"""
BFS and DFS — Complete Implementations
=======================================

Purpose:
    Comprehensive implementations of Breadth-First Search and Depth-First
    Search with practical applications: level tracking, connected components,
    cycle detection (directed and undirected), and topological sort.

Key Concepts:
    - BFS explores level-by-level using a queue → shortest path in unweighted
      graphs, level tracking, bipartiteness testing.
    - DFS explores depth-first using a stack (or recursion) → cycle detection,
      topological ordering, connected components.
    - Cycle detection differs for directed vs. undirected graphs:
        • Directed:   a cycle exists ⟺ DFS encounters a back edge (a vertex
                      still in the current recursion stack).
        • Undirected: a cycle exists ⟺ DFS encounters a visited vertex that
                      is NOT the parent of the current vertex.
    - Topological sort (DFS-based) appends vertices in post-order, then
      reverses — valid only for DAGs.

Expected Output:
    === Graph Visualization ===
    (adjacency list printed for each demo graph)

    === BFS with Level Tracking ===
    (vertex visit order with distances / levels from source)

    === DFS — Recursive ===
    (vertex visit order with discovery/finish times)

    === DFS — Iterative ===
    (vertex visit order)

    === Connected Components (Undirected) ===
    (list of components)

    === Cycle Detection — Undirected Graph ===
    (whether a cycle exists and the cycle path)

    === Cycle Detection — Directed Graph ===
    (whether a cycle exists and the cycle path)

    === Topological Sort (DFS) ===
    (a valid topological ordering of a DAG)
"""

from collections import deque


# ---------------------------------------------------------------------------
# Graph helper
# ---------------------------------------------------------------------------

class Graph:
    """Simple adjacency-list graph supporting directed and undirected modes."""

    def __init__(self, directed=False):
        self.directed = directed
        self.adj = {}  # vertex -> list of neighbors

    def add_vertex(self, v):
        if v not in self.adj:
            self.adj[v] = []

    def add_edge(self, u, v):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].append(v)
        if not self.directed:
            self.adj[v].append(u)

    def vertices(self):
        return sorted(self.adj.keys())

    def display(self):
        for v in self.vertices():
            neighbors = ", ".join(str(n) for n in sorted(self.adj[v]))
            arrow = "→" if self.directed else "—"
            print(f"  {v} {arrow} [{neighbors}]")


# ---------------------------------------------------------------------------
# 1. BFS with level tracking
# ---------------------------------------------------------------------------

def bfs_with_levels(graph, source):
    """
    Breadth-First Search that tracks the level (distance) of every vertex
    from the source.

    Returns:
        visit_order : list of vertices in the order they were visited
        level       : dict mapping vertex → distance from source
        parent      : dict mapping vertex → predecessor on shortest path
    """
    visited = {source}
    queue = deque([source])
    level = {source: 0}
    parent = {source: None}
    visit_order = []

    while queue:
        u = queue.popleft()
        visit_order.append(u)

        for v in sorted(graph.adj.get(u, [])):
            if v not in visited:
                visited.add(v)
                level[v] = level[u] + 1
                parent[v] = u
                queue.append(v)

    return visit_order, level, parent


def reconstruct_path_bfs(parent, target):
    """Reconstruct shortest path from BFS parent map."""
    path = []
    current = target
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()
    return path


# ---------------------------------------------------------------------------
# 2. DFS — Recursive
# ---------------------------------------------------------------------------

def dfs_recursive(graph, source):
    """
    Recursive Depth-First Search that records discovery and finish times.

    Returns:
        visit_order : list of vertices in discovery order
        discovery   : dict mapping vertex → discovery time
        finish      : dict mapping vertex → finish time
    """
    visit_order = []
    discovery = {}
    finish = {}
    timer = [0]  # mutable counter for closure access

    def _dfs(u):
        timer[0] += 1
        discovery[u] = timer[0]
        visit_order.append(u)

        for v in sorted(graph.adj.get(u, [])):
            if v not in discovery:
                _dfs(v)

        timer[0] += 1
        finish[u] = timer[0]

    _dfs(source)

    # Visit any remaining vertices (disconnected components)
    for v in graph.vertices():
        if v not in discovery:
            _dfs(v)

    return visit_order, discovery, finish


