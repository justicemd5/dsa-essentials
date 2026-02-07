#!/usr/bin/env python3
"""
Union-Find (Disjoint Set Union) — Complete Implementation
==========================================================

Purpose:
    Implement the Disjoint Set Union data structure with both union by rank
    and path compression optimizations, achieving nearly O(α(n)) amortized
    time per operation (where α is the inverse Ackermann function).

    Demonstrate its usage in:
      1. Kruskal's Minimum Spanning Tree algorithm (cycle detection).
      2. Connected component counting on an undirected graph.
      3. Step-by-step traces showing the internal tree structure after each
         union operation.

Key Concepts:
    1. MAKE-SET  — Initialize each element as its own singleton set.
    2. FIND      — Return the root representative of an element's set,
                   applying path compression to flatten the tree.
    3. UNION     — Merge two sets using union by rank (attach the shorter
                   tree under the taller one's root).
    4. PATH COMPRESSION — During Find, make every visited node point
                   directly to the root.  Future Finds on these nodes
                   become O(1).
    5. UNION BY RANK — Keep trees shallow by always attaching the tree
                   with smaller rank under the root of the tree with
                   larger rank.
    6. KRUSKAL'S MST — Sort edges by weight; add an edge if it connects
                   two different components (checked via Find).

Expected Output:
    ══════════════════════════════════════════════════════════════
     1 · Union-Find: Basic Operations with Step-by-Step Trace
    ══════════════════════════════════════════════════════════════

    Initial state (8 elements, each is its own set):
      parent: [0, 1, 2, 3, 4, 5, 6, 7]
      rank:   [0, 0, 0, 0, 0, 0, 0, 0]
      Components: 8
      Sets: {0} {1} {2} {3} {4} {5} {6} {7}

    Union(0, 1):
      Attach 1 under 0 (equal rank → 0's rank increases)
      parent: [0, 0, 2, 3, 4, 5, 6, 7]
      rank:   [1, 0, 0, 0, 0, 0, 0, 0]
      Tree:
        0
        └── 1

    Union(2, 3):
      Attach 3 under 2
      parent: [0, 0, 2, 2, 4, 5, 6, 7]
      rank:   [1, 0, 1, 0, 0, 0, 0, 0]
      Tree:
        2
        └── 3

    Union(0, 2):
      Roots: 0 (rank 1), 2 (rank 1) → equal rank, attach 2 under 0
      parent: [0, 0, 0, 2, 4, 5, 6, 7]
      rank:   [2, 0, 1, 0, 0, 0, 0, 0]
      Tree:
        0
        ├── 1
        └── 2
            └── 3

    Union(4, 5):
      parent: [0, 0, 0, 2, 4, 4, 6, 7]
      rank:   [2, 0, 1, 0, 1, 0, 0, 0]

    Union(6, 7):
      parent: [0, 0, 0, 2, 4, 4, 6, 6]
      rank:   [2, 0, 1, 0, 1, 0, 1, 0]

    Union(4, 6):
      parent: [0, 0, 0, 2, 4, 4, 4, 6]
      rank:   [2, 0, 1, 0, 2, 0, 1, 0]
      Tree:
        4
        ├── 5
        └── 6
            └── 7

    Union(0, 4):
      Roots: 0 (rank 2), 4 (rank 2) → equal rank, attach 4 under 0
      parent: [0, 0, 0, 2, 0, 4, 4, 6]
      rank:   [3, 0, 1, 0, 2, 0, 1, 0]
      Components: 1
      Tree:
        0
        ├── 1
        ├── 2
        │   └── 3
        └── 4
            ├── 5
            └── 6
                └── 7

    Path compression demo — Find(7):
      Path: 7 → 6 → 4 → 0  (root)
      After compression, 7 → 0 directly
      parent: [0, 0, 0, 2, 0, 4, 0, 0]

    ══════════════════════════════════════════════════════════════
     2 · Kruskal's MST using Union-Find
    ══════════════════════════════════════════════════════════════

    Graph (7 vertices, 11 edges):
      (0)--1--(1)  (0)--2--(3)  (1)--2--(2)  (1)--3--(4)
      (2)--1--(4)  (2)--3--(5)  (3)--3--(4)  (3)--5--(5)
      (4)--4--(5)  (4)--2--(6)  (5)--6--(6)

    Sorted edges (by weight):
      (0,1,w=1) (2,4,w=1) (0,3,w=2) (1,2,w=2) (4,6,w=2)
      (1,4,w=3) (2,5,w=3) (3,4,w=3) (4,5,w=4) (3,5,w=5) (5,6,w=6)

    Processing edges:
      Edge (0, 1, w=1): Find(0)=0, Find(1)=1 → DIFFERENT → ADD to MST
      Edge (2, 4, w=1): Find(2)=2, Find(4)=4 → DIFFERENT → ADD to MST
      Edge (0, 3, w=2): Find(0)=0, Find(3)=3 → DIFFERENT → ADD to MST
      Edge (1, 2, w=2): Find(1)=0, Find(2)=2 → DIFFERENT → ADD to MST
      Edge (4, 6, w=2): Find(4)=0, Find(6)=6 → DIFFERENT → ADD to MST
      Edge (1, 4, w=3): Find(1)=0, Find(4)=0 → SAME → SKIP (cycle!)
      Edge (2, 5, w=3): Find(2)=0, Find(5)=5 → DIFFERENT → ADD to MST
      Edge (3, 4, w=3): SKIP (already have 6 edges = V-1)

    MST edges: [(0,1,1), (2,4,1), (0,3,2), (1,2,2), (4,6,2), (2,5,3)]
    Total MST weight: 11

    ══════════════════════════════════════════════════════════════
     3 · Connected Components
    ══════════════════════════════════════════════════════════════

    Graph (10 vertices):
      Edges: (0,1) (1,2) (3,4) (4,5) (6,7) (8,9)

    After processing all edges:
      Component count: 4
      Components:
        {0, 1, 2}
        {3, 4, 5}
        {6, 7}
        {8, 9}

    ── All demonstrations complete! ──
"""

