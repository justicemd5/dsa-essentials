# Chapter 17 — Optimization and Approximation Algorithms

> Many of the most important real-world problems — scheduling, routing, resource
> allocation, network design — are **NP-hard**. Since we cannot solve them exactly
> in polynomial time (assuming P ≠ NP), we turn to **approximation algorithms**:
> polynomial-time methods that provably come within a known factor of the optimum.

---

## Table of Contents

1. [NP-Hard Problems](#1--np-hard-problems)
2. [Approximation Algorithms — Foundations](#2--approximation-algorithms--foundations)
3. [Classic Approximation: Vertex Cover](#3--classic-approximation-vertex-cover)
4. [Classic Approximation: Set Cover](#4--classic-approximation-set-cover)
5. [Classic Approximation: TSP with Triangle Inequality](#5--classic-approximation-tsp-with-triangle-inequality)
6. [Local Search Methods](#6--local-search-methods)
7. [Linear Programming Relaxation](#7--linear-programming-relaxation)
8. [Summary of Approximation Guarantees](#8--summary-of-approximation-guarantees)
9. [References](#9--references)

---

## 1 — NP-Hard Problems

### 1.1 Definition

A problem H is **NP-hard** if every problem in NP can be reduced to H in
polynomial time.  Equivalently, if any NP-hard problem could be solved in
polynomial time, then **P = NP**.

```
┌─────────────────────────────────────────────────────────────────┐
│                   Complexity Class Landscape                    │
│                                                                 │
│   ┌───────────────────────────────────────────────────────┐     │
│   │                      NP-hard                          │     │
│   │   ┌───────────────────────────────────────────┐       │     │
│   │   │              NP-complete                  │       │     │
│   │   │   ┌───────────────────────────────┐       │       │     │
│   │   │   │             NP                │       │       │     │
│   │   │   │   ┌───────────────────┐       │       │       │     │
│   │   │   │   │        P          │       │       │       │     │
│   │   │   │   │  (poly-time)      │       │       │       │     │
│   │   │   │   └───────────────────┘       │       │       │     │
│   │   │   └───────────────────────────────┘       │       │     │
│   │   └───────────────────────────────────────────┘       │     │
│   └───────────────────────────────────────────────────────┘     │
│                                                                 │
│   NP-complete = NP ∩ NP-hard                                    │
│   (assuming P ≠ NP, the boundaries are strict)                  │
└─────────────────────────────────────────────────────────────────┘
```

Key distinctions:

| Class | Decision? | Verifiable in Poly-Time? | Solvable in Poly-Time? |
|---|---|---|---|
| **P** | Yes | Yes | Yes |
| **NP** | Yes | Yes | Unknown |
| **NP-complete** | Yes | Yes | Unknown (if any one is, then P = NP) |
| **NP-hard** | Not necessarily | Not necessarily | No (unless P = NP) |

### 1.2 Canonical NP-Hard Examples

#### Travelling Salesman Problem (TSP)

**Input:** A complete graph on n cities with pairwise distances d(i, j).
**Goal:** Find a Hamiltonian cycle (tour visiting every city exactly once) of
minimum total distance.

- **Decision version (NP-complete):** Is there a tour of length ≤ k?
- **Optimization version (NP-hard):** Find the shortest tour.
- Brute-force: O(n!) — evaluate all permutations.
- Best exact (Held-Karp DP): O(n² · 2ⁿ).

```
        10
   A ─────── B            Optimal tour: A → B → D → C → A
   │╲       ╱│            Cost: 10 + 25 + 30 + 15 = 80
15 │  ╲35 20╱ │ 25
   │   ╲   ╱  │
   C ─────── D
        30
```

#### Vertex Cover

**Input:** An undirected graph G = (V, E).
**Goal:** Find the smallest set S ⊆ V such that every edge has at least one
endpoint in S.

```
    A ─── B ─── C         Minimum vertex cover: {B, D}
    │     │     │         (covers all 5 edges with only 2 vertices)
    D ─── E ─── F         
                          Other valid cover: {A, B, E, F} (size 4)
```

#### Set Cover

**Input:** A universe U = {1, 2, …, n} and a collection S₁, S₂, …, Sₘ of
subsets of U, each with an associated cost.
**Goal:** Find the minimum-cost sub-collection whose union equals U.

```
    Universe U = {1, 2, 3, 4, 5, 6}

    S₁ = {1, 2, 3}       cost = 5
    S₂ = {2, 4}          cost = 3
    S₃ = {3, 4, 5}       cost = 4
    S₄ = {4, 5, 6}       cost = 4
    S₅ = {6}             cost = 1

    Optimal: S₁ ∪ S₄ = U, cost = 5 + 4 = 9
    Greedy might pick: S₁ (covers 3), S₄ (covers 2 new), S₂ or S₅ (cover rest)
```

#### Graph Coloring

**Input:** An undirected graph G = (V, E).
**Goal:** Assign colors to vertices so no two adjacent vertices share a color,
using as few colors as possible (the **chromatic number** χ(G)).

```
    Chromatic number examples:

    Complete graph K₄      Cycle C₅ (odd)       Bipartite graph
    χ(K₄) = 4             χ(C₅) = 3             χ = 2

      R───G                 R                     R───B
      │╲ ╱│               ╱   ╲                   │   │
      │ ╳ │             B       B                 B───R
      │╱ ╲│               ╲   ╱                   │   │
      B───Y                 G─R                   R───B

    R = Red, G = Green, B = Blue, Y = Yellow
```

### 1.3 Why Approximation?

For NP-hard problems, we have three options:

1. **Exact algorithms** — exponential worst case (acceptable for small n).
2. **Heuristics** — no formal guarantee on solution quality.
3. **Approximation algorithms** — polynomial time + provable quality bound.

This chapter focuses on option 3: getting the **best of both worlds** — efficiency
and a mathematical guarantee on how far from optimal we can be.

---

## 2 — Approximation Algorithms — Foundations

### 2.1 Approximation Ratio

For a minimization problem, an algorithm A has **approximation ratio α ≥ 1** if
for every instance I:

$$
\frac{A(I)}{OPT(I)} \leq \alpha
$$

For a maximization problem, the ratio is inverted:

$$
\frac{OPT(I)}{A(I)} \leq \alpha
$$

In both cases, α = 1 means exact, and α > 1 means we allow some slack.

```
┌──────────────────────────────────────────────────────────────────┐
│              Approximation Ratio — Visual                        │
│                                                                  │
│   Minimization Problem                                           │
│                                                                  │
│   OPT ─────────|                                                 │
│                 |  ← gap ≤ α · OPT                               │
│   ALG ─────────────────|                                         │
│                                                                  │
│   |─────────────────────────────────────────────| cost axis      │
│   0            OPT         α·OPT                                 │
│                                                                  │
│   Guarantee: ALG never exceeds α · OPT                           │
│                                                                  │
│   Examples:                                                      │
│     α = 1.0  →  exact solution                                   │
│     α = 1.5  →  at most 50% worse than optimal                   │
│     α = 2.0  →  at most 2× the optimal cost                     │
│     α = ln n →  logarithmic factor (grows slowly)                │
└──────────────────────────────────────────────────────────────────┘
```

### 2.2 Polynomial-Time Approximation Scheme (PTAS)

A **PTAS** is a family of algorithms {A_ε} indexed by ε > 0 such that:

- A_ε runs in polynomial time in n (for each fixed ε), and
- A_ε achieves approximation ratio (1 + ε).

An **FPTAS** (Fully Polynomial-Time Approximation Scheme) is polynomial in
**both** n and 1/ε.

| Scheme | Time | Ratio | Example |
|---|---|---|---|
| PTAS | poly(n) for fixed ε | 1 + ε | Euclidean TSP |
| FPTAS | poly(n, 1/ε) | 1 + ε | Knapsack |

### 2.3 Inapproximability

Not all NP-hard problems can be approximated well.  For example:

- **General TSP** (without triangle inequality) cannot be approximated to
  any constant factor unless P = NP.
- **Max Clique** cannot be approximated to within n^(1−ε) for any ε > 0
  unless P = NP (Håstad, 1999).
- **Set Cover** cannot be approximated better than (1 − ε) ln n unless
  P = NP (Dinur & Steurer, 2014).

---

## 3 — Classic Approximation: Vertex Cover

### 3.1 The Problem

Given an undirected graph G = (V, E), find the smallest vertex set S such that
every edge (u, v) ∈ E has at least one endpoint in S.

### 3.2 The 2-Approximation Algorithm (Maximal Matching)

```
APPROX-VERTEX-COVER(G):
    C ← ∅                          // the cover set
    E' ← copy of E                 // working edge set
    while E' ≠ ∅:
        pick any edge (u, v) from E'
        C ← C ∪ {u, v}            // add both endpoints
        remove from E' every edge incident to u or v
    return C
```

This computes a **maximal matching** — a set of edges with no shared endpoints.
Both endpoints of every matched edge go into the cover.

### 3.3 Proof of 2-Approximation

1. Let M be the set of edges selected by the algorithm (the maximal matching).
2. The algorithm's cover has size |C| = 2|M|.
3. **Key insight:** Any valid cover must include at least one endpoint of each
   edge in M (since no two edges in M share an endpoint). Therefore
   OPT ≥ |M|.
4. Thus: |C| = 2|M| ≤ 2 · OPT.  ∎

```
┌──────────────────────────────────────────────────────────────────┐
│         Vertex Cover 2-Approximation — Worked Example            │
│                                                                  │
│   Original Graph:            Maximal Matching (bold edges):      │
│                                                                  │
│   A ─── B ─── C              A ═══ B     C                       │
│   │     │     │              │           │                       │
│   D ─── E ─── F              D     E ═══ F                       │
│                                                                  │
│   Matching M = {(A,B), (E,F)}                                    │
│   Cover C   = {A, B, E, F}       |C| = 4                        │
│   Optimal   = {B, E}             |OPT| = 2                      │
│                                                                  │
│   Ratio: 4/2 = 2  ✓  (meets the 2-approximation guarantee)      │
└──────────────────────────────────────────────────────────────────┘
```

### 3.4 Tightness

The factor of 2 is **tight** for this algorithm — there are graph families where
the algorithm always returns a cover of size exactly 2 · OPT.  However, whether
vertex cover can be approximated better than factor 2 in polynomial time is a
major open question tied to the **Unique Games Conjecture** (Khot, 2002).

> See [examples/vertex-cover-approximation.md](examples/vertex-cover-approximation.md)
> for a detailed walkthrough with proof and discussion of the UGC implications.

---

## 4 — Classic Approximation: Set Cover

### 4.1 The Problem

Given a universe U = {1, …, n} and subsets S₁, …, Sₘ, find the minimum number
of subsets whose union is U.  (The weighted version assigns costs to subsets and
minimizes total cost.)

### 4.2 Greedy Algorithm

```
GREEDY-SET-COVER(U, S₁, …, Sₘ):
    C ← ∅                          // chosen subsets
    R ← U                          // remaining uncovered elements
    while R ≠ ∅:
        select Sᵢ that covers the most elements in R
        C ← C ∪ {Sᵢ}
        R ← R \ Sᵢ
    return C
```

### 4.3 Approximation Guarantee: Hₙ ≈ ln n

**Theorem (Chvátal, 1979; Johnson, 1974).**  The greedy algorithm achieves an
approximation ratio of H(n) — the n-th harmonic number:

$$
H(n) = 1 + \frac{1}{2} + \frac{1}{3} + \cdots + \frac{1}{n} = \ln n + \Theta(1)
$$

**Proof sketch:**

1. Number the elements 1, …, n in the order they are first covered.
2. When element eⱼ is newly covered, assign it a "price" of 1/k, where k is
   the number of newly covered elements in the chosen subset.
3. The total price equals the number of subsets chosen (each subset's new
   coverage sums to 1).
4. Show that no element's price exceeds H(dⱼ), where dⱼ is the degree of
   element eⱼ (number of sets containing it).
5. Since OPT covers every element and each OPT subset has size ≤ n, sum
   over elements to get greedy cost ≤ Hₙ · OPT.

### 4.4 Worked Example

```
    U = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}

    S₁ = {1, 2, 3, 4}        S₂ = {5, 6, 7, 8}
    S₃ = {9, 10}              S₄ = {1, 5, 9}
    S₅ = {2, 6, 10}           S₆ = {3, 4, 7, 8}

    Greedy execution:
    ┌───────┬──────────────────────┬──────────────────────────────┐
    │ Step  │ Chosen Subset        │ Remaining Elements           │
    ├───────┼──────────────────────┼──────────────────────────────┤
    │  1    │ S₁ (covers 4 new)   │ {5, 6, 7, 8, 9, 10}         │
    │  2    │ S₂ (covers 4 new)   │ {9, 10}                      │
    │  3    │ S₃ (covers 2 new)   │ ∅                            │
    └───────┴──────────────────────┴──────────────────────────────┘

    Greedy picks 3 subsets: {S₁, S₂, S₃}.
    Optimal also picks 3: {S₁, S₂, S₃}  (or {S₄, S₅, S₆}).
    Ratio: 3/3 = 1  (greedy is optimal here).

    In the worst case, the ratio can approach ln(10) ≈ 2.30 for |U| = 10.
```

### 4.5 Matching Lower Bound

The ln n approximation ratio is essentially **optimal**: no polynomial-time
algorithm can achieve a ratio better than (1 − ε) ln n for any ε > 0 unless
P = NP (Dinur & Steurer, 2014).

---

## 5 — Classic Approximation: TSP with Triangle Inequality

### 5.1 Metric TSP

When distances satisfy the **triangle inequality** — d(u, w) ≤ d(u, v) + d(v, w)
for all vertices u, v, w — the problem is called **Metric TSP**.  This is the
common case for Euclidean distances and many practical scenarios.

### 5.2 The 2-Approximation via MST

```
MST-TSP-APPROX(G):
    1. Compute a Minimum Spanning Tree (MST) T of G.
    2. Perform a DFS (preorder walk) of T, listing vertices in visit order.
    3. Return the tour formed by this ordering (shortcuts repeated vertices).
```

```
┌──────────────────────────────────────────────────────────────────┐
│          TSP 2-Approximation via MST — Diagram                   │
│                                                                  │
│   Step 1: Compute MST              Step 2: DFS preorder walk     │
│                                                                  │
│       A                                 A                        │
│      ╱ ╲                               ╱ ╲                       │
│     B   C                             B   C                      │
│    ╱     ╲                           ╱     ╲                     │
│   D       E                         D       E                    │
│                                                                  │
│   MST cost = w(AB) + w(AC)          Walk: A→B→D→B→A→C→E→C→A     │
│            + w(BD) + w(CE)                                       │
│                                                                  │
│   Step 3: Shortcut repeated vertices                             │
│                                                                  │
│   Tour: A → B → D → C → E → A                                   │
│   (skip revisits; triangle inequality ensures shortcut ≤ detour) │
│                                                                  │
│   Cost(tour) ≤ Cost(full walk) = 2 · Cost(MST) ≤ 2 · OPT       │
│     because OPT ≥ MST (removing one edge from the optimal tour   │
│     gives a spanning tree, which costs ≥ MST).                   │
└──────────────────────────────────────────────────────────────────┘
```

### 5.3 Proof of 2-Approximation

1. Let T* be the optimal TSP tour with cost OPT.
2. Removing any edge from T* yields a spanning tree, so MST cost ≤ OPT.
3. The full DFS walk traverses every MST edge exactly twice:
   cost(walk) = 2 · cost(MST) ≤ 2 · OPT.
4. Shortcutting (skipping already-visited vertices) can only decrease cost
   due to the triangle inequality.
5. Therefore: cost(tour) ≤ 2 · OPT.  ∎

### 5.4 Christofides' Algorithm (1.5-Approximation)

A tighter bound is achievable:

1. Compute MST T.
2. Find the set V_odd of vertices with odd degree in T.
3. Find a minimum-weight perfect matching M on V_odd.
4. Combine T and M to form an Eulerian multigraph.
5. Find an Eulerian circuit and shortcut repeated vertices.

**Result:** cost ≤ 1.5 · OPT.  (Christofides, 1976.)  This remains the best
known polynomial-time approximation ratio for Metric TSP.

> See [examples/tsp-approximation.py](examples/tsp-approximation.py) for
> a working implementation of the MST-based 2-approximation.

---

## 6 — Local Search Methods

When we lack clean structural properties for a provable guarantee, **local
search** heuristics often produce excellent solutions in practice.

### 6.1 Hill Climbing

```
HILL-CLIMBING(initial_solution):
    current ← initial_solution
    loop:
        neighbor ← best_neighbor(current)
        if cost(neighbor) ≥ cost(current):
            return current              // stuck at local optimum
        current ← neighbor
```

**Problem:** Gets trapped in **local optima**.

```
┌──────────────────────────────────────────────────────────────────┐
│            Local Search Landscape                                │
│                                                                  │
│   Cost                                                           │
│    ▲                                                             │
│    │     ╱╲         ╱╲                                           │
│    │    ╱  ╲  ╱╲   ╱  ╲        ╱╲                               │
│    │   ╱    ╲╱  ╲ ╱    ╲      ╱  ╲                              │
│    │  ╱          ╲      ╲    ╱    ╲                              │
│    │ ╱   local    ╲      ╲  ╱      ╲                             │
│    │╱    optimum   ╲      ╲╱        ╲                            │
│    │       ↑        ╲    global      ╲                           │
│    │    hill climb    ╲   optimum     ╲                           │
│    │    gets stuck     ╲    ↑         ╲                           │
│    │                    ╲   SA can    ╲                           │
│    │                     ╲  escape    ╲                           │
│    └──────────────────────────────────────→  Solution space       │
│                                                                  │
│   Hill climbing: follows gradient downhill → stuck at local opt  │
│   Simulated annealing: occasionally goes uphill → can escape     │
└──────────────────────────────────────────────────────────────────┘
```

### 6.2 Simulated Annealing (SA)

Inspired by metallurgical annealing:

```
SIMULATED-ANNEALING(initial, T₀, cooling_rate, T_min):
    current ← initial
    T ← T₀                          // initial temperature (high)
    while T > T_min:
        neighbor ← random_neighbor(current)
        Δ ← cost(neighbor) − cost(current)
        if Δ < 0:                    // improvement
            current ← neighbor
        else:                        // worse — accept with probability e^(−Δ/T)
            if random() < exp(−Δ / T):
                current ← neighbor
        T ← T × cooling_rate        // cool down
    return current
```

Key parameters:

| Parameter | Role | Typical Values |
|---|---|---|
| T₀ (initial temperature) | Controls initial exploration | Problem-dependent |
| cooling_rate | How fast T decreases | 0.90 – 0.9999 |
| T_min | Stopping criterion | 10⁻⁶ – 10⁻³ |

At high T, almost all moves are accepted (random walk / exploration).
At low T, only improvements are accepted (hill climbing / exploitation).

**Theoretical guarantee:** Under a sufficiently slow cooling schedule,
SA converges to the global optimum with probability 1 (though the required
schedule may be impractically slow).

### 6.3 Genetic Algorithms (GA)

Maintain a **population** of candidate solutions and evolve them via
biologically inspired operators:

```
GENETIC-ALGORITHM(pop_size, generations, p_cross, p_mutate):
    population ← initialize_random_population(pop_size)
    for gen in 1 … generations:
        evaluate fitness of each individual
        parents ← selection(population)         // e.g., tournament
        offspring ← crossover(parents, p_cross) // combine pairs
        mutate(offspring, p_mutate)             // random perturbation
        population ← replace(population, offspring)
    return best individual found
```

| Operator | Description |
|---|---|
| **Selection** | Choose fitter individuals (tournament, roulette wheel) |
| **Crossover** | Combine two parents to produce offspring (1-point, 2-point, uniform) |
| **Mutation** | Randomly alter an individual (bit flip, swap, insertion) |
| **Replacement** | Decide which individuals survive to the next generation |

**Strengths:** population diversity avoids premature convergence; parallelizable.
**Weaknesses:** many hyperparameters; no worst-case guarantees.

### 6.4 Comparison of Local Search Methods

| Method | Escapes Local Optima? | Guarantees | Parallelism |
|---|---|---|---|
| Hill Climbing | No | Local optimum only | Limited |
| Simulated Annealing | Yes (probabilistic) | Asymptotic convergence | Sequential |
| Genetic Algorithm | Yes (population-based) | None formal | Highly parallel |
| Tabu Search | Yes (memory-based) | None formal | Limited |

---

## 7 — Linear Programming Relaxation

### 7.1 Integer Linear Programming (ILP)

Many combinatorial optimization problems can be formulated as an ILP:

$$
\min\ \mathbf{c}^\top \mathbf{x} \quad \text{subject to } A\mathbf{x} \leq \mathbf{b},\quad \mathbf{x} \in \{0, 1\}^n
$$

Solving ILPs is NP-hard in general.

### 7.2 LP Relaxation

**Relax** the integrality constraint x ∈ {0, 1} to x ∈ [0, 1]:

$$
\min\ \mathbf{c}^\top \mathbf{x} \quad \text{subject to } A\mathbf{x} \leq \mathbf{b},\quad 0 \leq x_i \leq 1
$$

This is a **linear program** (LP), solvable in polynomial time (e.g., interior
point methods).

```
┌──────────────────────────────────────────────────────────────────┐
│              LP Relaxation — Geometric View                       │
│                                                                  │
│   x₂                                                            │
│    ▲                                                             │
│   1├──────╮                                                      │
│    │░░░░░░│ ← LP feasible region (continuous polytope)           │
│    │░░░░░░│                                                      │
│    │░░●░░░│    ● = fractional LP optimum (e.g., x₁=0.5, x₂=0.7)│
│    │░░░░░░│                                                      │
│    │░░░░░░│    ■ = integer points in the polytope                │
│    ■──────■                                                      │
│    │      │    LP-OPT ≤ ILP-OPT  (relaxation is a lower bound)  │
│    └──────┴──→ x₁                                                │
│   0       1                                                      │
│                                                                  │
│   Rounding the fractional LP solution gives an approximate       │
│   integer solution.  The quality depends on the integrality gap. │
└──────────────────────────────────────────────────────────────────┘
```

### 7.3 Integrality Gap

The **integrality gap** of an ILP formulation is:

$$
\text{gap} = \sup_I \frac{OPT_{ILP}(I)}{OPT_{LP}(I)}
$$

(for minimization problems).  It measures the worst-case ratio between the
integer optimum and the LP relaxation optimum across all instances.

| Problem | LP Formulation | Integrality Gap |
|---|---|---|
| Vertex Cover | Standard LP | 2 |
| Set Cover | Standard LP | Hₙ ≈ ln n |
| Max-SAT | Standard LP | 4/3 |
| Facility Location | Standard LP | ≤ 1.61 |

### 7.4 LP Rounding for Vertex Cover

**ILP formulation:**

$$
\min \sum_{v \in V} x_v \quad \text{s.t. } x_u + x_v \geq 1 \; \forall (u,v) \in E, \quad x_v \in \{0,1\}
$$

**LP relaxation:** Replace x_v ∈ {0, 1} with 0 ≤ x_v ≤ 1.

**Rounding:** Include vertex v in the cover if x_v ≥ 0.5.

**Analysis:**

1. LP-OPT ≤ OPT (relaxation is a lower bound).
2. For each edge (u, v), the constraint x_u + x_v ≥ 1 guarantees that at
   least one of x_u, x_v ≥ 0.5, so at least one endpoint is in the rounded
   cover.  (The cover is valid.)
3. The rounded solution has cost ≤ 2 · LP-OPT ≤ 2 · OPT.

This LP-rounding approach gives the **same 2-approximation** as the matching
algorithm, but generalizes to weighted vertex cover and inspires LP-based
techniques for many other problems.

### 7.5 Randomized Rounding

Instead of a deterministic threshold, include vertex v independently with
probability x_v (the LP value).  This often yields better expected
approximation ratios, especially for covering problems.

---

## 8 — Summary of Approximation Guarantees

| Problem | Algorithm | Ratio | Best Known Lower Bound | Complexity |
|---|---|---|---|---|
| **Vertex Cover** | Maximal Matching | 2 | 2 − ε (under UGC) | O(V + E) |
| **Vertex Cover** | LP Rounding | 2 | 2 − ε (under UGC) | LP solve time |
| **Set Cover** | Greedy | Hₙ ≈ ln n | (1 − ε) ln n | O(n·m) |
| **Metric TSP** | MST + DFS shortcut | 2 | — | O(E log V) |
| **Metric TSP** | Christofides | 1.5 | — | O(V³) |
| **General TSP** | — | None (inapprox.) | — | — |
| **Knapsack** | FPTAS | 1 + ε | — | O(n / ε) |
| **Max-SAT** | LP + randomized rounding | 3/4 | 7/8 (under UGC) | LP solve time |
| **Graph Coloring** | Greedy | O(n / log n) | n^(1−ε) (under P≠NP) | O(V + E) |
| **Max-Cut** | Goemans-Williamson SDP | ≈ 0.878 | ≈ 0.878 (under UGC) | SDP solve time |

> **Reading the table:** For minimization, ratio α means ALG ≤ α · OPT.
> For maximization (Max-SAT, Max-Cut), ratio α means ALG ≥ α · OPT.

---

## 9 — References

1. **Vazirani, V.** *Approximation Algorithms.* Springer, 2001.
   — The standard textbook on approximation algorithms.

2. **Williamson, D. P. & Shmoys, D. B.** *The Design of Approximation Algorithms.*
   Cambridge University Press, 2011.
   — Comprehensive treatment of LP-based and primal-dual methods.

3. **Cormen, Leiserson, Rivest, & Stein.** *Introduction to Algorithms* (4th ed.),
   Chapter 35. MIT Press, 2022.
   — Covers vertex cover, TSP, set cover, and randomized rounding.

4. **Christofides, N.** "Worst-Case Analysis of a New Heuristic for the
   Travelling Salesman Problem." Technical Report 388, CMU, 1976.

5. **Khot, S.** "On the Power of Unique 2-Prover 1-Round Games." *STOC*, 2002.
   — Introduced the Unique Games Conjecture.

6. **Dinur, I. & Steurer, D.** "Analytical Approach to Parallel Repetition."
   *STOC*, 2014.
   — Hardness of approximation for set cover.

7. **Arora, S.** "Polynomial Time Approximation Schemes for Euclidean
   Traveling Salesman and Other Geometric Problems." *JACM*, 1998.
   — PTAS for Euclidean TSP.

---

*Next chapter: [16 — Parallel and Distributed Algorithms](../16-parallel-and-distributed/README.md)*
*Previous chapter: [16 — Parallel and Distributed Algorithms](../16-parallel-and-distributed/README.md)*