# ---------------------------------------------------------------------------
# 3. DFS — Iterative
# ---------------------------------------------------------------------------

def dfs_iterative(graph, source):
    """
    Iterative Depth-First Search using an explicit stack.

    Returns:
        visit_order : list of vertices in visit order
    """
    visited = set()
    stack = [source]
    visit_order = []

    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        visit_order.append(u)

        # Push neighbors in reverse sorted order so that the smallest
        # neighbor is processed first (matches recursive DFS order).
        for v in sorted(graph.adj.get(u, []), reverse=True):
            if v not in visited:
                stack.append(v)

    return visit_order


# ---------------------------------------------------------------------------
# 4. Connected Components (undirected)
# ---------------------------------------------------------------------------

def connected_components(graph):
    """
    Find all connected components of an undirected graph using BFS.

    Returns:
        components : list of sets, each set is a connected component
    """
    visited = set()
    components = []

    for v in graph.vertices():
        if v not in visited:
            # BFS from v
            component = set()
            queue = deque([v])
            visited.add(v)
            while queue:
                u = queue.popleft()
                component.add(u)
                for w in graph.adj.get(u, []):
                    if w not in visited:
                        visited.add(w)
                        queue.append(w)
            components.append(component)

    return components


# ---------------------------------------------------------------------------
# 5. Cycle Detection — Undirected Graph
# ---------------------------------------------------------------------------

def has_cycle_undirected(graph):
    """
    Detect whether an undirected graph contains a cycle using DFS.

    A cycle exists if we encounter a visited vertex that is NOT the
    parent of the current vertex.

    Returns:
        (has_cycle, cycle_path)
        cycle_path is a list showing the cycle if found, else [].
    """
    visited = set()
    parent = {}

    def _dfs(u, par):
        visited.add(u)
        parent[u] = par

        for v in graph.adj.get(u, []):
            if v not in visited:
                result = _dfs(v, u)
                if result is not None:
                    return result
            elif v != par:
                # Found a cycle: reconstruct it
                cycle = [v]
                curr = u
                while curr != v:
                    cycle.append(curr)
                    curr = parent[curr]
                cycle.append(v)
                return cycle

        return None

    for v in graph.vertices():
        if v not in visited:
            result = _dfs(v, None)
            if result is not None:
                return True, result

    return False, []


# ---------------------------------------------------------------------------
# 6. Cycle Detection — Directed Graph
# ---------------------------------------------------------------------------

def has_cycle_directed(graph):
    """
    Detect whether a directed graph contains a cycle using DFS.

    A cycle exists if we encounter a vertex that is in the current
    recursion stack (i.e., a back edge).

    Returns:
        (has_cycle, cycle_path)
        cycle_path is a list showing the cycle if found, else [].
    """
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {v: WHITE for v in graph.vertices()}
    parent = {v: None for v in graph.vertices()}

    def _dfs(u):
        color[u] = GRAY

        for v in graph.adj.get(u, []):
            if color[v] == GRAY:
                # Back edge found → cycle
                cycle = [v]
                curr = u
                while curr != v:
                    cycle.append(curr)
                    curr = parent[curr]
                cycle.append(v)
                cycle.reverse()
                return cycle
            if color[v] == WHITE:
                parent[v] = u
                result = _dfs(v)
                if result is not None:
                    return result

        color[u] = BLACK
        return None

    for v in graph.vertices():
        if color[v] == WHITE:
            result = _dfs(v)
            if result is not None:
                return True, result

    return False, []


# ---------------------------------------------------------------------------
# 7. Topological Sort (DFS-based)
# ---------------------------------------------------------------------------

