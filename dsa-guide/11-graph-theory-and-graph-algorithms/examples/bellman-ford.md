# Bellman-Ford Algorithm — Detailed Walkthrough

## Overview

The **Bellman-Ford algorithm** computes the shortest paths from a single
source vertex to all other vertices in a weighted directed graph. Unlike
Dijkstra's algorithm, it correctly handles **negative edge weights** and can
**detect negative-weight cycles**.

---

## Algorithm

```
Algorithm Bellman-Ford(G, source):
    // Step 1: Initialize distances
    for each vertex v in G:
        dist[v] ← ∞
        predecessor[v] ← null
    dist[source] ← 0

    // Step 2: Relax all edges V - 1 times
    for i from 1 to |V| - 1:
        for each edge (u, v, w) in G:
            if dist[u] + w < dist[v]:
                dist[v] ← dist[u] + w
                predecessor[v] ← u

    // Step 3: Check for negative-weight cycles
    for each edge (u, v, w) in G:
        if dist[u] + w < dist[v]:
            report "Graph contains a negative-weight cycle"

    return dist, predecessor
```

### Why V − 1 Iterations?

The shortest path between any two vertices in a graph with V vertices
contains **at most V − 1 edges** (otherwise it would revisit a vertex,
implying a cycle). After iteration *i*, the algorithm has found the correct
shortest paths for all vertices reachable via at most *i* edges. Therefore,
after V − 1 iterations, all shortest paths are finalized.

If a V-th iteration still improves a distance, it means there is a
negative-weight cycle reachable from the source (the "shortest path" would
decrease indefinitely by traversing the cycle).

---

## Step-by-Step Example

### Graph

```
        -1         4
   A ───────→ B ───────→ E
   |        ↗ |
  4|     3/   |2
   ↓   /      ↓
   C ───────→ D
        5

Edges:
   (A, B, -1)
   (A, C,  4)
   (B, D,  2)
   (B, E,  4)
   (C, B,  3)
   (C, D,  5)
```

**Vertices:** A, B, C, D, E (|V| = 5)  
**Edges:** 6 edges  
**Source:** A  
**Iterations needed:** V − 1 = 4

### Edge Processing Order

We process edges in a fixed order each iteration. Let's use:

```
Edge #1: (A, B, -1)
Edge #2: (A, C,  4)
Edge #3: (B, D,  2)
Edge #4: (B, E,  4)
Edge #5: (C, B,  3)
Edge #6: (C, D,  5)
```

---

### Initialization

| Vertex | dist | predecessor |
|--------|------|-------------|
| **A**  | 0    | —           |
| B      | ∞    | —           |
| C      | ∞    | —           |
| D      | ∞    | —           |
| E      | ∞    | —           |

---

### Iteration 1

Process every edge and attempt relaxation:

| Edge | (u, v, w) | dist[u] + w | dist[v] | Update? | New dist[v] |
|------|-----------|-------------|---------|---------|-------------|
| #1 | (A, B, −1) | 0 + (−1) = **−1** | ∞ | ✅ YES | **−1** |
| #2 | (A, C,  4) | 0 + 4 = **4** | ∞ | ✅ YES | **4** |
| #3 | (B, D,  2) | −1 + 2 = **1** | ∞ | ✅ YES | **1** |
| #4 | (B, E,  4) | −1 + 4 = **3** | ∞ | ✅ YES | **3** |
| #5 | (C, B,  3) | 4 + 3 = **7** | −1 | ❌ no (7 > −1) | −1 |
| #6 | (C, D,  5) | 4 + 5 = **9** | 1 | ❌ no (9 > 1) | 1 |

**Distances after iteration 1:**

| Vertex | dist | predecessor |
|--------|------|-------------|
| A      | 0    | —           |
| B      | **−1** | A         |
| C      | **4**  | A         |
| D      | **1**  | B         |
| E      | **3**  | B         |

---

### Iteration 2

| Edge | (u, v, w) | dist[u] + w | dist[v] | Update? | New dist[v] |
|------|-----------|-------------|---------|---------|-------------|
| #1 | (A, B, −1) | 0 + (−1) = −1 | −1 | ❌ no (equal) | −1 |
| #2 | (A, C,  4) | 0 + 4 = 4 | 4 | ❌ no (equal) | 4 |
| #3 | (B, D,  2) | −1 + 2 = 1 | 1 | ❌ no (equal) | 1 |
| #4 | (B, E,  4) | −1 + 4 = 3 | 3 | ❌ no (equal) | 3 |
| #5 | (C, B,  3) | 4 + 3 = 7 | −1 | ❌ no | −1 |
| #6 | (C, D,  5) | 4 + 5 = 9 | 1 | ❌ no | 1 |

**No changes in iteration 2.** All distances are already optimal.

---

### Iterations 3 and 4

No further relaxations occur. The algorithm continues for completeness (it
doesn't know in advance when to stop — though an optimization can detect
early termination if no relaxation happens in a full pass).

---

### Final Distances

| Vertex | Shortest Distance from A | Path |
|--------|--------------------------|------|
| A      | 0                        | A |
| B      | −1                       | A → B |
| C      | 4                        | A → C |
| D      | 1                        | A → B → D |
| E      | 3                        | A → B → E |

```
Shortest path tree from A:

   A ──(−1)──→ B ──(2)──→ D
   |           |
  (4)         (4)
   ↓           ↓
   C           E
```

---

## Negative-Weight Cycle Detection

### What Is a Negative-Weight Cycle?

A cycle whose total edge weight is **negative**. Any path that includes this
cycle can be made arbitrarily short by looping through it more times.

