# Vertex Cover 2-Approximation — Detailed Walkthrough

## Overview

The **Minimum Vertex Cover** problem is one of Karp's 21 NP-complete problems
(1972). Given an undirected graph G = (V, E), we want the smallest set of
vertices S ⊆ V such that every edge has at least one endpoint in S.

Despite its NP-hardness, there is an elegant **2-approximation algorithm** based
on **maximal matching** that runs in linear time. This document provides a
complete walkthrough: the algorithm, its proof of correctness, a detailed worked
example, comparison with the optimal solution, and discussion of the theoretical
limits of approximation.

---

## 1 — The Algorithm

### 1.1 Pseudocode

```
APPROX-VERTEX-COVER(G = (V, E)):
    C ← ∅                                  // vertex cover (output)
    E' ← E                                 // working copy of edge set
    while E' ≠ ∅:
        (u, v) ← pick an arbitrary edge from E'
        C ← C ∪ {u, v}                     // add BOTH endpoints
        remove from E' all edges incident to u or v
    return C
```

### 1.2 Key Observation

The edges picked by the algorithm form a **matching** M — no two selected edges
share an endpoint (because after selecting (u, v), we remove all edges touching
u or v). Moreover, this matching is **maximal**: when the algorithm terminates,
no edges remain, so no edge can be added to M.

```
┌──────────────────────────────────────────────────────────────────┐
│                    Algorithm Invariant                            │
│                                                                  │
│   At each iteration:                                             │
│   • One edge (u, v) is added to matching M                       │
│   • Both u and v are added to cover C                            │
│   • All edges incident to u or v are removed from E'             │
│                                                                  │
│   On termination:                                                │
│   • M is a maximal matching (no more edges to pick)              │
│   • C contains exactly 2|M| vertices                             │
│   • C is a valid vertex cover (every edge is incident to C)      │
└──────────────────────────────────────────────────────────────────┘
```

### 1.3 Time Complexity

Using an adjacency list representation:

| Operation | Cost |
|---|---|
| Pick an arbitrary edge | O(1) amortized |
| Remove incident edges | O(deg(u) + deg(v)) per iteration |
| **Total** | **O(V + E)** |

---

## 2 — Proof of 2-Approximation

We prove that the algorithm always returns a vertex cover of size at most
2 × OPT, where OPT is the size of the minimum vertex cover.

### 2.1 The Cover is Valid

**Claim:** C is a valid vertex cover.

**Proof:** The algorithm only terminates when E' = ∅. At that point, every
original edge (u, v) ∈ E has been removed — which only happens when at least one
of its endpoints was added to C via a matched edge.  Therefore every edge is
covered.  ∎

### 2.2 The Approximation Bound

**Claim:** |C| ≤ 2 · OPT.

**Proof:**

Let M = {(u₁, v₁), (u₂, v₂), …, (uₖ, vₖ)} be the edges selected by the
algorithm.

**Step 1.** |C| = 2k (we add two new vertices per matched edge, and matched
edges share no endpoints).

**Step 2.** Consider any optimal vertex cover C*. For each matched edge
(uᵢ, vᵢ), at least one of uᵢ, vᵢ must be in C* (since C* covers all edges).

**Step 3.** No two matched edges share an endpoint (M is a matching), so the
vertices that C* must include from different matched edges are distinct.
Therefore:

$$
|C^*| \geq k = \frac{|C|}{2}
$$

**Step 4.** Rearranging:

$$
|C| \leq 2 \cdot |C^*| = 2 \cdot OPT
$$

This completes the proof.  ∎

