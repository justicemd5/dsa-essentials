"""
Dijkstra's Shortest Path Algorithm
====================================

Purpose:
    Implement Dijkstra's algorithm using a min-heap (priority queue) to find
    the shortest path from a single source to all reachable vertices in a
    weighted graph with non-negative edge weights.  Includes full path
    reconstruction and a step-by-step relaxation trace.

Key Concepts:
    - Dijkstra maintains a tentative distance dist[v] for every vertex,
      initialized to ∞ (except the source, which is 0).
    - At each step, the vertex u with the smallest tentative distance is
      extracted from a priority queue. For every neighbor v of u, we check if
      going through u improves dist[v] — this is called RELAXATION:
          if dist[u] + weight(u, v) < dist[v]:
              dist[v] = dist[u] + weight(u, v)
    - Once a vertex is extracted, its distance is finalized (greedy choice).
    - Does NOT work with negative edge weights (use Bellman-Ford instead).
    - Time: O((V + E) log V) with a binary heap.

Expected Output:
    === Weighted Graph ===
    (adjacency list with weights)

    === Dijkstra from source A ===
    (step-by-step relaxation table)

    === Final Distances ===
    (shortest distances from source to all vertices)

    === Shortest Paths ===
    (reconstructed paths from source to every vertex)

    === Disconnected Graph Demo ===
    (demonstrates handling of unreachable vertices)
"""

import heapq
from collections import defaultdict


# ---------------------------------------------------------------------------
# Weighted Graph
# ---------------------------------------------------------------------------

class WeightedGraph:
    """Adjacency-list representation for a weighted directed graph."""

    def __init__(self):
        self.adj = defaultdict(list)  # vertex -> [(neighbor, weight), ...]
        self._vertices = set()

    def add_edge(self, u, v, weight):
        """Add a directed edge u → v with the given weight."""
        self.adj[u].append((v, weight))
        self._vertices.update([u, v])

    def add_undirected_edge(self, u, v, weight):
        """Add an undirected edge u — v (two directed edges)."""
        self.add_edge(u, v, weight)
        self.add_edge(v, u, weight)

    def vertices(self):
        return sorted(self._vertices)

    def display(self):
        for v in self.vertices():
            edges = ", ".join(
                f"{n}({w})" for n, w in sorted(self.adj[v])
            )
            print(f"  {v} → [{edges}]")


# ---------------------------------------------------------------------------
# Dijkstra's Algorithm
# ---------------------------------------------------------------------------

def dijkstra(graph, source, trace=False):
    """
    Dijkstra's shortest path algorithm using a min-heap.

    Args:
        graph  : WeightedGraph instance
        source : the starting vertex
        trace  : if True, print a step-by-step relaxation table

    Returns:
        dist   : dict mapping vertex → shortest distance from source
        parent : dict mapping vertex → predecessor on the shortest path
    """
    INF = float('inf')

    # Initialize distances and parent pointers
    dist = {v: INF for v in graph.vertices()}
    dist[source] = 0
    parent = {v: None for v in graph.vertices()}

    # Priority queue: (distance, vertex)
    pq = [(0, source)]
    finalized = set()

    step = 0

    if trace:
        verts = graph.vertices()
        header = "Step | Extract    | Relaxation"
        col_header = " | ".join(f"d[{v}]".rjust(6) for v in verts)
        print(f"  {header} | {col_header}")
        print(f"  {'—' * len(header)} | {'—' * len(col_header)}")

        # Print initial state
        dist_str = " | ".join(
            f"{'0' if v == source else '∞':>6}" for v in verts
        )
        print(f"  {'init':4} | {'—':10} | {'—':30} | {dist_str}")

    while pq:
        d_u, u = heapq.heappop(pq)

        # Skip stale entries (vertex already finalized with a shorter dist)
        if u in finalized:
            continue
        finalized.add(u)

        step += 1
        relaxations = []

        for v, w in sorted(graph.adj[u]):
            new_dist = dist[u] + w
            if new_dist < dist[v]:
                old = dist[v]
                dist[v] = new_dist
                parent[v] = u
                heapq.heappush(pq, (new_dist, v))
                relaxations.append(
                    f"{u}→{v}: {_fmt(old)}→{new_dist}"
                )

        if trace:
            verts = graph.vertices()
            relax_str = "; ".join(relaxations) if relaxations else "—"
            dist_str = " | ".join(
                f"{_fmt(dist[v]):>6}" for v in verts
            )
            print(
                f"  {step:4} | {u}({_fmt(d_u):>3}){'':<5} "
                f"| {relax_str:<30} | {dist_str}"
            )

    return dist, parent


def _fmt(val):
    """Format a distance value, showing ∞ for infinity."""
    return "∞" if val == float('inf') else str(val)


# ---------------------------------------------------------------------------
# Path Reconstruction
# ---------------------------------------------------------------------------

def reconstruct_path(parent, source, target):
    """
    Reconstruct the shortest path from source to target using the parent map.

    Returns:
        A list of vertices from source to target, or None if unreachable.
    """
    if parent.get(target) is None and target != source:
        return None  # unreachable

    path = []
    current = target
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()

    # Verify path starts at source
    if path[0] != source:
        return None

    return path


def print_all_paths(graph, source, dist, parent):
    """Print the shortest path from source to every vertex."""
    for v in graph.vertices():
        if v == source:
            print(f"  {source} → {v} : distance = 0, path = [{source}]")
            continue

        path = reconstruct_path(parent, source, v)
        if path is None:
            print(f"  {source} → {v} : UNREACHABLE")
        else:
            path_str = " → ".join(str(p) for p in path)
            print(f"  {source} → {v} : distance = {dist[v]}, "
                  f"path = [{path_str}]")


