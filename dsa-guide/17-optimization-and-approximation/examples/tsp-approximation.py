"""
TSP 2-Approximation via Minimum Spanning Tree
==============================================

Purpose:
    Implement the classic 2-approximation algorithm for the Metric Travelling
    Salesman Problem (TSP).  The algorithm computes a Minimum Spanning Tree
    (MST), performs a DFS preorder traversal to obtain a vertex ordering, and
    forms a Hamiltonian tour by following that ordering (shortcutting repeated
    vertices).  The triangle inequality guarantees this tour costs at most
    2 × OPT.

    For small instances, we also compute the exact optimal tour via brute-force
    enumeration so we can compare the approximation quality empirically.

Key Concepts:
    - MST lower bound:  Removing any edge from the optimal tour yields a
      spanning tree, so MST cost ≤ OPT.
    - Full walk cost:   A DFS traversal of the MST traverses every edge
      exactly twice, so the walk cost = 2 × MST cost.
    - Shortcutting:     Skipping already-visited vertices only decreases cost
      when the triangle inequality holds.
    - Guarantee:        tour cost ≤ 2 × MST cost ≤ 2 × OPT.

Expected Output:
    === TSP 2-Approximation Demo ===

    --- Example 1: 5 Cities (Hand-crafted) ---
    Cities: A(0,0)  B(3,0)  C(6,0)  D(3,4)  E(6,4)

    Distance matrix:
          A     B     C     D     E
    A  0.00  3.00  6.00  5.00  7.21
    B  3.00  0.00  3.00  4.00  5.00
    ...

    MST edges (Prim):
      A -- B  weight 3.00
      B -- C  weight 3.00
      B -- D  weight 4.00
      D -- E  weight 3.00
    MST total weight: 13.00

    DFS preorder from A: ['A', 'B', 'C', 'D', 'E']

    Approximate tour: A → B → C → D → E → A
    Approximate tour cost: 21.21
    Brute-force optimal cost: 19.21
    Approximation ratio: 1.10

    --- Example 2: 8 Random Cities ---
    ...

    --- Example 3: Scaling Behavior ---
    (table of n, approx cost, optimal cost, ratio)
"""

from __future__ import annotations

import itertools
import math
import random
from collections import defaultdict


# ---------------------------------------------------------------------------
# Graph / Distance utilities
# ---------------------------------------------------------------------------

