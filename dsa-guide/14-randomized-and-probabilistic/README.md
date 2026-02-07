# 14 — Randomized and Probabilistic Algorithms

> *Randomness is not the enemy of correctness — it is a powerful tool.*
> By injecting controlled randomness into algorithms, we can defeat
> adversarial inputs, simplify complex logic, and achieve excellent
> expected-case performance that no deterministic algorithm can guarantee
> against all inputs.

---

## Table of Contents

1. [Why Randomization?](#1-why-randomization)
2. [Random Sampling](#2-random-sampling)
3. [Monte Carlo vs Las Vegas Algorithms](#3-monte-carlo-vs-las-vegas-algorithms)
4. [Randomized Quicksort](#4-randomized-quicksort)
5. [Randomized Selection (Quickselect)](#5-randomized-selection-quickselect)
6. [Skip Lists](#6-skip-lists)
7. [Probabilistic Analysis](#7-probabilistic-analysis)
8. [Random Hashing](#8-random-hashing)
9. [Complexity Cheat-Sheet](#9-complexity-cheat-sheet)
10. [References](#10-references)

---

## 1 — Why Randomization?

### 1.1 The Adversary Argument

A **deterministic** algorithm's behavior is completely determined by its
input.  An adversary who knows the algorithm can craft a worst-case input.

```
 Deterministic Algorithm            Randomized Algorithm

  Input ──→ [ Fixed Logic ] ──→ Output     Input ──→ [ Logic + 🎲 ] ──→ Output
               │                                         │
          Adversary can                            Adversary cannot
          predict every                            predict the random
          step and craft                           choices, so no single
          worst-case input                         input is always worst
```

**Classic example:** Deterministic quicksort with "first element as pivot"
degrades to O(n²) on already-sorted input.  Randomized quicksort picks a
uniformly random pivot, making O(n²) behavior astronomically unlikely
regardless of the input.

### 1.2 Simplicity

Many problems have complex deterministic solutions but elegant randomized
ones:

| Problem | Deterministic | Randomized |
|---|---|---|
| Primality testing | AKS (complex, large constants) | Miller-Rabin (simple, fast) |
| Min-cut | Stoer-Wagner O(VE + V² log V) | Karger's O(V² log³ V), trivial to code |
| Closest pair (high dim.) | Complex geometric structures | Random sampling + hashing |
| Polynomial identity | Symbolic algebra | Schwartz-Zippel: evaluate at random point |

### 1.3 Key Insight

> 💡 **Randomization moves the "badness" from the input to the coin flips.**
> A randomized algorithm has no worst-case *input* — only worst-case
> *random choices*, which happen with negligible probability.

---

## 2 — Random Sampling

### 2.1 The Problem

Given a data stream of unknown (or very large) length $n$, select exactly
$k$ elements uniformly at random such that every element has an equal
probability $k/n$ of being chosen — **without knowing $n$ in advance**.

### 2.2 Reservoir Sampling (Algorithm R)

**Vitter's Algorithm R (1985):**

```
RESERVOIR-SAMPLE(stream, k):
    reservoir ← first k elements of stream
    i ← k
    for each subsequent element x in stream:
        i ← i + 1
        j ← random integer in [0, i-1]     ← uniform
        if j < k:
            reservoir[j] ← x               ← replace a random slot
    return reservoir
```

### 2.3 Proof of Correctness

**Claim:** After processing all $n$ elements, each element is in the
reservoir with probability exactly $k/n$.

**Proof by induction on $n$:**

*Base case:* After the first $k$ elements, each is in the reservoir with
probability $k/k = 1$. ✓

*Inductive step:* Assume after processing $i - 1$ elements ($i > k$), each
element is in the reservoir with probability $k/(i-1)$.

When element $i$ arrives:
- It is selected with probability $k/i$ (since $j < k$ with probability $k/i$).
- Each existing element survives if it is NOT the one replaced:
  $$P(\text{survive}) = 1 - \frac{1}{i} = \frac{i-1}{i}$$
- So each existing element's final probability is:
  $$\frac{k}{i-1} \cdot \frac{i-1}{i} = \frac{k}{i}$$

By induction, after all $n$ elements, each has probability $k/n$. $\square$

### 2.4 Visualization

```
Stream: [ a  b  c  d  e  f  g  h ]       k = 3

Step 1–3: Fill reservoir directly
  Reservoir: [a, b, c]

Step 4 (d): j = rand(0..3)
  j=0 → replace a: [d, b, c]
  j=1 → replace b: [a, d, c]
  j=2 → replace c: [a, b, d]
  j=3 → skip:      [a, b, c]     ← 3/4 chance element stays

Step 5 (e): j = rand(0..4)
  j<3 → replace reservoir[j]:    ← 3/5 chance of inclusion
  j≥3 → skip:                    ← 2/5 chance of exclusion

  ...and so on for f, g, h.

After all 8 elements: each has P(in reservoir) = 3/8.
```

### 2.5 Applications

- **Streaming analytics** — sample from logs, sensor data, network packets.
- **Random graph sampling** — select edges uniformly from massive graphs.
- **A/B testing** — randomly assign users to experimental groups.
- **Machine learning** — stochastic mini-batch selection.

---

## 3 — Monte Carlo vs Las Vegas Algorithms

Two fundamental paradigms for randomized computation:

### 3.1 Definitions

| Property | Monte Carlo | Las Vegas |
|---|---|---|
| **Correctness** | May return **wrong** answer | Always returns **correct** answer |
| **Runtime** | Always runs in bounded time | Runtime is a **random variable** |
| **Guarantee** | Bounded runtime, probabilistic correctness | Correct output, expected bounded runtime |
| **Error** | $P(\text{wrong}) \le \epsilon$ | None (always correct) |

### 3.2 Comparison Diagram

```
┌───────────────────────────────────────────────────────────────────┐
│                  Randomized Algorithms                            │
├─────────────────────────┬─────────────────────────────────────────┤
│      Monte Carlo        │           Las Vegas                     │
├─────────────────────────┼─────────────────────────────────────────┤
│ ✓ Fixed runtime         │ ✓ Always correct                       │
│ ✗ May give wrong answer │ ✗ Runtime varies (but E[T] is bounded) │
├─────────────────────────┼─────────────────────────────────────────┤
│                         │                                         │
│ "I'll answer quickly,   │ "I'll get it right,                     │
│  but I might be wrong"  │  but it might take a while"             │
│                         │                                         │
├─────────────────────────┼─────────────────────────────────────────┤
│ Examples:               │ Examples:                                │
│ • Miller-Rabin primality│ • Randomized Quicksort                  │
│ • Bloom filters         │ • Randomized Quickselect                │
│ • Monte Carlo integr.   │ • Las Vegas factoring                   │
│ • Karger's min-cut      │ • Randomized BST insertion              │
│ • Freivald's (mat. mul.)│ • Skip lists                            │
└─────────────────────────┴─────────────────────────────────────────┘
```

### 3.3 Monte Carlo Examples

**Freivald's Algorithm** — Verify matrix multiplication $AB = C$ in O(n²):

1. Pick a random binary vector $\vec{r} \in \{0,1\}^n$.
2. Compute $A(B\vec{r})$ and $C\vec{r}$ — each is O(n²).
3. If $A(B\vec{r}) \ne C\vec{r}$, output **INCORRECT**.
4. Otherwise, output **PROBABLY CORRECT**.

Error probability: $P(\text{wrong}) \le 1/2$ per trial.
After $t$ independent trials: $P(\text{wrong}) \le (1/2)^t$.

**Karger's Min-Cut:** Contract random edges; repeat O(n² log n) times.
Succeeds with high probability. Each trial is O(V²); total O(V⁴ log V).

### 3.4 Las Vegas Examples

**Randomized Quicksort:** Always produces a correctly sorted array.
The randomness only affects *how fast* it runs.
- Expected time: O(n log n)
- Worst-case time: O(n²) — but probability is $1/n!$ for any fixed input.

### 3.5 Converting Between the Two

| Conversion | Technique |
|---|---|
| Monte Carlo → Las Vegas | Run MC, **verify** result; repeat until correct. Only works if verification is cheap. |
| Las Vegas → Monte Carlo | Run LV for a fixed time budget $T$; if it hasn't finished, output a default/random answer. |

### 3.6 Error Amplification (Monte Carlo)

If a Monte Carlo algorithm has error probability $\epsilon < 1/2$, run it
$t$ times independently and take the **majority vote**.

$$P(\text{majority wrong}) \le e^{-2t(1/2 - \epsilon)^2}$$

This decreases **exponentially** in $t$. With $\epsilon = 1/3$ and $t = 100$:
$P(\text{error}) < 2^{-30} \approx 10^{-9}$.

---

## 4 — Randomized Quicksort

### 4.1 The Algorithm

```
RANDOMIZED-QUICKSORT(A, lo, hi):
    if lo < hi:
        pivot_index ← RANDOM(lo, hi)      ← uniform random choice
        swap A[pivot_index] with A[hi]     ← move pivot to end
        q ← PARTITION(A, lo, hi)           ← standard Lomuto partition
        RANDOMIZED-QUICKSORT(A, lo, q - 1)
        RANDOMIZED-QUICKSORT(A, q + 1, hi)
```

### 4.2 Pivot Selection Visualization

```
Array: [8, 3, 1, 7, 0, 10, 2]

Deterministic (first pivot = 8):
  Partition around 8:   [3, 1, 7, 0, 2] | 8 | [10]
  Highly unbalanced if array is nearly sorted!

Randomized (random pivot, say index 3 → value 7):
  Swap: [8, 3, 1, 2, 0, 10, 7]  →  pivot = 7
  Partition around 7:  [3, 1, 2, 0] | 7 | [8, 10]
  Better balance!

Random pivots produce balanced partitions "on average":

  ┌────────── Array ──────────┐
  │ ░░░░░░░░░░░░░░░░░░░░░░░░ │   n elements
  └────────────────────────────┘
       ↑                  ↑
     n/4                3n/4

  A pivot landing in the middle half [n/4, 3n/4] gives
  a "good" split.  This happens with probability ≥ 1/2.
  So on average, every other partition is "good" →
  expected depth O(log n).
```

### 4.3 Expected Comparison Count: O(n log n)

**Analysis using indicator random variables:**

Let $z_1 < z_2 < \cdots < z_n$ be the sorted elements.  Define:

$$X_{ij} = \begin{cases} 1 & \text{if } z_i \text{ and } z_j \text{ are compared} \\ 0 & \text{otherwise} \end{cases}$$

Total comparisons: $X = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} X_{ij}$

By linearity of expectation:

$$E[X] = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} P(z_i \text{ compared with } z_j)$$

$z_i$ and $z_j$ are compared **if and only if** one of them is the first
element chosen as a pivot from the set $\{z_i, z_{i+1}, \ldots, z_j\}$.

$$P(z_i \text{ compared with } z_j) = \frac{2}{j - i + 1}$$

Therefore:

$$E[X] = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} \frac{2}{j - i + 1} = \sum_{i=1}^{n-1} \sum_{k=1}^{n-i} \frac{2}{k+1} \le 2n \sum_{k=1}^{n} \frac{1}{k} = 2n \cdot H_n \approx 2n \ln n$$

$$\boxed{E[\text{comparisons}] \le 2n \ln n \approx 1.39\, n \log_2 n}$$

### 4.4 Why Adversarial Inputs Don't Matter

```
Sorted input [1, 2, 3, 4, 5, 6, 7, 8]:

  Deterministic QS (first pivot):
    Pivot = 1 → partition: [] | 1 | [2,3,4,5,6,7,8]
    Pivot = 2 → partition: [] | 2 | [3,4,5,6,7,8]
    ...
    Every partition is maximally unbalanced → O(n²)

  Randomized QS:
    Random pivot ≈ median → balanced partitions
    Expected O(n log n) regardless of input order!

  The adversary cannot construct a "bad" input because the
  pivot choices are independent of the input ordering.
```

---

## 5 — Randomized Selection (Quickselect)

### 5.1 The Problem

Find the $k$-th smallest element in an unsorted array in expected O(n) time.

### 5.2 The Algorithm

```
RANDOMIZED-SELECT(A, lo, hi, k):
    if lo == hi:
        return A[lo]

    pivot_index ← RANDOM(lo, hi)
    q ← PARTITION(A, lo, hi, pivot_index)

    rank ← q - lo + 1          ← rank of pivot in A[lo..hi]
    if k == rank:
        return A[q]             ← pivot is the answer
    elif k < rank:
        return RANDOMIZED-SELECT(A, lo, q - 1, k)
    else:
        return RANDOMIZED-SELECT(A, q + 1, hi, k - rank)
```

Key difference from quicksort: **only recurse on ONE side**.

### 5.3 Expected Time Analysis

Let $T(n)$ denote the expected time on an array of size $n$.

If the pivot has rank $q$ (equally likely to be $1, 2, \ldots, n$):

$$T(n) \le \frac{1}{n} \sum_{q=1}^{n} T(\max(q-1, n-q)) + O(n)$$

A "good" pivot (rank in $[n/4, 3n/4]$) reduces the problem to at most $3n/4$.
This happens with probability $\ge 1/2$.

$$T(n) \le T(3n/4) + O(n)$$

(on average, every other partition is "good")

Expanding the recurrence: $T(n) \le cn + c(3/4)n + c(3/4)^2 n + \cdots = cn \sum_{i=0}^{\infty}(3/4)^i = 4cn$

$$\boxed{E[T(n)] = O(n)}$$

### 5.4 Comparison with Sorting

| Approach | Time | Extra Work |
|---|---|---|
| Sort then index | O(n log n) | Sorts everything (wasteful) |
| Quickselect | **Expected O(n)** | Only finds the k-th element |
| Median of medians | Worst-case O(n) | Deterministic but larger constants |

---

## 6 — Skip Lists

A **skip list** is a probabilistic alternative to balanced BSTs (AVL, red-black
trees) invented by William Pugh (1989).  It uses randomized multi-level linked
lists to achieve O(log n) expected time for search, insert, and delete.

### 6.1 Structure

```
Level 3:  HEAD ─────────────────────────────────────→ 47 ────────────────→ NIL
            │                                          │
Level 2:  HEAD ─────────→ 17 ────────────────────────→ 47 ────────────────→ NIL
            │               │                          │
Level 1:  HEAD ────→ 7 ──→ 17 ────→ 25 ────────────→ 47 ──→ 55 ────────→ NIL
            │        │      │        │                 │      │
Level 0:  HEAD → 3 → 7 → 12→17 → 21→25 → 31 → 38 → 47 → 55 → 62 → 78 → NIL
          (base level: ordinary sorted linked list with ALL elements)
```

### 6.2 How It Works

**Building levels randomly:**
When inserting an element, its level is determined by coin flips:
- Level 0: always (probability 1)
- Level 1: with probability $p$ (typically $p = 1/2$)
- Level 2: with probability $p^2$
- Level $\ell$: with probability $p^\ell$

```
random_level():
    lvl ← 0
    while random() < p and lvl < MAX_LEVEL:
        lvl ← lvl + 1
    return lvl
```

**Expected number of levels:** $O(\log_{1/p} n)$.  With $p = 1/2$: $O(\log_2 n)$.

### 6.3 Search

Start at the top-left. Move **right** if the next element is ≤ target;
move **down** if the next element is > target or NIL.

```
Search for 25:

Level 3:  HEAD ──────────────────────→ 47 (too big!)
            ↓
Level 2:  HEAD ────→ 17 ────────────→ 47 (too big!)
                      ↓
Level 1:         ... 17 ──→ 25 ✓ FOUND!

  Comparisons: 47, 17, 47, 25  →  4 comparisons (vs 6 in base list)
```

### 6.4 Insertion

1. Search for the insertion position (track predecessors at each level).
2. Generate a random level $\ell$ for the new node.
3. Splice the new node into levels $0$ through $\ell$.

```
Insert 20 with random level = 2:

Before:
  Level 2: HEAD ──→ 17 ────────→ 47 ──→ NIL
  Level 1: HEAD ──→ 17 ──→ 25 ──→ 47 ──→ NIL
  Level 0: HEAD ──→ 17 ──→ 25 ──→ 47 ──→ NIL

After:
  Level 2: HEAD ──→ 17 ──→ 20 ──→ 47 ──→ NIL
  Level 1: HEAD ──→ 17 ──→ 20 ──→ 25 ──→ 47 ──→ NIL
  Level 0: HEAD ──→ 17 ──→ 20 ──→ 25 ──→ 47 ──→ NIL
                           ↑
                       new node
```

### 6.5 Expected Complexity

| Operation | Expected | Worst Case |
|---|---|---|
| Search | O(log n) | O(n) |
| Insert | O(log n) | O(n) |
| Delete | O(log n) | O(n) |
| Space  | O(n)     | O(n log n) |

**Expected space:** Each element appears at level $\ell$ with probability
$p^\ell$. Total expected pointers:

$$\sum_{\ell=0}^{\infty} n \cdot p^\ell = \frac{n}{1-p}$$

With $p = 1/2$: expected $2n$ pointers → O(n) space.

### 6.6 Why Skip Lists?

| Property | Skip List | Red-Black Tree |
|---|---|---|
| Conceptual simplicity | ✓ Very simple | Complex rotations and color rules |
| Implementation | ~100 lines | ~300+ lines |
| Concurrency | Excellent (lock-free variants) | Difficult (rebalancing is global) |
| Range queries | Natural (follow level-0 links) | In-order traversal |
| Expected time | O(log n) | O(log n) worst case |
| Used in practice | Redis, LevelDB, MemSQL | Most standard libraries |

---

## 7 — Probabilistic Analysis

### 7.1 Expected Value

The **expected value** of a discrete random variable $X$:

$$E[X] = \sum_{x} x \cdot P(X = x)$$

**Linearity of expectation** (always holds, even for dependent variables):

$$E[X_1 + X_2 + \cdots + X_n] = E[X_1] + E[X_2] + \cdots + E[X_n]$$

This is the single most useful tool in probabilistic analysis of algorithms.

### 7.2 Indicator Random Variables

An **indicator random variable** for event $A$:

$$I_A = \begin{cases} 1 & \text{if event } A \text{ occurs} \\ 0 & \text{otherwise} \end{cases}$$

$$E[I_A] = P(A)$$

**Power of indicators:** Decompose a complex random variable into a sum of
simple indicators, then apply linearity of expectation.

### 7.3 Example: Expected Comparisons in Randomized Quicksort

(See Section 4.3 for the full derivation using indicator variables.)

$$E[\text{comparisons}] = \sum_{i<j} P(z_i \text{ compared with } z_j) = \sum_{i<j} \frac{2}{j-i+1} \le 2n H_n$$

### 7.4 Example: Birthday Paradox

How many people must be in a room before two share a birthday (with probability ≥ 1/2)?

Let $X_{ij}$ be an indicator that persons $i$ and $j$ share a birthday.

$$E[\text{collisions}] = \binom{m}{2} \cdot \frac{1}{365}$$

Setting this to 1: $\binom{m}{2} \approx 365 \Rightarrow m \approx 23$.

**Algorithmic relevance:** Hash collisions, random sampling overlap, coupon
collector analyses all rely on birthday-paradox reasoning.

### 7.5 Example: Coupon Collector

How many random draws (with replacement) from $n$ distinct items until all
are collected?

Let $X_i$ = draws to go from $i-1$ to $i$ distinct items. Then
$X_i \sim \text{Geometric}(p_i)$ with $p_i = (n - i + 1)/n$.

$$E[X] = \sum_{i=1}^{n} \frac{n}{n-i+1} = n \sum_{k=1}^{n} \frac{1}{k} = n H_n \approx n \ln n$$

**Algorithmic relevance:** Expected time for a randomized algorithm to "cover"
all cases (e.g., random testing, randomized search).

### 7.6 Tail Bounds

**Markov's Inequality:** For non-negative $X$:
$$P(X \ge a) \le \frac{E[X]}{a}$$

**Chebyshev's Inequality:**
$$P(|X - E[X]| \ge t) \le \frac{\text{Var}(X)}{t^2}$$

**Chernoff Bound:** For $X = \sum X_i$ (independent indicators), $\mu = E[X]$:
$$P(X \ge (1+\delta)\mu) \le \left(\frac{e^\delta}{(1+\delta)^{(1+\delta)}}\right)^\mu$$

Simplified: $P(X \ge (1+\delta)\mu) \le e^{-\mu \delta^2 / 3}$ for $0 < \delta \le 1$.

> 💡 **Why tail bounds matter:** Expected value alone doesn't tell you how
> *concentrated* the performance is. Chernoff bounds prove that randomized
> algorithms are tightly concentrated around their expected performance with
> overwhelmingly high probability.

---

## 8 — Random Hashing

### 8.1 The Problem with Deterministic Hashing

A fixed hash function $h$ has a fixed set of collisions. An adversary can
learn $h$ and craft inputs that all map to the same bucket → O(n) per lookup.

### 8.2 Universal Hash Families

A family $\mathcal{H}$ of hash functions mapping a universe $U$ to
$\{0, 1, \ldots, m-1\}$ is **universal** if for all $x \ne y \in U$:

$$P_{h \sim \mathcal{H}}[h(x) = h(y)] \le \frac{1}{m}$$

**At runtime**, we pick a random $h$ from $\mathcal{H}$. The adversary
doesn't know which $h$ we chose.

### 8.3 Carter-Wegman Construction

For a prime $p \ge |U|$, define:

$$h_{a,b}(x) = ((ax + b) \mod p) \mod m$$

where $a \in \{1, 2, \ldots, p-1\}$ and $b \in \{0, 1, \ldots, p-1\}$ are
chosen uniformly at random.

**Theorem:** $\mathcal{H} = \{h_{a,b} : a \in [1,p), b \in [0,p)\}$ is a
universal hash family.

### 8.4 Multiply-Shift Hashing

For $w$-bit keys and $m = 2^M$ buckets, choose a random odd $a$ ($w$ bits):

$$h_a(x) = (a \cdot x) \gg (w - M)$$

(Take the top $M$ bits of the product.) This is:
- Extremely fast (one multiply + one shift)
- 2-universal (almost-universal)
- Used in practice (e.g., hash maps in modern runtimes)

### 8.5 Performance Guarantee

**Theorem:** With a universal hash family and $n$ keys in $m$ buckets:

$$E[\text{chain length at any bucket}] = \frac{n}{m} = \alpha$$

where $\alpha$ is the load factor. Expected lookup time is $O(1 + \alpha)$.

With Chernoff bounds, the maximum chain length is $O(\log n / \log \log n)$
with high probability (when $m = \Theta(n)$).

### 8.6 Perfect Hashing (FKS Scheme)

Using two levels of universal hashing:
1. **Level 1:** Hash $n$ keys into $n$ buckets (some collisions).
2. **Level 2:** For each bucket with $k_i$ keys, use a separate universal
   hash into $k_i^2$ slots → **no collisions** within each bucket (birthday
   paradox guarantee).

**Result:** O(n) space, **O(1) worst-case** lookup.

### 8.7 Comparison

| Method | Worst-Case Lookup | Space | Construction |
|---|---|---|---|
| Fixed hash | O(n) adversarial | O(n) | O(n) |
| Universal hashing | O(1) expected | O(n) | O(n) |
| Perfect hashing (FKS) | **O(1) worst-case** | O(n) | O(n) expected |
| Cuckoo hashing | **O(1) worst-case** | O(n) | O(n) expected |

---

## 9 — Complexity Cheat-Sheet

| Algorithm | Type | Expected Time | Worst Case | Space |
|---|---|---|---|---|
| Randomized Quicksort | Las Vegas | O(n log n) | O(n²) | O(log n) |
| Randomized Quickselect | Las Vegas | O(n) | O(n²) | O(1) |
| Reservoir Sampling | Las Vegas | O(n) | O(n) | O(k) |
| Skip List (search) | Las Vegas | O(log n) | O(n) | O(n) |
| Skip List (insert) | Las Vegas | O(log n) | O(n) | O(n) |
| Miller-Rabin Primality | Monte Carlo | O(k log² n) | O(k log² n) | O(1) |
| Karger's Min-Cut | Monte Carlo | O(V² log³ V) | O(V² log³ V) | O(V²) |
| Freivald's (AB=C?) | Monte Carlo | O(n²) | O(n²) | O(n) |
| Random Hashing (lookup) | — | O(1) expected | O(n) worst | O(n) |

---

## 10 — References

1. **Motwani & Raghavan**, *Randomized Algorithms* (Cambridge, 1995) — the
   definitive textbook on randomized algorithms.
2. **Cormen, Leiserson, Rivest, Stein (CLRS)**, *Introduction to Algorithms*,
   Chapter 5 (Probabilistic Analysis) and Chapter 7 (Quicksort).
3. **Mitzenmacher & Upfal**, *Probability and Computing* — accessible
   introduction to probabilistic methods in CS.
4. **Pugh, W.**, "Skip Lists: A Probabilistic Alternative to Balanced Trees",
   *Communications of the ACM*, 1990.
5. **Vitter, J.S.**, "Random Sampling with a Reservoir", *ACM TOMS*, 1985.
6. **Carter & Wegman**, "Universal Classes of Hash Functions",
   *JCSS*, 1979.

---

### Examples in This Chapter

| File | Description |
|---|---|
| [`examples/randomized-quicksort.py`](examples/randomized-quicksort.py) | Randomized quicksort + quickselect with comparison counting |
| [`examples/reservoir-sampling.py`](examples/reservoir-sampling.py) | Algorithm R with proof-of-correctness demonstration |
