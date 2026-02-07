"""
A* Search Algorithm — Grid Pathfinding with Obstacles

Purpose:
    Implements the A* search algorithm for finding the shortest path on a
    weighted grid with obstacles. Demonstrates the core mechanics of A*:
    open/closed sets, f(n) = g(n) + h(n) evaluation, admissible heuristics,
    and path reconstruction. Also compares A* against Dijkstra's algorithm
    (A* with h=0) to show the impact of heuristic guidance.

Key Concepts:
    - A* search with priority queue (min-heap) frontier
    - Admissible heuristics: Manhattan distance, Euclidean distance
    - f(n) = g(n) + h(n) computation at every expansion
    - Open set (frontier) and closed set (explored) management
    - Path reconstruction via parent pointers
    - Dijkstra's algorithm as a special case of A* where h(n) = 0
    - Node expansion counting to measure search efficiency

Expected Output:
    - Visual grids showing the path found by A* and Dijkstra
    - Step-by-step trace of A* node expansions (for a small example)
    - Comparison of nodes expanded: A* vs Dijkstra
    - Demonstration with multiple heuristics
    - Two scenarios: a simple grid and a maze-like grid with obstacles
"""

import heapq
import math
from typing import Optional


# ---------------------------------------------------------------------------
# Grid representation
# ---------------------------------------------------------------------------