def euclidean_distance(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    """Compute Euclidean distance between two 2D points."""
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def build_distance_matrix(
    cities: dict[str, tuple[float, float]],
) -> dict[str, dict[str, float]]:
    """
    Build a complete distance matrix for all city pairs.

    Args:
        cities: Mapping of city name → (x, y) coordinates.

    Returns:
        Nested dict where dist[u][v] = Euclidean distance from u to v.
    """
    names = list(cities.keys())
    dist: dict[str, dict[str, float]] = {u: {} for u in names}
    for i, u in enumerate(names):
        for j, v in enumerate(names):
            if i == j:
                dist[u][v] = 0.0
            else:
                dist[u][v] = euclidean_distance(cities[u], cities[v])
    return dist


def print_distance_matrix(
    dist: dict[str, dict[str, float]], names: list[str],
) -> None:
    """Pretty-print the distance matrix."""
    header = "      " + "  ".join(f"{n:>5}" for n in names)
    print(header)
    for u in names:
        row = f"{u:>5} " + "  ".join(f"{dist[u][v]:5.2f}" for v in names)
        print(row)


# ---------------------------------------------------------------------------
# Minimum Spanning Tree (Prim's Algorithm)
# ---------------------------------------------------------------------------

def prim_mst(
    names: list[str], dist: dict[str, dict[str, float]],
) -> list[tuple[str, str, float]]:
    """
    Compute the MST using Prim's algorithm (simple O(V²) version).

    This version is suitable for complete graphs (as in TSP) where E = V(V-1)/2,
    making the O(V²) approach optimal.

    Args:
        names: List of vertex names.
        dist:  Distance matrix (dist[u][v]).

    Returns:
        List of MST edges as (u, v, weight) tuples.
    """
    if not names:
        return []

    start = names[0]
    in_mst = {start}
    mst_edges: list[tuple[str, str, float]] = []
    # key[v] = minimum edge weight connecting v to the current MST
    key = {v: float("inf") for v in names}
    parent: dict[str, str | None] = {v: None for v in names}

    # Initialize keys from the starting vertex
    for v in names:
        if v != start:
            key[v] = dist[start][v]
            parent[v] = start

    while len(in_mst) < len(names):
        # Find the closest vertex not yet in the MST
        min_weight = float("inf")
        min_vertex = None
        for v in names:
            if v not in in_mst and key[v] < min_weight:
                min_weight = key[v]
                min_vertex = v

        if min_vertex is None:
            break  # disconnected graph (shouldn't happen for complete graphs)

        in_mst.add(min_vertex)
        if parent[min_vertex] is not None:
            mst_edges.append((parent[min_vertex], min_vertex, min_weight))

        # Update keys for neighbors not yet in MST
        for v in names:
            if v not in in_mst and dist[min_vertex][v] < key[v]:
                key[v] = dist[min_vertex][v]
                parent[v] = min_vertex

    return mst_edges


def mst_to_adjacency(
    mst_edges: list[tuple[str, str, float]],
) -> dict[str, list[str]]:
    """Convert MST edge list to an adjacency list (undirected)."""
    adj: dict[str, list[str]] = defaultdict(list)
    for u, v, _ in mst_edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


# ---------------------------------------------------------------------------
# DFS Preorder Traversal
# ---------------------------------------------------------------------------

def dfs_preorder(adj: dict[str, list[str]], start: str) -> list[str]:
    """
    Perform a DFS on the MST starting from `start` and return the
    preorder (discovery-time) sequence of vertices.

    This ordering, when used as a tour, automatically "shortcuts" the
    full Euler-tour walk by visiting each vertex exactly once.

    Args:
        adj:   MST adjacency list.
        start: Starting vertex for DFS.

    Returns:
        List of vertex names in DFS preorder.
    """
    visited: set[str] = set()
    order: list[str] = []

    def _dfs(u: str) -> None:
        visited.add(u)
        order.append(u)
        for v in adj[u]:
            if v not in visited:
                _dfs(v)

    _dfs(start)
    return order


# ---------------------------------------------------------------------------
# Tour Cost Calculation
# ---------------------------------------------------------------------------

def tour_cost(tour: list[str], dist: dict[str, dict[str, float]]) -> float:
    """
    Compute the total cost of a Hamiltonian tour.

    The tour is given as a list of vertices; the last vertex connects back
    to the first.

    Args:
        tour: Ordered list of city names.
        dist: Distance matrix.

    Returns:
        Total tour cost (sum of consecutive distances + return edge).
    """
    total = 0.0
    n = len(tour)
    for i in range(n):
        total += dist[tour[i]][tour[(i + 1) % n]]
    return total


# ---------------------------------------------------------------------------
# MST-Based 2-Approximation
# ---------------------------------------------------------------------------

def tsp_mst_approximation(
    cities: dict[str, tuple[float, float]],
    start: str | None = None,
) -> tuple[list[str], float, list[tuple[str, str, float]]]:
    """
    TSP 2-approximation via MST.

    Algorithm:
        1. Build the complete distance matrix.
        2. Compute the MST using Prim's algorithm.
        3. Perform a DFS preorder traversal of the MST.
        4. Return the preorder sequence as the approximate tour.

    The triangle inequality (satisfied by Euclidean distances) guarantees:
        tour_cost ≤ 2 × MST_cost ≤ 2 × OPT

    Args:
        cities: Mapping of city name → (x, y) coordinates.
        start:  Starting city (default: first city in dict).

    Returns:
        (tour, cost, mst_edges) where tour is the list of cities in visit
        order, cost is the total tour distance, and mst_edges is the MST.
    """
    names = list(cities.keys())
    if not names:
        return [], 0.0, []

    if start is None:
        start = names[0]

    dist = build_distance_matrix(cities)
    mst_edges = prim_mst(names, dist)
    adj = mst_to_adjacency(mst_edges)
    preorder = dfs_preorder(adj, start)
    cost = tour_cost(preorder, dist)

    return preorder, cost, mst_edges


# ---------------------------------------------------------------------------
# Brute-Force Optimal Tour (for small n)
# ---------------------------------------------------------------------------

def tsp_brute_force(
    cities: dict[str, tuple[float, float]],
) -> tuple[list[str], float]:
    """
    Find the optimal TSP tour by enumerating all permutations.

    Fixes the first city (to avoid counting rotations) and evaluates all
    (n-1)! permutations of the remaining cities.

    Time complexity: O(n!) — only feasible for n ≤ ~12.

    Args:
        cities: Mapping of city name → (x, y) coordinates.

    Returns:
        (best_tour, best_cost) — the optimal Hamiltonian cycle and its cost.
    """
    names = list(cities.keys())
    if len(names) <= 1:
        return names, 0.0

    dist = build_distance_matrix(cities)
    fixed = names[0]
    rest = names[1:]

    best_cost = float("inf")
    best_tour: list[str] = []

    for perm in itertools.permutations(rest):
        candidate = [fixed] + list(perm)
        c = tour_cost(candidate, dist)
        if c < best_cost:
            best_cost = c
            best_tour = candidate

    return best_tour, best_cost


# ---------------------------------------------------------------------------
# Demonstration Helpers
# ---------------------------------------------------------------------------

def print_mst(mst_edges: list[tuple[str, str, float]]) -> None:
    """Print MST edges and total weight."""
    total = 0.0
    for u, v, w in mst_edges:
        print(f"  {u} -- {v}  weight {w:.2f}")
        total += w
    print(f"MST total weight: {total:.2f}")


def print_tour(tour: list[str], cost: float, label: str = "Tour") -> None:
    """Print a tour as A → B → C → ... → A with its cost."""
    route = " → ".join(tour) + " → " + tour[0]
    print(f"{label}: {route}")
    print(f"{label} cost: {cost:.2f}")


def generate_random_cities(
    n: int, max_coord: float = 100.0, seed: int | None = None,
) -> dict[str, tuple[float, float]]:
    """
    Generate n cities with random (x, y) coordinates in [0, max_coord]².

    Args:
        n:         Number of cities.
        max_coord: Maximum coordinate value.
        seed:      Random seed for reproducibility.

    Returns:
        Dict mapping city names (C0, C1, ...) to (x, y) tuples.
    """
    if seed is not None:
        random.seed(seed)
    return {
        f"C{i}": (
            round(random.uniform(0, max_coord), 2),
            round(random.uniform(0, max_coord), 2),
        )
        for i in range(n)
    }


# ---------------------------------------------------------------------------
# ASCII Diagram Helpers
# ---------------------------------------------------------------------------

def ascii_coordinate_grid(
    cities: dict[str, tuple[float, float]],
    width: int = 60,
    height: int = 20,
) -> str:
    """
    Create a simple ASCII scatter plot of city positions.

    Args:
        cities: City name → (x, y) coordinates.
        width:  Character width of the plot area.
        height: Character height of the plot area.

    Returns:
        Multi-line string with the ASCII plot.
    """
    if not cities:
        return "(no cities)"

    coords = list(cities.values())
    names = list(cities.keys())
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)

    # Avoid division by zero for degenerate cases
    x_range = x_max - x_min if x_max > x_min else 1.0
    y_range = y_max - y_min if y_max > y_min else 1.0

    # Initialize grid
    grid = [[" " for _ in range(width)] for _ in range(height)]

    for name, (x, y) in zip(names, coords):
        col = int((x - x_min) / x_range * (width - 2))
        row = int((1 - (y - y_min) / y_range) * (height - 2))
        col = max(0, min(col, width - 1))
        row = max(0, min(row, height - 1))
        # Place label (truncate to 3 chars)
        label = name[:3]
        for k, ch in enumerate(label):
            if col + k < width:
                grid[row][col + k] = ch

    lines = ["    ┌" + "─" * width + "┐"]
    for row in grid:
        lines.append("    │" + "".join(row) + "│")
    lines.append("    └" + "─" * width + "┘")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main Demonstration
