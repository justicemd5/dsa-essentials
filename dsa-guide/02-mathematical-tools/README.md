# 02 — Mathematical Tools

> *Algorithms are built on mathematics. This section covers the discrete math, logic, and probability you need to analyze and design algorithms rigorously.*

---

## Table of Contents

1. [Sets, Relations, and Functions](#1-sets-relations-and-functions)
2. [Propositional and Predicate Logic](#2-propositional-and-predicate-logic)
3. [Proof Techniques](#3-proof-techniques)
4. [Mathematical Induction](#4-mathematical-induction)
5. [Recurrence Relations](#5-recurrence-relations)
6. [Combinatorics](#6-combinatorics)
7. [Probability Essentials](#7-probability-essentials)
8. [Basic Linear Algebra for CS](#8-basic-linear-algebra-for-cs)
9. [Examples](#9-examples)

---

## 1. Sets, Relations, and Functions

### Sets

A **set** is an unordered collection of distinct elements.

| Notation | Meaning |
|---|---|
| $\{1, 2, 3\}$ | Set with elements 1, 2, 3 |
| $x \in S$ | $x$ is an element of $S$ |
| $\emptyset$ | The empty set |
| $\|S\|$ | Cardinality (number of elements) |
| $S \cup T$ | Union |
| $S \cap T$ | Intersection |
| $S \setminus T$ | Set difference |
| $S \subseteq T$ | $S$ is a subset of $T$ |
| $\mathcal{P}(S)$ | Power set ($2^{|S|}$ subsets) |

### Relations

A **relation** $R$ on sets $A$ and $B$ is a subset $R \subseteq A \times B$.

Properties of relations on a set $A$:

```
┌──────────────────────────────────────────────────────┐
│            Properties of Relations                   │
├──────────────┬───────────────────────────────────────┤
│ Reflexive    │ ∀a ∈ A: (a, a) ∈ R                   │
│ Symmetric    │ (a, b) ∈ R → (b, a) ∈ R              │
│ Transitive   │ (a,b) ∈ R ∧ (b,c) ∈ R → (a,c) ∈ R   │
│ Antisymmetric│ (a,b) ∈ R ∧ (b,a) ∈ R → a = b        │
├──────────────┴───────────────────────────────────────┤
│ Equivalence relation = Reflexive + Symmetric +       │
│                        Transitive                    │
│ Partial order        = Reflexive + Antisymmetric +   │
│                        Transitive                    │
└──────────────────────────────────────────────────────┘
```

💡 **Insight:** Many algorithmic structures rely on order relations. Sorting assumes a total order; topological sort works on partial orders.

### Functions

A **function** $f: A \to B$ maps each element of $A$ to exactly one element of $B$.

| Type | Condition | Algorithmic Relevance |
|---|---|---|
| Injective (1-to-1) | $f(a) = f(b) \Rightarrow a = b$ | Perfect hashing |
| Surjective (onto) | $\forall b \in B, \exists a: f(a) = b$ | Covering all outputs |
| Bijective | Both injective and surjective | Encryption, permutations |

---

## 2. Propositional and Predicate Logic

### Propositional Logic

| Symbol | Name | Truth |
|---|---|---|
| $\neg p$ | Negation | True when $p$ is false |
| $p \wedge q$ | Conjunction (AND) | True when both true |
| $p \vee q$ | Disjunction (OR) | True when at least one true |
| $p \Rightarrow q$ | Implication | False only when $p$ true, $q$ false |
| $p \Leftrightarrow q$ | Biconditional | True when both same |

### Key Equivalences

- **Contrapositive:** $p \Rightarrow q \equiv \neg q \Rightarrow \neg p$ (always valid for proofs)
- **De Morgan's Laws:** $\neg(p \wedge q) \equiv \neg p \vee \neg q$

### Predicate Logic

Extends propositional logic with variables and quantifiers:
- $\forall x \, P(x)$: "For all $x$, $P(x)$ holds"
- $\exists x \, P(x)$: "There exists an $x$ such that $P(x)$ holds"

⚠️ **Pitfall:** The order of quantifiers matters. $\forall x \, \exists y \, P(x,y)$ is very different from $\exists y \, \forall x \, P(x,y)$.

---

## 3. Proof Techniques

```mermaid
flowchart TD
    A[Proof Techniques] --> B[Direct Proof]
    A --> C[Proof by Contradiction]
    A --> D[Proof by Contrapositive]
    A --> E[Mathematical Induction]
    A --> F[Proof by Construction]
    A --> G[Proof by Cases]
    
    B --> B1["Assume P, derive Q<br/>to show P → Q"]
    C --> C1["Assume ¬Q, derive<br/>a contradiction"]
    D --> D1["Prove ¬Q → ¬P<br/>(equivalent to P → Q)"]
    E --> E1["Base case + inductive<br/>step → ∀n P(n)"]
    F --> F1["Exhibit an explicit<br/>example or algorithm"]
    G --> G1["Split into exhaustive<br/>cases, prove each"]
```

### Example: Direct Proof

**Theorem:** The sum of two even numbers is even.

**Proof:** Let $a = 2k$ and $b = 2m$ for integers $k, m$. Then $a + b = 2k + 2m = 2(k + m)$, which is even. $\square$

### Example: Proof by Contradiction

**Theorem:** $\sqrt{2}$ is irrational.

**Proof:** Assume $\sqrt{2} = p/q$ with $p, q$ coprime integers. Then $2q^2 = p^2$, so $p^2$ is even, hence $p$ is even. Write $p = 2r$. Then $2q^2 = 4r^2$, so $q^2 = 2r^2$, hence $q$ is even. But $p$ and $q$ both even contradicts them being coprime. $\square$

---

## 4. Mathematical Induction

### Standard Induction

To prove $P(n)$ for all $n \geq n_0$:
1. **Base case:** Prove $P(n_0)$
2. **Inductive step:** Prove $P(k) \Rightarrow P(k+1)$ for arbitrary $k \geq n_0$

### Strong Induction

Like standard induction, but the inductive hypothesis assumes $P(n_0), P(n_0+1), \ldots, P(k)$ are all true.

### Example: Sum Formula

**Theorem:** $\sum_{i=1}^{n} i = \frac{n(n+1)}{2}$ for all $n \geq 1$.

📐 **Proof by Induction:**

**Base case** $(n=1)$: $\sum_{i=1}^{1} i = 1 = \frac{1 \cdot 2}{2}$. ✓

**Inductive step:** Assume $\sum_{i=1}^{k} i = \frac{k(k+1)}{2}$.

Then:
$$\sum_{i=1}^{k+1} i = \left(\sum_{i=1}^{k} i\right) + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{k(k+1) + 2(k+1)}{2} = \frac{(k+1)(k+2)}{2}$$

This is the formula with $n = k+1$. $\square$

💡 **Insight:** Induction is the mathematical foundation of loop invariants and recursive correctness proofs. They are structurally identical.

---

## 5. Recurrence Relations

A **recurrence relation** defines a sequence where each term depends on previous terms. They arise naturally when analyzing recursive algorithms.

### Common Recurrences in Algorithms

| Recurrence | Solution | Algorithm |
|---|---|---|
| $T(n) = T(n-1) + O(1)$ | $O(n)$ | Linear scan |
| $T(n) = T(n-1) + O(n)$ | $O(n^2)$ | Insertion sort |
| $T(n) = 2T(n/2) + O(n)$ | $O(n \log n)$ | Merge sort |
| $T(n) = 2T(n/2) + O(1)$ | $O(n)$ | Binary tree traversal |
| $T(n) = T(n/2) + O(1)$ | $O(\log n)$ | Binary search |
| $T(n) = 2T(n/2) + O(n^2)$ | $O(n^2)$ | Certain matrix algorithms |

### Solving Methods

1. **Substitution method:** Guess the form, prove by induction
2. **Recursion tree method:** Expand the recurrence as a tree, sum all levels
3. **Master Theorem:** For recurrences of the form $T(n) = aT(n/b) + f(n)$

### The Master Theorem

For $T(n) = aT(n/b) + \Theta(n^c)$ where $a \geq 1, b > 1$:

$$T(n) = \begin{cases} \Theta(n^c) & \text{if } c > \log_b a \\ \Theta(n^c \log n) & \text{if } c = \log_b a \\ \Theta(n^{\log_b a}) & \text{if } c < \log_b a \end{cases}$$

```
Master Theorem Decision Tree:
                                              
     Compare c with log_b(a)                  
     ┌──────────┼──────────┐                  
     │          │          │                  
  c > log_b(a) │  c < log_b(a)               
     │     c = log_b(a)    │                  
     ▼          ▼          ▼                  
   Θ(n^c)  Θ(n^c·logn)  Θ(n^(log_b(a)))    
   Work      Balanced     Leaf               
  dominated                dominated          
```

---

## 6. Combinatorics

### Counting Principles

| Principle | Formula | When to Use |
|---|---|---|
| **Product rule** | $|A \times B| = |A| \cdot |B|$ | Sequential independent choices |
| **Sum rule** | $|A \cup B| = |A| + |B|$ (if disjoint) | Alternative choices |
| **Inclusion-Exclusion** | $|A \cup B| = |A| + |B| - |A \cap B|$ | Overlapping sets |

### Key Formulas

- **Permutations:** $P(n, k) = \frac{n!}{(n-k)!}$ — ordered selections of $k$ from $n$
- **Combinations:** $\binom{n}{k} = \frac{n!}{k!(n-k)!}$ — unordered selections
- **Binomial Theorem:** $(x + y)^n = \sum_{k=0}^{n} \binom{n}{k} x^{n-k} y^k$

### Algorithmic Applications

- Counting the number of binary strings of length $n$: $2^n$
- Number of subsets of a set with $n$ elements: $2^n$ (power set)
- Number of ways to place $n$ items in a binary tree: Catalan numbers $C_n = \frac{1}{n+1}\binom{2n}{n}$

---

## 7. Probability Essentials

### Basic Definitions

- **Sample space** $\Omega$: set of all possible outcomes
- **Event** $E \subseteq \Omega$: a subset of outcomes
- **Probability:** $P(E) = \frac{|E|}{|\Omega|}$ (for uniform distributions)

### Key Rules

| Rule | Formula |
|---|---|
| Complement | $P(\bar{E}) = 1 - P(E)$ |
| Union | $P(A \cup B) = P(A) + P(B) - P(A \cap B)$ |
| Conditional | $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$ |
| Independence | $P(A \cap B) = P(A) \cdot P(B)$ |

### Expected Value and Variance

- $E[X] = \sum_x x \cdot P(X = x)$
- $\text{Var}(X) = E[X^2] - (E[X])^2$
- **Linearity of expectation:** $E[X + Y] = E[X] + E[Y]$ (always, even if dependent!)

💡 **Insight:** Linearity of expectation is the single most useful tool in probabilistic algorithm analysis. It lets us decompose complex random variables into simple indicator variables.

### Application: Expected Comparisons in Quicksort

Using linearity of expectation, one can show that randomized quicksort performs $2n \ln n + O(n) \approx 1.39 n \log_2 n$ expected comparisons — see Section 14 for the full analysis.

---

## 8. Basic Linear Algebra for CS

### Vectors and Matrices

A **vector** $\mathbf{v} \in \mathbb{R}^n$ is an ordered list of $n$ numbers.

A **matrix** $A \in \mathbb{R}^{m \times n}$ has $m$ rows and $n$ columns.

### Matrix Multiplication

$C = AB$ where $C_{ij} = \sum_{k} A_{ik} B_{kj}$

- Standard algorithm: $O(n^3)$
- Strassen's algorithm: $O(n^{2.807})$
- Current best: $O(n^{2.371})$ (theoretical)

### Algorithmic Relevance

| Concept | Where It Appears |
|---|---|
| Matrix multiplication | Graph algorithms (transitive closure), dynamic programming |
| Eigenvalues | PageRank, spectral clustering |
| Linear systems | Gaussian elimination, computational geometry |
| Dot product | Similarity measures, machine learning |

---

## 9. Examples

All worked examples for this section are in [`examples/`](examples/):

| File | Description |
|---|---|
| [`induction-proofs.py`](examples/induction-proofs.py) | Programmatic verification of induction proofs for sum formulas |
| [`recurrence-solver.py`](examples/recurrence-solver.py) | Solves and visualizes common algorithm recurrences |
| [`combinatorics-counting.py`](examples/combinatorics-counting.py) | Computes permutations, combinations, and Catalan numbers |
| [`probability-simulation.py`](examples/probability-simulation.py) | Monte Carlo verification of probability identities |

---

## Further Reading

- Rosen — *Discrete Mathematics and Its Applications*
- Graham, Knuth, Patashnik — *Concrete Mathematics*
- CLRS — Appendices A–C

---

[← Previous: 01 Foundations](../01-foundations/README.md) | [Next: 03 Algorithm Analysis →](../03-algorithm-analysis/README.md)