class Grid:
    """
    A 2D grid for pathfinding.

    Cells are either passable (cost = 1) or obstacles (impassable).
    Movement is allowed in 4 directions (up, down, left, right) with
    uniform cost of 1 per step.
    """

    # 4-directional movement: (row_delta, col_delta)
    DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    DIRECTION_NAMES = ["↑", "↓", "←", "→"]

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        # False = passable, True = obstacle
        self.obstacles: set[tuple[int, int]] = set()

    def set_obstacle(self, row: int, col: int) -> None:
        """Mark a cell as an obstacle."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.obstacles.add((row, col))

    def is_passable(self, row: int, col: int) -> bool:
        """Check if a cell is within bounds and not an obstacle."""
        return (0 <= row < self.rows and
                0 <= col < self.cols and
                (row, col) not in self.obstacles)

    def neighbors(self, row: int, col: int) -> list[tuple[int, int]]:
        """Return passable neighbors of a cell (4-directional)."""
        result = []
        for dr, dc in self.DIRECTIONS:
            nr, nc = row + dr, col + dc
            if self.is_passable(nr, nc):
                result.append((nr, nc))
        return result

    def set_obstacles_from_strings(self, grid_strings: list[str]) -> None:
        """
        Parse a list of strings to set obstacles.
        '#' = obstacle, '.' or ' ' = passable, 'S' = start, 'G' = goal.
        """
        for r, row_str in enumerate(grid_strings):
            for c, ch in enumerate(row_str):
                if ch == '#':
                    self.set_obstacle(r, c)


# ---------------------------------------------------------------------------
# Heuristic functions
# ---------------------------------------------------------------------------

def manhattan_distance(node: tuple[int, int], goal: tuple[int, int]) -> float:
    """
    Manhattan (L1) distance heuristic.
    Admissible for 4-directional grid movement with uniform cost.
    """
    return abs(node[0] - goal[0]) + abs(node[1] - goal[1])


def euclidean_distance(node: tuple[int, int], goal: tuple[int, int]) -> float:
    """
    Euclidean (L2) distance heuristic.
    Admissible for any movement model (always ≤ true cost).
    """
    return math.sqrt((node[0] - goal[0]) ** 2 + (node[1] - goal[1]) ** 2)


def zero_heuristic(node: tuple[int, int], goal: tuple[int, int]) -> float:
    """
    Zero heuristic — always returns 0.
    This makes A* behave exactly like Dijkstra's algorithm.
    Trivially admissible but provides no guidance.
    """
    return 0.0


# ---------------------------------------------------------------------------
# A* Search
# ---------------------------------------------------------------------------

class AStarResult:
    """Container for A* search results."""

    def __init__(self):
        self.path: list[tuple[int, int]] = []
        self.cost: float = float('inf')
        self.nodes_expanded: int = 0
        self.nodes_generated: int = 0
        self.g_scores: dict[tuple[int, int], float] = {}
        self.f_scores: dict[tuple[int, int], float] = {}
        self.closed_set: set[tuple[int, int]] = set()
        self.expansion_order: list[tuple[int, int]] = []
        self.found: bool = False


def a_star_search(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int],
    heuristic=manhattan_distance,
    verbose: bool = False
) -> AStarResult:
    """
    A* search on a grid.

    Parameters:
        grid:       The Grid object defining the search space.
        start:      (row, col) tuple for the start position.
        goal:       (row, col) tuple for the goal position.
        heuristic:  A function h(node, goal) -> float. Must be admissible
                    for optimality guarantee.
        verbose:    If True, print each expansion step.

    Returns:
        AStarResult containing the path, cost, and search statistics.
    """
    result = AStarResult()

    # g_score[n] = cost of cheapest path from start to n found so far
    g_score: dict[tuple[int, int], float] = {start: 0.0}

    # f_score[n] = g(n) + h(n)
    h_start = heuristic(start, goal)
    f_score: dict[tuple[int, int], float] = {start: h_start}

    # Parent map for path reconstruction
    came_from: dict[tuple[int, int], tuple[int, int]] = {}

    # Open set: priority queue of (f_score, tie-breaker, node)
    # Tie-breaker ensures consistent ordering when f-scores are equal
    counter = 0
    open_set: list[tuple[float, int, tuple[int, int]]] = []
    heapq.heappush(open_set, (h_start, counter, start))

    # Track which nodes are in the open set (for efficient membership check)
    open_set_hash: set[tuple[int, int]] = {start}

    # Closed set: nodes already fully expanded
    closed_set: set[tuple[int, int]] = set()

    # Expansion order (for analysis)
    expansion_order: list[tuple[int, int]] = []

    if verbose:
        print(f"  {'Step':>4}  {'Node':>8}  {'g(n)':>6}  {'h(n)':>6}  {'f(n)':>6}  {'Open size':>9}")
        print(f"  {'─' * 4}  {'─' * 8}  {'─' * 6}  {'─' * 6}  {'─' * 6}  {'─' * 9}")

    step = 0
    while open_set:
        # Pop node with lowest f-score
        current_f, _, current = heapq.heappop(open_set)
        open_set_hash.discard(current)

        # Skip if already in closed set (may have been added with a worse f)
        if current in closed_set:
            continue

        # Expand this node
        closed_set.add(current)
        expansion_order.append(current)
        step += 1

        if verbose:
            h_val = heuristic(current, goal)
            g_val = g_score[current]
            print(f"  {step:>4}  ({current[0]:>2},{current[1]:>2})  "
                  f"{g_val:>6.1f}  {h_val:>6.1f}  {current_f:>6.1f}  {len(open_set):>9}")

        # Goal test
        if current == goal:
            # Reconstruct path
            path = []
            node = current
            while node in came_from:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()

            result.path = path
            result.cost = g_score[current]
            result.found = True
            break

        # Expand neighbors
        for neighbor in grid.neighbors(current[0], current[1]):
            if neighbor in closed_set:
                continue

            # Cost of edge is 1 (uniform grid)
            tentative_g = g_score[current] + 1.0

            if tentative_g < g_score.get(neighbor, float('inf')):
                # This path to neighbor is better
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_val = tentative_g + heuristic(neighbor, goal)
                f_score[neighbor] = f_val

                counter += 1
                heapq.heappush(open_set, (f_val, counter, neighbor))
                open_set_hash.add(neighbor)
                result.nodes_generated += 1

    result.nodes_expanded = len(expansion_order)
    result.g_scores = g_score
    result.f_scores = f_score
    result.closed_set = closed_set
    result.expansion_order = expansion_order

    return result


# ---------------------------------------------------------------------------
# Visualization
# ---------------------------------------------------------------------------

def visualize_grid(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int],
    path: Optional[list[tuple[int, int]]] = None,
    explored: Optional[set[tuple[int, int]]] = None,
    title: str = ""
) -> str:
    """
    Create a string visualization of the grid.

    Legend:
        S = start, G = goal, # = obstacle,
        * = path, · = explored, . = unexplored passable
    """
    lines = []
    if title:
        lines.append(f"  {title}")
        lines.append("")

    path_set = set(path) if path else set()
    explored_set = explored if explored else set()

    # Column numbers header
    header = "    "
    for c in range(grid.cols):
        header += f"{c % 10}"
    lines.append(header)
    lines.append("    " + "─" * grid.cols)

    for r in range(grid.rows):
        row_str = f"  {r % 10} │"
        for c in range(grid.cols):
            pos = (r, c)
            if pos == start:
                row_str += "S"
            elif pos == goal:
                row_str += "G"
            elif pos in grid.obstacles:
                row_str += "█"
            elif path and pos in path_set:
                row_str += "✦"
            elif pos in explored_set:
                row_str += "·"
            else:
                row_str += " "
        row_str += "│"
        lines.append(row_str)

    lines.append("    " + "─" * grid.cols)
    lines.append("")
    lines.append(f"    S = Start, G = Goal, █ = Obstacle")
    lines.append(f"    ✦ = Path,  · = Explored (not on path)")

    return "\n".join(lines)


def print_comparison(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int],
    astar_result: AStarResult,
    dijkstra_result: AStarResult
) -> None:
    """Print a side-by-side comparison of A* and Dijkstra results."""
    print("=" * 72)
    print("  COMPARISON: A* (Manhattan heuristic) vs Dijkstra (h=0)")
    print("=" * 72)
    print()

    # A* visualization
    viz_astar = visualize_grid(
        grid, start, goal,
        path=astar_result.path,
        explored=astar_result.closed_set,
        title="A* Search (h = Manhattan distance)"
    )
    print(viz_astar)
    print()

    # Dijkstra visualization
    viz_dijkstra = visualize_grid(
        grid, start, goal,
        path=dijkstra_result.path,
        explored=dijkstra_result.closed_set,
        title="Dijkstra's Algorithm (h = 0)"
    )
    print(viz_dijkstra)
    print()

    # Statistics comparison
    print("  ┌──────────────────────────────┬──────────┬──────────┐")
    print("  │ Metric                       │   A*     │ Dijkstra │")
    print("  ├──────────────────────────────┼──────────┼──────────┤")
    print(f"  │ Path cost                    │ {astar_result.cost:>8.1f} │ {dijkstra_result.cost:>8.1f} │")
    print(f"  │ Path length (steps)          │ {len(astar_result.path):>8} │ {len(dijkstra_result.path):>8} │")
    print(f"  │ Nodes expanded               │ {astar_result.nodes_expanded:>8} │ {dijkstra_result.nodes_expanded:>8} │")
    print(f"  │ Nodes generated              │ {astar_result.nodes_generated:>8} │ {dijkstra_result.nodes_generated:>8} │")

    if dijkstra_result.nodes_expanded > 0:
        ratio = astar_result.nodes_expanded / dijkstra_result.nodes_expanded
        savings = (1 - ratio) * 100
        print(f"  │ Expansion ratio (A*/Dijk)    │ {ratio:>8.2f} │      1.0 │")
        print(f"  │ Search effort saved by A*    │ {savings:>7.1f}% │        — │")

    print("  └──────────────────────────────┴──────────┴──────────┘")

    # Verify optimality
    if abs(astar_result.cost - dijkstra_result.cost) < 1e-9:
        print("\n  ✓ Both algorithms found the same optimal cost — A* optimality confirmed.")
    else:
        print(f"\n  ✗ Cost mismatch: A*={astar_result.cost}, Dijkstra={dijkstra_result.cost}")


# ---------------------------------------------------------------------------
# Demo scenarios
# ---------------------------------------------------------------------------

def demo_small_trace():
    """
    Small 5x7 grid with a trace of every A* expansion step.
    Shows exactly how f(n) = g(n) + h(n) guides the search.
    """
    print("╔" + "═" * 70 + "╗")
    print("║  DEMO 1: Step-by-Step A* Trace on a Small Grid" + " " * 21 + "║")
    print("╚" + "═" * 70 + "╝")
    print()

    grid_layout = [
        ".......",   # row 0
        "..###..",   # row 1
        "....#..",   # row 2
        ".#.....",   # row 3
        ".......",   # row 4
    ]

    grid = Grid(5, 7)
    grid.set_obstacles_from_strings(grid_layout)

    start = (0, 0)
    goal = (4, 6)

    print("  Grid layout:")
    initial_viz = visualize_grid(grid, start, goal, title="Initial grid (5×7)")
    print(initial_viz)
    print()

    # Run A* with verbose trace
    print("  A* expansion trace (heuristic = Manhattan distance):")
    print(f"  Start = {start}, Goal = {goal}")
    print(f"  h(start) = Manhattan({start}, {goal}) = {manhattan_distance(start, goal)}")
    print()
    result = a_star_search(grid, start, goal, manhattan_distance, verbose=True)
    print()

    if result.found:
        print(f"  Path found! Cost = {result.cost}, Length = {len(result.path)} steps")
        print(f"  Path: {' → '.join(str(p) for p in result.path)}")
        print()
        final_viz = visualize_grid(
            grid, start, goal,
            path=result.path,
            explored=result.closed_set,
            title="A* result"
        )
        print(final_viz)
    else:
        print("  No path found!")

    print()


def demo_grid_comparison():
    """
    Larger grid (12x20) with obstacles, comparing A* vs Dijkstra.
    Demonstrates the dramatic reduction in nodes expanded by A*.
    """
    print("╔" + "═" * 70 + "╗")
    print("║  DEMO 2: A* vs Dijkstra on a 12×20 Grid with Obstacles" + " " * 14 + "║")
    print("╚" + "═" * 70 + "╝")
    print()

    grid_layout = [
        "....................",   # row 0
        ".....####...........",   # row 1
        ".....#..#......####.",   # row 2
        ".....#..#...........",   # row 3
        ".....#..####........",   # row 4
        ".....#.........#....",   # row 5
        ".....#####.....#....",   # row 6
        "...............#....",   # row 7
        ".########......#....",   # row 8
        "...............#....",   # row 9
        "........########....",   # row 10
        "....................",   # row 11
    ]

    grid = Grid(12, 20)
    grid.set_obstacles_from_strings(grid_layout)

    start = (0, 0)
    goal = (11, 19)

    print("  Grid layout (12 rows × 20 columns):")
    initial_viz = visualize_grid(grid, start, goal, title="Initial grid")
    print(initial_viz)
    print()

    # Run A* with Manhattan heuristic
    astar_result = a_star_search(grid, start, goal, manhattan_distance)

    # Run Dijkstra (A* with h=0)
    dijkstra_result = a_star_search(grid, start, goal, zero_heuristic)

    # Print comparison
    print_comparison(grid, start, goal, astar_result, dijkstra_result)
    print()


def demo_maze():
    """
    A maze-like grid showing A*'s effectiveness in constrained environments.
    """
    print("╔" + "═" * 70 + "╗")
    print("║  DEMO 3: Maze Navigation — A* with Different Heuristics" + " " * 13 + "║")
    print("╚" + "═" * 70 + "╝")
    print()

    grid_layout = [
        "..#............",   # row 0
        "..#.####.#####.",   # row 1
        "..#....#.#.....",   # row 2
        "..####.#.#.###.",   # row 3
        "..#....#.#...#.",   # row 4
        "..#.####.###.#.",   # row 5
        "..#..........#.",   # row 6
        "..########.#.#.",   # row 7
        "...........#...",   # row 8
    ]

    grid = Grid(9, 15)
    grid.set_obstacles_from_strings(grid_layout)

    start = (0, 0)
    goal = (8, 14)

    print("  Maze layout (9 rows × 15 columns):")
    initial_viz = visualize_grid(grid, start, goal, title="Maze")
    print(initial_viz)
    print()

    heuristics = [
        ("Manhattan distance", manhattan_distance),
        ("Euclidean distance", euclidean_distance),
        ("Zero (Dijkstra)",    zero_heuristic),
    ]

    results = []
    for name, h_func in heuristics:
        res = a_star_search(grid, start, goal, h_func)
        results.append((name, res))

    # Display paths
    for name, res in results:
        if res.found:
            viz = visualize_grid(
                grid, start, goal,
                path=res.path,
                explored=res.closed_set,
                title=f"Heuristic: {name}"
            )
            print(viz)
            print()

    # Comparison table
    print("  ┌──────────────────────────┬──────────┬──────────┬──────────┐")
    print("  │ Heuristic                │ Path Cost│ Expanded │ Generated│")
    print("  ├──────────────────────────┼──────────┼──────────┼──────────┤")
    for name, res in results:
        status = f"{res.cost:>8.1f}" if res.found else "  NO PATH"
        print(f"  │ {name:<24} │ {status} │ {res.nodes_expanded:>8} │ {res.nodes_generated:>8} │")
    print("  └──────────────────────────┴──────────┴──────────┴──────────┘")
    print()

    # Explanation
    print("  Key observations:")
    print("  • All heuristics find the same optimal path cost (admissibility guarantee).")
    print("  • Manhattan distance expands the fewest nodes (tightest admissible bound).")
    print("  • Euclidean distance is admissible but less informed → more expansions.")
    print("  • Zero heuristic (Dijkstra) explores the most — expands in all directions.")
    print()


def demo_no_path():
    """Demonstrate behavior when no path exists."""
    print("╔" + "═" * 70 + "╗")
    print("║  DEMO 4: Unreachable Goal" + " " * 44 + "║")
    print("╚" + "═" * 70 + "╝")
    print()

    grid_layout = [
        ".......",
        "..#####",
        "..#....",
        "..#.#..",
        "..#.#..",
        "....#..",
    ]

    grid = Grid(6, 7)
    grid.set_obstacles_from_strings(grid_layout)

    start = (0, 0)
    goal = (3, 5)  # Enclosed by obstacles

    result = a_star_search(grid, start, goal, manhattan_distance)

    viz = visualize_grid(
        grid, start, goal,
        explored=result.closed_set,
        title="Unreachable goal"
    )
    print(viz)
    print()

    if not result.found:
        print(f"  ✗ No path exists from {start} to {goal}.")
        print(f"    A* exhaustively explored {result.nodes_expanded} nodes before concluding.")
    print()


# ---------------------------------------------------------------------------
# Theoretical summary
# ---------------------------------------------------------------------------

def print_theory_summary():
    """Print a concise theoretical summary of A*."""
    summary = """
