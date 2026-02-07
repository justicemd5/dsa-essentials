# 8 · Divide and Conquer

> *"To solve a hard problem, break it into smaller problems that are easier to
> solve, solve each one, and combine the results."*

---

## Table of Contents

1. [The Divide‑and‑Conquer Paradigm](#1--the-divideandconquer-paradigm)
2. [Recurrence Relations & the Master Theorem](#2--recurrence-relations--the-master-theorem)
3. [Binary Search](#3--binary-search)
4. [Merge Sort](#4--merge-sort)
5. [Quicksort](#5--quicksort)
6. [Closest Pair of Points](#6--closest-pair-of-points)
7. [Karatsuba Multiplication](#7--karatsuba-multiplication)
8. [Summary & Comparison](#8--summary--comparison)
9. [Exercises](#9--exercises)
10. [Further Reading](#10--further-reading)

---

## 1 · The Divide‑and‑Conquer Paradigm

Every D&C algorithm follows exactly three steps:

| Step | What Happens | Analogy |
|-----------|-----------------------------------------------|-------------------------------|
| **Divide** | Split the problem into smaller sub‑problems | Tear a phone book in half |
| **Conquer** | Solve each sub‑problem recursively (or directly if small enough) | Look up a name in the half |
| **Combine** | Merge the sub‑solutions into the final answer | Tape the results together |

### Conceptual Flow

```
                    ┌───────────────────────┐
                    │   Original Problem     │
                    └───────────┬───────────┘
                         DIVIDE │
                 ┌──────────────┴──────────────┐
                 ▼                              ▼
        ┌────────────────┐            ┌────────────────┐
        │  Sub‑problem 1 │            │  Sub‑problem 2 │
        └───────┬────────┘            └───────┬────────┘
         DIVIDE │                      DIVIDE │
        ┌───────┴───────┐            ┌───────┴───────┐
        ▼               ▼            ▼               ▼
   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐
   │ Base    │   │ Base    │   │ Base    │   │ Base    │
   │ Case    │   │ Case    │   │ Case    │   │ Case    │
   └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘
        │CONQUER       │             │              │
        └──────┬───────┘             └──────┬───────┘
               │ COMBINE                    │ COMBINE
               ▼                            ▼
       ┌───────────────┐           ┌───────────────┐
       │  Partial Sol. │           │  Partial Sol. │
       └───────┬───────┘           └───────┬───────┘
               │                           │
               └─────────┬─────────────────┘
                  COMBINE │
                         ▼
               ┌──────────────────┐
               │  Final Solution  │
               └──────────────────┘
```

### When to Use D&C

* The problem can be broken into **independent** sub‑problems of the **same type**.
* Combining partial solutions is **efficient** (ideally linear or better).
* There is a clear **base case** (a trivially‑solvable small input).

### Key Properties

| Property | Description |
|---|---|
| **Optimal sub‑structure** | An optimal solution contains optimal solutions to sub‑problems. |
| **Independence** | Sub‑problems do not share state (contrast with dynamic programming). |
| **Reduction in size** | Each recursive call operates on a *strictly* smaller input. |

---

## 2 · Recurrence Relations & the Master Theorem

### 2.1 Recurrences from D&C

A D&C algorithm that divides a problem of size $n$ into $a$ sub‑problems each
of size $n / b$ and spends $f(n)$ time dividing and combining produces the
recurrence:

$$T(n) = a \, T\!\left(\frac{n}{b}\right) + f(n)$$

| Symbol | Meaning |
|--------|---------|
| $a$ | Number of recursive calls (sub‑problems) |
| $b$ | Factor by which the input shrinks |
| $f(n)$ | Cost of divide + combine steps |

### 2.2 The Master Theorem

Given $T(n) = a\,T(n/b) + \Theta(n^c \log^k n)$ with $a \ge 1$, $b > 1$,
define the **critical exponent**:

$$p = \log_b a$$

| Case | Condition | Solution |
|------|-----------|----------|
| **Case 1** — Recursion dominates | $c < p$ | $T(n) = \Theta(n^p)$ |
| **Case 2** — Even split | $c = p$ | $T(n) = \Theta(n^p \log^{k+1} n)$ |
| **Case 3** — Combine dominates | $c > p$ (and regularity condition) | $T(n) = \Theta(f(n))$ |

### 2.3 Master Theorem — Worked Examples

#### Example A: Merge Sort

$$T(n) = 2\,T(n/2) + \Theta(n)$$

* $a = 2,\; b = 2,\; f(n) = \Theta(n^1)$
* $p = \log_2 2 = 1$
* $c = 1 = p$ → **Case 2** with $k = 0$
* $T(n) = \Theta(n \log n)$ ✓

#### Example B: Binary Search

$$T(n) = 1\,T(n/2) + \Theta(1)$$

* $a = 1,\; b = 2,\; f(n) = \Theta(1) = \Theta(n^0)$
* $p = \log_2 1 = 0$
* $c = 0 = p$ → **Case 2** with $k = 0$
* $T(n) = \Theta(\log n)$ ✓

#### Example C: Karatsuba Multiplication

$$T(n) = 3\,T(n/2) + \Theta(n)$$

* $a = 3,\; b = 2,\; f(n) = \Theta(n^1)$
* $p = \log_2 3 \approx 1.585$
* $c = 1 < p$ → **Case 1**
* $T(n) = \Theta(n^{\log_2 3}) \approx \Theta(n^{1.585})$ ✓

#### Example D: Strassen's Matrix Multiplication

$$T(n) = 7\,T(n/2) + \Theta(n^2)$$

* $a = 7,\; b = 2,\; f(n) = \Theta(n^2)$
* $p = \log_2 7 \approx 2.807$
* $c = 2 < p$ → **Case 1**
* $T(n) = \Theta(n^{\log_2 7}) \approx \Theta(n^{2.807})$ ✓

### 2.4 Recursion‑Tree Intuition

For $T(n) = 2T(n/2) + cn$ (merge sort):

```
Level 0:           cn                                  cost = cn
                 /    \
Level 1:      cn/2    cn/2                             cost = cn
              / \      / \
Level 2:   cn/4 cn/4 cn/4 cn/4                        cost = cn
             ...    ...   ...  ...
              ⋮
Level k:   c  c  c  c  c  c  c  c  ... (n leaves)     cost = cn
           └──────────── n terms ──────────────┘

Height = log₂ n
Total  = cn · log₂ n  =  Θ(n log n)
```

---

## 3 · Binary Search

### 3.1 The Idea

Given a **sorted** array, repeatedly halve the search space by comparing the
target to the middle element.

```
Array:  [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
Target: 23

Step 1:  lo=0  hi=9  mid=4  →  A[4]=16 < 23  →  lo=5
         [2, 5, 8, 12, 16, | 23, 38, 56, 72, 91]
                              ^^^^^^^^^^^^^^^^^^ search here

Step 2:  lo=5  hi=9  mid=7  →  A[7]=56 > 23  →  hi=6
         [23, 38, 56, 72, 91]
          ^^^^^^^^ search here

Step 3:  lo=5  hi=6  mid=5  →  A[5]=23 = 23  →  FOUND at index 5 ✓
```

### 3.2 Variants

| Variant | Returns | Key Invariant |
|---------|---------|---------------|
| **Standard** | Index of target, or −1 | `A[lo] ≤ target ≤ A[hi]` |
| **Lower bound** | First index where `A[i] ≥ target` | `A[lo-1] < target ≤ A[hi]` |
| **Upper bound** | First index where `A[i] > target` | `A[lo-1] ≤ target < A[hi]` |
| **Rotated array** | Index in a rotated sorted array | One half is always sorted |

### 3.3 Complexity

| Metric | Value |
|--------|-------|
| Time (worst) | $O(\log n)$ |
| Time (best) | $O(1)$ — target is at the midpoint |
| Space | $O(1)$ iterative, $O(\log n)$ recursive |

> See [`examples/binary-search-variants.py`](examples/binary-search-variants.py)
> for full implementations of all variants.

---

## 4 · Merge Sort

### 4.1 Algorithm

1. **Divide** — split the array into two halves.
2. **Conquer** — recursively sort each half.
3. **Combine** — merge the two sorted halves into one sorted array.

### 4.2 Splitting and Merging — Visual Trace

```
             [38, 27, 43, 3, 9, 82, 10]
                    SPLIT
            /                     \
     [38, 27, 43, 3]         [9, 82, 10]
        SPLIT                    SPLIT
      /        \              /        \
  [38, 27]  [43, 3]      [9, 82]    [10]
   SPLIT     SPLIT        SPLIT       │
   /  \      /  \         /  \        │
 [38] [27] [43] [3]    [9] [82]    [10]
   \  /      \  /         \  /        │
   MERGE     MERGE        MERGE      │
 [27, 38]  [3, 43]      [9, 82]    [10]
      \      /              \        /
       MERGE                 MERGE
   [3, 27, 38, 43]       [9, 10, 82]
          \                  /
              MERGE
      [3, 9, 10, 27, 38, 43, 82]   ✓ sorted
```

### 4.3 Merge Procedure Detail

Merging `[3, 27, 38, 43]` and `[9, 10, 82]`:

```
Left:   [3, 27, 38, 43]    Right: [9, 10, 82]
         ^                          ^
         i                          j

Compare 3 < 9   →  output 3,   advance i
Compare 27 > 9  →  output 9,   advance j
Compare 27 > 10 →  output 10,  advance j
Compare 27 < 82 →  output 27,  advance i
Compare 38 < 82 →  output 38,  advance i
Compare 43 < 82 →  output 43,  advance i
Right remaining  →  output 82

Result: [3, 9, 10, 27, 38, 43, 82]
```

### 4.4 Complexity

| Metric | Value | Notes |
|--------|-------|-------|
| Time (all cases) | $\Theta(n \log n)$ | Always splits in half, always merges linearly |
| Space | $O(n)$ | Auxiliary array for merging |
| Stable | **Yes** | Equal elements preserve original order |
| In‑place | **No** | Requires $O(n)$ extra memory |

### 4.5 Inversion Counting

An **inversion** is a pair $(i, j)$ with $i < j$ and $A[i] > A[j]$.
Merge sort can count inversions during the merge step at no extra asymptotic
cost — every time we pick from the right half, all remaining elements in the
left half form inversions with it.

> See [`examples/merge-sort.py`](examples/merge-sort.py) for top‑down,
> bottom‑up, and inversion‑counting implementations.

---

## 5 · Quicksort

### 5.1 Algorithm

1. **Divide** — choose a **pivot** and **partition** the array so that elements
   ≤ pivot come before it and elements > pivot come after.
2. **Conquer** — recursively sort the two partitions.
3. **Combine** — nothing! The array is sorted in‑place after the recursive
   calls.

### 5.2 Lomuto Partitioning

Pivot is the **last** element. Pointer `i` tracks the boundary of the "≤ pivot"
region.

```
Array: [8, 3, 1, 7, 0, 10, 2]       pivot = 2

  j=0: A[0]=8 > 2   → skip
       [8, 3, 1, 7, 0, 10, 2]
        i

  j=1: A[1]=3 > 2   → skip
       [8, 3, 1, 7, 0, 10, 2]
        i

  j=2: A[2]=1 ≤ 2   → swap A[0]↔A[2], i++
       [1, 3, 8, 7, 0, 10, 2]
           i

  j=3: A[3]=7 > 2   → skip

  j=4: A[4]=0 ≤ 2   → swap A[1]↔A[4], i++
       [1, 0, 8, 7, 3, 10, 2]
              i

  j=5: A[5]=10 > 2  → skip

  Place pivot: swap A[2]↔A[6]
       [1, 0, 2, 7, 3, 10, 8]
              ^
            pivot in final position (index 2)

  Left partition:  [1, 0]        (indices 0..1)
  Right partition: [7, 3, 10, 8] (indices 3..6)
```

### 5.3 Hoare Partitioning

Two pointers start from opposite ends and walk toward each other, swapping
elements that are on the wrong side.

```
Array: [8, 3, 1, 7, 0, 10, 2]       pivot value = A[0] = 8

  i=0 →                          ← j=6

  Advance i until A[i] ≥ 8:  i stops at 0 (A[0]=8)
  Advance j until A[j] ≤ 8:  j stops at 6 (A[6]=2)
  Swap A[0]↔A[6]:   [2, 3, 1, 7, 0, 10, 8]
                      i                  j

  Advance i → i=5 (A[5]=10 ≥ 8)
  Advance j ← j=4 (A[4]=0 ≤ 8)
  i > j? No. Swap A[5]↔A[4]:  [2, 3, 1, 7, 10, 0, 8]
  Wait — let's redo correctly:

  After first swap: [2, 3, 1, 7, 0, 10, 8]
  i starts at 1, j starts at 5

  Advance i until A[i] ≥ 8:  i=5 (A[5]=10)
  Advance j until A[j] ≤ 8:  j=4 (A[4]=0)
  i > j → STOP.  Return j=4 as partition index.

  Left partition:  [2, 3, 1, 7, 0]  (indices 0..4)
  Right partition: [10, 8]           (indices 5..6)
```

> **Hoare does ~3× fewer swaps than Lomuto on average** and handles
> already‑sorted input better.

### 5.4 Quicksort Complexity

| Case | Pivot Selection | Recurrence | Time |
|------|----------------|------------|------|
| **Best** | Median every time | $T(n) = 2T(n/2) + \Theta(n)$ | $\Theta(n \log n)$ |
| **Average** | Random pivot | — | $\Theta(n \log n)$ |
| **Worst** | Always min/max | $T(n) = T(n-1) + \Theta(n)$ | $\Theta(n^2)$ |

**Space:** $O(\log n)$ average (stack depth), $O(n)$ worst case.

### 5.5 Quicksort vs Merge Sort

| Property | Quicksort | Merge Sort |
|----------|-----------|------------|
| Average time | $O(n \log n)$ | $\Theta(n \log n)$ |
| Worst time | $O(n^2)$ | $\Theta(n \log n)$ |
| Space | $O(\log n)$ in‑place | $O(n)$ auxiliary |
| Stable | No (standard) | Yes |
| Cache behaviour | Excellent (sequential access) | Good |
| Practical speed | Usually faster (small constant) | Predictable |

### 5.6 Three‑Way Partitioning (Dutch National Flag)

When the array contains many **duplicate** keys, standard two‑way partitioning
degrades. Three‑way partitioning divides into `< pivot`, `= pivot`, `> pivot`:

```
                lo          mid                 hi
                 ▼           ▼                   ▼
Array regions:  [ < pivot  | = pivot | unknown | > pivot ]
                 0      lo  lo    mid          hi      n-1
```

This makes quicksort $O(n)$ on arrays with $O(1)$ distinct keys.

> See [`examples/quicksort-analysis.md`](examples/quicksort-analysis.md) for
> in‑depth analysis, diagrams, and optimization techniques.

---

## 6 · Closest Pair of Points

### 6.1 Problem

Given $n$ points in the plane, find the pair with the smallest Euclidean
distance.

**Brute force:** $O(n^2)$ — check every pair.

### 6.2 D&C Approach

```
                    All Points
                    ┌─────────────────────────────┐
                    │  •    •      │   •       •   │
                    │     •    •   │      •        │
                    │  •       •   │   •     •     │
                    │        •     │          •    │
                    └──────────────┴──────────────┘
                      Left Half       Right Half

1. Sort points by x‑coordinate.
2. DIVIDE: split into left half (L) and right half (R).
3. CONQUER: find closest pair in L → δ_L
                    closest pair in R → δ_R
            δ = min(δ_L, δ_R)
4. COMBINE: check the "strip" of width 2δ around the dividing line.
            For each point in the strip, compare with at most 7 other
            points sorted by y‑coordinate.
```

### 6.3 The Strip Observation

```
            ◄── δ ──►◄── δ ──►
            ┌────────┬────────┐
            │        │        │  ▲
            │   •    │  •     │  │
            │     •  │     •  │  2δ
            │  •     │   •    │  │
            │        │        │  ▼
            └────────┴────────┘
              Left     Right
```

Within the strip, any point need only be compared to at most **7** subsequent
points (when sorted by y‑coordinate) — a geometric packing argument ensures
this constant bound.

### 6.4 Complexity

| Metric | Value |
|--------|-------|
| Time | $O(n \log n)$ if pre‑sorted by y, else $O(n \log^2 n)$ |
| Space | $O(n)$ |
| Recurrence | $T(n) = 2T(n/2) + O(n)$ |

---

## 7 · Karatsuba Multiplication

### 7.1 Problem

Multiply two $n$‑digit numbers. The grade‑school algorithm takes $O(n^2)$.

### 7.2 The Trick

Given two $n$‑digit numbers $x$ and $y$, write:

$$x = a \cdot 10^{n/2} + b, \qquad y = c \cdot 10^{n/2} + d$$

Then:

$$x \cdot y = ac \cdot 10^n + (ad + bc) \cdot 10^{n/2} + bd$$

Naively this requires **4** multiplications ($ac, ad, bc, bd$). Karatsuba's
insight:

$$ad + bc = (a + b)(c + d) - ac - bd$$

So we only need **3** multiplications: $ac$, $bd$, and $(a+b)(c+d)$.

### 7.3 Visual Breakdown

```
 x = 1234,   y = 5678,   n = 4

 a = 12,  b = 34,  c = 56,  d = 78

 Step 1:  ac   = 12 × 56  = 672
 Step 2:  bd   = 34 × 78  = 2652
 Step 3:  (a+b)(c+d) = 46 × 134 = 6164
 Step 4:  ad + bc = 6164 − 672 − 2652 = 2840

 Result:  672 × 10^4  +  2840 × 10^2  +  2652
        = 6720000  +  284000  +  2652
        = 7006652

 Check: 1234 × 5678 = 7006652 ✓
```

### 7.4 Complexity

| Metric | Value |
|--------|-------|
| Recurrence | $T(n) = 3\,T(n/2) + O(n)$ |
| Time | $O(n^{\log_2 3}) \approx O(n^{1.585})$ |
| Improvement | Beats $O(n^2)$ grade‑school for large $n$ |

---

## 8 · Summary & Comparison

| Algorithm | Divide | Conquer | Combine | Time | Space |
|-----------|--------|---------|---------|------|-------|
| **Binary Search** | Discard half | 1 sub‑problem | None | $O(\log n)$ | $O(1)$ |
| **Merge Sort** | Split in half | 2 sub‑problems | Merge | $\Theta(n \log n)$ | $O(n)$ |
| **Quicksort** | Partition | 2 sub‑problems | None | $O(n \log n)$ avg | $O(\log n)$ |
| **Closest Pair** | Split in half | 2 sub‑problems | Strip check | $O(n \log n)$ | $O(n)$ |
| **Karatsuba** | Split digits | 3 sub‑problems | Add & shift | $O(n^{1.585})$ | $O(n)$ |

### D&C Decision Flowchart

```mermaid
flowchart TD
    A[Can the problem be<br>split into independent<br>sub‑problems?] -->|Yes| B[Can sub‑solutions<br>be combined efficiently?]
    A -->|No| X[Consider DP or Greedy]
    B -->|Yes| C[Use Divide & Conquer]
    B -->|No| Y[Consider other approaches]
    C --> D{How does the input shrink?}
    D -->|Halved, 1 branch| E[Binary Search pattern<br>T = T n/2 + O 1]
    D -->|Halved, 2 branches| F[Merge Sort pattern<br>T = 2T n/2 + O n]
    D -->|Partitioned, 2 branches| G[Quicksort pattern<br>T = 2T n/2 + O n avg]
    D -->|Halved, 3 branches| H[Karatsuba pattern<br>T = 3T n/2 + O n]
```

---

## 9 · Exercises

### Warm‑Up

1. **Trace merge sort** on `[5, 1, 4, 2, 8]`. Draw every split and merge step.
2. **Apply the Master Theorem** to $T(n) = 4T(n/2) + n^2$.
3. **Implement** `lower_bound` using binary search. Verify on `[1,2,2,2,3,5]`
   with target 2 → answer should be index 1.

### Intermediate

4. Write a function that counts the number of inversions in an array in
   $O(n \log n)$ time using merge sort.
5. Implement quicksort with **median‑of‑three** pivot selection.
6. Given a sorted array rotated $k$ times, find $k$ in $O(\log n)$.

### Challenge

7. Implement the **closest pair of points** algorithm in 2D.
8. Implement **Karatsuba multiplication** for arbitrarily long integers
   represented as strings.
9. Prove that the merge step of merge sort maintains the invariant: "the output
   array contains the sorted union of the elements processed so far."

---

## 10 · Further Reading

| Resource | Topic |
|----------|-------|
| CLRS Chapter 4 | Divide‑and‑Conquer, Master Theorem |
| Sedgewick & Wayne, *Algorithms* 4th ed. Ch. 2 | Merge Sort, Quicksort |
| Kleinberg & Tardos Ch. 5 | D&C design patterns |
| *Algorithm Design Manual* (Skiena) §4 | Sorting & searching |
| [Visualgo — Sorting](https://visualgo.net/en/sorting) | Interactive merge/quick sort |

---

*Next chapter: [09 · Dynamic Programming →](../09-dynamic-programming/README.md)*
