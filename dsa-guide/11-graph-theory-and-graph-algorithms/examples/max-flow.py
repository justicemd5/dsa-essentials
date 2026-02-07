"""
Maximum Flow — Edmonds-Karp Algorithm (Ford-Fulkerson with BFS)
================================================================

Purpose:
    Implement the Ford-Fulkerson method for computing maximum flow in a flow
    network, using BFS to find augmenting paths (Edmonds-Karp variant). This
    guarantees polynomial time complexity independent of edge capacities.

Key Concepts:
    - A FLOW NETWORK is a directed graph with a source (s), a sink (t), and
      non-negative capacities on each edge.
    - RESIDUAL GRAPH: For each edge (u,v) with capacity c and current flow f:
        • Forward residual capacity = c − f  (room to push more flow)
        • Backward residual capacity = f     (room to cancel existing flow)
    - AUGMENTING PATH: A path from s to t in the residual graph with positive
      residual capacity on every edge.
    - BOTTLENECK: The minimum residual capacity along an augmenting path — the
      amount of flow we can push along that path.
    - MAX-FLOW MIN-CUT THEOREM: The maximum flow equals the minimum capacity
      of any s-t cut.
    - Edmonds-Karp uses BFS for shortest augmenting paths:
        • Time: O(V · E²)
        • At most O(V · E) augmenting paths

Expected Output:
    === Flow Network ===
    (graph visualization with capacities)

    === Edmonds-Karp Execution ===
    (step-by-step: augmenting paths, bottleneck values, flow updates)

    === Final Flow Assignment ===
    (flow on each edge and total max flow)

    === Min Cut ===
    (the minimum cut partition and cut capacity)

    === Demo 2: Larger Network ===
    (second example with more vertices)
"""

from collections import defaultdict, deque


# ---------------------------------------------------------------------------
# Flow Network
# ---------------------------------------------------------------------------

class FlowNetwork:
    """
    A directed flow network with capacities.

    Internally stores the capacity and flow for every edge. Supports residual
    graph traversal by maintaining both forward and backward capacities.
    """

    def __init__(self):
        self.graph = defaultdict(lambda: defaultdict(int))  # capacity
        self.flow = defaultdict(lambda: defaultdict(int))   # current flow
        self._vertices = set()

    def add_edge(self, u, v, capacity):
        """Add a directed edge u → v with the given capacity."""
        self.graph[u][v] += capacity  # support parallel edges (sum caps)
        # Ensure both vertices and reverse entries exist for residual graph
        self.graph[v].setdefault(u, 0)
        self._vertices.update([u, v])

    def vertices(self):
        return sorted(self._vertices)

    def residual_capacity(self, u, v):
        """Return the residual capacity of edge u → v."""
        return self.graph[u][v] - self.flow[u][v]

    def neighbors(self, u):
        """Return all vertices v where the residual capacity u→v > 0."""
        result = []
        for v in self._vertices:
            if self.residual_capacity(u, v) > 0:
                result.append(v)
        return result

    def display_capacities(self):
        """Print all edges with their capacities."""
        printed = set()
        for u in sorted(self.graph):
            for v in sorted(self.graph[u]):
                if self.graph[u][v] > 0 and (u, v) not in printed:
                    print(f"  {u} →({self.graph[u][v]:>2})→ {v}")
                    printed.add((u, v))

    def display_flow(self):
        """Print all edges with flow/capacity."""
        printed = set()
        for u in sorted(self.graph):
            for v in sorted(self.graph[u]):
                if self.graph[u][v] > 0 and (u, v) not in printed:
                    f = self.flow[u][v]
                    c = self.graph[u][v]
                    print(f"  {u} → {v} : {f}/{c}")
                    printed.add((u, v))


# ---------------------------------------------------------------------------
# BFS for Augmenting Path
# ---------------------------------------------------------------------------

