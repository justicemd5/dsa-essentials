# Chapter 9 — Greedy Algorithms

## Table of Contents

1. [The Greedy Strategy](#1-the-greedy-strategy)
2. [When Greedy Works vs When It Fails](#2-when-greedy-works-vs-when-it-fails)
3. [Matroids and Greedy Algorithms](#3-matroids-and-greedy-algorithms)
4. [Classic Problems](#4-classic-problems)
   - [Activity / Interval Scheduling](#41-activity--interval-scheduling)
   - [Huffman Coding](#42-huffman-coding)
   - [Fractional Knapsack vs 0/1 Knapsack](#43-fractional-knapsack-vs-01-knapsack)
   - [Minimum Spanning Trees](#44-minimum-spanning-trees-overview)
   - [Job Scheduling with Deadlines](#45-job-scheduling-with-deadlines)
5. [Greedy vs Dynamic Programming](#5-greedy-vs-dynamic-programming)
6. [Summary](#6-summary)

---

## 1. The Greedy Strategy

A **greedy algorithm** builds a solution incrementally, choosing the locally optimal
option at every step, with the hope that these local choices lead to a globally
optimal solution. Unlike dynamic programming, a greedy algorithm never
reconsiders its choices — once a decision is made, it is final.

### 1.1 Two Key Properties

For a greedy algorithm to produce an optimal solution, the problem must exhibit
**both** of the following properties:

#### Greedy Choice Property

> At each decision point, a locally optimal ("greedy") choice can be made that
> is consistent with some globally optimal solution.

In other words, we can safely commit to the greedy choice without worrying that
it will prevent us from finding the best overall answer. This is typically proved
via an **exchange argument**: take any optimal solution, and show that swapping
in the greedy choice produces a solution that is at least as good.

#### Optimal Substructure

> An optimal solution to the problem contains within it optimal solutions to
> subproblems.

After making the greedy choice, the remaining subproblem must itself have an
optimal solution that, combined with the greedy choice, yields the global
optimum. This property is shared with dynamic programming.

### 1.2 The Greedy Choice — Illustrated

Consider selecting items to maximise value. A greedy algorithm commits to the
best-looking item first, then solves the reduced problem:

```
┌─────────────────────────────────────────────────────────────────┐
│                    GREEDY CHOICE ILLUSTRATION                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Full Problem: {A, B, C, D, E}                                  │
│                                                                 │
│  Step 1 ── Evaluate all candidates                              │
│            Score:  A=3  B=7  C=5  D=2  E=6                      │
│                         ▲                                       │
│                    best local choice                            │
│                                                                 │
│  Step 2 ── Commit to B  ✓                                       │
│            Remaining subproblem: {A, C, D, E}                   │
│                                                                 │
│  Step 3 ── Evaluate remaining                                   │
│            Score:  A=3  C=5  D=2  E=6                           │
│                                        ▲                        │
│                                   best local choice             │
│                                                                 │
│  Step 4 ── Commit to E  ✓                                       │
│            Remaining subproblem: {A, C, D}                      │
│                                                                 │
│  ...continue until done or no candidates remain...              │
│                                                                 │
│  Final greedy solution: {B, E, C, A, D}  (order of selection)   │
└─────────────────────────────────────────────────────────────────┘
```

### 1.3 General Template

```
GREEDY-ALGORITHM(candidates):
    solution ← ∅
    while candidates ≠ ∅ and solution is not complete:
        x ← best candidate in candidates        // greedy choice
        candidates ← candidates \ {x}
        if x is feasible (adding x doesn't violate constraints):
            solution ← solution ∪ {x}
    return solution
```

---

## 2. When Greedy Works vs When It Fails

### 2.1 When Greedy Works

| Problem | Greedy Strategy | Why It Works |
|---|---|---|
| Activity Selection | Pick earliest finishing activity | Exchange argument: swapping any other first activity with the earliest-finishing one never reduces the count |
| Huffman Coding | Merge two lowest-frequency nodes | Optimal prefix-free codes always pair the two rarest symbols at the deepest level |
| Fractional Knapsack | Take items by best value/weight ratio | Continuous fractions allow us to always fill remaining capacity optimally |
| Dijkstra's Algorithm | Expand nearest unvisited node | Triangle inequality ensures no shorter path to the expanded node exists (non-negative weights) |
| Kruskal's / Prim's MST | Pick lightest safe edge | Cut property guarantees the lightest crossing edge belongs to some MST |

### 2.2 When Greedy Fails — Counterexamples

#### Counterexample 1: 0/1 Knapsack

```
Items:        A (weight=10, value=60)   → ratio 6.0
              B (weight=20, value=100)  → ratio 5.0
              C (weight=30, value=120)  → ratio 4.0
Capacity: 50

Greedy (by ratio):  Take A (w=10, v=60), Take B (w=20, v=100)
                    Remaining capacity = 20, C doesn't fit
                    Total value = 160

Optimal (DP):       Take B (w=20, v=100), Take C (w=30, v=120)
                    Total value = 220  ✗ Greedy is suboptimal!
```

The greedy approach fails because items cannot be split — taking the
highest-ratio item first can block a more valuable combination.

#### Counterexample 2: Coin Change (Arbitrary Denominations)

```
Denominations: {1, 3, 4}
Target: 6

Greedy:   4 + 1 + 1 = 3 coins
Optimal:  3 + 3     = 2 coins  ✗
```

Greedy coin change only works for **canonical** coin systems (like US
denominations: 1, 5, 10, 25).

#### Counterexample 3: Longest Path in a Graph

Greedy exploration (always pick the heaviest edge) can lead to dead ends or
cycles. The longest path problem is NP-hard for general graphs — no greedy
(or known polynomial) algorithm solves it.

### 2.3 Red Flags That Greedy May Fail

- The problem requires considering **combinations** of items (0/1 choices).
- There are **dependencies** between choices (choosing one item affects the
  value of others).
- The problem has **overlapping subproblems** without the greedy choice
  property — this typically signals DP is needed.
- Counterexamples are easy to construct.

---

## 3. Matroids and Greedy Algorithms

### 3.1 What Is a Matroid?

A **matroid** $M = (S, \mathcal{I})$ is a combinatorial structure consisting of:

- A finite ground set $S$
- A family $\mathcal{I}$ of **independent sets** (subsets of $S$) satisfying:

  1. **Hereditary property:** If $B \in \mathcal{I}$ and $A \subseteq B$,
     then $A \in \mathcal{I}$.
  2. **Exchange property:** If $A, B \in \mathcal{I}$ and $|A| < |B|$, then
     there exists $x \in B \setminus A$ such that $A \cup \{x\} \in \mathcal{I}$.

### 3.2 Why Matroids Matter

**Theorem (Rado–Edmonds):** A greedy algorithm finds a maximum-weight
independent set in a **weighted matroid**. This is the deepest theoretical
justification for why greedy works on certain problems.

### 3.3 Examples of Matroids

| Matroid | Ground Set $S$ | Independent Sets $\mathcal{I}$ |
|---|---|---|
| **Uniform matroid** $U_{k,n}$ | $n$ elements | All subsets of size ≤ $k$ |
| **Graphic (cycle) matroid** | Edges of graph $G$ | Acyclic edge subsets (forests) |
| **Partition matroid** | Elements partitioned into groups | Sets with ≤ $k_i$ elements from group $i$ |
| **Linear matroid** | Vectors over a field | Linearly independent subsets |

### 3.4 Kruskal's Algorithm as a Matroid Greedy

Kruskal's algorithm operates on the **graphic matroid**:

- **Ground set:** Edges of the graph.
- **Independent sets:** Forests (acyclic subsets of edges).
- **Weight function:** Edge weights (we minimise, so negate or sort ascending).

The greedy algorithm on this matroid — sort edges by weight, add each edge if
it doesn't create a cycle — produces a minimum spanning tree. This is exactly
Kruskal's algorithm.

---

## 4. Classic Problems

### 4.1 Activity / Interval Scheduling

> **Problem:** Given $n$ activities with start times $s_i$ and finish times $f_i$,
> select the maximum number of non-overlapping activities.

**Greedy strategy:** Always pick the activity with the **earliest finish time**
among those compatible with already-selected activities.

```
Timeline (sorted by finish time):

Time:  0  1  2  3  4  5  6  7  8  9  10  11  12  13  14
       |  |  |  |  |  |  |  |  |  |   |   |   |   |   |

  A:   [=====]                                              (0, 3)   ✓ select
  B:      [=====]                                           (1, 4)   ✗ overlaps A
  C:         [=====]                                        (2, 5)   ✗ overlaps A
  D:            [=====]                                     (3, 6)   ✓ select
  E:               [========]                               (4, 8)   ✗ overlaps D
  F:                     [=====]                            (6, 9)   ✓ select
  G:                        [========]                      (7, 11)  ✗ overlaps F
  H:                              [======]                  (9, 12)  ✓ select
  I:                                    [======]            (11, 14) ✗ overlaps H

Selected: {A, D, F, H}  →  4 activities (optimal)
```

**Time complexity:** $O(n \log n)$ for sorting, $O(n)$ for selection → $O(n \log n)$.

> See [examples/activity-selection.md](examples/activity-selection.md) for a
> complete walkthrough with proof of correctness.

---

### 4.2 Huffman Coding

> **Problem:** Given characters with known frequencies, construct a binary
> prefix-free code that minimises the total encoded length.

**Greedy strategy:** Repeatedly merge the two nodes with the **lowest
frequency** into a new internal node whose frequency is their sum.

#### Huffman Tree Construction — Step by Step

```
Frequencies:  a:5   b:9   c:12   d:13   e:16   f:45

Step 1: Merge a(5) and b(9) → [14]

         [14]
        /    \
      a:5    b:9

  Queue: [14]  c:12  d:13  e:16  f:45

Step 2: Merge c(12) and d(13) → [25]

         [25]
        /    \
      c:12   d:13

  Queue: [14]  e:16  [25]  f:45

Step 3: Merge [14] and e(16) → [30]

            [30]
           /    \
        [14]    e:16
       /    \
     a:5    b:9

  Queue: [25]  [30]  f:45

Step 4: Merge [25] and [30] → [55]

              [55]
             /    \
          [25]    [30]
         /    \   /    \
       c:12 d:13 [14] e:16
                /    \
              a:5    b:9

  Queue: f:45  [55]

Step 5: Merge f(45) and [55] → [100]  (root)

                   [100]
                  /      \
               f:45      [55]
                        /    \
                     [25]    [30]
                    /    \   /    \
                  c:12 d:13 [14] e:16
                           /    \
                         a:5    b:9

Generated Codes (left=0, right=1):

  f: 0         (1 bit  — most frequent, shortest code ✓)
  c: 100       (3 bits)
  d: 101       (3 bits)
  a: 1100      (4 bits — least frequent, longest code ✓)
  b: 1101      (4 bits)
  e: 111       (3 bits)
```

**Key insight:** Huffman coding is optimal among prefix-free codes. Characters
with higher frequencies get shorter codes — exactly what we want to minimise
the total encoded length.

**Time complexity:** $O(n \log n)$ using a min-heap (priority queue).

> See [examples/huffman-coding.py](examples/huffman-coding.py) for a complete
> implementation.

---

### 4.3 Fractional Knapsack vs 0/1 Knapsack

#### Fractional Knapsack (Greedy ✓)

> **Problem:** Given items with weights and values and a knapsack of capacity $W$,
> maximise the total value. Items **can be split** — you may take any fraction
> of an item.

**Greedy strategy:** Sort items by value-to-weight ratio $v_i / w_i$ in
decreasing order. Take as much of each item as possible.

```
Items (sorted by ratio):

  Item │ Value │ Weight │ Ratio
  ─────┼───────┼────────┼──────
    A  │   60  │   10   │  6.0
    B  │  100  │   20   │  5.0
    C  │  120  │   30   │  4.0

Capacity W = 50

Greedy execution:
  Take all of A:  value += 60,  remaining capacity = 40
  Take all of B:  value += 100, remaining capacity = 20
  Take 2/3 of C:  value += 80,  remaining capacity = 0
                                 ─────
  Total value = 240 (optimal)
```

**Why greedy works:** Because we can take fractions, we always get the best
"bang per unit weight." There's no waste — every unit of capacity is filled
with the highest available ratio.

**Time complexity:** $O(n \log n)$ for sorting.

#### 0/1 Knapsack (Greedy ✗, needs DP)

When items **cannot be split**, the greedy ratio approach fails (see the
counterexample in Section 2.2). The 0/1 Knapsack problem has **overlapping
subproblems** and requires dynamic programming with time complexity
$O(nW)$.

```
Comparison:

                 │ Fractional Knapsack  │  0/1 Knapsack
  ───────────────┼──────────────────────┼────────────────────
  Item splitting │ Yes (fractions)      │ No (take or leave)
  Approach       │ Greedy               │ Dynamic Programming
  Time           │ O(n log n)           │ O(nW)
  Greedy works?  │ ✓ Always optimal     │ ✗ Counterexamples exist
  Key property   │ Greedy choice + OS   │ Optimal substructure only
```

---

### 4.4 Minimum Spanning Trees (Overview)

> **Problem:** Given a connected, undirected, weighted graph, find a spanning
> tree with minimum total edge weight.

Two classic greedy algorithms solve this:

#### Kruskal's Algorithm

1. Sort all edges by weight (ascending).
2. For each edge (in sorted order): add it to the MST if it doesn't create
   a cycle (checked via Union-Find / Disjoint Set).
3. Stop when the MST has $|V| - 1$ edges.

**Time:** $O(E \log E)$ (sorting dominates).

#### Prim's Algorithm

1. Start from any vertex; add it to the MST set.
2. Repeatedly add the lightest edge connecting an MST vertex to a non-MST vertex.
3. Stop when all vertices are in the MST.

**Time:** $O(E \log V)$ with a binary heap; $O(E + V \log V)$ with a
Fibonacci heap.

```
Example Graph:

      2       3
  A───────B───────C
  |       |       |
 6|      8|      5|
  |       |       |
  D───────E───────F
      9       7

MST (Kruskal's — edges sorted by weight):

  Edge   Weight  Action
  ─────  ──────  ────────────────────
  A–B      2     Add (no cycle)    ✓
  B–C      3     Add (no cycle)    ✓
  C–F      5     Add (no cycle)    ✓
  A–D      6     Add (no cycle)    ✓
  E–F      7     Add (no cycle)    ✓
  B–E      8     Skip (creates cycle A–B–E–D–A... no wait)
                 Actually: check if B and E are connected.
                 B→C→F→E? Yes → skip (cycle) ✗
  D–E      9     Skip (all vertices connected) ✗

MST edges: {A–B, B–C, C–F, A–D, E–F}
MST weight: 2 + 3 + 5 + 6 + 7 = 23
```

> Detailed MST implementations are covered in the **Graph Algorithms** chapter.

---

### 4.5 Job Scheduling with Deadlines

> **Problem:** Given $n$ jobs, each with a profit $p_i$ and a deadline $d_i$
> (the job must be completed by time $d_i$), schedule jobs on a single machine
> (each job takes 1 unit of time) to maximise total profit.

**Greedy strategy:** Sort jobs by profit in decreasing order. For each job,
schedule it in the **latest available time slot** on or before its deadline.

```
Jobs (sorted by profit):

  Job │ Profit │ Deadline
  ────┼────────┼─────────
   J1 │   100  │    2
   J2 │    80  │    1
   J3 │    60  │    2
   J4 │    40  │    1
   J5 │    20  │    3

Time slots:   [ _ ] [ _ ] [ _ ]
               t=1   t=2   t=3

Schedule J1 (profit=100, deadline=2):
  Latest slot ≤ 2 → slot 2
  Slots: [ _ ] [J1 ] [ _ ]

Schedule J2 (profit=80, deadline=1):
  Latest slot ≤ 1 → slot 1
  Slots: [J2 ] [J1 ] [ _ ]

Schedule J3 (profit=60, deadline=2):
  Latest slot ≤ 2 → slot 2 taken, slot 1 taken → cannot schedule ✗

Schedule J4 (profit=40, deadline=1):
  Latest slot ≤ 1 → slot 1 taken → cannot schedule ✗

Schedule J5 (profit=20, deadline=3):
  Latest slot ≤ 3 → slot 3
  Slots: [J2 ] [J1 ] [J5 ]

Total profit: 80 + 100 + 20 = 200 (optimal)
```

**Time complexity:**
- Naïve: $O(n^2)$ — for each job, scan for available slot.
- With Union-Find: $O(n \cdot \alpha(n)) \approx O(n)$ — each slot points to
  the next available slot.

**Correctness:** This is an instance of matroid optimisation (partition
matroid), so the greedy approach is guaranteed to find the optimum.

---

## 5. Greedy vs Dynamic Programming

Both greedy and DP exploit **optimal substructure**, but they differ in how
they make choices:

```
                    ┌─────────────────────────────────────┐
                    │         GREEDY vs DP                 │
                    ├──────────────────┬──────────────────┤
                    │     GREEDY       │       DP          │
   ─────────────────┼──────────────────┼──────────────────┤
   Choice strategy  │ Locally optimal  │ Try all options   │
                    │ (commit & move)  │ (compare & pick)  │
   ─────────────────┼──────────────────┼──────────────────┤
   Looks ahead?     │ No               │ Yes (subproblems) │
   ─────────────────┼──────────────────┼──────────────────┤
   Reconsiders?     │ Never            │ Implicitly (memo) │
   ─────────────────┼──────────────────┼──────────────────┤
   Key property     │ Greedy choice    │ Overlapping       │
                    │ property         │ subproblems       │
   ─────────────────┼──────────────────┼──────────────────┤
   Time complexity  │ Often O(n log n) │ Often O(n²) or    │
                    │ or O(n)          │ O(nW), etc.       │
   ─────────────────┼──────────────────┼──────────────────┤
   Proof technique  │ Exchange argument│ Bellman's         │
                    │ / matroid theory │ principle of       │
                    │                  │ optimality         │
   ─────────────────┼──────────────────┼──────────────────┤
   Implementation   │ Simple           │ More complex      │
                    │ (sort + scan)    │ (table + recurrence│
   ─────────────────┴──────────────────┴──────────────────┘
```

### Decision Guide

```
  Does the problem have optimal substructure?
      │
      ├── No  →  Neither greedy nor DP applies.
      │          Consider brute force, heuristics, or approximation.
      │
      └── Yes
           │
           ├── Does a greedy choice property hold?
           │      │
           │      ├── Yes → Use GREEDY (faster, simpler)
           │      │         Prove via exchange argument.
           │      │
           │      └── Not sure → Try to find a counterexample.
           │             │
           │             ├── Counterexample found → Greedy fails.
           │             │
           │             └── No counterexample → Attempt a proof.
           │                   If proof works → Greedy ✓
           │                   If proof fails → Likely need DP.
           │
           └── Are there overlapping subproblems?
                  │
                  ├── Yes → Use DP (memoisation or tabulation).
                  │
                  └── No  → Use plain recursion (divide & conquer).
```

### Side-by-Side Examples

| Problem | Greedy? | DP? | Winner |
|---|---|---|---|
| Activity Selection (unweighted) | ✓ Earliest finish | ✓ But overkill | **Greedy** |
| Weighted Activity Selection | ✗ | ✓ | **DP** |
| Fractional Knapsack | ✓ Best ratio | ✓ But overkill | **Greedy** |
| 0/1 Knapsack | ✗ | ✓ | **DP** |
| Huffman Coding | ✓ Merge min freq | N/A | **Greedy** |
| Longest Common Subsequence | ✗ | ✓ | **DP** |
| Shortest Path (non-neg weights) | ✓ Dijkstra | ✓ Bellman-Ford | **Greedy** (faster) |
| Shortest Path (neg weights) | ✗ Dijkstra fails | ✓ Bellman-Ford | **DP** |
| Coin Change (arbitrary) | ✗ | ✓ | **DP** |
| Coin Change (canonical) | ✓ | ✓ But overkill | **Greedy** |

---

## 6. Summary

| Concept | Key Takeaway |
|---|---|
| Greedy choice property | A local optimum leads to a global optimum |
| Optimal substructure | Optimal solutions contain optimal sub-solutions |
| Exchange argument | Proof technique: swap greedy choice into any optimal solution |
| Matroid theory | Formal framework guaranteeing greedy optimality |
| Activity Selection | Greedy by earliest finish time — $O(n \log n)$ |
| Huffman Coding | Greedy merge of min-frequency nodes — $O(n \log n)$ |
| Fractional Knapsack | Greedy by value/weight ratio — $O(n \log n)$ |
| 0/1 Knapsack | Greedy **fails** — use DP |
| MST (Kruskal / Prim) | Greedy by lightest edge — $O(E \log V)$ |
| Job Scheduling | Greedy by highest profit — $O(n \log n)$ or $O(n \cdot \alpha(n))$ |

### Key Proof Strategies

1. **Exchange argument:** Show that replacing any non-greedy choice in an
   optimal solution with the greedy choice produces an equally good (or better)
   solution.
2. **Stays ahead:** Show that at every step, the greedy solution is at least as
   good as any other solution.
3. **Matroid characterisation:** Show that the problem's feasibility structure
   forms a matroid; the greedy algorithm is then guaranteed to optimise any
   linear weight function.

### Files in This Chapter

| File | Description |
|---|---|
| [examples/huffman-coding.py](examples/huffman-coding.py) | Complete Huffman coding: build, encode, decode |
| [examples/activity-selection.md](examples/activity-selection.md) | Activity selection walkthrough with proof |