from __future__ import annotations

from collections import defaultdict
from typing import List, Optional, Tuple


# ─────────────────────────────────────────────────────────────────────────────
# 1.  UNION-FIND DATA STRUCTURE
# ─────────────────────────────────────────────────────────────────────────────

class UnionFind:
    """Disjoint Set Union with union by rank and path compression.

    Attributes:
        parent: parent[i] is the parent of element i.  Roots are their own
                parent (parent[r] == r).
        rank:   rank[i] is an upper bound on the height of the subtree
                rooted at i.
        n:      Total number of elements.
        components: Current number of disjoint sets.

    Example:
        >>> uf = UnionFind(5)
        >>> uf.union(0, 1)
        True
        >>> uf.union(2, 3)
        True
        >>> uf.find(1) == uf.find(0)
        True
        >>> uf.find(0) == uf.find(2)
        False
        >>> uf.component_count()
        3
    """

    def __init__(self, n: int) -> None:
        """Initialize n singleton sets {0}, {1}, ..., {n-1}.

        Time:  O(n)
        Space: O(n)
        """
        self.parent: List[int] = list(range(n))
        self.rank: List[int] = [0] * n
        self.n: int = n
        self.components: int = n

    # ── FIND ─────────────────────────────────────────────────────────────

    def find(self, x: int) -> int:
        """Return the root representative of the set containing x.

        Applies **path compression**: every node on the path from x to the
        root is re-pointed directly to the root.

        Time:  O(α(n)) amortized  (nearly O(1))
        Space: O(α(n)) stack depth for recursion (O(log n) worst case
               before compression)

        Algorithm:
            if parent[x] ≠ x:
                parent[x] = Find(parent[x])   ← recursive path compression
            return parent[x]
        """
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    # ── FIND (iterative, no recursion) ───────────────────────────────────

    def find_iterative(self, x: int) -> int:
        """Iterative Find with two-pass path compression.

        Pass 1: Walk from x to root to discover the root.
        Pass 2: Walk from x to root again, setting each node's parent
                to root.

        Avoids recursion depth issues for very large inputs.

        Time:  O(α(n)) amortized
        Space: O(1) auxiliary
        """
        # Pass 1: find root
        root = x
        while self.parent[root] != root:
            root = self.parent[root]

        # Pass 2: compress path
        while self.parent[x] != root:
            next_x = self.parent[x]
            self.parent[x] = root
            x = next_x

        return root

    # ── UNION ────────────────────────────────────────────────────────────

    def union(self, x: int, y: int) -> bool:
        """Merge the sets containing x and y.

        Uses **union by rank**: the root with smaller rank becomes a child
        of the root with larger rank.  If ranks are equal, one is chosen
        arbitrarily and its rank is incremented.

        Returns:
            True if x and y were in different sets (merge happened).
            False if they were already in the same set (no-op).

        Time:  O(α(n)) amortized
        Space: O(1) auxiliary
        """
        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return False  # already in the same set — adding edge would create a cycle

        # Union by rank: attach smaller-rank tree under larger-rank root
        if self.rank[root_x] < self.rank[root_y]:
            root_x, root_y = root_y, root_x  # ensure root_x has >= rank

        self.parent[root_y] = root_x

        if self.rank[root_x] == self.rank[root_y]:
            self.rank[root_x] += 1

        self.components -= 1
        return True

    # ── CONNECTED ────────────────────────────────────────────────────────

    def connected(self, x: int, y: int) -> bool:
        """Check whether x and y are in the same set.

        Time:  O(α(n)) amortized
        """
        return self.find(x) == self.find(y)

    # ── COMPONENT COUNT ──────────────────────────────────────────────────

    def component_count(self) -> int:
        """Return the current number of disjoint sets.

        Time: O(1)
        """
        return self.components

    # ── GET ALL COMPONENTS ───────────────────────────────────────────────

    def get_components(self) -> List[List[int]]:
        """Return a list of all components, each as a sorted list of elements.

        Time: O(n · α(n))
        """
        comp_map: dict[int, list[int]] = defaultdict(list)
        for i in range(self.n):
            comp_map[self.find(i)].append(i)
        return sorted(comp_map.values())

    # ── STRING REPRESENTATION ────────────────────────────────────────────

    def snapshot(self) -> str:
        """Return a human-readable snapshot of parent and rank arrays."""
        return (
            f"  parent: {self.parent}\n"
            f"  rank:   {self.rank}\n"
            f"  Components: {self.components}"
        )

    # ── TREE VISUALIZATION ───────────────────────────────────────────────

    def tree_str(self, roots: Optional[List[int]] = None) -> str:
        """Return an ASCII tree representation of the forest.

        Args:
            roots: If provided, only show trees rooted at these elements.
                   Otherwise, show all trees.

        Example output:
            0
            ├── 1
            └── 2
                └── 3
        """
        # Build children adjacency from parent array (without compression)
        children: dict[int, list[int]] = defaultdict(list)
        all_roots: list[int] = []
        for i in range(self.n):
            if self.parent[i] == i:
                all_roots.append(i)
            else:
                children[self.parent[i]].append(i)

        if roots is not None:
            display_roots = roots
        else:
            display_roots = all_roots

        lines: list[str] = []

        def _build(node: int, prefix: str, is_last: bool, is_root: bool) -> None:
            connector = "" if is_root else ("└── " if is_last else "├── ")
            lines.append(f"{prefix}{connector}{node}")
            child_prefix = prefix + ("" if is_root else ("    " if is_last else "│   "))
            kids = sorted(children.get(node, []))
            for idx, child in enumerate(kids):
                _build(child, child_prefix, idx == len(kids) - 1, False)

        for root in display_roots:
            _build(root, "    ", True, True)

        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# 2.  KRUSKAL'S MST