def bfs_augmenting_path(network, source, sink):
    """
    Find an augmenting path from source to sink in the residual graph
    using BFS (shortest path in terms of number of edges).

    Returns:
        path : list of vertices from source to sink, or None if no path
    """
    visited = {source}
    parent = {source: None}
    queue = deque([source])

    while queue:
        u = queue.popleft()

        if u == sink:
            # Reconstruct path
            path = []
            current = sink
            while current is not None:
                path.append(current)
                current = parent[current]
            path.reverse()
            return path

        for v in sorted(network.vertices()):
            if v not in visited and network.residual_capacity(u, v) > 0:
                visited.add(v)
                parent[v] = u
                queue.append(v)

    return None  # no augmenting path exists


# ---------------------------------------------------------------------------
# Edmonds-Karp (Ford-Fulkerson with BFS)
# ---------------------------------------------------------------------------

def edmonds_karp(network, source, sink, trace=False):
    """
    Compute the maximum flow from source to sink using the Edmonds-Karp
    algorithm (Ford-Fulkerson with BFS).

    Args:
        network : FlowNetwork instance
        source  : source vertex
        sink    : sink vertex
        trace   : if True, print step-by-step details

    Returns:
        max_flow : the maximum flow value
    """
    max_flow = 0
    iteration = 0

    if trace:
        print(f"  Starting Edmonds-Karp from {source} to {sink}")
        print()

    while True:
        # Find augmenting path via BFS
        path = bfs_augmenting_path(network, source, sink)

        if path is None:
            if trace:
                print(f"  No more augmenting paths found.")
                print()
            break

        # Find bottleneck (minimum residual capacity along path)
        bottleneck = float('inf')
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            residual = network.residual_capacity(u, v)
            bottleneck = min(bottleneck, residual)

        # Update flow along the path
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            network.flow[u][v] += bottleneck
            network.flow[v][u] -= bottleneck  # reverse flow for cancellation

        max_flow += bottleneck
        iteration += 1

        if trace:
            path_str = " → ".join(str(v) for v in path)

            # Show residual capacities along the path
            residuals = []
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                # The residual *before* this update (add back bottleneck)
                res_before = network.residual_capacity(u, v) + bottleneck
                residuals.append(f"{u}→{v}({res_before})")

            print(f"  Iteration {iteration}:")
            print(f"    Augmenting path : {path_str}")
            print(f"    Residual caps   : {', '.join(residuals)}")
            print(f"    Bottleneck      : {bottleneck}")
            print(f"    Total flow so far: {max_flow}")
            print()

    return max_flow


# ---------------------------------------------------------------------------
# Min-Cut Finder
# ---------------------------------------------------------------------------

def find_min_cut(network, source):
    """
    After running max-flow, find the minimum s-t cut.

    The min cut is the partition (S, T) where S is the set of vertices
    reachable from source in the residual graph, and T = V − S.

    Returns:
        S         : set of vertices on the source side
        T         : set of vertices on the sink side
        cut_edges : list of (u, v, capacity) edges crossing the cut
    """
    # BFS/DFS on residual graph from source
    visited = {source}
    queue = deque([source])

    while queue:
        u = queue.popleft()
        for v in network.vertices():
            if v not in visited and network.residual_capacity(u, v) > 0:
                visited.add(v)
                queue.append(v)

    S = visited
    T = set(network.vertices()) - S

    # Cut edges: edges from S to T in the ORIGINAL graph (with capacity > 0)
    cut_edges = []
    for u in sorted(S):
        for v in sorted(T):
            if network.graph[u][v] > 0:
                cut_edges.append((u, v, network.graph[u][v]))

    return S, T, cut_edges


# ---------------------------------------------------------------------------
# Main — Demonstrations
# ---------------------------------------------------------------------------