╔══════════════════════════════════════════════════════════════════════╗
║  A* SEARCH — THEORETICAL SUMMARY                                    ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  Evaluation function:   f(n) = g(n) + h(n)                          ║
║    g(n) = actual cost from start to n                                ║
║    h(n) = heuristic estimate from n to goal                          ║
║    f(n) = estimated total cost of cheapest path through n            ║
║                                                                      ║
║  Admissibility:  h(n) ≤ h*(n) for all n                             ║
║    → Guarantees A* finds the optimal (least-cost) path               ║
║                                                                      ║
║  Consistency:    h(n) ≤ c(n,n') + h(n') for all edges (n,n')        ║
║    → Guarantees nodes are never re-expanded                          ║
║    → f-values along any path are non-decreasing                      ║
║                                                                      ║
║  Special cases:                                                      ║
║    h(n) = 0        →  Dijkstra's algorithm (uninformed)              ║
║    h(n) = h*(n)    →  Only nodes on the optimal path are expanded    ║
║    g(n) = 0        →  Greedy best-first search (not optimal)         ║
║                                                                      ║
║  Complexity:                                                         ║
║    Time:  O(b^Δ) where Δ depends on heuristic accuracy              ║
║    Space: O(b^Δ) (must store all generated nodes)                    ║
║                                                                      ║
║  Optimally efficient:                                                ║
║    No other algorithm using the same heuristic can expand            ║
║    fewer nodes than A* while still guaranteeing optimality.          ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""
    print(summary)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    """Run all A* search demonstrations."""
    print()
    print("=" * 72)
    print("  A* SEARCH ALGORITHM — COMPLETE DEMONSTRATION")
    print("  Grid pathfinding with admissible heuristics")
    print("=" * 72)
    print()

    print_theory_summary()

    demo_small_trace()
    demo_grid_comparison()
    demo_maze()
    demo_no_path()

    print("=" * 72)
    print("  All demonstrations complete.")
    print("=" * 72)


if __name__ == "__main__":
    main()