```
┌──────────────────────────────────────────────────────────────────┐
│                 Proof Visualized                                  │
│                                                                  │
│   Matching edges:    (u₁,v₁)    (u₂,v₂)    (u₃,v₃)             │
│                       ║           ║           ║                  │
│   Algorithm adds:    u₁,v₁      u₂,v₂      u₃,v₃               │
│                      ──────      ──────      ──────              │
│   |C| = 6                                                        │
│                                                                  │
│   OPT must include                                               │
│   ≥1 from each:     {u₁ or v₁}  {u₂ or v₂}  {u₃ or v₃}        │
│                      ──────────  ──────────  ──────────          │
│   OPT ≥ 3                                                        │
│                                                                  │
│   Ratio: |C| / OPT ≤ 6 / 3 = 2  ✓                               │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3 — Worked Example

### 3.1 The Graph

Consider the following graph with 8 vertices and 10 edges:

```
    A ─────── B ─────── C
    │ ╲       │       ╱ │
    │   ╲     │     ╱   │
    │     ╲   │   ╱     │
    │       ╲ │ ╱       │
    D ─────── E ─────── F
    │                   │
    │                   │
    G ─────────────── H

    Vertices: {A, B, C, D, E, F, G, H}
    Edges:    {AB, BC, AE, AD, BE, CE, CF, DE, EF, DG, FH, GH}
              (12 edges)
```

### 3.2 Algorithm Execution (One Possible Run)

The algorithm picks edges arbitrarily. Here is one possible execution:

**Iteration 1:** Pick edge (A, B)

```
    Matched: M = {(A,B)}
    Cover:   C = {A, B}
    Remove edges incident to A or B: AB, AD, AE, BC, BE
    Remaining edges: CE, CF, DE, EF, DG, FH, GH
```

```
    [A]═══════[B]         C            [ ] = in cover
                        ╱ │            ═══ = matched edge
                      ╱   │            ─── = remaining edge
                    ╱     │
    D ─────── E ─────── F
    │                   │
    │                   │
    G ─────────────── H
```

**Iteration 2:** Pick edge (C, E)

```
    Matched: M = {(A,B), (C,E)}
    Cover:   C = {A, B, C, E}
    Remove edges incident to C or E: CE, CF, DE, EF
    Remaining edges: DG, FH, GH
```

```
    [A]═══════[B]       [C]
                        ║
                        ║ (matched)
                        ║
    D         [E]         F
    │                   │
    │                   │
    G ─────────────── H
```

**Iteration 3:** Pick edge (D, G)

```
    Matched: M = {(A,B), (C,E), (D,G)}
    Cover:   C = {A, B, C, D, E, G}
    Remove edges incident to D or G: DG, GH
    Remaining edges: FH
```

**Iteration 4:** Pick edge (F, H)

```
    Matched: M = {(A,B), (C,E), (D,G), (F,H)}
    Cover:   C = {A, B, C, D, E, F, G, H}
    Remove edges incident to F or H: FH
    Remaining edges: ∅  →  DONE
```

### 3.3 Algorithm Result

```
    [A]═══════[B]       [C]
                        ║
                        ║
                        ║
    [D]       [E]       [F]
    ║                   ║
    ║                   ║
    [G]               [H]

    Matching:  M = {(A,B), (C,E), (D,G), (F,H)}
    Cover:     C = {A, B, C, D, E, F, G, H}   — all 8 vertices!
    |C| = 8
```

### 3.4 The Optimal Solution

By inspection (or exhaustive search), a minimum vertex cover is:

```
    A ─────── [B] ─────── C
    │ ╲        │        ╱ │
    │   ╲      │      ╱   │
    │     ╲    │    ╱     │
    │       ╲  │  ╱       │
    [D] ──── [E] ─────── F
    │                     │
    │                     │
    G ───────────────── [H]

    Optimal cover:  C* = {B, D, E, H}
    |C*| = 4

    Verification — every edge is covered:
      AB  → B ∈ C*  ✓       CE  → E ∈ C*  ✓       FH  → H ∈ C*  ✓
      BC  → B ∈ C*  ✓       CF  → ? (neither C nor F)