# ─────────────────────────────────────────────────────────────────────────────

def kruskal_mst(
    num_vertices: int,
    edges: List[Tuple[int, int, int]],
    verbose: bool = True,
) -> Tuple[List[Tuple[int, int, int]], int]:
    """Find the Minimum Spanning Tree using Kruskal's algorithm with Union-Find.

    Kruskal's algorithm:
        1. Sort all edges by weight.
        2. Initialize Union-Find with V sets.
        3. For each edge (u, v, w) in sorted order:
           a. If Find(u) ≠ Find(v), add edge to MST and Union(u, v).
           b. Otherwise, skip (adding it would create a cycle).
        4. Stop when MST has V-1 edges.

    Time:  O(E log E + E · α(V)) ≈ O(E log E)   (sorting dominates)
    Space: O(V + E)

    Args:
        num_vertices: Number of vertices (labeled 0..V-1).
        edges:        List of (u, v, weight) tuples.
        verbose:      If True, print step-by-step processing.

    Returns:
        (mst_edges, total_weight) where mst_edges is a list of (u, v, w)
        tuples in the MST.
    """
    # Sort edges by weight
    sorted_edges = sorted(edges, key=lambda e: e[2])

    if verbose:
        print("\n  Sorted edges (by weight):")
        edge_strs = [f"({u},{v},w={w})" for u, v, w in sorted_edges]
        # Print in rows of 5
        for i in range(0, len(edge_strs), 5):
            print("    " + " ".join(edge_strs[i:i+5]))

    uf = UnionFind(num_vertices)
    mst: List[Tuple[int, int, int]] = []
    total_weight = 0

    if verbose:
        print("\n  Processing edges:")

    for u, v, w in sorted_edges:
        if len(mst) == num_vertices - 1:
            if verbose:
                print(f"    Edge ({u}, {v}, w={w}): SKIP (already have {num_vertices-1} edges = V-1)")
            break

        root_u = uf.find(u)
        root_v = uf.find(v)

        if root_u != root_v:
            uf.union(u, v)
            mst.append((u, v, w))
            total_weight += w
            if verbose:
                print(f"    Edge ({u}, {v}, w={w}): Find({u})={root_u}, Find({v})={root_v} → DIFFERENT → ADD to MST")
        else:
            if verbose:
                print(f"    Edge ({u}, {v}, w={w}): Find({u})={root_u}, Find({v})={root_v} → SAME → SKIP (cycle!)")

    return mst, total_weight


