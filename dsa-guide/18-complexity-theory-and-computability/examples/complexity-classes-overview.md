# Complexity Classes — Visual Reference and Overview

> A comprehensive visual guide to computational complexity classes, their relationships, example problems, and the chain of classic NP-completeness reductions.

---

## Table of Contents

1. [The Verifier Framework: What "In NP" Really Means](#1-the-verifier-framework)
2. [NP-Hard vs NP-Complete — Precise Definitions](#2-np-hard-vs-np-complete)
3. [Complexity Class Map](#3-complexity-class-map)
4. [Class-by-Class Reference](#4-class-by-class-reference)
5. [Mermaid Diagrams](#5-mermaid-diagrams)
6. [The Chain of Classic Reductions](#6-the-chain-of-classic-reductions)
7. [Decision vs Optimization vs Counting](#7-decision-vs-optimization-vs-counting)
8. [Quick Reference Table](#8-quick-reference-table)

---

## 1. The Verifier Framework

### What Does "In NP" Actually Mean?

A decision problem $L$ is **in NP** if there exists:
1. A **polynomial** $p(n)$, and
2. A **polynomial-time** deterministic Turing machine $V$ (the **verifier**),

such that for every input $x$:

$$x \in L \iff \exists\; c \in \{0,1\}^{p(|x|)} \text{ such that } V(x, c) = \text{accept}$$

The string $c$ is called a **certificate** (or **witness** or **proof**).

```
  The Verifier Model
  ═══════════════════════════════════════════════════════

                  ┌───────────────────────┐
   Input x ──────▶│                       │
                  │  Verifier V           │──▶ ACCEPT or REJECT
   Certificate ──▶│  (runs in poly time)  │
   c              │                       │
                  └───────────────────────┘

  x ∈ L  ⟺  there EXISTS a certificate c that makes V accept
  x ∉ L  ⟺  for ALL certificates c, V rejects
```

### Concrete Examples

| Problem | Input $x$ | Certificate $c$ | Verification |
|---|---|---|---|
| **SAT** | Boolean formula $\varphi$ | Truth assignment $\tau$ | Evaluate $\varphi$ under $\tau$: $O(|\varphi|)$ |
| **CLIQUE** | Graph $G$, integer $k$ | Set $S$ of $k$ vertices | Check all $\binom{k}{2}$ pairs are edges: $O(k^2)$ |
| **HAMPATH** | Graph $G$, vertices $s, t$ | Sequence of vertices | Check it's a valid path visiting all vertices: $O(V)$ |
| **SUBSET-SUM** | Set $S$, target $t$ | Subset $S'$ | Sum elements of $S'$, compare to $t$: $O(|S|)$ |
| **COMPOSITE** | Integer $n$ | Factor $d$ with $1 < d < n$ | Check $d \mid n$: $O(\log^2 n)$ |

### What "In NP" Does NOT Mean

Common misconceptions:

| ❌ Misconception | ✅ Reality |
|---|---|
| "NP means Not Polynomial" | NP means Nondeterministic Polynomial |
| "NP problems can't be solved efficiently" | P ⊆ NP, so all P problems are also in NP |
| "NP problems take exponential time" | We don't know that — it's the P vs NP question |
| "NP = NP-complete" | NP-complete is a subset of NP (the hardest problems in NP) |

---

## 2. NP-Hard vs NP-Complete

### Definitions Side by Side

```
  NP-Hard vs NP-Complete
  ═══════════════════════════════════════════════════════════

  ┌─────────────────────────────────────────────────────────┐
  │                      NP-hard                            │
  │                                                         │
  │  ● Every problem in NP reduces to it                    │
  │  ● At least as hard as the hardest NP problems          │
  │  ● Does NOT need to be in NP                            │
  │  ● Does NOT need to be a decision problem               │
  │  ● May be undecidable!                                  │
  │                                                         │
  │  Examples outside NP:                                   │
  │    - Halting problem (undecidable)                      │
  │    - QBF / TQBF (PSPACE-complete)                       │
  │    - Optimization TSP (not a decision problem)          │
  │                                                         │
  │  ┌───────────────────────────────────────────────────┐  │
  │  │                    NP                             │  │
  │  │                                                   │  │
  │  │  ┌───────────────────────────────────┐            │  │
  │  │  │         NP-complete               │            │  │
  │  │  │                                   │            │  │
  │  │  │  = NP ∩ NP-hard                   │            │  │
  │  │  │                                   │            │  │
  │  │  │  ● In NP (verifiable in poly time)│            │  │
  │  │  │  ● NP-hard (all of NP reduces     │            │  │
  │  │  │    to it)                          │            │  │
  │  │  │  ● The "hardest" problems IN NP   │            │  │
  │  │  │                                   │            │  │
  │  │  │  Examples: SAT, 3-SAT, Clique,    │            │  │
  │  │  │  Vertex Cover, Subset Sum,        │            │  │
  │  │  │  TSP (decision), Ham. Path        │            │  │
  │  │  └───────────────────────────────────┘            │  │
  │  │                                                   │  │
  │  │  ┌───────────────────────┐                        │  │
  │  │  │          P            │   NP-intermediate      │  │
  │  │  │                       │   (if P ≠ NP):         │  │
  │  │  │  Sorting, BFS/DFS,   │   Factoring?            │  │
  │  │  │  Shortest path, MST, │   Graph Isomorphism?    │  │
  │  │  │  2-SAT, Matching     │                         │  │
  │  │  └───────────────────────┘                        │  │
  │  └───────────────────────────────────────────────────┘  │
  └─────────────────────────────────────────────────────────┘
```

### The Key Distinction

| Property | NP-hard | NP-complete |
|---|---|---|
| All NP problems reduce to it? | ✅ Yes | ✅ Yes |
| Is it in NP? | Not necessarily | ✅ Yes |
| Has a poly-time verifier? | Not necessarily | ✅ Yes |
| Must be a decision problem? | No | Yes (by convention) |
| If solved in poly time, P = NP? | ✅ Yes | ✅ Yes |

---

## 3. Complexity Class Map

### ASCII Containment Diagram

```
  Known Containment Relationships
  ══════════════════════════════════════════════════════════════════════

  ┌──────────────────────────────────────────────────────────────────┐
  │                          R (Decidable)                          │
  │                                                                  │
  │  ┌────────────────────────────────────────────────────────────┐  │
  │  │                       EXPTIME                              │  │
  │  │                                                            │  │
  │  │  ┌──────────────────────────────────────────────────────┐  │  │
  │  │  │                    PSPACE = NPSPACE                  │  │  │
  │  │  │                    (Savitch's theorem)               │  │  │
  │  │  │                                                      │  │  │
  │  │  │  ┌────────────────────────────────────────────────┐  │  │  │
  │  │  │  │              Polynomial Hierarchy (PH)         │  │  │  │
  │  │  │  │                                                │  │  │  │
  │  │  │  │    Σ₃ᵖ   Π₃ᵖ                                  │  │  │  │
  │  │  │  │     │      │                                   │  │  │  │
  │  │  │  │    Σ₂ᵖ   Π₂ᵖ                                  │  │  │  │
  │  │  │  │     │      │                                   │  │  │  │
  │  │  │  │    NP    co-NP                                 │  │  │  │
  │  │  │  │     │      │                                   │  │  │  │
  │  │  │  │     └──┬───┘                                   │  │  │  │
  │  │  │  │        │                                       │  │  │  │
  │  │  │  │ ┌──────┴──────┐                                │  │  │  │
  │  │  │  │ │ NP ∩ co-NP  │ ⊇ P                           │  │  │  │
  │  │  │  │ └──────┬──────┘                                │  │  │  │
  │  │  │  │        │                                       │  │  │  │
  │  │  │  │  ┌─────┴─────┐                                 │  │  │  │
  │  │  │  │  │     P      │                                │  │  │  │
  │  │  │  │  │            │                                │  │  │  │
  │  │  │  │  │  ┌──────┐  │                                │  │  │  │
  │  │  │  │  │  │  NC  │  │  (efficiently parallelizable)  │  │  │  │
  │  │  │  │  │  │  ⊆   │  │                                │  │  │  │
  │  │  │  │  │  │  L   │  │  (logarithmic space)           │  │  │  │
  │  │  │  │  │  └──────┘  │                                │  │  │  │
  │  │  │  │  └────────────┘                                │  │  │  │
  │  │  │  └────────────────────────────────────────────────┘  │  │  │
  │  │  │                                                      │  │  │
  │  │  │  BPP sits here (conjectured: BPP = P)               │  │  │
  │  │  │  #P sits here (counting — very powerful)             │  │  │
  │  │  └──────────────────────────────────────────────────────┘  │  │
  │  │                                                            │  │
  │  │  EXPTIME-complete: Generalized Chess, Generalized Go       │  │
  │  └────────────────────────────────────────────────────────────┘  │
  │                                                                  │
  │  EXPSPACE, etc.                                                  │
  └──────────────────────────────────────────────────────────────────┘
```

### Mermaid: Basic Containment

```mermaid
graph TB
    subgraph "Decidable Problems"
        EXPTIME["EXPTIME<br/>e.g., Generalized Chess"]
        PSPACE["PSPACE<br/>e.g., QBF, Generalized Geography"]
        PH["Polynomial Hierarchy (PH)"]
        NP["NP<br/>e.g., SAT, Clique, TSP-decision"]
        coNP["co-NP<br/>e.g., Tautology, Primality*"]
        NPC["NP-complete<br/>SAT, 3-SAT, Vertex Cover, etc."]
        P["P<br/>e.g., Sorting, Shortest Path, 2-SAT, MST"]
        L["L (Log Space)<br/>e.g., Undirected connectivity"]
    end

    L --> P
    P --> NP
    P --> coNP
    NP --> PH
    coNP --> PH
    PH --> PSPACE
    PSPACE --> EXPTIME
    NPC -.->|"subset of"| NP
    
    style NPC fill:#ff6b6b,stroke:#333,stroke-width:2px,color:#fff
    style P fill:#51cf66,stroke:#333,stroke-width:2px,color:#fff
    style NP fill:#339af0,stroke:#333,stroke-width:2px,color:#fff
    style PSPACE fill:#cc5de8,stroke:#333,stroke-width:2px,color:#fff
    style EXPTIME fill:#ff922b,stroke:#333,stroke-width:2px,color:#fff
```

---

## 4. Class-by-Class Reference

### L — Logarithmic Space

| Aspect | Detail |
|---|---|
| **Definition** | $\text{DSPACE}(O(\log n))$ — decidable using $O(\log n)$ work tape |
| **Intuition** | Can only store a constant number of pointers/counters into the input |
| **Containment** | $\text{L} \subseteq \text{NL} \subseteq \text{P}$ |
| **Example problems** | Undirected graph reachability (Reingold 2004), palindrome checking |

### P — Polynomial Time

| Aspect | Detail |
|---|---|
| **Definition** | $\bigcup_{k \geq 0} \text{DTIME}(n^k)$ |
| **Intuition** | "Efficiently solvable" — feasible on modern computers for reasonable inputs |
| **Verifier view** | Both YES and NO instances have polynomial-time proofs |
| **Containment** | $\text{P} \subseteq \text{NP} \cap \text{co-NP}$ |

**Example problems in P:**

| Problem | Best Known Time | Algorithm |
|---|---|---|
| Sorting | $O(n \log n)$ | Merge sort, heap sort |
| Shortest paths | $O((V+E) \log V)$ | Dijkstra's algorithm |
| Minimum spanning tree | $O(E \cdot \alpha(V))$ | Near-linear (Chazelle) |
| Maximum matching | $O(V \cdot E)$ | Edmonds' blossom algorithm |
| 2-SAT | $O(V + E)$ | Implication graph + SCCs |
| Primality testing | $\tilde{O}(n^6)$ | AKS (2002) |
| Linear programming | Polynomial | Ellipsoid / interior point |

### NP — Nondeterministic Polynomial Time

| Aspect | Detail |
|---|---|
| **Definition** | $\bigcup_{k \geq 0} \text{NTIME}(n^k)$ |
| **Verifier definition** | YES instances have short (polynomial-length), efficiently verifiable proofs |
| **Intuition** | "Easy to check, possibly hard to solve" |
| **Key property** | $\text{P} \subseteq \text{NP}$ (a poly-time algorithm is trivially a verifier — ignore the certificate) |

**Example problems in NP (believed not in P):**

| Problem | Certificate | Verification Time |
|---|---|---|
| SAT | Truth assignment | $O(n)$ |
| 3-Coloring | Color assignment | $O(V + E)$ |
| Clique | Set of $k$ vertices | $O(k^2)$ |
| Hamiltonian Path | Vertex sequence | $O(V)$ |
| Subset Sum | Subset indices | $O(n)$ |
| Integer Factoring* | A factor | $O(\log^2 n)$ |

*Factoring is in NP ∩ co-NP but not known to be NP-complete. Many believe it is NP-intermediate.

### co-NP — Complement of NP

| Aspect | Detail |
|---|---|
| **Definition** | $\{L \mid \bar{L} \in \text{NP}\}$ |
| **Verifier view** | NO instances have short, efficiently verifiable proofs |
| **Intuition** | "Easy to disprove" |
| **Open question** | Does NP = co-NP? (Most believe no.) |

**Example problems in co-NP:**

| Problem | Refutation certificate |
|---|---|
| TAUTOLOGY ("is φ always true?") | An assignment that makes φ false |
| PRIMES (complement: COMPOSITE) | In both NP and co-NP; now known in P |
| "Graph has no Hamiltonian cycle" | ??? (no known short certificate — this is why the question NP vs co-NP is hard) |

### NP-Complete

| Aspect | Detail |
|---|---|
| **Definition** | $\text{NPC} = \text{NP} \cap \text{NP-hard}$ |
| **Intuition** | The hardest problems within NP; all of NP reduces to each one |
| **Key theorem** | If ANY NP-complete problem is in P, then P = NP |
| **Converse** | If P ≠ NP, then NO NP-complete problem is in P |

### BPP — Bounded-Error Probabilistic Polynomial Time

| Aspect | Detail |
|---|---|
| **Definition** | Probabilistic TM, poly time, error $\leq 1/3$ on both sides |
| **Containment** | $\text{P} \subseteq \text{BPP} \subseteq \text{PSPACE}$ |
| **Conjecture** | $\text{BPP} = \text{P}$ (Impagliazzo–Wigderson, assuming circuit lower bounds) |
| **Example** | Polynomial identity testing (Schwartz–Zippel) |

### PSPACE

| Aspect | Detail |
|---|---|
| **Definition** | $\bigcup_{k \geq 0} \text{DSPACE}(n^k)$ |
| **Intuition** | Problems solvable with polynomial memory (but possibly exponential time) |
| **Key result** | $\text{PSPACE} = \text{NPSPACE}$ (Savitch's theorem) |
| **Containment** | $\text{NP} \cup \text{co-NP} \subseteq \text{PSPACE} \subseteq \text{EXPTIME}$ |

**PSPACE-complete problems:**

| Problem | Description |
|---|---|
| QBF / TQBF | Is a fully quantified Boolean formula true? |
| Generalized Geography | Two-player game on a directed graph |
| Regular expression equivalence | Do two regexes describe the same language? |
| Stochastic games | Determining winner of certain game forms |

### EXPTIME

| Aspect | Detail |
|---|---|
| **Definition** | $\bigcup_{k \geq 0} \text{DTIME}(2^{n^k})$ |
| **Key result** | $\text{P} \subsetneq \text{EXPTIME}$ (Time Hierarchy Theorem — one of the few proven strict separations) |
| **Containment** | $\text{PSPACE} \subseteq \text{EXPTIME}$ |

**EXPTIME-complete problems:**

| Problem | Description |
|---|---|
| Generalized Chess | Optimal play on $n \times n$ board |
| Generalized Checkers | Optimal play on $n \times n$ board |
| Certain planning problems | AI planning with complex state spaces |

### #P — Counting Complexity

| Aspect | Detail |
|---|---|
| **Definition** | Counting the number of accepting paths of a poly-time NTM |
| **Intuition** | "How many solutions exist?" vs NP's "Does a solution exist?" |
| **Power** | $\text{PH} \subseteq \text{P}^{\#\text{P}}$ (Toda's theorem) |
| **Key result** | Computing the permanent is #P-complete (Valiant), even though the associated decision problem (perfect matching existence) is in P |

**Example problems:**

| #P Problem | Corresponding NP Problem |
|---|---|
| #SAT: count satisfying assignments | SAT: does one exist? |
| #MATCHING: count perfect matchings | MATCHING: does one exist? (in P!) |
| #3-COLORING: count valid 3-colorings | 3-COLORING: does one exist? |

---

## 5. Mermaid Diagrams

### Diagram 1: Complexity Class Containment

```mermaid
graph TB
    L["L<br/>(Log Space)"]
    NL["NL<br/>(Nondeterministic Log Space)"]
    P["P"]
    BPP["BPP"]
    NP["NP"]
    coNP["co-NP"]
    PH["PH<br/>(Polynomial Hierarchy)"]
    PSPACE["PSPACE"]
    EXPTIME["EXPTIME"]
    EXPSPACE["EXPSPACE"]

    L -->|"⊆"| NL
    NL -->|"⊆"| P
    P -->|"⊆"| BPP
    P -->|"⊆"| NP
    P -->|"⊆"| coNP
    BPP -->|"⊆"| PSPACE
    NP -->|"⊆"| PH
    coNP -->|"⊆"| PH
    PH -->|"⊆"| PSPACE
    PSPACE -->|"⊆"| EXPTIME
    EXPTIME -->|"⊆"| EXPSPACE

    style P fill:#2ecc71,stroke:#333,stroke-width:2px,color:#fff
    style NP fill:#3498db,stroke:#333,stroke-width:2px,color:#fff
    style coNP fill:#3498db,stroke:#333,stroke-width:2px,color:#fff
    style PSPACE fill:#9b59b6,stroke:#333,stroke-width:2px,color:#fff
    style EXPTIME fill:#e74c3c,stroke:#333,stroke-width:2px,color:#fff
    style BPP fill:#1abc9c,stroke:#333,stroke-width:2px,color:#fff
    style PH fill:#f39c12,stroke:#333,stroke-width:2px,color:#fff
```

### Diagram 2: The NP Landscape (Assuming P ≠ NP)

```mermaid
graph TB
    subgraph NP["NP"]
        direction TB
        NPC["NP-complete<br/>SAT, Clique, TSP-d, Vertex Cover"]
        NPI["NP-intermediate<br/>(Ladner's theorem)<br/>Factoring?, Graph Isomorphism?"]
        PIN["P<br/>Sorting, Shortest Path, MST, 2-SAT"]
    end
    
    NPH["NP-hard but not in NP<br/>Halting Problem, QBF, Optimization TSP"]
    
    NPC ---|"reductions from all NP"| NPH
    
    style NPC fill:#e74c3c,stroke:#333,stroke-width:2px,color:#fff
    style NPI fill:#f39c12,stroke:#333,stroke-width:2px,color:#fff
    style PIN fill:#2ecc71,stroke:#333,stroke-width:2px,color:#fff
    style NPH fill:#8e44ad,stroke:#333,stroke-width:2px,color:#fff
```

### Diagram 3: Relationship Between Decision/Counting/Optimization

```mermaid
graph LR
    D["Decision Problem<br/>(Is there a solution?)"]
    O["Optimization Problem<br/>(Find the best solution)"]
    C["Counting Problem<br/>(How many solutions?)"]
    
    D -->|"easier than"| O
    D -->|"easier than"| C
    
    D2["NP"]
    O2["NP-hard (often)"]
    C2["#P"]
    
    D --- D2
    O --- O2
    C --- C2

    style D fill:#3498db,stroke:#333,color:#fff
    style O fill:#e74c3c,stroke:#333,color:#fff
    style C fill:#9b59b6,stroke:#333,color:#fff
```

---

## 6. The Chain of Classic Reductions

### The Master Reduction Chain

The NP-completeness of most textbook problems is established through a chain of Karp reductions. Below is the standard genealogy.

```mermaid
graph TD
    CL["Cook–Levin Theorem<br/>(any NP problem)"] -->|"tableau encoding"| SAT["SAT"]
    SAT -->|"clause splitting"| THREESAT["3-SAT"]
    
    THREESAT -->|"complement graph"| CLIQUE["CLIQUE"]
    THREESAT -->|"gadget construction"| IND["INDEPENDENT SET"]
    THREESAT -->|"variable + clause gadgets"| VC["VERTEX COVER"]
    THREESAT -->|"color gadgets"| COL["3-COLORING"]
    THREESAT -->|"Hamiltonian gadgets"| HP["HAMILTONIAN PATH"]
    THREESAT -->|"number encoding"| SS["SUBSET SUM"]
    
    CLIQUE -->|"complement"| IND2["INDEPENDENT SET"]
    IND2 -->|"complement"| VC2["VERTEX COVER"]
    
    VC -->|"set reformulation"| SC["SET COVER"]
    
    HP -->|"add return edge"| HC["HAMILTONIAN CYCLE"]
    HC -->|"weight = 1"| TSP["TSP (decision)"]
    
    SS -->|"target = sum/2"| PART["PARTITION"]
    SS -->|"profit = weight"| KS["KNAPSACK"]
    PART -->|"job scheduling"| SCHED["SCHEDULING"]
    
    THREESAT -->|"exact cover gadgets"| EC["EXACT COVER"]
    EC -->|"subset sums"| SS2["SUBSET SUM"]
    
    style SAT fill:#e74c3c,stroke:#333,stroke-width:2px,color:#fff
    style THREESAT fill:#e74c3c,stroke:#333,stroke-width:2px,color:#fff
    style CLIQUE fill:#3498db,stroke:#333,stroke-width:2px,color:#fff
    style VC fill:#3498db,stroke:#333,stroke-width:2px,color:#fff
    style HP fill:#2ecc71,stroke:#333,stroke-width:2px,color:#fff
    style TSP fill:#2ecc71,stroke:#333,stroke-width:2px,color:#fff
    style SS fill:#f39c12,stroke:#333,stroke-width:2px,color:#fff
    style PART fill:#f39c12,stroke:#333,stroke-width:2px,color:#fff
```

### ASCII Version of the Reduction Chain

```
  The Classic NP-Completeness Reduction Chain
  ═══════════════════════════════════════════════════════════════════

  COOK–LEVIN THEOREM
  Any L ∈ NP ──────────────────────────▶ SAT
                                          │
                         (restrict to 3 literals per clause)
                                          │
                                          ▼
                                        3-SAT
                                      /   |   \
                                    /     |     \
                                  /       |       \
                                /         |         \
                              ▼           ▼           ▼
                          CLIQUE    3-COLORING    INDEPENDENT
                            │                       SET
                            │                        │
               (complement graph)           (complement)
                            │                        │
                            ▼                        ▼
                     INDEPENDENT              VERTEX COVER
                        SET                      │
                         │                       ▼
                         ▼                   SET COVER
                    VERTEX COVER


  3-SAT ───▶ SUBSET SUM ───▶ PARTITION ───▶ SCHEDULING
                   │
                   ▼
               KNAPSACK (decision)


  3-SAT ───▶ HAMILTONIAN PATH ───▶ HAMILTONIAN CYCLE ───▶ TSP (decision)


  3-SAT ───▶ EXACT COVER BY 3-SETS ───▶ SUBSET SUM
```

### Detailed Reduction Sketches

#### SAT → 3-SAT

**Idea:** Convert each clause to equivalent 3-literal clauses.

- **Short clause** $(a)$: Replace with $(a \lor y_1 \lor y_2) \land (a \lor y_1 \lor \neg y_2) \land (a \lor \neg y_1 \lor y_2) \land (a \lor \neg y_1 \lor \neg y_2)$
- **2-literal clause** $(a \lor b)$: Replace with $(a \lor b \lor y) \land (a \lor b \lor \neg y)$
- **3-literal clause** $(a \lor b \lor c)$: Keep as is.
- **Long clause** $(a_1 \lor a_2 \lor \cdots \lor a_k)$ for $k > 3$: Introduce fresh variables $y_1, \ldots, y_{k-3}$:
  
  $(a_1 \lor a_2 \lor y_1) \land (\neg y_1 \lor a_3 \lor y_2) \land (\neg y_2 \lor a_4 \lor y_3) \land \cdots \land (\neg y_{k-3} \lor a_{k-1} \lor a_k)$

#### 3-SAT → CLIQUE

**Given:** 3-SAT formula with $m$ clauses.

**Construct:** Graph $G$ with $3m$ vertices (one per literal per clause). Add edge between vertices $v$ and $w$ if:
1. They belong to **different** clauses, AND
2. They are **not** contradictory (not $x_i$ and $\neg x_i$).

**Set** $k = m$.

**Key idea:** A clique of size $m$ picks one vertex from each clause such that no contradictions arise → satisfying assignment.

#### CLIQUE → INDEPENDENT SET

**Reduction:** Complement the graph. $G$ has a clique of size $k$ iff $\bar{G}$ has an independent set of size $k$.

#### INDEPENDENT SET → VERTEX COVER

**Reduction:** $S$ is an independent set of size $k$ in $G$ iff $V \setminus S$ is a vertex cover of size $|V| - k$ in $G$.

#### 3-SAT → VERTEX COVER

**Direct reduction:** See [sat-reduction.md](sat-reduction.md) for the full proof.

#### 3-SAT → HAMILTONIAN PATH

**Construction:** For each variable, create a "diamond" path gadget that can be traversed left-to-right (TRUE) or right-to-left (FALSE). For each clause, create a clause node that must be visited. Connect clause nodes to the appropriate positions in the diamond paths.

#### HAMILTONIAN CYCLE → TSP (Decision)

**Reduction:** Given graph $G = (V, E)$, create complete weighted graph $G'$:
- Edge weight 1 if $(u,v) \in E$
- Edge weight 2 if $(u,v) \notin E$

Set budget $B = |V|$.

$G$ has a Hamiltonian cycle iff $G'$ has a tour of cost $\leq |V|$.

#### 3-SAT → SUBSET SUM

**Reduction:** Encode variables and clauses as digits in large numbers. Each variable $x_i$ gets two numbers (one for TRUE, one for FALSE). The target sum is constructed so that exactly one number per variable must be chosen, and each clause must be "covered."

---

## 7. Decision vs Optimization vs Counting

For many problems, there are three natural variants:

```
  Three Variants of the Same Problem
  ═══════════════════════════════════════════════════════════

  Example: Vertex Cover

  ┌─────────────────────────────────┐
  │  DECISION                       │
  │  "Does G have a vertex cover    │
  │   of size ≤ k?"                 │
  │                                 │
  │  Complexity: NP-complete        │
  │  Answer: YES/NO                 │
  └─────────────────────────────────┘

  ┌─────────────────────────────────┐
  │  OPTIMIZATION (SEARCH)          │
  │  "Find the minimum vertex       │
  │   cover of G."                  │
  │                                 │
  │  Complexity: NP-hard            │
  │  Answer: The actual cover       │
  │  (at least as hard as decision) │
  └─────────────────────────────────┘

  ┌─────────────────────────────────┐
  │  COUNTING                       │
  │  "How many vertex covers of     │
  │   size ≤ k does G have?"        │
  │                                 │
  │  Complexity: #P-complete        │
  │  Answer: A number               │
  │  (at least as hard as decision) │
  └─────────────────────────────────┘
```

**Important:** The decision version is always **at most as hard** as the optimization and counting versions. If the decision version is NP-complete, the optimization version is at least NP-hard.

---

## 8. Quick Reference Table

### Complete Complexity Classes Summary

| Class | Definition | Complete Problems | Example (not complete) | Key Property |
|---|---|---|---|---|
| **L** | $\text{DSPACE}(\log n)$ | Undirected reachability (L-complete) | Palindromes | Very limited memory |
| **NL** | $\text{NSPACE}(\log n)$ | Directed reachability (st-CONN) | — | NL = co-NL (Immerman–Szelepcsényi) |
| **P** | $\text{DTIME}(n^{O(1)})$ | Circuit Value Problem | Sorting, shortest path | "Efficiently solvable" |
| **NP** | $\text{NTIME}(n^{O(1)})$ | SAT, 3-SAT, Clique, etc. | Factoring (?) | Efficiently verifiable |
| **co-NP** | Complements of NP | TAUTOLOGY | Primality (now in P) | Efficiently refutable |
| **BPP** | Probabilistic poly time | — (none known) | Polynomial identity testing | Randomized; likely = P |
| **PH** | $\bigcup_k \Sigma_k^p$ | — (if complete prob exists, PH collapses) | — | Generalization of NP/co-NP |
| **PSPACE** | $\text{DSPACE}(n^{O(1)})$ | QBF, Generalized Geography | — | Poly space, exp time |
| **EXPTIME** | $\text{DTIME}(2^{n^{O(1)}})$ | Generalized chess | — | Strictly contains P |
| **#P** | Counting NP witnesses | #SAT, Permanent | — | Immensely powerful (Toda) |
| **R (Decidable)** | Halts on all inputs | — | Everything above | The boundary of algorithmic solvability |

### "Is My Problem Hard?" Flowchart

```
  Determining Problem Hardness
  ═══════════════════════════════════════════════════════════════

  START: You have a computational problem Q.
  
  ┌─────────────────────────┐
  │ Can you find a poly-time│───YES──▶ Q ∈ P. Done! 🎉
  │ algorithm?              │
  └────────────┬────────────┘
               │ NO (stuck)
               ▼
  ┌─────────────────────────┐
  │ Can you find a poly-time│───NO───▶ Q might not even be
  │ verifier (certificate)? │          in NP. Consider PSPACE,
  └────────────┬────────────┘          EXPTIME, undecidable.
               │ YES
               ▼
         Q ∈ NP.
  ┌─────────────────────────┐
  │ Can you reduce a known  │───YES──▶ Q is NP-hard.
  │ NP-complete problem to  │          Combined with Q ∈ NP:
  │ Q in poly time?         │          Q is NP-complete. 🔴
  └────────────┬────────────┘
               │ NO (can't find reduction)
               ▼
  ┌─────────────────────────┐
  │ Q might be in P (you    │
  │ haven't looked hard     │
  │ enough) or it might be  │
  │ NP-intermediate.        │
  │                          │
  │ Try harder in both      │
  │ directions!             │
  └─────────────────────────┘
```

---

## Appendix: Key Theorems at a Glance

| Theorem | Statement | Significance |
|---|---|---|
| **Cook–Levin (1971)** | SAT is NP-complete | First NP-complete problem; enables all subsequent proofs |
| **Karp's 21 (1972)** | 21 problems are NP-complete | Showed NP-completeness is widespread |
| **Ladner (1975)** | If P ≠ NP, NP-intermediate problems exist | The NP landscape is richer than just P and NPC |
| **Baker–Gill–Solovay (1975)** | Relativization barrier | Standard diagonalization can't resolve P vs NP |
| **Savitch (1970)** | NSPACE($s$) ⊆ DSPACE($s^2$) | PSPACE = NPSPACE |
| **Immerman–Szelepcsényi (1988)** | NSPACE($s$) = co-NSPACE($s$) | NL = co-NL |
| **Toda (1991)** | PH ⊆ P^#P | Counting is extremely powerful |
| **Razborov–Rudich (1997)** | Natural proofs barrier | Most combinatorial lower-bound techniques can't separate P from NP |
| **Reingold (2004)** | Undirected st-connectivity ∈ L | Resolved a major open problem in space complexity |
| **Aaronson–Wigderson (2009)** | Algebrization barrier | Even algebraic techniques can't resolve P vs NP alone |