```

Let us reconsider with the correct edge set. The graph has edges:
AB, AD, AE, BC, BE, CE, CF, DE, EF, DG, FH, GH.

A valid minimum vertex cover must be verified:

```
    Try C* = {B, E, D, F}:
      AB  → B ✓      BC  → B ✓      AE  → E ✓
      AD  → D ✓      BE  → B ✓      CE  → E ✓
      CF  → F ✓      DE  → D,E ✓    EF  → E,F ✓
      DG  → D ✓      FH  → F ✓      GH  → ?  ✗ (neither G nor H)

    Try C* = {B, E, D, F, G}:
      AB → B ✓   BC → B ✓   AE → E ✓   AD → D ✓
      BE → B ✓   CE → E ✓   CF → F ✓   DE → D ✓
      EF → E ✓   DG → D ✓   FH → F ✓   GH → G ✓
      All 12 edges covered.  |C*| = 5.

    Try C* = {B, E, F, G}:
      AD → ?  ✗   (neither A nor D)

    Try C* = {A, E, F, G}:
      BC → ?  ✗

    Try C* = {B, D, E, H}:
      CF → ?  ✗

    Try C* = {B, D, F, G}:
      AE → ?  ✗

    Try C* = {E, B, D, F, H}:
      GH → H ✓   DG → D ✓   ... all covered. |C*| = 5.
```

The minimum vertex cover has size **5** (e.g., {B, D, E, F, G} or {B, D, E, F, H}).

```
    Algorithm returned: |C| = 8
    Optimal:            |C*| = 5
    Ratio:              8 / 5 = 1.6 ≤ 2  ✓
```

> Note: The algorithm's ratio of 1.6 on this instance is below the worst-case
> bound of 2. In practice, the algorithm often performs better than its
> worst-case guarantee.

### 3.5 A Worst-Case Instance

The 2-approximation bound is **tight**. Consider the **complete bipartite graph
K(n, n)**:

```
    Left:  L = {l₁, l₂, …, lₙ}
    Right: R = {r₁, r₂, …, rₙ}
    Every lᵢ is connected to every rⱼ.

    l₁ ──╲╱── r₁
    l₂ ──╳╳── r₂
    l₃ ──╱╲── r₃
        ...

    OPT:  Either L or R alone is a cover → |OPT| = n.

    Algorithm: If it picks edge (l₁, r₁) first, then (l₂, r₂), etc.,
    it gets matching M = {(l₁,r₁), (l₂,r₂), …, (lₙ,rₙ)},
    returning C = L ∪ R with |C| = 2n.

    Ratio: 2n / n = 2  (exactly matches the bound).
```

---

## 4 — Comparison with the NP-Hard Optimal

### 4.1 Exact Algorithms

Finding the true minimum vertex cover is NP-hard, so exact methods have
exponential worst-case time:

| Method | Time Complexity | Space |
|---|---|---|
| Brute force (try all subsets) | O(2^V · E) | O(V) |
| Branch and bound | O(1.2^V) (practical) | O(V) |
| Fixed-parameter tractable (FPT) | O(1.2738^k · V) where k = |cover| | O(V + E) |
| ILP solver (e.g., Gurobi) | Exponential worst case, fast in practice | Varies |

### 4.2 When to Use What

| Scenario | Recommended Approach |
|---|---|
| |V| < 30 | Exact (brute force or ILP) |
| |V| < 10,000 and solution quality matters | FPT or ILP solver |
| |V| > 10,000 and speed matters | 2-approximation (maximal matching) |
| Need a guaranteed bound for analysis | 2-approximation |

### 4.3 Empirical Performance

In practice, the maximal-matching algorithm often achieves ratios well below 2.
On random Erdős–Rényi graphs G(n, p):

```
    ┌────────────────────────────────────────────────────────┐
    │   Empirical Approximation Ratio on G(100, p)           │
    │                                                        │
    │   Ratio                                                │
    │   2.0 ┤                                                │
    │       │                                                │
    │   1.8 ┤                                                │
    │       │                                                │
    │   1.6 ┤          ×                                     │
    │       │      × ×   ×                                   │
    │   1.4 ┤    ×         × × ×                             │
    │       │  ×                 × ×                          │
    │   1.2 ┤×                       × × ×                   │
    │       │                                                │
    │   1.0 ┤──────────────────────────────── (optimal)      │
    │       └──┬──┬──┬──┬──┬──┬──┬──┬──┬──→ p               │
    │         0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9           │
    │                                                        │
    │   Ratio tends to improve for denser graphs.            │
    └────────────────────────────────────────────────────────┘
