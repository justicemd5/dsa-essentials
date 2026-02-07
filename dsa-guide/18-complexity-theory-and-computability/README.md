# Chapter 18 — Complexity Theory and Computability

> _"If P = NP, then the world would be a profoundly different place than we usually assume it to be."_ — Scott Aaronson

Complexity theory asks a deceptively simple question: **how hard is a problem, inherently?** Not "how fast is my algorithm," but "what is the best any algorithm could ever do?" This chapter formalizes that question, introduces the major complexity classes, surveys the landmark NP-completeness results, and ventures into undecidability and the limits of computation itself.

---

## Table of Contents

1. [Turing Machines](#1-turing-machines)
2. [Complexity Classes](#2-complexity-classes)
3. [Polynomial-Time Reductions](#3-polynomial-time-reductions)
4. [Classic NP-Complete Problems](#4-classic-np-complete-problems)
5. [The Cook–Levin Theorem](#5-the-cooklevin-theorem)
6. [Decidability and Undecidability](#6-decidability-and-undecidability)
7. [Beyond NP](#7-beyond-np)
8. [The P vs NP Question](#8-the-p-vs-np-question)
9. [Summary and Key Takeaways](#9-summary-and-key-takeaways)
10. [References](#10-references)

---

## 1. Turing Machines

### 1.1 Informal Definition

A **Turing machine** (TM) is the standard formal model of computation. It consists of:

- An **infinite tape** divided into cells, each holding a symbol from a finite alphabet Γ.
- A **head** that reads and writes symbols and moves left or right, one cell at a time.
- A **finite state control** — a finite set of states Q with a designated start state q₀ and accept/reject states.
- A **transition function** δ : Q × Γ → Q × Γ × {L, R} that dictates behaviour.

```
  Turing Machine Structure
  ════════════════════════════════════════════════════════════════

   Tape (infinite in both directions)
  ┌───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┐
  │ … │ B │ 1 │ 0 │ 1 │ 1 │ 0 │ 0 │ 1 │ B │ B │ B │ B │ … │
  └───┴───┴───┴─▲─┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┘
                │
            ┌───┴───┐
            │ Head  │       ← reads/writes, moves L or R
            └───┬───┘
                │
       ┌────────┴────────┐
       │  Finite Control  │
       │                  │
       │  State: q₃      │
       │  δ(q₃, 0) =     │
       │    (q₅, 1, R)   │
       │                  │
       │  States: {q₀,    │
       │   q₁, q₂, …,    │
       │   q_accept,      │
       │   q_reject}      │
       └──────────────────┘
```

### 1.2 Formal Definition

A (deterministic) Turing machine is a 7-tuple:

$$M = (Q,\; \Sigma,\; \Gamma,\; \delta,\; q_0,\; q_{\text{accept}},\; q_{\text{reject}})$$

| Component | Meaning |
|---|---|
| $Q$ | Finite set of states |
| $\Sigma$ | Input alphabet ($\Sigma \subseteq \Gamma$, blank symbol $B \notin \Sigma$) |
| $\Gamma$ | Tape alphabet ($\Sigma \subset \Gamma$, $B \in \Gamma$) |
| $\delta$ | Transition function $Q \times \Gamma \to Q \times \Gamma \times \{L, R\}$ |
| $q_0$ | Start state |
| $q_{\text{accept}}$ | Accept state (halts and accepts) |
| $q_{\text{reject}}$ | Reject state (halts and rejects) |

A **nondeterministic Turing machine** (NTM) generalises δ so that from any configuration, multiple transitions are possible:

$$\delta : Q \times \Gamma \to \mathcal{P}(Q \times \Gamma \times \{L, R\})$$

The NTM **accepts** if *any* branch of computation reaches $q_{\text{accept}}$.

### 1.3 The Church–Turing Thesis

> **Church–Turing Thesis:** Every function that is "effectively computable" (in the intuitive sense) is computable by a Turing machine.

This is not a theorem — it is a thesis (a well-supported hypothesis). It has held for every proposed model of computation: lambda calculus, recursive functions, register machines, cellular automata, and modern programming languages all compute exactly the same class of functions.

**Implications:**
- If you can write a program to solve a problem, a Turing machine can solve it too.
- If a Turing machine *cannot* solve a problem, then *no* algorithm can.

---

## 2. Complexity Classes

We measure the resources (time, space) a Turing machine uses as a function of input size $n = |x|$.

### 2.1 The Class P

$$\mathbf{P} = \bigcup_{k \geq 0} \text{DTIME}(n^k)$$

**P** is the class of decision problems solvable by a **deterministic** Turing machine in **polynomial time**.

**Intuition:** P captures what we consider "efficiently solvable."

**Examples in P:**
- Sorting ($O(n \log n)$)
- Shortest path in a graph (Dijkstra: $O((V+E)\log V)$)
- Primality testing (AKS: $O(n^{6})$ where $n$ is the number of digits)
- 2-SAT ($O(n)$ via implication graphs)
- Maximum matching in bipartite graphs ($O(V \cdot E)$)

### 2.2 The Class NP

$$\mathbf{NP} = \bigcup_{k \geq 0} \text{NTIME}(n^k)$$

**NP** is the class of decision problems solvable by a **nondeterministic** Turing machine in polynomial time.

**Equivalent (verifier) definition:** A language $L \in \mathbf{NP}$ if and only if there exists a polynomial-time deterministic TM $V$ (the **verifier**) and a polynomial $p$ such that:

$$x \in L \iff \exists\; c \in \{0,1\}^{p(|x|)} \text{ such that } V(x, c) = 1$$

Here $c$ is the **certificate** (or **witness**). The verifier checks the certificate in polynomial time.

**Key insight:** NP problems may be hard to *solve*, but a proposed solution can be *verified* quickly.

**Examples in NP:**
- Boolean satisfiability (SAT)
- Graph coloring
- Hamiltonian path
- Subset sum
- Travelling salesman (decision version)
- Integer factoring (also believed to be in co-NP)

### 2.3 The Class co-NP

$$\mathbf{co\text{-}NP} = \{ L \mid \bar{L} \in \mathbf{NP} \}$$

A language is in co-NP if its **complement** is in NP. Equivalently, "no" answers have short, efficiently verifiable proofs.

**Examples in co-NP:**
- TAUTOLOGY (is a Boolean formula always true?) — complement of SAT
- PRIMES (now known to be in P as well, via AKS)

**Relationship:** $\mathbf{P} \subseteq \mathbf{NP} \cap \mathbf{co\text{-}NP}$. Whether the inclusion is strict is open.

### 2.4 NP-Hard and NP-Complete

**NP-hard:** A problem $H$ is NP-hard if every problem in NP can be reduced to $H$ in polynomial time:

$$\forall\; L \in \mathbf{NP}: L \leq_p H$$

NP-hard problems are **at least as hard as the hardest problems in NP.** They need not be in NP themselves.

**NP-complete:** A problem is NP-complete if it is:
1. In NP, **and**
2. NP-hard.

$$\mathbf{NPC} = \mathbf{NP} \cap \mathbf{NP\text{-}hard}$$

NP-complete problems sit at the boundary — they are the **hardest problems in NP**.

### 2.5 Complexity Class Hierarchy — Venn Diagram

```
  Assumed Complexity Class Relationships (P ≠ NP)
  ══════════════════════════════════════════════════════════════

  ┌─────────────────────────────────────────────────────────────┐
  │                        NP-hard                              │
  │                                                             │
  │   ┌──────────────────────────────────────────────────┐      │
  │   │                     NP                           │      │
  │   │                                                  │      │
  │   │         ┌──────────────────────┐                 │      │
  │   │         │    NP-complete       │                 │      │
  │   │         │                      │                 │      │
  │   │         │  SAT, 3-SAT,        │                 │      │
  │   │         │  Vertex Cover,      │                 │      │
  │   │         │  Clique, TSP(d),    │  NP-intermediate│      │
  │   │         │  Subset Sum,        │  (if P ≠ NP):  │      │
  │   │         │  Ham. Path,         │  Factoring?     │      │
  │   │         │  Graph Coloring     │  Graph Iso.?    │      │
  │   │         └──────────────────────┘                 │      │
  │   │                                                  │      │
  │   │         ┌──────────────────────┐                 │      │
  │   │         │         P            │                 │      │
  │   │         │                      │                 │      │
  │   │         │  Sorting, Shortest   │                 │      │
  │   │         │  Path, 2-SAT,       │                 │      │
  │   │         │  MST, Matching,     │                 │      │
  │   │         │  Primality          │                 │      │
  │   │         └──────────────────────┘                 │      │
  │   └──────────────────────────────────────────────────┘      │
  │                                                             │
  │   (Problems outside NP but NP-hard:)                        │
  │     Halting Problem, QBF (PSPACE-complete),                 │
  │     Generalized Chess (EXPTIME-complete)                    │
  └─────────────────────────────────────────────────────────────┘
```

> **Note:** By Ladner's theorem (1975), if P ≠ NP, there exist problems in NP that are neither in P nor NP-complete. These are called **NP-intermediate** problems. Integer factoring and graph isomorphism are conjectured to be in this class.

---

## 3. Polynomial-Time Reductions

### 3.1 Karp Reductions (Many-One Reductions)

A **Karp reduction** (polynomial-time many-one reduction) from language $A$ to language $B$ is a polynomial-time computable function $f$ such that:

$$x \in A \iff f(x) \in B$$

We write $A \leq_p B$ ("$A$ reduces to $B$").

```
  Karp Reduction: A ≤_p B
  ═══════════════════════════════════════════════

   Instance of A          Instance of B
  ┌──────────────┐       ┌──────────────┐
  │     x        │──f──▶ │    f(x)      │
  └──────┬───────┘       └──────┬───────┘
         │                      │
    x ∈ A  ⟺              f(x) ∈ B
         │                      │
    x ∉ A  ⟺              f(x) ∉ B

  Requirements:
    1. f is computable in polynomial time
    2. x ∈ A  if and only if  f(x) ∈ B
```

### 3.2 What Reductions Prove

| Statement | What it means |
|---|---|
| $A \leq_p B$ | "$A$ is no harder than $B$" — if we can solve $B$ in poly-time, we can solve $A$ in poly-time |
| $B$ is NP-hard | Every $L \in \text{NP}$ satisfies $L \leq_p B$ |
| $B$ is NP-complete | $B \in \text{NP}$ and $B$ is NP-hard |

**Transitivity:** If $A \leq_p B$ and $B \leq_p C$, then $A \leq_p C$.

**To show a new problem $X$ is NP-complete:**
1. Show $X \in \text{NP}$ (exhibit a polynomial-time verifier).
2. Pick a known NP-complete problem $Y$.
3. Show $Y \leq_p X$ (reduce FROM the known hard problem TO the new one).

### 3.3 Classic Reduction Chain

The NP-completeness of most problems is established through a chain of reductions originating from SAT (via the Cook–Levin theorem):

```
  Reduction Chain (arrows show ≤_p direction)
  ══════════════════════════════════════════════════════════════

                     Cook–Levin Theorem
                            │
                            ▼
                      ┌──────────┐
                      │   SAT    │
                      └────┬─────┘
                           │
                           ▼
                      ┌──────────┐
                      │  3-SAT   │
                      └────┬─────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────────┐
        │  CLIQUE  │ │ IND. SET │ │ 3-COLORING   │
        └────┬─────┘ └────┬─────┘ └──────────────┘
             │            │
             ▼            ▼
       ┌───────────┐ ┌───────────┐
       │  VERTEX   │ │  SUBSET   │
       │  COVER    │ │   SUM     │
       └─────┬─────┘ └─────┬─────┘
             │              │
             ▼              ▼
       ┌───────────┐ ┌───────────┐
       │  SET      │ │ KNAPSACK  │
       │  COVER    │ │ (decision)│
       └───────────┘ └─────┬─────┘
                           │
                           ▼
                     ┌───────────┐
                     │  PARTITION │
                     └───────────┘

  Side branches:
    3-SAT ──▶ HAMILTONIAN PATH ──▶ HAMILTONIAN CYCLE ──▶ TSP (decision)
    3-SAT ──▶ EXACT COVER ──▶ SUBSET SUM
```

---

## 4. Classic NP-Complete Problems

### 4.1 SAT (Boolean Satisfiability)

**Input:** A Boolean formula φ over variables $x_1, x_2, \ldots, x_n$.

**Question:** Is there an assignment of truth values to the variables that makes φ evaluate to TRUE?

**Significance:** The *first* problem proven NP-complete (Cook–Levin theorem, 1971).

**Example:**
$$\varphi = (x_1 \lor \neg x_2) \land (\neg x_1 \lor x_3) \land (x_2 \lor x_3)$$

Setting $x_1 = T, x_2 = T, x_3 = T$ satisfies all clauses. ✓

### 4.2 3-SAT

**Input:** A Boolean formula in **conjunctive normal form** (CNF) where every clause has **exactly 3 literals**.

**Question:** Is there a satisfying assignment?

**Why it matters:** 3-SAT is NP-complete, yet 2-SAT is in P. The jump from 2 to 3 literals per clause crosses the P/NP-complete boundary.

**Reduction from SAT:** Any clause with $k > 3$ literals can be split into multiple 3-literal clauses by introducing auxiliary variables. Clauses with fewer than 3 literals can be padded.

### 4.3 Vertex Cover

**Input:** An undirected graph $G = (V, E)$ and an integer $k$.

**Question:** Is there a subset $S \subseteq V$ with $|S| \leq k$ such that every edge in $E$ has at least one endpoint in $S$?

**Example:**
```
  Graph:              Vertex Cover of size 2: {B, D}
    A───B               A───[B]
    |   |               |    |
    C───D               C──[D]

  Every edge is "covered" by B or D:
    A-B: B ∈ S ✓    A-C: neither? Wait — 
    
  Better example with size 2:
    A───B               [A]──B
    │ ╲ │                │ ╲  │
    C───D               C──[D]
    
  Edges: A-B, A-C, A-D, B-D, C-D
  Cover {A, D}: A-B✓ A-C✓ A-D✓ B-D✓ C-D✓  ✓
```

### 4.4 Clique

**Input:** An undirected graph $G = (V, E)$ and an integer $k$.

**Question:** Does $G$ contain a **complete subgraph** (clique) of size $k$?

**Relationship to Vertex Cover:** In the complement graph $\bar{G}$, a clique of size $k$ in $G$ corresponds to an independent set of size $k$ in $\bar{G}$, and an independent set of size $|V| - k$ in $G$ corresponds to a vertex cover of size $k$.

### 4.5 Subset Sum

**Input:** A set of positive integers $S = \{s_1, s_2, \ldots, s_n\}$ and a target $t$.

**Question:** Is there a subset $S' \subseteq S$ such that $\sum_{s \in S'} s = t$?

**Example:** $S = \{3, 7, 1, 8, 4\}$, $t = 11$. Answer: Yes — $\{3, 8\} \to 3 + 8 = 11$. ✓

**Note:** The pseudo-polynomial dynamic programming algorithm runs in $O(nt)$, which is exponential in the *size* of the input (since $t$ can be exponentially large relative to the number of bits needed to write it).

### 4.6 Hamiltonian Path / Cycle

**Input:** A graph $G = (V, E)$.

**Question:** Is there a path (cycle) that visits every vertex exactly once?

**Contrast with Euler:** An **Eulerian** path visits every *edge* once — decidable in polynomial time. A **Hamiltonian** path visits every *vertex* once — NP-complete. The subtle difference highlights how problem structure affects complexity.

### 4.7 Travelling Salesman Problem (TSP) — Decision Version

**Input:** A complete weighted graph and a budget $B$.

**Question:** Is there a tour (Hamiltonian cycle) of total weight $\leq B$?

**Relationship:** Hamiltonian Cycle $\leq_p$ TSP (set all weights to 1, budget $B = |V|$).

---

## 5. The Cook–Levin Theorem

### 5.1 Statement

> **Theorem (Cook 1971, Levin 1973):** SAT is NP-complete.

This was the **foundational** result. Before Cook–Levin, we had no known NP-complete problem. After it, every subsequent NP-completeness proof could reduce from SAT (or a problem already shown NP-complete).

### 5.2 Proof Sketch

**Part 1: SAT ∈ NP.**
Given a formula φ and a truth assignment (the certificate), we can evaluate φ in polynomial time. ✓

**Part 2: SAT is NP-hard.** We must show that for every $L \in \text{NP}$, $L \leq_p \text{SAT}$.

Let $L \in \text{NP}$. Then there is an NTM $M$ that decides $L$ in time $p(n)$ for some polynomial $p$.

**Key idea:** Encode the entire computation of $M$ on input $x$ as a Boolean formula $\varphi_x$ such that:

$$M \text{ accepts } x \iff \varphi_x \text{ is satisfiable}$$

**Construction:** Create Boolean variables representing the computation tableau — a $p(n) \times p(n)$ grid where:

```
  Computation Tableau
  ═══════════════════════════════════════════

  Each row = one step of computation
  Each cell = (state, tape-symbol) or just tape-symbol

  Time ↓    Tape position →
        ┌─────┬─────┬─────┬─────┬─────┬─────┐
  t = 0 │q₀,x₁│ x₂  │ x₃  │ ··· │ xₙ  │  B  │  ← initial config
        ├─────┼─────┼─────┼─────┼─────┼─────┤
  t = 1 │     │     │     │     │     │     │  ← after 1 step
        ├─────┼─────┼─────┼─────┼─────┼─────┤
  t = 2 │     │     │     │     │     │     │
        ├─────┼─────┼─────┼─────┼─────┼─────┤
   ···  │     │     │     │     │     │     │
        ├─────┼─────┼─────┼─────┼─────┼─────┤
t=p(n)  │     │     │ q_a │     │     │     │  ← accepting config
        └─────┴─────┴─────┴─────┴─────┴─────┘
```

**Variables:** For each cell $(i, j)$ in the tableau and each possible symbol/state $s$, create a Boolean variable $x_{i,j,s}$ that is true iff cell $(i,j)$ contains $s$.

**Clauses enforce:**
1. **Cell consistency:** Each cell contains exactly one symbol.
2. **Start configuration:** Row 0 encodes $q_0$ and input $x$.
3. **Accept condition:** Some cell in the last row contains $q_{\text{accept}}$.
4. **Valid transitions:** Each "window" of cells (2×3 block) is consistent with δ.

The formula $\varphi_x$ has $O(p(n)^2)$ variables and $O(p(n)^2)$ clauses — polynomial in $n$.

$$x \in L \iff M \text{ accepts } x \iff \varphi_x \in \text{SAT}$$

The function $x \mapsto \varphi_x$ is computable in polynomial time. ∎

### 5.3 Significance

- Provides the **first** NP-complete problem.
- Every subsequent NP-completeness proof reduces from SAT (or a descendant).
- Shows a deep connection between **logic** and **computation**.

---

## 6. Decidability and Undecidability

### 6.1 Decidable vs. Undecidable Languages

| Term | Meaning |
|---|---|
| **Decidable** (recursive) | A TM exists that always halts (accepts or rejects) for every input |
| **Recognizable** (recursively enumerable) | A TM exists that accepts every string in the language (but may loop on strings not in the language) |
| **Undecidable** | No TM decides the language |
| **Unrecognizable** | No TM even recognizes (semi-decides) the language |

```
  Language Hierarchy
  ═══════════════════════════════════════════

  ┌──────────────────────────────────────────┐
  │           All Languages                  │
  │  (uncountably many — most are here)      │
  │                                          │
  │   ┌──────────────────────────────────┐   │
  │   │  Recognizable (r.e.) Languages   │   │
  │   │                                  │   │
  │   │   ┌──────────────────────────┐   │   │
  │   │   │  Decidable (recursive)   │   │   │
  │   │   │  Languages               │   │   │
  │   │   │                          │   │   │
  │   │   │  e.g., every problem     │   │   │
  │   │   │  in P, NP, PSPACE,       │   │   │
  │   │   │  EXPTIME, etc.           │   │   │
  │   │   └──────────────────────────┘   │   │
  │   │                                  │   │
  │   │  e.g., HALT (the halting         │   │
  │   │  problem) — recognizable but     │   │
  │   │  not decidable                   │   │
  │   └──────────────────────────────────┘   │
  │                                          │
  │  e.g., complement of HALT —              │
  │  not even recognizable                   │
  └──────────────────────────────────────────┘
```

### 6.2 The Halting Problem

**HALT** = { ⟨M, w⟩ : TM $M$ halts on input $w$ }

> **Theorem (Turing, 1936):** The halting problem is undecidable.

**Proof (by diagonalization/contradiction):**

Assume for contradiction that a TM $H$ decides HALT:

$$H(\langle M, w \rangle) = \begin{cases} \text{accept} & \text{if } M \text{ halts on } w \\ \text{reject} & \text{if } M \text{ loops on } w \end{cases}$$

Construct a new TM $D$:

```
  D(⟨M⟩):
    1. Run H(⟨M, ⟨M⟩⟩)        // Does M halt on its own description?
    2. If H accepts: loop forever
    3. If H rejects: accept
```

Now ask: what does $D(\langle D \rangle)$ do?

- If $D$ halts on $\langle D \rangle$: $H$ accepts → $D$ loops. **Contradiction.**
- If $D$ loops on $\langle D \rangle$: $H$ rejects → $D$ accepts (halts). **Contradiction.**

Both cases lead to contradiction, so $H$ cannot exist. ∎

### 6.3 Reduction from the Halting Problem

To show another problem is undecidable, reduce HALT to it.

**Example — undecidability of the "does this TM accept the empty string?" problem:**

Define $E_{\text{TM}}$ = { ⟨M⟩ : $M$ accepts ε }.

**Reduction:** Given ⟨M, w⟩, construct TM $M'$:
```
M'(x):
  1. Ignore x
  2. Simulate M on w
  3. If M accepts w, accept
```

Then: $M$ halts and accepts $w$ $\iff$ $M'$ accepts $\varepsilon$ $\iff$ $\langle M' \rangle \in E_{\text{TM}}$.

If we could decide $E_{\text{TM}}$, we could decide (a variant of) HALT. Contradiction. ∎

### 6.4 Rice's Theorem

> **Theorem (Rice, 1953):** Every **non-trivial** property of the language recognized by a Turing machine is undecidable.

A property is "non-trivial" if some TMs have it and some don't. Examples of undecidable questions about TMs:
- Does $M$ accept any string at all?
- Does $M$ accept a finite number of strings?
- Is $L(M) = \Sigma^*$?
- Is $L(M)$ regular?
- Is $L(M)$ context-free?

---

## 7. Beyond NP

### 7.1 The Bigger Picture

```
  Complexity Class Containment (known and conjectured)
  ═══════════════════════════════════════════════════════════════

   ┌─────────────────────────────────────────────────────────┐
   │                       EXPTIME                           │
   │                                                         │
   │    ┌─────────────────────────────────────────────────┐  │
   │    │                   PSPACE                        │  │
   │    │                                                 │  │
   │    │    ┌───────────────────────────────────────┐    │  │
   │    │    │           Polynomial Hierarchy        │    │  │
   │    │    │                                       │    │  │
   │    │    │    Σ₃ᵖ ⊇ Σ₂ᵖ ⊇ NP = Σ₁ᵖ            │    │  │
   │    │    │    Π₃ᵖ ⊇ Π₂ᵖ ⊇ co-NP = Π₁ᵖ         │    │  │
   │    │    │                                       │    │  │
   │    │    │         ┌─────────┐                   │    │  │
   │    │    │         │    P    │                   │    │  │
   │    │    │         └─────────┘                   │    │  │
   │    │    └───────────────────────────────────────┘    │  │
   │    │                                                 │  │
   │    └─────────────────────────────────────────────────┘  │
   │                                                         │
   └─────────────────────────────────────────────────────────┘

   Known: P ⊆ NP ⊆ PSPACE ⊆ EXPTIME
   Known: P ⊊ EXPTIME  (strict, by the time hierarchy theorem)
   Unknown: Whether any of P ⊆ NP ⊆ PSPACE are strict
```

### 7.2 PSPACE

$$\mathbf{PSPACE} = \bigcup_{k \geq 0} \text{DSPACE}(n^k)$$

Problems solvable using polynomial *space* (but potentially exponential time).

**PSPACE-complete problems:**
- **QBF** (Quantified Boolean Formula): Given $\forall x_1 \exists x_2 \forall x_3 \ldots \varphi$, is this true?
- **Generalized geography**
- **Certain two-player games** (generalized Hex, Go on $n \times n$ board)

**Key result:** $\text{PSPACE} = \text{NPSPACE}$ (Savitch's theorem: nondeterministic space can be simulated deterministically with only a quadratic blowup in space).

### 7.3 EXPTIME

$$\mathbf{EXPTIME} = \bigcup_{k \geq 0} \text{DTIME}(2^{n^k})$$

Problems solvable in exponential time.

**EXPTIME-complete problems:**
- Generalized chess (is there a winning strategy on an $n \times n$ board?)
- Generalized checkers
- Certain scheduling problems

**Key result:** $\mathbf{P} \subsetneq \mathbf{EXPTIME}$ — this is one of the few **proven** strict separations (via the time hierarchy theorem).

### 7.4 BPP (Bounded-Error Probabilistic Polynomial Time)

$$\mathbf{BPP} = \text{problems solvable by a probabilistic TM in polynomial time with error} \leq 1/3$$

The TM can flip random coins; it must give the correct answer with probability $\geq 2/3$.

**Key facts:**
- $\mathbf{P} \subseteq \mathbf{BPP} \subseteq \mathbf{PSPACE}$
- It is conjectured that $\mathbf{P} = \mathbf{BPP}$ (randomness doesn't truly help, given good enough pseudorandom generators).
- Primality testing was in BPP (Miller–Rabin) before it was shown to be in P (AKS, 2002).

### 7.5 #P (Sharp-P / Counting Complexity)

**#P** is the class of **counting** problems associated with NP decision problems.

While NP asks "does a solution exist?", **#P** asks "**how many** solutions exist?"

**Examples:**
- **#SAT:** How many satisfying assignments does a formula have?
- **Counting perfect matchings** in a bipartite graph (equals the permanent of the adjacency matrix)

**Key result (Toda's theorem):** $\mathbf{PH} \subseteq \mathbf{P}^{\#\mathbf{P}}$ — a single call to a #P oracle is enough to solve the entire polynomial hierarchy. This shows #P is extraordinarily powerful.

**Valiant's theorem:** Computing the permanent of a 0/1 matrix is #P-complete, even though the corresponding decision problem (does a perfect matching exist?) is in P.

---

## 8. The P vs NP Question

### 8.1 The Question

> **Does P = NP?**

Equivalently: if solutions to a problem can be *verified* in polynomial time, can they always be *found* in polynomial time?

This is one of the seven **Millennium Prize Problems** (Clay Mathematics Institute, $1,000,000 prize).

### 8.2 Consequences of P = NP

If P = NP, then:
- Every NP-complete problem has a polynomial-time algorithm.
- Most public-key cryptography breaks (RSA, Diffie–Hellman, elliptic curves).
- Optimization, scheduling, protein folding, and drug design become "easy."
- Mathematical proof discovery becomes automatable (finding proofs is in NP).
- Machine learning and AI could find optimal models efficiently.

### 8.3 Consequences of P ≠ NP

If P ≠ NP (the majority belief), then:
- NP-complete problems are inherently intractable — no polynomial-time algorithm exists.
- Cryptography has a firm theoretical foundation.
- We must rely on approximation algorithms, heuristics, and special-case solvers.
- By Ladner's theorem, NP-intermediate problems exist.

### 8.4 Current State of Knowledge

| What we know | What we don't know |
|---|---|
| P ⊆ NP ⊆ PSPACE ⊆ EXPTIME | Whether P = NP |
| P ⊊ EXPTIME (strict) | Whether NP = co-NP |
| NP-complete problems exist | Whether NP = PSPACE |
| If any NPC problem is in P, then P = NP | A single super-polynomial lower bound for any NP problem on a general TM |
| Relativization barrier (Baker–Gill–Solovay, 1975) | — |
| Natural proofs barrier (Razborov–Rudich, 1997) | — |
| Algebrization barrier (Aaronson–Wigderson, 2009) | — |

### 8.5 Why Is It So Hard to Prove?

Three **barriers** explain why standard proof techniques fail:

1. **Relativization (1975):** There exist oracles $A$ and $B$ such that $\text{P}^A = \text{NP}^A$ and $\text{P}^B \neq \text{NP}^B$. Any proof technique that "relativizes" (works regardless of oracles) cannot resolve P vs NP.

2. **Natural Proofs (1997):** If one-way functions exist, then "natural" combinatorial proof techniques cannot prove circuit lower bounds strong enough to separate P from NP.

3. **Algebrization (2009):** Extends the relativization barrier to algebraic techniques. Even proofs using algebraic tricks (like the IP = PSPACE proof) cannot resolve P vs NP in their current form.

A valid proof must circumvent **all three** barriers simultaneously.

---

## 9. Summary and Key Takeaways

| Concept | Key Idea |
|---|---|
| **Turing Machine** | Universal model of computation; basis for defining decidability and complexity |
| **P** | Efficiently solvable problems (polynomial time) |
| **NP** | Efficiently *verifiable* problems (polynomial-time verifier with certificate) |
| **NP-complete** | Hardest problems in NP; NP-hard ∩ NP |
| **NP-hard** | At least as hard as everything in NP (may not be in NP) |
| **Karp reduction** | Poly-time transformation preserving yes/no; used to prove NP-completeness |
| **Cook–Levin** | SAT is NP-complete (the foundational result) |
| **Halting problem** | Undecidable — no algorithm can determine if an arbitrary TM halts |
| **Rice's theorem** | All non-trivial semantic properties of TMs are undecidable |
| **PSPACE** | Polynomial space; contains NP; QBF is complete for it |
| **EXPTIME** | Exponential time; strictly contains P |
| **BPP** | Randomized polynomial time; conjectured equal to P |
| **#P** | Counting solutions; extraordinarily powerful (Toda's theorem) |
| **P vs NP** | The greatest open question in computer science |

### Practical Implications for Algorithm Design

When you encounter a new problem:

1. **Try to find a polynomial-time algorithm.** (It might be in P.)
2. **If stuck, try to prove it NP-hard** by reducing a known NP-complete problem to it.
3. **If NP-hard, consider:**
   - Approximation algorithms (Chapter 17)
   - Heuristics (simulated annealing, genetic algorithms)
   - Fixed-parameter tractable (FPT) algorithms
   - Special-case restrictions (e.g., the problem on trees might be in P)
   - Randomized algorithms

---

## 10. References

- Sipser, M. *Introduction to the Theory of Computation*, 3rd ed. (Cengage, 2013).
- Arora, S. & Barak, B. *Computational Complexity: A Modern Approach* (Cambridge, 2009).
- Cormen, T. H. et al. *Introduction to Algorithms* (CLRS), 4th ed. (MIT Press, 2022), Chapters 34–35.
- Garey, M. R. & Johnson, D. S. *Computers and Intractability: A Guide to the Theory of NP-Completeness* (Freeman, 1979).
- Cook, S. A. "The complexity of theorem-proving procedures." *STOC*, 1971.
- Karp, R. M. "Reducibility among combinatorial problems." In *Complexity of Computer Computations*, 1972.
- Turing, A. M. "On computable numbers, with an application to the Entscheidungsproblem." *Proc. London Math. Soc.*, 1936.

---

**Next steps:** See [examples/sat-reduction.md](examples/sat-reduction.md) for a detailed NP-completeness proof walkthrough, and [examples/complexity-classes-overview.md](examples/complexity-classes-overview.md) for a visual reference of complexity classes.