```
Example of a negative cycle:

   A ──(1)──→ B
   ↑          |
   |        (−3)
   |          ↓
   └──(1)─── C

Cycle B → C → A → B  has weight: (−3) + 1 + 1 = −1  (negative!)

Every loop through the cycle reduces the total distance by 1.
```

### Detection Mechanism

After V − 1 iterations, run **one more pass** over all edges. If any edge
can still be relaxed:

```
for each edge (u, v, w):
    if dist[u] + w < dist[v]:
        → Negative-weight cycle exists!
```

**Why does this work?** After V − 1 iterations, if there are no negative
cycles, all shortest paths are finalized. If a V-th pass still finds an
improvement, it means some vertex can be reached via a path with ≥ V edges
that is shorter — this is only possible if the path contains a cycle with
negative total weight.

### Walkthrough: Detecting a Negative Cycle

```
Graph with negative cycle:

        1          −4
   A ───────→ B ───────→ C
               ↑         |
               |    2    |
               └─────────┘

Edges: (A,B,1), (B,C,−4), (C,B,2)
Cycle: B → C → B has weight (−4) + 2 = −2  (NEGATIVE)
```

**Initialization:**

| Vertex | dist |
|--------|------|
| A      | 0    |
| B      | ∞    |
| C      | ∞    |

**Iteration 1:**

| Edge | Relax? | New dist |
|------|--------|----------|
| (A,B,1) | 0 + 1 = 1 < ∞ → ✅ | dist[B] = 1 |
| (B,C,−4) | 1 + (−4) = −3 < ∞ → ✅ | dist[C] = −3 |
| (C,B,2) | −3 + 2 = −1 < 1 → ✅ | dist[B] = −1 |

**Iteration 2 (V − 1 = 2):**

| Edge | Relax? | New dist |
|------|--------|----------|
| (A,B,1) | 0 + 1 = 1, dist[B] = −1 → ❌ | — |
| (B,C,−4) | −1 + (−4) = −5 < −3 → ✅ | dist[C] = −5 |
| (C,B,2) | −5 + 2 = −3 < −1 → ✅ | dist[B] = −3 |

**Negative cycle check (iteration 3):**

| Edge | Relax? |
|------|--------|
| (A,B,1) | ❌ |
| (B,C,−4) | −3 + (−4) = −7 < −5 → ✅ **CYCLE DETECTED!** |

> ⚠️ Edge (B,C) can still be relaxed after V − 1 passes. This proves a
> negative-weight cycle exists.

---

## Early Termination Optimization

If during an iteration **no edge is relaxed**, the algorithm can terminate
early — all shortest paths are already optimal.

```
Optimized Bellman-Ford:
    for i from 1 to |V| - 1:
        changed ← false
        for each edge (u, v, w):
            if dist[u] + w < dist[v]:
                dist[v] ← dist[u] + w
                changed ← true
        if not changed:
            break    ← early exit!
```

In our first example, the algorithm converges after just **1 iteration**
(instead of the full 4), saving 3 unnecessary passes.

---

## Comparison: Bellman-Ford vs. Dijkstra

| Property | Dijkstra | Bellman-Ford |
|---|---|---|
| **Strategy** | Greedy (extract minimum) | Relaxation (iterate all edges) |
| **Data structure** | Priority queue (min-heap) | Simple array |
| **Negative weights** | ❌ Incorrect results | ✅ Handles correctly |
| **Negative cycles** | ❌ Cannot detect | ✅ Detects |
| **Time complexity** | O((V + E) log V) | O(V · E) |
| **Space complexity** | O(V) | O(V) |
| **Best for** | Non-negative weights, sparse | Negative weights, cycle detection |
| **Early termination** | Naturally (via finalized set) | With optimization flag |

### When to Use Which?

```
Is the graph weighted?
├── No  → Use BFS (O(V + E))
└── Yes
    ├── All weights ≥ 0?
    │   ├── Yes → Use Dijkstra (faster)
    │   └── No
    │       ├── Need negative cycle detection? → Bellman-Ford
    │       └── Just shortest paths? → Bellman-Ford
    └── Need all-pairs shortest paths?
        └── Use Floyd-Warshall (O(V³))
```

---

## Complexity Analysis

| Aspect | Complexity |
|--------|-----------|
| Time (worst case) | O(V · E) — V−1 iterations × E edges per iteration |
| Time (best case, early termination) | O(E) — one pass if already optimal |
| Space | O(V) — distance and predecessor arrays |

For **dense graphs** (E ≈ V²), Bellman-Ford is O(V³), which is the same as
Floyd-Warshall. For **sparse graphs** (E ≈ V), it is O(V²).

---

## Applications

1. **Routing protocols:** The RIP (Routing Information Protocol) is based on
   Bellman-Ford — each router shares its distance vector with neighbors.

2. **Arbitrage detection:** In currency exchange, negative cycles in a graph
   of log-exchange-rates indicate arbitrage opportunities.

3. **Constraint solving:** Systems of difference constraints (x_j − x_i ≤ w)
   can be solved by Bellman-Ford on a constraint graph.

4. **Network analysis:** Detecting negative cycles in financial networks,
   game theory payoff graphs, etc.

---

## Summary

- Bellman-Ford performs V − 1 passes over all edges, relaxing each one.
- After V − 1 passes, if any edge can still be relaxed, a negative cycle exists.
- Slower than Dijkstra (O(VE) vs. O((V+E) log V)) but more versatile.
- Simple to implement — no priority queue needed.
- Foundation for distributed shortest-path algorithms (distance-vector routing).