# ─────────────────────────────────────────────────────────────────────────────
# 3.  CONNECTED COMPONENTS
# ─────────────────────────────────────────────────────────────────────────────

def find_connected_components(
    num_vertices: int,
    edges: List[Tuple[int, int]],
) -> List[List[int]]:
    """Find all connected components using Union-Find.

    Algorithm:
        1. Initialize Union-Find with V singleton sets.
        2. For each edge (u, v), union(u, v).
        3. Group elements by their root representative.

    Time:  O(V + E · α(V))
    Space: O(V)

    Args:
        num_vertices: Number of vertices (labeled 0..V-1).
        edges:        List of (u, v) tuples.

    Returns:
        List of components, each a sorted list of vertex labels.
    """
    uf = UnionFind(num_vertices)
    for u, v in edges:
        uf.union(u, v)
    return uf.get_components()


# ─────────────────────────────────────────────────────────────────────────────
# 4.  DEMONSTRATIONS
# ─────────────────────────────────────────────────────────────────────────────

def demo_basic_operations() -> None:
    """Demonstrate Union-Find with step-by-step trace."""

    print("═" * 62)
    print(" 1 · Union-Find: Basic Operations with Step-by-Step Trace")
    print("═" * 62)

    uf = UnionFind(8)

    print("\nInitial state (8 elements, each is its own set):")
    print(uf.snapshot())
    sets_str = " ".join(f"{{{e}}}" for e in range(8))
    print(f"  Sets: {sets_str}")

    # ── Union(0, 1) ──────────────────────────────────────────────────────
    print("\nUnion(0, 1):")
    uf.union(0, 1)
    print("  Attach 1 under 0 (equal rank → 0's rank increases)")
    print(uf.snapshot().replace("Components: 7", ""))
    print("  Tree:")
    print(uf.tree_str(roots=[0]))

    # ── Union(2, 3) ──────────────────────────────────────────────────────
    print("\nUnion(2, 3):")
    uf.union(2, 3)
    print("  Attach 3 under 2")
    print(uf.snapshot().replace("Components: 6", ""))
    print("  Tree:")
    print(uf.tree_str(roots=[2]))

    # ── Union(0, 2) ──────────────────────────────────────────────────────
    print("\nUnion(0, 2):")
    print("  Roots: 0 (rank 1), 2 (rank 1) → equal rank, attach 2 under 0")
    uf.union(0, 2)
    print(uf.snapshot())
    print("  Tree:")
    print(uf.tree_str(roots=[0]))

    # ── Union(4, 5) ──────────────────────────────────────────────────────
    print("\nUnion(4, 5):")
    uf.union(4, 5)
    print(uf.snapshot())

    # ── Union(6, 7) ──────────────────────────────────────────────────────
    print("\nUnion(6, 7):")
    uf.union(6, 7)
    print(uf.snapshot())

    # ── Union(4, 6) ──────────────────────────────────────────────────────
    print("\nUnion(4, 6):")
    uf.union(4, 6)
    print(uf.snapshot())
    print("  Tree:")
    print(uf.tree_str(roots=[4]))

    # ── Union(0, 4) ──────────────────────────────────────────────────────
    print("\nUnion(0, 4):")
    print("  Roots: 0 (rank 2), 4 (rank 2) → equal rank, attach 4 under 0")
    uf.union(0, 4)
    print(uf.snapshot())
    print("  Tree:")
    print(uf.tree_str())

    # ── Path compression demo ────────────────────────────────────────────
    print("\nPath compression demo — Find(7):")
    # Show path before compression
    path = []
    x = 7
    while uf.parent[x] != x:
        path.append(x)
        x = uf.parent[x]
    path.append(x)
    print(f"  Path: {' → '.join(str(p) for p in path)}  (root)")

    uf.find(7)  # triggers path compression
    print(f"  After compression, 7 → {uf.parent[7]} directly")
    print(f"  parent: {uf.parent}")