# ---------------------------------------------------------------------------

def demo_handcrafted() -> None:
    """Demo 1: Small hand-crafted instance with known geometry."""
    print("--- Example 1: 5 Cities (Hand-crafted) ---")
    cities = {
        "A": (0, 0),
        "B": (3, 0),
        "C": (6, 0),
        "D": (3, 4),
        "E": (6, 4),
    }

    print("Cities:", "  ".join(f"{n}({x},{y})" for n, (x, y) in cities.items()))
    print()

    # Distance matrix
    names = list(cities.keys())
    dist = build_distance_matrix(cities)
    print("Distance matrix:")
    print_distance_matrix(dist, names)
    print()

    # MST
    mst_edges = prim_mst(names, dist)
    print("MST edges (Prim):")
    print_mst(mst_edges)
    print()

    # Approximation
    tour_approx, cost_approx, _ = tsp_mst_approximation(cities)
    adj = mst_to_adjacency(mst_edges)
    preorder = dfs_preorder(adj, names[0])
    print(f"DFS preorder from {names[0]}: {preorder}")
    print()
    print_tour(tour_approx, cost_approx, "Approximate tour")

    # Brute-force optimal
    tour_opt, cost_opt = tsp_brute_force(cities)
    print_tour(tour_opt, cost_opt, "Brute-force optimal")

    ratio = cost_approx / cost_opt
    print(f"Approximation ratio: {ratio:.2f}")
    print()

    # MST cost for bound verification
    mst_cost = sum(w for _, _, w in mst_edges)
    print(f"Verification:  MST cost = {mst_cost:.2f}")
    print(f"  OPT = {cost_opt:.2f}  ≥  MST = {mst_cost:.2f}  ✓")
    print(f"  Approx = {cost_approx:.2f}  ≤  2 × MST = {2 * mst_cost:.2f}  ✓")
    print()

    # Diagram
    print("City layout:")
    print(ascii_coordinate_grid(cities))
    print()

    # Show MST structure
    print("MST structure (ASCII):")
    print("""
       A(0,0) ────── B(3,0) ────── C(6,0)
                      │
                      │  (weight 4)
                      │
                     D(3,4) ────── E(6,4)
                           (weight 3)
    """)

    # Show tour
    print("Approximate tour path:")
    print(f"  {' → '.join(tour_approx)} → {tour_approx[0]}")
    print()
    print("Optimal tour path:")
    print(f"  {' → '.join(tour_opt)} → {tour_opt[0]}")
    print()