def topological_sort_dfs(graph):
    """
    Topological sort of a directed acyclic graph (DAG) using DFS.

    Appends each vertex to a list after all its descendants have been
    visited (post-order), then reverses.

    Returns:
        order : list of vertices in topological order
    Raises:
        ValueError if the graph contains a cycle.
    """
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {v: WHITE for v in graph.vertices()}
    order = []

    def _dfs(u):
        color[u] = GRAY

        for v in sorted(graph.adj.get(u, [])):
            if color[v] == GRAY:
                raise ValueError(
                    f"Graph has a cycle (back edge {u} → {v}). "
                    "Topological sort is not possible."
                )
            if color[v] == WHITE:
                _dfs(v)

        color[u] = BLACK
        order.append(u)  # post-order

    for v in graph.vertices():
        if color[v] == WHITE:
            _dfs(v)

    order.reverse()
    return order


# ---------------------------------------------------------------------------
# 8. Main — demonstrations
# ---------------------------------------------------------------------------

def main():
    # ── Demo Graph 1: Undirected ──────────────────────────────────────────
    #
    #     0 --- 1 --- 4
    #     |     |
    #     2 --- 3 --- 5
    #           |
    #           6
    #
    #     7 --- 8          (disconnected component)
    #

    print("=" * 65)
    print("  GRAPH VISUALIZATION — Undirected Graph")
    print("=" * 65)
    print()
    print("     0 --- 1 --- 4")
    print("     |     |        ")
    print("     2 --- 3 --- 5  ")
    print("           |        ")
    print("           6        ")
    print("                    ")
    print("     7 --- 8  (disconnected)")
    print()

    g1 = Graph(directed=False)
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 3), (3, 5), (3, 6),
                 (7, 8)]:
        g1.add_edge(u, v)

    print("  Adjacency List:")
    g1.display()
    print()

    # ── BFS with Level Tracking ───────────────────────────────────────────
    print("=" * 65)
    print("  BFS WITH LEVEL TRACKING (source = 0)")
    print("=" * 65)
    print()

    order, levels, parents = bfs_with_levels(g1, 0)

    print(f"  Visit order : {order}")
    print(f"  Levels      : {levels}")
    print()
    print("  Level breakdown:")
    max_level = max(levels.values())
    for lv in range(max_level + 1):
        verts = [v for v, l in sorted(levels.items()) if l == lv]
        print(f"    Level {lv}: {verts}")
    print()

    # Shortest path from 0 to 6
    path_0_6 = reconstruct_path_bfs(parents, 6)
    print(f"  Shortest path 0 → 6: {' → '.join(map(str, path_0_6))}  "
          f"(distance = {levels[6]})")
    print()

    # ── DFS — Recursive ──────────────────────────────────────────────────
    print("=" * 65)
    print("  DFS — RECURSIVE (source = 0)")
    print("=" * 65)
    print()

    order, disc, fin = dfs_recursive(g1, 0)

    print(f"  Visit order : {order}")
    print()
    print("  Discovery / Finish times:")
    for v in sorted(disc.keys()):
        print(f"    Vertex {v}: discovered at t={disc[v]}, "
              f"finished at t={fin[v]}")
    print()

    # ── DFS — Iterative ──────────────────────────────────────────────────
    print("=" * 65)
    print("  DFS — ITERATIVE (source = 0)")
    print("=" * 65)
    print()

    order = dfs_iterative(g1, 0)
    print(f"  Visit order : {order}")
    print()

    # ── Connected Components ──────────────────────────────────────────────
    print("=" * 65)
    print("  CONNECTED COMPONENTS")
    print("=" * 65)
    print()

    comps = connected_components(g1)
    for i, comp in enumerate(comps):
        print(f"  Component {i + 1}: {sorted(comp)}")
    print()

    # ── Cycle Detection — Undirected ──────────────────────────────────────
    print("=" * 65)
    print("  CYCLE DETECTION — UNDIRECTED GRAPH")
    print("=" * 65)
    print()

    # g1 has a cycle: 0 - 1 - 3 - 2 - 0
    found, cycle = has_cycle_undirected(g1)
    print(f"  Has cycle? {found}")
    if found:
        print(f"  Cycle path: {' → '.join(map(str, cycle))}")
    print()

    # Test on a tree (no cycle)
    tree = Graph(directed=False)
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4)]:
        tree.add_edge(u, v)
    found, cycle = has_cycle_undirected(tree)
    print(f"  Tree graph — has cycle? {found}")
    print()

    # ── Cycle Detection — Directed ────────────────────────────────────────
    #
    #     0 → 1 → 2
    #     ↓       ↓
    #     3 → 4 → 5
    #         ↑   ↓
    #         └───┘   (cycle: 4 → 5 → 4)
    #

    print("=" * 65)
    print("  CYCLE DETECTION — DIRECTED GRAPH")
    print("=" * 65)
    print()

    print("  Graph:")
    print("     0 → 1 → 2")
    print("     ↓       ↓")
    print("     3 → 4 → 5")
    print("         ↑   ↓")
    print("         └───┘  (cycle: 4 → 5 → 4)")
    print()

    g2 = Graph(directed=True)
    for u, v in [(0, 1), (1, 2), (0, 3), (3, 4), (2, 5), (4, 5), (5, 4)]:
        g2.add_edge(u, v)

    g2.display()
    print()

    found, cycle = has_cycle_directed(g2)
    print(f"  Has cycle? {found}")
    if found:
        print(f"  Cycle path: {' → '.join(map(str, cycle))}")
    print()

    # DAG test (no cycle)
    dag = Graph(directed=True)
    for u, v in [(0, 1), (0, 2), (1, 3), (2, 3)]:
        dag.add_edge(u, v)
    found, cycle = has_cycle_directed(dag)
    print(f"  Simple DAG — has cycle? {found}")
    print()

    # ── Topological Sort ──────────────────────────────────────────────────
    #
    #  Course prerequisites (DAG):
    #
    #     CS101 → CS201 → CS301
    #               ↓       ↓
    #     MA101 → CS202 → CS302
    #               ↓
    #             CS203
    #

    print("=" * 65)
    print("  TOPOLOGICAL SORT (DFS-based)")
    print("=" * 65)
    print()

    print("  Course prerequisite DAG:")
    print("     CS101 → CS201 → CS301")
    print("               ↓       ↓  ")
    print("     MA101 → CS202 → CS302")
    print("               ↓          ")
    print("             CS203         ")
    print()

    dag_courses = Graph(directed=True)
    for u, v in [("CS101", "CS201"), ("CS201", "CS301"), ("CS201", "CS202"),
                 ("MA101", "CS202"), ("CS202", "CS302"), ("CS301", "CS302"),
                 ("CS202", "CS203")]:
        dag_courses.add_edge(u, v)

    dag_courses.display()
    print()

    topo_order = topological_sort_dfs(dag_courses)
    print(f"  Topological order: {topo_order}")
    print()
    print("  Interpretation: take courses in this order to satisfy all")
    print("  prerequisites.")
    print()

    # Second example with numbers for clarity
    print("  Numeric DAG:  5 → 2 → 3 → 1")
    print("                5 → 0          ")
    print("                4 → 0          ")
    print("                4 → 1          ")
    print()

    dag2 = Graph(directed=True)
    for u, v in [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)]:
        dag2.add_edge(u, v)

    topo_order2 = topological_sort_dfs(dag2)
    print(f"  Topological order: {topo_order2}")
    print()

    # Show that topological sort detects cycles
    print("  Attempting topological sort on a cyclic graph...")
    try:
        topological_sort_dfs(g2)
    except ValueError as e:
        print(f"  Caught: {e}")
    print()

    print("=" * 65)
    print("  ALL DEMOS COMPLETE")
    print("=" * 65)


if __name__ == "__main__":
    main()