# ---------------------------------------------------------------------------
# Main — Demonstrations
# ---------------------------------------------------------------------------

def main():
    # ── Demo 1: Standard Weighted Graph ───────────────────────────────────
    #
    #            1          3
    #     A ─────────→ B ─────────→ E
    #     |          ↗ |            ↑
    #    4|       2/   |1           |1
    #     ↓     /      ↓            |
    #     C ─────────→ D ──────────┘
    #            5
    #

    print("=" * 75)
    print("  DIJKSTRA'S ALGORITHM — DEMONSTRATION")
    print("=" * 75)
    print()

    print("  Weighted Graph:")
    print()
    print("            1          3")
    print("     A ─────────→ B ─────────→ E")
    print("     |          ↗ |            ↑")
    print("    4|       2/   |1           |1")
    print("     ↓     /      ↓            |")
    print("     C ─────────→ D ──────────┘")
    print("            5")
    print()

    g = WeightedGraph()
    g.add_edge("A", "B", 1)
    g.add_edge("A", "C", 4)
    g.add_edge("B", "D", 1)
    g.add_edge("B", "E", 3)
    g.add_edge("C", "B", 2)
    g.add_edge("C", "D", 5)
    g.add_edge("D", "E", 1)

    print("  Adjacency List:")
    g.display()
    print()

    # ── Run Dijkstra with trace ───────────────────────────────────────────
    print("-" * 75)
    print("  STEP-BY-STEP RELAXATION TRACE (source = A)")
    print("-" * 75)
    print()

    dist, parent = dijkstra(g, "A", trace=True)

    print()

    # ── Final distances ───────────────────────────────────────────────────
    print("-" * 75)
    print("  FINAL SHORTEST DISTANCES FROM A")
    print("-" * 75)
    print()

    for v in g.vertices():
        print(f"  dist[{v}] = {_fmt(dist[v])}")
    print()

    # ── Shortest paths ───────────────────────────────────────────────────
    print("-" * 75)
    print("  SHORTEST PATHS FROM A")
    print("-" * 75)
    print()

    print_all_paths(g, "A", dist, parent)
    print()

    # ── Verify: manual check ──────────────────────────────────────────────
    print("-" * 75)
    print("  VERIFICATION")
    print("-" * 75)
    print()
    print("  Path A → E:")
    print("    Route 1: A → B → E       = 1 + 3 = 4")
    print("    Route 2: A → B → D → E   = 1 + 1 + 1 = 3  ← shortest")
    print("    Route 3: A → C → B → E   = 4 + 2 + 3 = 9")
    print("    Route 4: A → C → D → E   = 4 + 5 + 1 = 10")
    print(f"    Dijkstra found: {dist['E']}  ✓")
    print()

    # ── Demo 2: Larger undirected graph ───────────────────────────────────
    #
    #        7       9        14
    #   0 ───── 1 ───── 2 ──────── 5
    #    \      |      / \          |
    #  10 \     |11  2/   \10       |
    #      \    |   /      \        |6
    #       3 ──── 4 ──────── 6     |
    #        15       1       |     |
    #                         └─────┘
    #                           2
    #

    print("=" * 75)
    print("  DEMO 2: UNDIRECTED WEIGHTED GRAPH")
    print("=" * 75)
    print()

    print("        7       9        14")
    print("   0 ───── 1 ───── 2 ──────── 5")
    print("    \\      |      / \\          |")
    print("  10 \\     |11  2/   \\10       |")
    print("      \\    |   /      \\        |6")
    print("       3 ──── 4 ──────── 6     |")
    print("        15       1       |     |")
    print("                         └─────┘")
    print("                           2")
    print()

    g2 = WeightedGraph()
    for u, v, w in [(0, 1, 7), (0, 3, 10), (1, 2, 9), (1, 3, 11),
                    (2, 4, 2), (2, 5, 14), (2, 6, 10), (3, 4, 15),
                    (4, 6, 1), (5, 6, 2)]:
        g2.add_undirected_edge(u, v, w)

    print("  Adjacency List:")
    g2.display()
    print()

    print("-" * 75)
    print("  SHORTEST PATHS FROM VERTEX 0")
    print("-" * 75)
    print()

    dist2, parent2 = dijkstra(g2, 0, trace=True)
    print()
    print_all_paths(g2, 0, dist2, parent2)
    print()

    # ── Demo 3: Disconnected graph ────────────────────────────────────────

    print("=" * 75)
    print("  DEMO 3: DISCONNECTED GRAPH")
    print("=" * 75)
    print()

    print("  Graph: A →(2)→ B    C →(1)→ D   (two disconnected components)")
    print()

    g3 = WeightedGraph()
    g3.add_edge("A", "B", 2)
    g3.add_edge("C", "D", 1)

    dist3, parent3 = dijkstra(g3, "A")

    print("  Distances from A:")
    for v in g3.vertices():
        print(f"    dist[{v}] = {_fmt(dist3[v])}")
    print()
    print("  Paths from A:")
    print_all_paths(g3, "A", dist3, parent3)
    print()
    print("  Vertices C and D are UNREACHABLE from A — Dijkstra correctly")
    print("  leaves their distances as ∞.")
    print()

    # ── Demo 4: Single-vertex graph ───────────────────────────────────────

    print("=" * 75)
    print("  DEMO 4: SINGLE VERTEX")
    print("=" * 75)
    print()

    g4 = WeightedGraph()
    g4._vertices.add("X")
    dist4, parent4 = dijkstra(g4, "X")
    print(f"  dist[X] = {dist4['X']}  (source to itself is always 0)")
    print()

    print("=" * 75)
    print("  ALL DEMOS COMPLETE")
    print("=" * 75)


if __name__ == "__main__":
    main()
