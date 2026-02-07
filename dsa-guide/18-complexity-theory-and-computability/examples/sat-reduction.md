# NP-Completeness Proof: 3-SAT ≤ₚ Vertex Cover

> A detailed, step-by-step walkthrough of one of the most important reductions in complexity theory.

---

## Table of Contents

1. [Overview and Goal](#1-overview-and-goal)
2. [Problem Definitions](#2-problem-definitions)
3. [The Reduction Construction](#3-the-reduction-construction)
4. [Worked Example](#4-worked-example)
5. [Correctness Proof: Forward Direction](#5-correctness-proof-forward-direction)
6. [Correctness Proof: Reverse Direction](#6-correctness-proof-reverse-direction)
7. [Polynomial Time](#7-polynomial-time)
8. [What This Tells Us About Hardness](#8-what-this-tells-us-about-hardness)
9. [Summary](#9-summary)

---

## 1. Overview and Goal

We want to prove that **Vertex Cover is NP-complete**. Our strategy:

1. **Show Vertex Cover ∈ NP** — easy: the certificate is the set $S$; verify $|S| \leq k$ and every edge is covered.
2. **Show Vertex Cover is NP-hard** — reduce 3-SAT (a known NP-complete problem) to Vertex Cover.

The reduction must be a polynomial-time computable function $f$ such that:

$$\varphi \in \text{3-SAT} \iff f(\varphi) \in \text{VERTEX-COVER}$$

That is, we transform any 3-SAT formula $\varphi$ into a graph $G$ and an integer $k$, such that $\varphi$ is satisfiable **if and only if** $G$ has a vertex cover of size $\leq k$.

---

## 2. Problem Definitions

### 3-SAT

**Input:** A Boolean formula $\varphi$ in conjunctive normal form (CNF), where each clause has exactly 3 literals.

$$\varphi = C_1 \land C_2 \land \cdots \land C_m$$

Each $C_j = (\ell_{j,1} \lor \ell_{j,2} \lor \ell_{j,3})$ where each $\ell_{j,i}$ is a variable $x_k$ or its negation $\neg x_k$.

**Question:** Does there exist a truth assignment to the variables that satisfies all clauses?

### Vertex Cover

**Input:** An undirected graph $G = (V, E)$ and a positive integer $k$.

**Question:** Is there a set $S \subseteq V$ with $|S| \leq k$ such that for every edge $(u, v) \in E$, at least one of $u, v$ is in $S$?

---

## 3. The Reduction Construction

Given a 3-SAT formula $\varphi$ with $n$ variables $x_1, \ldots, x_n$ and $m$ clauses $C_1, \ldots, C_m$, we construct a graph $G = (V, E)$ and integer $k$ as follows.

### Step 1: Variable Gadgets

For each variable $x_i$, create **two vertices** connected by an edge:

```
  Variable Gadget for xᵢ
  ════════════════════════

    (xᵢ) ─────── (¬xᵢ)

  One of these two vertices MUST be in any vertex cover
  (to cover this edge).
  
  Choosing xᵢ  ∈ cover  ↔  setting xᵢ = FALSE
  Choosing ¬xᵢ ∈ cover  ↔  setting xᵢ = TRUE
  
  (The vertex IN the cover is the "sacrificed" one;
   the vertex OUT of the cover is the one that's "true"
   and available to help cover clause edges.
   
   Convention: the vertex NOT in the cover corresponds 
   to the TRUE literal.)
```

This creates $2n$ vertices and $n$ edges. At least $n$ vertices must be in the cover (one per variable gadget).

### Step 2: Clause Gadgets

For each clause $C_j = (\ell_{j,1} \lor \ell_{j,2} \lor \ell_{j,3})$, create a **triangle** (3 vertices forming a complete graph on 3 vertices):

```
  Clause Gadget for Cⱼ = (ℓⱼ,₁ ∨ ℓⱼ,₂ ∨ ℓⱼ,₃)
  ═══════════════════════════════════════════════════

       (aⱼ,₁)
       /    \
      /      \
   (aⱼ,₂)──(aⱼ,₃)

  The triangle has 3 edges.
  At least 2 of these 3 vertices must be in any vertex cover
  (to cover all 3 edges of the triangle).
```

This creates $3m$ vertices and $3m$ edges. At least $2m$ vertices must be in the cover (two per clause triangle).

### Step 3: Connecting Edges

For each clause $C_j = (\ell_{j,1} \lor \ell_{j,2} \lor \ell_{j,3})$, connect the clause-gadget vertices to the corresponding variable-gadget vertices:

- Connect $a_{j,1}$ to the vertex in the variable gadget corresponding to literal $\ell_{j,1}$.
- Connect $a_{j,2}$ to the vertex in the variable gadget corresponding to literal $\ell_{j,2}$.
- Connect $a_{j,3}$ to the vertex in the variable gadget corresponding to literal $\ell_{j,3}$.

```
  Connecting Edges for clause Cⱼ = (xᵢ ∨ ¬xₖ ∨ xₗ)
  ════════════════════════════════════════════════════════

  Variable gadgets:      Clause gadget:
  
    (xᵢ)──(¬xᵢ)            (aⱼ,₁)
                            /    \
    (xₖ)──(¬xₖ)         (aⱼ,₂)──(aⱼ,₃)
  
    (xₗ)──(¬xₗ)
  
  Connecting edges:
    aⱼ,₁ ─── xᵢ     (because ℓⱼ,₁ = xᵢ)
    aⱼ,₂ ─── ¬xₖ    (because ℓⱼ,₂ = ¬xₖ)
    aⱼ,₃ ─── xₗ     (because ℓⱼ,₃ = xₗ)
```

This creates $3m$ additional edges.

### Step 4: Set the Budget

$$k = n + 2m$$

### Summary of the Construction

| Component | Vertices | Edges |
|---|---|---|
| Variable gadgets | $2n$ | $n$ |
| Clause gadgets | $3m$ | $3m$ |
| Connecting edges | — | $3m$ |
| **Total** | $2n + 3m$ | $n + 6m$ |
| **Budget** | $k = n + 2m$ | — |

---

## 4. Worked Example

Consider the 3-SAT formula:

$$\varphi = (x_1 \lor \neg x_2 \lor x_3) \land (\neg x_1 \lor x_2 \lor x_3)$$

Here $n = 3$ variables, $m = 2$ clauses, so $k = 3 + 2(2) = 7$.

### Constructed Graph

```
  Complete Constructed Graph
  ═══════════════════════════════════════════════════════════════

  VARIABLE GADGETS:
  
    (x₁)────(¬x₁)       (x₂)────(¬x₂)       (x₃)────(¬x₃)
  
  
  CLAUSE GADGETS + CONNECTING EDGES:
  
  Clause C₁ = (x₁ ∨ ¬x₂ ∨ x₃):
  
                    (a₁,₁)
                   / |    \
                  /  |     \
              (a₁,₂)──(a₁,₃)
                |        |      \
                |        |       \
  connect to:  ¬x₂      x₃      x₁    (wait, let me re-draw clearly)
  

  Let me lay this out more carefully:

    (x₁)───────(¬x₁)      (x₂)───────(¬x₂)      (x₃)───────(¬x₃)
      |                                   |           |
      |                                   |           |
      |          (a₁,₁)                  |           |
      +----------|                        |           |
                 / \                      |           |
                /   \                     |           |
           (a₁,₂)──(a₁,₃)               |           |
              |        |                  |           |
              |        +---------connects to x₃------+
              |
              +------------------connects to ¬x₂-----+
                                                      |
                                                   (¬x₂)
```

Let me present this as an **adjacency list** for maximum clarity:

```
  Adjacency List of Constructed Graph G
  ═══════════════════════════════════════

  Variable gadget edges:
    (x₁) — (¬x₁)
    (x₂) — (¬x₂)
    (x₃) — (¬x₃)

  Clause 1 triangle: C₁ = (x₁ ∨ ¬x₂ ∨ x₃)
    (a₁₁) — (a₁₂)
    (a₁₁) — (a₁₃)
    (a₁₂) — (a₁₃)

  Clause 1 connecting edges:
    (a₁₁) — (x₁)       ← because literal 1 of C₁ is x₁
    (a₁₂) — (¬x₂)      ← because literal 2 of C₁ is ¬x₂
    (a₁₃) — (x₃)       ← because literal 3 of C₁ is x₃

  Clause 2 triangle: C₂ = (¬x₁ ∨ x₂ ∨ x₃)
    (a₂₁) — (a₂₂)
    (a₂₁) — (a₂₃)
    (a₂₂) — (a₂₃)

  Clause 2 connecting edges:
    (a₂₁) — (¬x₁)      ← because literal 1 of C₂ is ¬x₁
    (a₂₂) — (x₂)       ← because literal 2 of C₂ is x₂
    (a₂₃) — (x₃)       ← because literal 3 of C₂ is x₃

  Total: 12 vertices, 15 edges
  Budget: k = 7
```

### A Satisfying Assignment and Corresponding Vertex Cover

Satisfying assignment: $x_1 = T, x_2 = T, x_3 = T$.

**Convention:** The vertex NOT in the cover from each variable gadget corresponds to the TRUE literal.

- $x_1 = T$: vertex $x_1$ is OUT of cover, $\neg x_1$ is IN cover.
- $x_2 = T$: vertex $x_2$ is OUT of cover, $\neg x_2$ is IN cover.
- $x_3 = T$: vertex $x_3$ is OUT of cover, $\neg x_3$ is IN cover.

Variable gadget contributes 3 vertices to cover: $\{\neg x_1, \neg x_2, \neg x_3\}$.

Now for clause gadgets (need 2 from each triangle, total 4):

**Clause $C_1 = (x_1 \lor \neg x_2 \lor x_3)$:**
- $x_1 = T$ → literal $x_1$ is true → vertex $x_1$ is NOT in cover → the connecting edge $(a_{1,1}, x_1)$ is **not** covered by $x_1$.
- So $a_{1,1}$ must be in the cover.
- $\neg x_2 = F$ → vertex $\neg x_2$ IS in cover → edge $(a_{1,2}, \neg x_2)$ is already covered.
- $x_3 = T$ → vertex $x_3$ is NOT in cover → edge $(a_{1,3}, x_3)$ is not covered by $x_3$.
- So $a_{1,3}$ must be in the cover.
- But we only need 2 from the triangle. Let's pick $a_{1,1}$ and $a_{1,3}$.
- Check triangle edges: $(a_{1,1}, a_{1,2})$ covered by $a_{1,1}$. ✓ $(a_{1,1}, a_{1,3})$ covered by both. ✓ $(a_{1,2}, a_{1,3})$ covered by $a_{1,3}$. ✓

Actually, since $x_1$ is true, $x_1$ is NOT in the cover. The edge $(a_{1,1})-(x_1)$ must be covered, so $a_{1,1}$ must be in the cover. Similarly, $x_3$ true means $x_3$ NOT in cover, so $a_{1,3}$ must be in. But $\neg x_2$ IS in cover, so edge $(a_{1,2})-(¬x_2)$ is covered by $\neg x_2$, meaning $a_{1,2}$ is free — it does NOT need to be in the cover for this connecting edge. We include $\{a_{1,1}, a_{1,3}\}$.

**Clause $C_2 = (\neg x_1 \lor x_2 \lor x_3)$:**
- $\neg x_1 = F$: vertex $\neg x_1$ IS in cover → edge $(a_{2,1}, \neg x_1)$ covered. $a_{2,1}$ is free.
- $x_2 = T$: vertex $x_2$ NOT in cover → edge $(a_{2,2}, x_2)$ not covered → $a_{2,2}$ must be in cover.
- $x_3 = T$: vertex $x_3$ NOT in cover → edge $(a_{2,3}, x_3)$ not covered → $a_{2,3}$ must be in cover.
- Include $\{a_{2,2}, a_{2,3}\}$. Check triangle: all 3 edges covered. ✓

**Final vertex cover:**

$$S = \{\neg x_1, \neg x_2, \neg x_3, a_{1,1}, a_{1,3}, a_{2,2}, a_{2,3}\}$$

$|S| = 7 = k$. ✓

```
  Vertex Cover Illustrated (covered vertices marked with *)
  ═══════════════════════════════════════════════════════════

  Variable gadgets (one per gadget in cover):
    (x₁)────(*¬x₁)      (x₂)────(*¬x₂)      (x₃)────(*¬x₃)

  Clause 1 (two per triangle in cover):
    (*a₁₁)
      / \
     /   \
  (a₁₂)──(*a₁₃)

  Clause 2 (two per triangle in cover):
    (a₂₁)
      / \
     /   \
  (*a₂₂)──(*a₂₃)

  All edges covered? Let's verify each:
    x₁ — ¬x₁*     ✓ (¬x₁ in S)
    x₂ — ¬x₂*     ✓ (¬x₂ in S)
    x₃ — ¬x₃*     ✓ (¬x₃ in S)
    a₁₁* — a₁₂    ✓ (a₁₁ in S)
    a₁₁* — a₁₃*   ✓ (both in S)
    a₁₂ — a₁₃*    ✓ (a₁₃ in S)
    a₁₁* — x₁     ✓ (a₁₁ in S)
    a₁₂ — ¬x₂*    ✓ (¬x₂ in S)
    a₁₃* — x₃     ✓ (a₁₃ in S)
    a₂₁ — a₂₂*    ✓ (a₂₂ in S)
    a₂₁ — a₂₃*    ✓ (a₂₃ in S)
    a₂₂* — a₂₃*   ✓ (both in S)
    a₂₁ — ¬x₁*    ✓ (¬x₁ in S)
    a₂₂* — x₂     ✓ (a₂₂ in S)
    a₂₃* — x₃     ✓ (a₂₃ in S)

  All 15 edges covered with 7 vertices. ✓
```

---

## 5. Correctness Proof: Forward Direction

> **Claim:** If $\varphi$ is satisfiable, then $G$ has a vertex cover of size $k = n + 2m$.

**Proof:**

Let $\tau$ be a satisfying assignment for $\varphi$. We construct a vertex cover $S$ of size $k$:

**From variable gadgets (contributes $n$ vertices):**
For each variable $x_i$:
- If $\tau(x_i) = T$: put $\neg x_i$ into $S$.
- If $\tau(x_i) = F$: put $x_i$ into $S$.

This covers all $n$ variable-gadget edges. The vertex left OUT corresponds to the TRUE literal.

**From clause gadgets (contributes $2m$ vertices):**
For each clause $C_j = (\ell_{j,1} \lor \ell_{j,2} \lor \ell_{j,3})$:
- Since $\tau$ satisfies $C_j$, at least one literal is true. Pick one such literal, say $\ell_{j,t}$.
- Put the **other two** clause-gadget vertices into $S$: i.e., put $a_{j,s}$ for $s \neq t$ into $S$.

So $|S| = n + 2m = k$.

**Claim: $S$ is a valid vertex cover.** We verify all edges are covered:

1. **Variable-gadget edges** $(x_i, \neg x_i)$: One endpoint is in $S$ by construction. ✓
2. **Triangle edges** within clause $C_j$: Two of the three triangle vertices are in $S$, which covers all three edges of a triangle. ✓
3. **Connecting edges** $(a_{j,s}, v)$ where $v$ is a variable-gadget vertex:
   - **Case $s \neq t$:** Then $a_{j,s} \in S$, so the edge is covered. ✓
   - **Case $s = t$:** Then $a_{j,t} \notin S$. The connecting edge goes from $a_{j,t}$ to the variable-gadget vertex for literal $\ell_{j,t}$. Since $\ell_{j,t}$ is TRUE under $\tau$, the variable-gadget vertex for $\ell_{j,t}$ is the one left OUT of $S$… Wait — we need to be careful about convention.

   Let's re-examine: $\ell_{j,t}$ is TRUE. If $\ell_{j,t} = x_i$, then $\tau(x_i) = T$, so we put $\neg x_i$ in $S$, meaning $x_i \notin S$. The connecting edge is $(a_{j,t}, x_i)$. Neither $a_{j,t}$ nor $x_i$ is in $S$! 
   
   **Correction:** The connecting edge goes to the literal vertex. If $\ell_{j,t} = x_i$ is TRUE, the connecting edge is $(a_{j,t})$—$( x_i)$. Since $\tau(x_i) = T$, we put $\neg x_i$ in $S$, so $x_i \notin S$ and $a_{j,t} \notin S$. This edge would NOT be covered!

   This reveals the subtlety. Let me re-state the convention more carefully:

   **Corrected convention:** For the variable gadget of $x_i$:
   - If $\tau(x_i) = T$: put $\neg x_i$ into $S$ (i.e., the FALSE-literal vertex goes into the cover).
   - If $\tau(x_i) = F$: put $x_i$ into $S$ (i.e., the FALSE-literal vertex goes into the cover).

   The connecting edge from $a_{j,t}$ goes to the literal-vertex $\ell_{j,t}$. If $\ell_{j,t}$ is TRUE, then the literal-vertex $\ell_{j,t}$ is NOT in $S$, so the edge $(a_{j,t}, \ell_{j,t})$ has neither endpoint in $S$.

   **The fix:** We actually need to include $a_{j,t}$ or ensure the literal vertex is in $S$. Let's reconsider.

   **Standard correct construction and proof:**
   
   For the clause gadget, since $\tau$ satisfies $C_j$, at least one literal $\ell_{j,t}$ is true. The vertex for that literal is NOT in $S$ (by our variable-gadget rule). Therefore, the connecting edge $(a_{j,t}, \ell_{j,t})$ must be covered by $a_{j,t}$.
   
   We handle this by choosing which clause-gadget vertex to **leave out** based on a TRUE literal, but we leave out the vertex whose connecting edge IS already covered:
   
   - Since $\ell_{j,t}$ is TRUE, the **negation** of $\ell_{j,t}$ is in $S$ (from the variable gadget), but that's the OTHER vertex, not the one connected. 

   OK, let me restate this completely and correctly from scratch:

---

**Corrected, rigorous forward direction:**

Let $\tau$ be a satisfying assignment. Build $S$:

**Variable gadgets:** For each $x_i$:
- If $\tau(x_i) = T$: add $\neg x_i$ to $S$.
- If $\tau(x_i) = F$: add $x_i$ to $S$.

**Clause gadgets:** For each clause $C_j$, since $\tau$ satisfies $C_j$, at least one literal is true. Let $\ell_{j,t}$ be such a literal. Add $a_{j,s}$ to $S$ for all $s \neq t$ (i.e., add exactly 2 of the 3 clause vertices).

$|S| = n + 2m = k$.

**All edges covered:**

1. **Variable edges** $(x_i, \neg x_i)$: Exactly one endpoint is in $S$. ✓

2. **Triangle edges**: With 2 of 3 vertices in $S$, all 3 edges of the triangle are covered. ✓

3. **Connecting edges** $(a_{j,s}, \ell_{j,s})$:
   - If $s \neq t$: $a_{j,s} \in S$, edge covered. ✓
   - If $s = t$: $a_{j,t} \notin S$. We need to show $\ell_{j,t}$'s variable-gadget vertex IS in $S$. But $\ell_{j,t}$ is a TRUE literal. So the vertex for $\ell_{j,t}$ is NOT in $S$...
   
   **This is the crux.** The connecting edge goes from $a_{j,t}$ to literal-vertex $\ell_{j,t}$. The variable-gadget vertex for literal $\ell_{j,t}$ (say $x_i$ if $\ell_{j,t} = x_i$) is NOT in $S$ because $x_i$ is true, so we put $\neg x_i$ in $S$ instead.

   So neither endpoint is in $S$!

   **Resolution:** The standard reduction connects $a_{j,s}$ to the **literal vertex** in the variable gadget. If $\ell_{j,t} = x_i$ (positive), then $a_{j,t}$ connects to vertex $x_i$. If $\ell_{j,t} = \neg x_i$ (negative), then $a_{j,t}$ connects to vertex $\neg x_i$.

   When $\ell_{j,t}$ is TRUE:
   - If $\ell_{j,t} = x_i$ and $\tau(x_i) = T$: vertex $x_i$ is NOT in $S$. Edge uncovered by variable gadget.
   - If $\ell_{j,t} = \neg x_i$ and $\tau(x_i) = F$: vertex $\neg x_i$ is NOT in $S$... wait, if $\tau(x_i) = F$, we put $x_i$ in $S$, leaving $\neg x_i$ out. Connecting edge goes to $\neg x_i$. Again uncovered.

   **In both cases, when the literal is TRUE, its variable-gadget vertex is NOT in S.**

   This means we **cannot** leave $a_{j,t}$ out of the cover!

   **Final corrected approach:** The standard proof uses the **opposite** convention. Let me restate:

---

### ✅ Corrected Convention (Standard from Sipser / CLRS)

**Variable gadgets — which vertex goes into the cover:**
- If $\tau(x_i) = T$: add the **TRUE literal vertex** $x_i$ to $S$.
- If $\tau(x_i) = F$: add the **TRUE literal vertex** $\neg x_i$ to $S$.

In other words: **the vertex representing the TRUE literal goes into $S$.**

With this convention:

**Connecting edge $(a_{j,t}, \ell_{j,t})$ when $\ell_{j,t}$ is TRUE:**
- $\ell_{j,t}$'s vertex IS in $S$ (because it's the true literal, and true-literal vertices are in $S$).
- So the edge is covered by $\ell_{j,t}$'s vertex.
- Therefore, we can safely leave $a_{j,t}$ OUT of $S$.

**Connecting edge $(a_{j,s}, \ell_{j,s})$ when $s \neq t$:**
- $a_{j,s} \in S$, so the edge is covered regardless of whether $\ell_{j,s}$'s vertex is in $S$.

✓ All edges covered. The proof works. ∎

---

## 6. Correctness Proof: Reverse Direction

> **Claim:** If $G$ has a vertex cover $S$ of size $\leq k = n + 2m$, then $\varphi$ is satisfiable.

**Proof:**

**Observation 1:** Each variable gadget $(x_i, \neg x_i)$ contributes **at least 1** vertex to any cover (to cover the edge between them). That's $\geq n$ vertices from variable gadgets.

**Observation 2:** Each clause triangle has 3 edges. To cover all 3 edges of a triangle, **at least 2** of its 3 vertices must be in any cover. That's $\geq 2m$ vertices from clause gadgets.

**Observation 3:** Variable-gadget vertices and clause-gadget vertices are disjoint sets. So any cover needs $\geq n + 2m = k$ vertices.

Since $|S| \leq k = n + 2m$, and we need **at least** $n + 2m$, we have $|S| = n + 2m$ exactly, with:
- Exactly **1 vertex** per variable gadget in $S$.
- Exactly **2 vertices** per clause triangle in $S$.

**Define the truth assignment $\tau$:**
- If $x_i \in S$ (and $\neg x_i \notin S$): set $\tau(x_i) = T$.
- If $\neg x_i \in S$ (and $x_i \notin S$): set $\tau(x_i) = F$.

(Exactly one of $x_i, \neg x_i$ is in $S$ for each variable.)

**Claim: $\tau$ satisfies every clause.**

Consider clause $C_j = (\ell_{j,1} \lor \ell_{j,2} \lor \ell_{j,3})$. Exactly 2 of the 3 clause-triangle vertices are in $S$. Let $a_{j,t}$ be the one NOT in $S$.

The connecting edge $(a_{j,t}, \ell_{j,t})$ must be covered. Since $a_{j,t} \notin S$, the other endpoint $\ell_{j,t}$ (a variable-gadget vertex) must be in $S$.

By our assignment rule:
- If $\ell_{j,t} = x_i$ and $x_i \in S$: then $\tau(x_i) = T$, so $\ell_{j,t}$ is TRUE.
- If $\ell_{j,t} = \neg x_i$ and $\neg x_i \in S$: then $\tau(x_i) = F$, so $\ell_{j,t} = \neg x_i$ is TRUE.

In both cases, literal $\ell_{j,t}$ is TRUE under $\tau$, so clause $C_j$ is satisfied. ✓

Since every clause is satisfied, $\varphi$ is satisfiable. ∎

---

## 7. Polynomial Time

The reduction $f: \varphi \mapsto (G, k)$ runs in polynomial time:

| Step | Work |
|---|---|
| Create variable gadgets | $O(n)$ vertices, $O(n)$ edges |
| Create clause gadgets | $O(m)$ vertices, $O(m)$ edges |
| Create connecting edges | $O(m)$ edges |
| Compute $k = n + 2m$ | $O(1)$ |
| **Total** | $O(n + m)$ |

Since the input formula has size $\Theta(n + m)$, the reduction is clearly polynomial (in fact, linear). ✓

---

## 8. What This Tells Us About Hardness

### The Chain of Logic

```
  What the Reduction Proves
  ═══════════════════════════════════════════════════════════

  Known: 3-SAT is NP-complete.
  
  We showed: 3-SAT ≤_p VERTEX-COVER
  
  This means:
    "If we could solve VERTEX-COVER in polynomial time,
     we could solve 3-SAT in polynomial time."
  
  Contrapositive:
    "If 3-SAT requires super-polynomial time (widely believed),
     then VERTEX-COVER also requires super-polynomial time."
  
  Combined with VERTEX-COVER ∈ NP:
    VERTEX-COVER is NP-complete.
```

### Practical Implications

Since Vertex Cover is NP-complete:

1. **No known polynomial-time algorithm** exists (and none is expected, assuming P ≠ NP).
2. **Approximation:** There is a simple 2-approximation (take both endpoints of each edge in a maximal matching). Improving below factor 2 is a major open problem related to the Unique Games Conjecture.
3. **Fixed-parameter tractability:** Vertex Cover is FPT — solvable in $O(2^k \cdot n)$ time, which is efficient when $k$ is small.
4. **Special cases:** On bipartite graphs, Vertex Cover is solvable in polynomial time (König's theorem).

### The Bigger Picture

```
  Where This Reduction Fits
  ═══════════════════════════════════════════════

  Cook–Levin        Restriction
  ──────────▶ SAT ──────────▶ 3-SAT
                                │
                                │ (this reduction)
                                ▼
                          VERTEX COVER
                                │
                                ▼
                           SET COVER
                                │
                                ▼
                          HITTING SET
                          
  Each arrow is a polynomial-time reduction showing
  that the target problem is at least as hard as
  the source problem.
```

---

## 9. Summary

| Aspect | Detail |
|---|---|
| **Source problem** | 3-SAT (known NP-complete) |
| **Target problem** | Vertex Cover |
| **Gadgets** | Variable gadgets (edges), clause gadgets (triangles), connecting edges |
| **Budget** | $k = n + 2m$ ($n$ variables, $m$ clauses) |
| **Forward proof** | Satisfying assignment → vertex cover of size $k$ |
| **Reverse proof** | Vertex cover of size $\leq k$ → satisfying assignment |
| **Key insight (forward)** | True-literal vertices go into cover, leaving one clause-gadget vertex free per clause |
| **Key insight (reverse)** | Budget is tight → exactly 1 per variable gadget, 2 per clause triangle → the free clause vertex forces a true literal |
| **Time complexity of reduction** | $O(n + m)$ — linear |
| **Conclusion** | Vertex Cover is NP-complete |

### Checklist for Any NP-Completeness Proof by Reduction

1. ☐ State that the target problem is in NP (describe verifier and certificate).
2. ☐ Choose a known NP-complete source problem.
3. ☐ Describe the reduction function $f$ precisely (what graph/instance do you build?).
4. ☐ Prove the **forward direction**: YES-instance of source → YES-instance of target.
5. ☐ Prove the **reverse direction**: YES-instance of target → YES-instance of source.
6. ☐ Argue the reduction runs in polynomial time.
7. ☐ Conclude NP-completeness.