def demo_kruskal() -> None:
    """Demonstrate Kruskal's MST using Union-Find."""

    print("\n" + "═" * 62)
    print(" 2 · Kruskal's MST using Union-Find")
    print("═" * 62)

    #   Graph:
    #
    #     (0)---1---(1)
    #      |  \      |  \
    #      2   \     2    3
    #      |    \    |     \
    #     (3)---3---(4)---2---(6)
    #      |         | \       |
    #      5         4  1      6
    #      |         |   \     |
    #     (5)--------+---(2)--(5)---3---(5)
    #
    #   Simplified edge list:

    edges: List[Tuple[int, int, int]] = [
        (0, 1, 1),
        (0, 3, 2),
        (1, 2, 2),
        (1, 4, 3),
        (2, 4, 1),
        (2, 5, 3),
        (3, 4, 3),
        (3, 5, 5),
        (4, 5, 4),
        (4, 6, 2),
        (5, 6, 6),
    ]

    num_vertices = 7

    print(f"\n  Graph ({num_vertices} vertices, {len(edges)} edges):")
    edge_desc = [f"({u})--{w}--({v})" for u, v, w in edges]
    for i in range(0, len(edge_desc), 4):
        print("    " + "  ".join(edge_desc[i:i+4]))

    mst, total = kruskal_mst(num_vertices, edges, verbose=True)

    print(f"\n  MST edges: {mst}")
    print(f"  Total MST weight: {total}")