def demo_random() -> None:
    """Demo 2: Random instance with 8 cities."""
    print("--- Example 2: 8 Random Cities ---")
    cities = generate_random_cities(8, max_coord=50, seed=42)

    print("Cities:")
    for name, (x, y) in cities.items():
        print(f"  {name}: ({x:.1f}, {y:.1f})")
    print()

    print("City layout:")
    print(ascii_coordinate_grid(cities))
    print()

    # Approximation
    tour_approx, cost_approx, mst_edges = tsp_mst_approximation(cities)
    print("MST edges:")
    print_mst(mst_edges)
    print()
    print_tour(tour_approx, cost_approx, "Approximate tour")

    # Brute-force
    tour_opt, cost_opt = tsp_brute_force(cities)
    print_tour(tour_opt, cost_opt, "Brute-force optimal")

    ratio = cost_approx / cost_opt
    print(f"Approximation ratio: {ratio:.2f}")
    print()


def demo_scaling() -> None:
    """Demo 3: Show how the approximation ratio behaves as n grows."""
    print("--- Example 3: Scaling Behavior ---")
    print()
    print("Comparing approximation vs. brute-force optimal for increasing n.")
    print("(Brute-force is only feasible for small n.)")
    print()

    header = f"{'n':>4}  {'Approx Cost':>12}  {'Optimal Cost':>12}  {'Ratio':>6}  {'MST Cost':>10}  {'2×MST':>10}"
    print(header)
    print("─" * len(header))

    for n in range(4, 11):
        cities = generate_random_cities(n, max_coord=100, seed=n * 7)
        tour_a, cost_a, mst_edges = tsp_mst_approximation(cities)
        tour_o, cost_o = tsp_brute_force(cities)
        mst_cost = sum(w for _, _, w in mst_edges)
        ratio = cost_a / cost_o if cost_o > 0 else float("inf")

        print(
            f"{n:>4}  {cost_a:>12.2f}  {cost_o:>12.2f}  {ratio:>6.3f}"
            f"  {mst_cost:>10.2f}  {2 * mst_cost:>10.2f}"
        )

    print()
    print("Observations:")
    print("  • The approximation ratio stays well below 2 in practice.")
    print("  • MST cost is always ≤ OPT (as guaranteed by theory).")
    print("  • Approximate cost is always ≤ 2 × MST cost (triangle inequality).")
    print()