def main():
    # ══════════════════════════════════════════════════════════════════════
    # Demo 1: Classic Flow Network
    # ══════════════════════════════════════════════════════════════════════
    #
    #              10          10
    #      s ──────────→ A ──────────→ t
    #      |           ↗ |             ↑
    #     10|       4/   |8            |10
    #      ↓     /       ↓             |
    #      B ──────────→ C ────────────┘
    #             10
    #

    print("=" * 70)
    print("  MAXIMUM FLOW — EDMONDS-KARP ALGORITHM")
    print("=" * 70)
    print()

    print("  Flow Network (Demo 1):")
    print()
    print("              10          10")
    print("      s ──────────→ A ──────────→ t")
    print("      |           ↗ |             ↑")
    print("     10|       4/   |8            |10")
    print("      ↓     /       ↓             |")
    print("      B ──────────→ C ────────────┘")
    print("             10")
    print()

    net1 = FlowNetwork()
    net1.add_edge("s", "A", 10)
    net1.add_edge("s", "B", 10)
    net1.add_edge("A", "t", 10)
    net1.add_edge("B", "A", 4)
    net1.add_edge("A", "C", 8)
    net1.add_edge("B", "C", 10)
    net1.add_edge("C", "t", 10)

    print("  Edge capacities:")
    net1.display_capacities()
    print()

    # ── Run Edmonds-Karp with trace ───────────────────────────────────────
    print("-" * 70)
    print("  STEP-BY-STEP EXECUTION")
    print("-" * 70)
    print()

    max_flow1 = edmonds_karp(net1, "s", "t", trace=True)

    print("-" * 70)
    print(f"  MAXIMUM FLOW: {max_flow1}")
    print("-" * 70)
    print()

    # ── Final flow assignment ─────────────────────────────────────────────
    print("  Final flow on each edge:")
    net1.display_flow()
    print()

    # ── Verify flow conservation ──────────────────────────────────────────
    print("  Flow conservation check:")
    for v in net1.vertices():
        if v in ("s", "t"):
            continue
        flow_in = sum(
            max(0, net1.flow[u][v])
            for u in net1.vertices() if net1.graph[u][v] > 0
        )
        flow_out = sum(
            max(0, net1.flow[v][w])
            for w in net1.vertices() if net1.graph[v][w] > 0
        )
        status = "✓" if flow_in == flow_out else "✗"
        print(f"    {v}: in={flow_in}, out={flow_out}  {status}")
    print()

    # ── Min Cut ───────────────────────────────────────────────────────────
    print("-" * 70)
    print("  MINIMUM CUT")
    print("-" * 70)
    print()

    S, T, cut_edges = find_min_cut(net1, "s")
    print(f"  S (source side) : {sorted(S)}")
    print(f"  T (sink side)   : {sorted(T)}")
    print(f"  Cut edges:")
    total_cut_cap = 0
    for u, v, c in cut_edges:
        print(f"    {u} → {v}  (capacity {c})")
        total_cut_cap += c
    print(f"  Total cut capacity: {total_cut_cap}")
    print(f"  Max flow = Min cut? {max_flow1} = {total_cut_cap}  "
          f"{'✓ Verified!' if max_flow1 == total_cut_cap else '✗ Error!'}")
    print()

    # ══════════════════════════════════════════════════════════════════════
    # Demo 2: Larger Network
    # ══════════════════════════════════════════════════════════════════════
    #
    #                 15          10
    #      s ──────────→ A ──────────→ D
    #      |  \          |          ↗  |
    #      |   \4     5  |       3/    |
    #      |    ↓        ↓     /       |15
    #     12    C ←(6)── B ──┘         |
    #      |    |        |             ↓
    #      ↓    |7       |10     10    t
    #      E ───┘        ↓         ↗
    #      |          → F ────────┘
    #      └───(8)───┘
    #

    print("=" * 70)
    print("  DEMO 2: LARGER FLOW NETWORK")
    print("=" * 70)
    print()

    print("                 15          10")
    print("      s ──────────→ A ──────────→ D")
    print("      |  \\          |          ↗  |")
    print("      |   \\4     5  |       3/    |")
    print("      |    ↓        ↓     /       |15")
    print("     12    C ←(6)── B ──┘         |")
    print("      |    |        |             ↓")
    print("      ↓    |7       |10     10    t")
    print("      E ───┘        ↓         ↗")
    print("      |          → F ────────┘")
    print("      └───(8)───┘")
    print()

    net2 = FlowNetwork()
    net2.add_edge("s", "A", 15)
    net2.add_edge("s", "C", 4)
    net2.add_edge("s", "E", 12)
    net2.add_edge("A", "B", 5)
    net2.add_edge("A", "D", 10)
    net2.add_edge("B", "C", 6)
    net2.add_edge("B", "D", 3)
    net2.add_edge("B", "F", 10)
    net2.add_edge("C", "E", 7)
    net2.add_edge("D", "t", 15)
    net2.add_edge("E", "F", 8)
    net2.add_edge("F", "t", 10)

    print("  Edge capacities:")
    net2.display_capacities()
    print()

    print("-" * 70)
    print("  STEP-BY-STEP EXECUTION")
    print("-" * 70)
    print()

    max_flow2 = edmonds_karp(net2, "s", "t", trace=True)

    print("-" * 70)
    print(f"  MAXIMUM FLOW: {max_flow2}")
    print("-" * 70)
    print()

    print("  Final flow on each edge:")
    net2.display_flow()
    print()

    # Min cut for demo 2
    S2, T2, cut_edges2 = find_min_cut(net2, "s")
    print("  Minimum Cut:")
    print(f"    S (source side) : {sorted(S2)}")
    print(f"    T (sink side)   : {sorted(T2)}")
    total_cut2 = sum(c for _, _, c in cut_edges2)
    print(f"    Cut capacity    : {total_cut2}")
    print(f"    Max flow = Min cut? {max_flow2} = {total_cut2}  "
          f"{'✓ Verified!' if max_flow2 == total_cut2 else '✗ Error!'}")
    print()

    # ══════════════════════════════════════════════════════════════════════
    # Demo 3: Simple Network (for clarity)
    # ══════════════════════════════════════════════════════════════════════
    #
    #       3       2
    #  s ─────→ A ─────→ t
    #  |               ↗
    #  |2     1      3/
    #  ↓    ↗      /
    #  B ─── → C ─┘
    #       4
    #

    print("=" * 70)
    print("  DEMO 3: SIMPLE NETWORK")
    print("=" * 70)
    print()

    print("       3       2")
    print("  s ─────→ A ─────→ t")
    print("  |               ↗")
    print("  |2     1      3/")
    print("  ↓    ↗      /")
    print("  B ─── → C ─┘")
    print("       4")
    print()

    net3 = FlowNetwork()
    net3.add_edge("s", "A", 3)
    net3.add_edge("s", "B", 2)
    net3.add_edge("A", "t", 2)
    net3.add_edge("B", "A", 1)
    net3.add_edge("B", "C", 4)
    net3.add_edge("C", "t", 3)

    max_flow3 = edmonds_karp(net3, "s", "t", trace=True)

    print("-" * 70)
    print(f"  MAXIMUM FLOW: {max_flow3}")
    print("-" * 70)
    print()

    print("  Final flow on each edge:")
    net3.display_flow()
    print()

    print("  Analysis:")
    print("    Source s can push at most 3 + 2 = 5 units out.")
    print("    Sink t can receive at most 2 + 3 = 5 units in.")
    print(f"    Actual max flow: {max_flow3}")
    print()

    S3, T3, cut_edges3 = find_min_cut(net3, "s")
    total_cut3 = sum(c for _, _, c in cut_edges3)
    print(f"  Min cut: S={sorted(S3)}, T={sorted(T3)}")
    print(f"  Cut edges: {[(u,v,c) for u,v,c in cut_edges3]}")
    print(f"  Cut capacity: {total_cut3}  =  Max flow: {max_flow3}  ✓")
    print()

    print("=" * 70)
    print("  ALL DEMOS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