def demo_connected_components() -> None:
    """Demonstrate connected component detection."""

    print("\n" + "═" * 62)
    print(" 3 · Connected Components")
    print("═" * 62)

    num_vertices = 10
    edges = [(0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (8, 9)]

    print(f"\n  Graph ({num_vertices} vertices):")
    print(f"    Edges: {edges}")

    components = find_connected_components(num_vertices, edges)

    print(f"\n  After processing all edges:")
    print(f"    Component count: {len(components)}")
    print("    Components:")
    for comp in components:
        print(f"      {set(comp)}")


# ─────────────────────────────────────────────────────────────────────────────
# 5.  CORRECTNESS VERIFICATION
# ─────────────────────────────────────────────────────────────────────────────

def verify_correctness() -> None:
    """Run a battery of assertions to verify Union-Find correctness.

    Tests:
        1. Singleton sets: each element is its own representative.
        2. Union merges sets correctly.
        3. Transitivity: if a~b and b~c then a~c.
        4. Component count decreases on successful union.
        5. Union of already-connected elements returns False.
        6. Path compression doesn't break correctness.
        7. Large-scale random test.
    """
    import random

    # Test 1: Singletons
    uf = UnionFind(5)
    for i in range(5):
        assert uf.find(i) == i, f"Singleton find failed for {i}"
    assert uf.component_count() == 5

    # Test 2: Basic union
    uf.union(0, 1)
    assert uf.connected(0, 1)
    assert not uf.connected(0, 2)
    assert uf.component_count() == 4

    # Test 3: Transitivity
    uf.union(1, 2)
    assert uf.connected(0, 2), "Transitivity failed: 0~1, 1~2 but 0≁2"
    assert uf.component_count() == 3

    # Test 4: Union returns False for same set
    result = uf.union(0, 2)
    assert result is False, "Union of same-set elements should return False"
    assert uf.component_count() == 3  # unchanged

    # Test 5: Path compression preserves correctness
    uf2 = UnionFind(10)
    # Build a chain: 0-1-2-3-4-5-6-7-8-9
    for i in range(9):
        uf2.union(i, i + 1)
    assert uf2.component_count() == 1
    # Find from deepest node triggers compression
    root = uf2.find(9)
    for i in range(10):
        assert uf2.find(i) == root, f"Path compression broke find for {i}"
        assert uf2.parent[i] == root, f"Node {i} not directly under root after compression"

    # Test 6: Large-scale random test
    n = 1000
    uf3 = UnionFind(n)
    # Keep track of ground truth using Python sets
    ground_truth: List[set] = [set([i]) for i in range(n)]

    random.seed(42)
    for _ in range(2000):
        a, b = random.randint(0, n - 1), random.randint(0, n - 1)
        uf3.union(a, b)

        # Update ground truth
        set_a = None
        set_b = None
        for s in ground_truth:
            if a in s:
                set_a = s
            if b in s:
                set_b = s
        if set_a is not set_b:
            merged = set_a | set_b
            ground_truth.remove(set_a)
            ground_truth.remove(set_b)
            ground_truth.append(merged)

    # Verify all pairs
    for s in ground_truth:
        elements = list(s)
        root = uf3.find(elements[0])
        for e in elements:
            assert uf3.find(e) == root, (
                f"Correctness violation: {e} should be in same set as {elements[0]}"
            )

    assert uf3.component_count() == len(ground_truth)

    print("\n  ✓ All correctness tests passed!")


# ─────────────────────────────────────────────────────────────────────────────
# 6.  MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    """Run all demonstrations."""
    demo_basic_operations()
    demo_kruskal()
    demo_connected_components()
    verify_correctness()
    print("\n  ── All demonstrations complete! ──")


if __name__ == "__main__":
    main()