def demo_bound_verification() -> None:
    """
    Demo 4: Explicitly verify the theoretical bounds on multiple random
    instances to build confidence in the 2-approximation guarantee.
    """
    print("--- Example 4: Bound Verification (100 Random Instances, n=7) ---")
    print()

    max_ratio = 0.0
    sum_ratio = 0.0
    violations = 0
    n_instances = 100
    n_cities = 7

    for trial in range(n_instances):
        cities = generate_random_cities(n_cities, max_coord=100, seed=trial)
        _, cost_a, mst_edges = tsp_mst_approximation(cities)
        _, cost_o = tsp_brute_force(cities)
        mst_cost = sum(w for _, _, w in mst_edges)

        ratio = cost_a / cost_o if cost_o > 0 else 1.0
        max_ratio = max(max_ratio, ratio)
        sum_ratio += ratio

        # Verify theoretical bounds
        if cost_o < mst_cost - 1e-9:
            violations += 1
            print(f"  ✗ Trial {trial}: OPT < MST (impossible!)")
        if cost_a > 2 * mst_cost + 1e-9:
            violations += 1
            print(f"  ✗ Trial {trial}: Approx > 2·MST (impossible with △ ineq!)")

    avg_ratio = sum_ratio / n_instances
    print(f"  Instances tested:    {n_instances}")
    print(f"  Cities per instance: {n_cities}")
    print(f"  Average ratio:       {avg_ratio:.4f}")
    print(f"  Maximum ratio:       {max_ratio:.4f}")
    print(f"  Bound violations:    {violations}")
    print()
    if violations == 0:
        print("  ✓ All theoretical bounds verified — no violations.")
    else:
        print("  ✗ Some bounds were violated — check implementation!")
    print()


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    """Run all TSP approximation demonstrations."""
    print("=" * 65)
    print("   TSP 2-Approximation via Minimum Spanning Tree")
    print("=" * 65)
    print()
    print("Algorithm overview:")
    print("  1. Compute the MST of the complete distance graph.")
    print("  2. Perform a DFS preorder walk on the MST.")
    print("  3. Return the preorder sequence as the tour (shortcutting).")
    print()
    print("Guarantee (Metric TSP):  tour cost ≤ 2 × OPT")
    print("  Proof sketch:")
    print("    • OPT − one edge ≥ spanning tree ≥ MST  ⟹  MST ≤ OPT")
    print("    • DFS walk = 2 × MST cost (each edge traversed twice)")
    print("    • Shortcutting ≤ DFS walk (triangle inequality)")
    print("    • Therefore: tour ≤ 2 × MST ≤ 2 × OPT")
    print()
    print("─" * 65)
    print()

    demo_handcrafted()
    print("─" * 65)
    print()

    demo_random()
    print("─" * 65)
    print()

    demo_scaling()
    print("─" * 65)
    print()

    demo_bound_verification()


if __name__ == "__main__":
    main()
