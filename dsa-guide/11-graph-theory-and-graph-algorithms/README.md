# 11 — Graph Theory and Graph Algorithms

> Graphs are one of the most versatile abstractions in computer science.
> From social networks and routing tables to dependency resolution and circuit
> design, nearly every domain maps onto graph problems.

---

## Table of Contents

1. [Graph Terminology](#1-graph-terminology)
2. [Graph Representations](#2-graph-representations)
3. [Graph Traversals](#3-graph-traversals-bfs--dfs)
4. [Shortest Path Algorithms](#4-shortest-path-algorithms)
5. [Minimum Spanning Trees](#5-minimum-spanning-trees)
6. [Topological Sort](#6-topological-sort)
7. [Strongly Connected Components](#7-strongly-connected-components)
8. [Network Flow](#8-network-flow)
9. [Graph Coloring](#9-graph-coloring)
10. [Bipartite Matching](#10-bipartite-matching)
11. [Complexity Cheat-Sheet](#11-complexity-cheat-sheet)
12. [References](#12-references)

---

## 1 — Graph Terminology

A **graph** G = (V, E) consists of a set of **vertices** (nodes) V and a set
of **edges** (arcs) E that connect pairs of vertices.

### 1.1 Directed vs. Undirected Graphs

| Property | Undirected | Directed (Digraph) |
|---|---|---|
| Edge notation | {u, v} | (u, v) |
| Symmetry | edge(u,v) = edge(v,u) | edge(u,v) ≠ edge(v,u) |
| Max edges (simple) | |V|·(|V|−1)/2 | |V|·(|V|−1) |
| Example | friendship network | Twitter follow graph |

```
  Undirected              Directed

  A --- B                A --→ B
  |   / |                ↑   ↗ |
  |  /  |                |  /  ↓
  C --- D                C ←-- D
```

### 1.2 Weighted Graphs

Each edge carries a numerical **weight** (cost, distance, capacity, etc.).

```
       5
  A ------→ B
  |         ↗ |
 2|      3/   |7
  |     /     ↓
  C --------→ D
       4
```

### 1.3 Special Graph Types

| Type | Definition |
|---|---|
| **Simple graph** | No self-loops, no multi-edges |
| **Multigraph** | Allows multiple edges between the same pair |
| **DAG** | Directed Acyclic Graph — directed, no cycles |
| **Bipartite graph** | Vertices split into two disjoint sets; edges only cross sets |
| **Complete graph (Kₙ)** | Every pair of vertices is connected |
| **Tree** | Connected, acyclic, undirected graph with \|V\|−1 edges |
| **Forest** | Disjoint union of trees |
| **Planar graph** | Can be drawn in 2D without edge crossings |
| **Sparse graph** | \|E\| ≈ O(\|V\|) |
| **Dense graph** | \|E\| ≈ O(\|V\|²) |

### 1.4 Key Definitions

- **Degree** — number of edges incident to a vertex.
  - *In-degree*: edges coming in (directed). *Out-degree*: edges going out.
- **Path** — a sequence of vertices where each adjacent pair is connected.
- **Cycle** — a path that starts and ends at the same vertex.
- **Connected** (undirected) — a path exists between every pair of vertices.
- **Strongly Connected** (directed) — a directed path exists in *both*
  directions between every pair of vertices.
- **Weakly Connected** (directed) — connected if edge directions are ignored.
- **Cut vertex / Bridge** — removing it disconnects the graph.
- **Diameter** — the longest shortest path between any two vertices.

### 1.5 Bipartite Graphs

A graph is **bipartite** if its vertices can be divided into two disjoint sets
U and V such that every edge connects a vertex in U to one in V. Equivalently,
a graph is bipartite **if and only if** it contains no odd-length cycle.

```
  Set U        Set V

   u1 --------→ v1
     \         ↗
      \       /
   u2 --→ v2
      \
       \
   u3 ---→ v3
```

**Test**: Run BFS/DFS and try to 2-color the graph. If you find a conflict,
the graph is not bipartite.

---

## 2 — Graph Representations

### 2.1 Adjacency Matrix

A 2D array `M` of size |V| × |V| where `M[i][j]` = weight of edge (i, j),
or 0 / ∞ if no edge exists.

```
Graph:               Adjacency Matrix (unweighted):

  0 --- 1               0  1  2  3
  |   / |           0 [ 0  1  1  0 ]
  |  /  |           1 [ 1  0  1  1 ]
  2 --- 3           2 [ 1  1  0  1 ]
                    3 [ 0  1  1  0 ]
```

**Properties:**
- Space: O(V²)
- Edge lookup: O(1)
- Iterate neighbors: O(V)
- Add edge: O(1)
- Best for: dense graphs, Floyd-Warshall, when you need fast edge queries

### 2.2 Adjacency List

An array of lists. `adj[u]` stores all vertices (and optionally weights)
adjacent to u.

```
Graph (directed, weighted):

  0 →(5)→ 1 →(3)→ 2
  |                ↑
  └──(2)──→ 3 ─(7)┘

Adjacency List:
  0: [(1, 5), (3, 2)]
  1: [(2, 3)]
  2: []
  3: [(2, 7)]
```

**Properties:**
- Space: O(V + E)
- Edge lookup: O(degree(u))  — O(1) amortized with hash-set
- Iterate neighbors: O(degree(u))
- Add edge: O(1)
- Best for: sparse graphs, BFS/DFS, most graph algorithms

### 2.3 Edge List

A flat list of all edges, each stored as (u, v, weight).

```
Edge List:
  [(0, 1, 5), (0, 3, 2), (1, 2, 3), (3, 2, 7)]
```

**Properties:**
- Space: O(E)
- Edge lookup: O(E)
- Iterate neighbors: O(E)
- Add edge: O(1)
- Best for: Kruskal's MST, Bellman-Ford, when you need to iterate all edges

### 2.4 Comparison

| Operation | Adj. Matrix | Adj. List | Edge List |
|---|---|---|---|
| Space | O(V²) | O(V + E) | O(E) |
| Has edge (u,v)? | **O(1)** | O(deg u) | O(E) |
| All neighbors of u | O(V) | **O(deg u)** | O(E) |
| All edges | O(V²) | O(V + E) | **O(E)** |
| Add edge | O(1) | O(1) | O(1) |
| Remove edge | O(1) | O(deg u) | O(E) |
| Best suited for | Dense, matrix algos | Most algorithms | Edge-centric algos |

> **Rule of thumb:** Use adjacency lists unless you have a specific reason not
> to. They are the default representation for BFS, DFS, Dijkstra, Prim, etc.

---

## 3 — Graph Traversals: BFS & DFS

### 3.1 Breadth-First Search (BFS)

BFS explores the graph **level by level**, using a queue. It discovers all
vertices at distance *k* before any at distance *k + 1*.

```
Algorithm BFS(G, source):
    queue ← [source]
    visited ← {source}
    while queue is not empty:
        u ← queue.dequeue()
        for each neighbor v of u:
            if v not in visited:
                visited.add(v)
                queue.enqueue(v)
```

**Traversal order example:**

```
Graph:                    BFS from vertex 0:

  0 --- 1 --- 4          Level 0: {0}
  |     |                Level 1: {1, 2}
  2 --- 3 --- 5          Level 2: {3, 4}
                          Level 3: {5}

  Visit order: 0 → 1 → 2 → 3 → 4 → 5
```

**Time:** O(V + E)  |  **Space:** O(V)

**Applications:**
- Shortest path in unweighted graphs
- Level-order traversal
- Connected components
- Bipartiteness testing
- Finding the diameter of a tree

### 3.2 Depth-First Search (DFS)

DFS explores as **deep** as possible before backtracking, using a stack
(or recursion).

```
Algorithm DFS(G, source):
    stack ← [source]
    visited ← {}
    while stack is not empty:
        u ← stack.pop()
        if u not in visited:
            visited.add(u)
            for each neighbor v of u:
                if v not in visited:
                    stack.push(v)
```

**Traversal order example:**

```
Graph:                    DFS from vertex 0 (recursive):

  0 --- 1 --- 4            0 → 1 → 3 → 2 → 5 → 4
  |     |                  (depends on neighbor ordering)
  2 --- 3 --- 5

  DFS Tree:     Back edges shown as ~~~
       0
       |
       1
      / \
     3   4
    / \
   2   5
   ~(to 0)
```

**Time:** O(V + E)  |  **Space:** O(V)

**Applications:**
- Cycle detection
- Topological sort
- Strongly connected components
- Path finding / maze solving
- Articulation points and bridges

### 3.3 Edge Classification (DFS)

During DFS on a directed graph, edges fall into four categories:

| Edge Type | Description | Detection |
|---|---|---|
| **Tree edge** | Part of the DFS tree | v is unvisited |
| **Back edge** | Points to an ancestor | v is in the current recursion stack |
| **Forward edge** | Points to a descendant (non-tree) | v is visited, disc[u] < disc[v] |
| **Cross edge** | Points to a vertex in another subtree | v is visited, disc[u] > disc[v] |

> A **directed graph has a cycle** ⟺ DFS finds a **back edge**.
>
> An **undirected graph has a cycle** ⟺ DFS finds an edge to a visited
> vertex that is **not the parent**.

---

## 4 — Shortest Path Algorithms

### 4.1 Dijkstra's Algorithm

Finds the shortest path from a **single source** to all other vertices in a
graph with **non-negative weights**.

**Core idea:** Greedily extract the vertex with the smallest tentative
distance, then **relax** all its outgoing edges.

```
Algorithm Dijkstra(G, source):
    dist[v] ← ∞ for all v; dist[source] ← 0
    pq ← min-heap with (0, source)
    while pq is not empty:
        (d, u) ← pq.extract_min()
        if d > dist[u]: continue        # stale entry
        for each edge (u, v, w):
            if dist[u] + w < dist[v]:   # relaxation
                dist[v] ← dist[u] + w
                pq.insert((dist[v], v))
```

**Relaxation trace:**

```
Graph:
        1
   A ------→ B
   |        ↗ |
  4|     2/   |2
   ↓   /      ↓
   C ------→ D
        5

Source: A

Step | Extract | Relax         | dist[A] dist[B] dist[C] dist[D]
-----|---------|---------------|------------------------------------
init |    —    |      —        |   0       ∞       ∞       ∞
  1  |  A (0) | A→B(1),A→C(4) |   0       1       4       ∞
  2  |  B (1) | B→D(3)        |   0       1       4       3
  3  |  D (3) |      —        |   0       1       4       3
  4  |  C (4) | C→B(6)skip,   |   0       1       4       3
     |        | C→D(9)skip    |
```

**Time:** O((V + E) log V) with binary heap  |  O(V² + E) with array

**Limitation:** Does **not** work with negative edge weights.

### 4.2 Bellman-Ford Algorithm

Finds shortest paths from a single source, **handles negative weights**, and
can **detect negative-weight cycles**.

```
Algorithm Bellman-Ford(G, source):
    dist[v] ← ∞ for all v; dist[source] ← 0
    for i in 1 to |V| - 1:           # V-1 iterations
        for each edge (u, v, w):
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    # Negative cycle detection
    for each edge (u, v, w):
        if dist[u] + w < dist[v]:
            report "Negative-weight cycle exists"
```

**Why V − 1 iterations?** The shortest path between any two vertices has at
most V − 1 edges. In iteration *i*, we have correct shortest paths for all
vertices reachable within *i* edges. (See `examples/bellman-ford.md` for a
full walkthrough.)

**Time:** O(V · E)  |  **Space:** O(V)

### 4.3 Floyd-Warshall Algorithm

Finds shortest paths between **all pairs** of vertices.

```
Algorithm Floyd-Warshall(G):
    dist ← adjacency matrix (∞ for non-edges, 0 on diagonal)
    for k in 0 to |V| - 1:
        for i in 0 to |V| - 1:
            for j in 0 to |V| - 1:
                dist[i][j] = min(dist[i][j],
                                 dist[i][k] + dist[k][j])
```

The idea: at each step *k*, ask "is it cheaper to route through vertex k?"

**Time:** O(V³)  |  **Space:** O(V²)

**When to use:** Small, dense graphs where you need all-pairs distances.

### 4.4 Comparison of Shortest Path Algorithms

| Algorithm | Source | Negative Wt? | Neg. Cycle Detect? | Time |
|---|---|---|---|---|
| **BFS** | Single | No (unweighted) | — | O(V + E) |
| **Dijkstra** | Single | No | — | O((V+E) log V) |
| **Bellman-Ford** | Single | Yes | Yes | O(V · E) |
| **Floyd-Warshall** | All pairs | Yes | Yes (diag < 0) | O(V³) |
| **Johnson's** | All pairs | Yes | Yes | O(V·E + V²·log V) |

---

## 5 — Minimum Spanning Trees

A **Minimum Spanning Tree (MST)** of a connected, undirected, weighted graph
is a subset of edges that connects all vertices with the **minimum total edge
weight** and forms no cycles.

**Properties:**
- An MST has exactly |V| − 1 edges.
- A graph can have multiple MSTs (when edges share weights).
- **Cut property:** The lightest edge crossing any cut belongs to *some* MST.

### 5.1 Kruskal's Algorithm

1. Sort all edges by weight.
2. Process edges in order; add an edge if it doesn't create a cycle.
3. Use **Union-Find** (Disjoint Set Union) for cycle detection.

```
Algorithm Kruskal(G):
    edges ← sort E by weight
    mst ← []
    uf ← UnionFind(V)
    for (u, v, w) in edges:
        if uf.find(u) ≠ uf.find(v):
            mst.append((u, v, w))
            uf.union(u, v)
    return mst
```

**Construction trace:**

```
Graph:
       1        4
  A ------- B ------- E
  |       / |       / |
 3|    2/   |5   6/   |8
  |   /     |   /     |
  C ------- D ------- F
       7        9

Sorted edges: (A,B,1) (B,C,2) (A,C,3) (B,E,4) (B,D,5)
              (D,E,6) (C,D,7) (E,F,8) (D,F,9)

Step | Edge   | Wt | Action           | MST edges
-----|--------|----|------------------|----------
  1  | (A,B)  |  1 | union(A,B)       | {A-B}
  2  | (B,C)  |  2 | union(B,C)       | {A-B, B-C}
  3  | (A,C)  |  3 | SKIP (same set)  |
  4  | (B,E)  |  4 | union(B,E)       | {A-B, B-C, B-E}
  5  | (B,D)  |  5 | union(B,D)       | {A-B, B-C, B-E, B-D}
  6  | (D,E)  |  6 | SKIP (same set)  |
  7  | (C,D)  |  7 | SKIP (same set)  |
  8  | (E,F)  |  8 | union(E,F)       | {A-B, B-C, B-E, B-D, E-F}

MST total weight: 1 + 2 + 4 + 5 + 8 = 20

MST:
       1        4
  A ------- B ------- E
          / |           \
       2/   |5           \8
       /    |             \
      C     D              F
```

**Time:** O(E log E) — dominated by sorting  
**Space:** O(V) for Union-Find

### 5.2 Prim's Algorithm

1. Start from any vertex. Maintain a priority queue of **crossing edges**.
2. Greedily pick the cheapest edge that connects a new vertex.

```
Algorithm Prim(G, start):
    mst ← []
    visited ← {start}
    pq ← all edges from start
    while pq is not empty and |mst| < |V| - 1:
        (w, u, v) ← pq.extract_min()
        if v in visited: continue
        visited.add(v)
        mst.append((u, v, w))
        for each edge (v, x, w') where x not in visited:
            pq.insert((w', v, x))
    return mst
```

**Time:** O((V + E) log V) with binary heap  |  O(V² + E) with array

### 5.3 Kruskal vs. Prim

| | Kruskal's | Prim's |
|---|---|---|
| Strategy | Global (sort all edges) | Local (grow from a vertex) |
| Data structure | Union-Find | Priority queue |
| Better for | Sparse graphs | Dense graphs |
| Time | O(E log E) | O((V+E) log V) |
| Parallelizable | Easily | Not easily |

---

## 6 — Topological Sort

A **topological ordering** of a DAG is a linear ordering of its vertices
such that for every directed edge (u, v), u appears before v.

> Topological sort exists **if and only if** the graph is a DAG.

### 6.1 DFS-Based (Reverse Post-Order)

```
Algorithm TopologicalSort_DFS(G):
    visited ← {}
    order ← []
    for each vertex v in G:
        if v not in visited:
            DFS_visit(v, visited, order)
    return reversed(order)

DFS_visit(u, visited, order):
    visited.add(u)
    for each neighbor v of u:
        if v not in visited:
            DFS_visit(v, visited, order)
    order.append(u)      # post-order
```

### 6.2 Kahn's Algorithm (BFS-Based)

```
Algorithm TopologicalSort_BFS(G):
    in_degree[v] ← compute for all v
    queue ← [v for v where in_degree[v] == 0]
    order ← []
    while queue is not empty:
        u ← queue.dequeue()
        order.append(u)
        for each neighbor v of u:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.enqueue(v)
    if len(order) ≠ |V|:
        report "Graph has a cycle"
    return order
```

**Example:**

```
DAG:
  5 → 2 → 3
  5 → 0
  4 → 0
  4 → 1
  2 → 3
  3 → 1

One valid topological order: [5, 4, 2, 0, 3, 1]
Another valid order:         [4, 5, 2, 0, 3, 1]
```

**Applications:** Build systems, course scheduling, task dependencies, data
serialization, compiler instruction ordering.

---

## 7 — Strongly Connected Components

A **Strongly Connected Component (SCC)** of a directed graph is a maximal set
of vertices such that there is a directed path from every vertex to every
other vertex within the set.

```
Original graph:             SCCs:

  0 → 1                   ┌─────┐    ┌───┐
  ↑   ↓                   │0,1,2│ →  │ 3 │
  2 ← 1                   └─────┘    └─┬─┘
  ↓                                    ↓
  3 → 4                              ┌───┐
                                      │4,5│
  5 ← 4                              └───┘
  ↓   ↑
  4 ← 5  (cycle)

  SCC 1: {0, 1, 2}
  SCC 2: {3}
  SCC 3: {4, 5}
```

### 7.1 Kosaraju's Algorithm

1. Perform DFS on G, pushing vertices onto a stack in **finish order**.
2. Compute the **transpose** G^T (reverse all edges).
3. Pop vertices from the stack and run DFS on G^T — each DFS tree is an SCC.

**Time:** O(V + E)  (two DFS passes)

### 7.2 Tarjan's Algorithm

Uses a single DFS pass with a **low-link** value:

```
Algorithm Tarjan(G):
    index ← 0; stack ← []; sccs ← []
    disc[v] ← -1 for all v; low[v] ← -1; on_stack[v] ← False

    for each vertex v:
        if disc[v] == -1:
            strongconnect(v)

    strongconnect(u):
        disc[u] ← low[u] ← index; index += 1
        stack.push(u); on_stack[u] ← True
        for each neighbor v of u:
            if disc[v] == -1:
                strongconnect(v)
                low[u] = min(low[u], low[v])
            elif on_stack[v]:
                low[u] = min(low[u], disc[v])
        if low[u] == disc[u]:       # u is root of an SCC
            scc ← []
            repeat:
                w ← stack.pop()
                on_stack[w] ← False
                scc.append(w)
            until w == u
            sccs.append(scc)
```

**Time:** O(V + E)  (single DFS pass — typically preferred)

**Applications:** 2-SAT, finding cycles in dependency graphs, condensation
into a DAG.

---

## 8 — Network Flow

### 8.1 Flow Network

A **flow network** is a directed graph where each edge has a **capacity**
c(u, v) ≥ 0 and carries a **flow** f(u, v). There is a **source** s and
**sink** t.

**Constraints:**
1. **Capacity constraint:** 0 ≤ f(u, v) ≤ c(u, v)
2. **Flow conservation:** For all v ≠ s, t: Σ f(u,v) in = Σ f(v,w) out

```
Flow network:          Capacities on edges

             10         6
     s ──────────→ A ──────→ t
     |           ↗ |         ↑
    8|        4/   |5        |3
     ↓       /     ↓         |
     B ──────────→ C ────────┘
             9
```

### 8.2 Max-Flow Min-Cut Theorem

> The maximum flow from s to t equals the minimum capacity of any s-t cut.

An **s-t cut** partitions vertices into two sets S (containing s) and T
(containing t). The **capacity** of the cut is the sum of capacities of edges
crossing from S to T.

### 8.3 Ford-Fulkerson Method

Repeatedly find an **augmenting path** from s to t in the **residual graph**
and push flow along it.

```
Algorithm Ford-Fulkerson(G, s, t):
    Initialize flow f(u,v) = 0 for all edges
    while there exists an augmenting path P from s to t
          in the residual graph G_f:
        bottleneck ← min capacity along P in G_f
        for each edge (u, v) in P:
            f(u,v) += bottleneck        # forward edge
            f(v,u) -= bottleneck        # reverse (cancel flow)
    return total flow out of s
```

**Residual graph G_f:**
- For each edge (u,v) with capacity c and flow f:
  - Forward residual edge: capacity c − f  (room to push more)
  - Backward residual edge: capacity f  (room to cancel)

### 8.4 Edmonds-Karp Algorithm

Ford-Fulkerson with **BFS** to find the shortest augmenting path.

**Time:** O(V · E²) — polynomial and independent of max capacity

**Flow augmentation trace:**

```
Iteration 1: Path s → A → t, bottleneck = 6
Iteration 2: Path s → B → C → t, bottleneck = 3
Iteration 3: Path s → B → C → A → t  (uses backward edge C→A)
              ...

Final max flow = <sum of all augmentations>
```

### 8.5 Applications of Network Flow

- **Bipartite matching** (max matching = max flow)
- Transportation and logistics
- Image segmentation
- Baseball elimination problem
- Circulation with demands
- Edge-disjoint paths (Menger's theorem)

---

## 9 — Graph Coloring

A **proper k-coloring** assigns one of k colors to each vertex so that no
two adjacent vertices share the same color.

- **Chromatic number** χ(G): the minimum k for which a proper k-coloring
  exists.
- χ(complete graph Kₙ) = n
- χ(bipartite graph) = 2
- χ(odd cycle) = 3
- χ(tree) = 2  (for |V| ≥ 2)
- χ(planar graph) ≤ 4  (Four Color Theorem)

```
Graph:                    3-coloring:

  A --- B                 A(Red) --- B(Blue)
  |   / |                 |        / |
  |  /  |                 |       /  |
  C --- D                 C(Blue)-- D(Red)

   (not bipartite — triangle A-B-C needs 3 colors)
```

### 9.1 Greedy Coloring

```
Algorithm GreedyColor(G):
    for each vertex v (in some order):
        assign v the smallest color not used by its neighbors
```

Greedy coloring uses at most Δ + 1 colors (Δ = max degree) and is
**optimal for bipartite and interval graphs** with the right ordering.

> **NP-hard:** Determining χ(G) is NP-hard in general. Greedy coloring is a
> practical heuristic.

**Applications:** Register allocation, scheduling, map coloring, Sudoku,
frequency assignment.

---

## 10 — Bipartite Matching

Given a bipartite graph G = (U ∪ V, E), a **matching** is a set of edges
with no shared vertices. A **maximum matching** has the largest possible size.

```
Workers (U)          Tasks (V)

  w1 ──────────── t1
  w1 ──────────── t2
  w2 ──────────── t2
  w2 ──────────── t3
  w3 ──────────── t3
  w3 ──────────── t4

Maximum matching: {(w1,t1), (w2,t2), (w3,t3)}  — size 3
  or:             {(w1,t2), (w2,t3), (w3,t4)}  — size 3
```

### 10.1 Hungarian Algorithm (Augmenting Paths)

Use DFS/BFS to find **augmenting paths** — paths that alternate between
unmatched and matched edges, starting and ending at unmatched vertices.

**Hopcroft-Karp** improves this to O(E √V) by finding multiple augmenting
paths simultaneously via BFS layers.

### 10.2 Reduction to Max Flow

1. Add a **super-source** s connected to all vertices in U (capacity 1).
2. Add a **super-sink** t connected from all vertices in V (capacity 1).
3. Direct all edges from U to V (capacity 1).
4. **Max flow = max matching.**

### 10.3 König's Theorem

> In a bipartite graph, the size of the **maximum matching** equals the size
> of the **minimum vertex cover**.

(A vertex cover is a set of vertices that touches every edge.)

---

## 11 — Complexity Cheat-Sheet

| Algorithm | Time | Space | Notes |
|---|---|---|---|
| BFS / DFS | O(V + E) | O(V) | Traversal |
| Dijkstra (bin heap) | O((V+E) log V) | O(V) | Non-negative weights |
| Bellman-Ford | O(V · E) | O(V) | Handles negative weights |
| Floyd-Warshall | O(V³) | O(V²) | All pairs |
| Kruskal's MST | O(E log E) | O(V) | Sparse graphs |
| Prim's MST (bin heap) | O((V+E) log V) | O(V) | Dense graphs |
| Topological Sort | O(V + E) | O(V) | DAGs only |
| Tarjan's SCC | O(V + E) | O(V) | Single DFS |
| Kosaraju's SCC | O(V + E) | O(V) | Two DFS passes |
| Edmonds-Karp Flow | O(V · E²) | O(V²) | BFS-based max flow |
| Hopcroft-Karp | O(E √V) | O(V) | Bipartite matching |

---

## 12 — References

- Cormen, Leiserson, Rivest, Stein — *Introduction to Algorithms* (CLRS),
  Chapters 20–26
- Sedgewick & Wayne — *Algorithms*, Part II (Graphs)
- Kleinberg & Tardos — *Algorithm Design*, Chapters 3, 4, 6, 7
- Jeff Erickson — *Algorithms* (free online), Chapters on Graphs
- Skiena — *The Algorithm Design Manual*, Chapters 7–8

---

*Next chapter: [12 — String Algorithms and Pattern Matching](../12-string-algorithms/README.md)*