```

---

## 5 — Limits of Approximation: The Unique Games Conjecture

### 5.1 Can We Do Better Than 2?

The 2-approximation has been known since the 1970s. A natural question: can we
achieve a (2 − ε)-approximation for some constant ε > 0?

**Current status:** This is **open** and deeply connected to one of the most
important conjectures in computational complexity.

### 5.2 The Unique Games Conjecture (UGC)

**Conjecture (Khot, 2002):** For every ε > 0, there exists a prime p such that
the following problem is NP-hard: given a system of linear equations modulo p
where each equation involves exactly two variables (a "unique game"), determine
whether ≥ (1 − ε) fraction of equations can be satisfied.

### 5.3 UGC Implications for Vertex Cover

**Theorem (Khot & Regev, 2008):** Assuming the Unique Games Conjecture, for
every ε > 0 it is NP-hard to approximate Minimum Vertex Cover within a factor
of (2 − ε).

This means:

```
┌──────────────────────────────────────────────────────────────────┐
│            Vertex Cover Approximation Landscape                  │
│                                                                  │
│   Ratio                                                          │
│    ▲                                                             │
│    │                                                             │
│    │                                                             │
│   2├────── ★ Maximal Matching / LP Rounding                      │
│    │       ↑                                                     │
│    │       UGC says: you CAN'T go below 2 − ε                   │
│    │       ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ (barrier)       │
│    │                                                             │
│   1├────── exact solution (NP-hard to achieve)                   │
│    │                                                             │
│    └──────────────────────────────────────────→                  │
│                                                                  │
│   Without UGC:                                                   │
│   • Best unconditional hardness: ≈ 1.36 (Dinur & Safra, 2005)   │
│   • Gap between 1.36 and 2 remains open                          │
│                                                                  │
│   With UGC:                                                      │
│   • The 2-approximation is OPTIMAL — no poly-time algorithm      │
│     can do better.                                               │
└──────────────────────────────────────────────────────────────────┘
```

### 5.4 What We Know Unconditionally

Without assuming UGC, the best known hardness result is:

**Theorem (Dinur & Safra, 2005):** It is NP-hard to approximate Minimum Vertex
Cover within a factor of 1.3606.

So the true approximation threshold lies somewhere in [1.3606, 2]:

```
    1.0       1.3606                              2.0
    |─────────|═══════════════════════════════════|
    exact     unconditional          matching / LP rounding
              hardness               (our algorithm)

              ╠══════════ open gap ══════════════╣

    UGC would close this gap: threshold = 2.
```

### 5.5 Broader Impact of UGC

The Unique Games Conjecture has far-reaching consequences beyond vertex cover:

| Problem | Best Ratio | UGC-Hardness |
|---|---|---|
| Vertex Cover | 2 | 2 − ε |
| Max-Cut | ≈ 0.878 (GW) | ≈ 0.878 |
| Graph Coloring (3-colorable) | O(n^0.199) | Any constant |
| Sparsest Cut | O(√log n) | Any constant |

If the UGC is true, many of our current best approximation algorithms are
**provably optimal** — a remarkable situation where we know we cannot do better.

### 5.6 Status of the UGC

As of 2025, the UGC remains **unresolved**. Key developments:

- **Evidence for:** Optimal hardness results matching known algorithms for
  Max-Cut, vertex cover, and constraint satisfaction problems.
- **Evidence against:** Subexponential algorithms for certain special cases
  of Unique Games (Arora, Barak, Steurer, 2010).
- **Related results:** The 2-to-2 Games Conjecture (a strengthening) has seen
  progress (Khot, Minzer, Safra, 2018).

---

## 6 — Summary

| Aspect | Detail |
|---|---|
| **Problem** | Minimum Vertex Cover |
| **Complexity** | NP-complete (decision), NP-hard (optimization) |
| **Algorithm** | Maximal matching: add both endpoints of each matched edge |
| **Time** | O(V + E) |
| **Approximation ratio** | 2 |
| **Tightness** | Tight for the algorithm; optimal under UGC |
| **Better algorithms?** | Not known; would refute UGC or require P = NP |

The vertex cover 2-approximation is a textbook example of the power and
limitations of approximation algorithms: it is simple, fast, and provably
good — and likely the best we can ever do in polynomial time.
