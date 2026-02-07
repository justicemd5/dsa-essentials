# Recursion Trees — Visual Analysis of Recursive Algorithms

> A **recursion tree** is a tree diagram where each node represents a single
> recursive call. The value at each node is the work done in that call
> *excluding* the recursive sub-calls. By summing the work across all levels,
> we can derive the total time complexity and discover the recurrence relation
> that governs the algorithm.

---

## Table of Contents

1. [How to Read a Recursion Tree](#1-how-to-read-a-recursion-tree)
2. [Factorial — Linear Recursion](#2-factorial--linear-recursion)
3. [Fibonacci — Overlapping Binary Recursion](#3-fibonacci--overlapping-binary-recursion)
4. [Binary Search — Logarithmic Recursion](#4-binary-search--logarithmic-recursion)
5. [Merge Sort — Balanced Binary Recursion](#5-merge-sort--balanced-binary-recursion)
6. [Tower of Hanoi — Exponential Recursion](#6-tower-of-hanoi--exponential-recursion)
7. [Summary — From Tree to Big-O](#7-summary--from-tree-to-big-o)
8. [Deriving Recurrence Relations from Trees](#8-deriving-recurrence-relations-from-trees)

---

## 1  How to Read a Recursion Tree

```
                    f(n)              ← root: the original call
                   /    \
              f(n/2)    f(n/2)        ← level 1: sub-problems
              /    \    /    \
          f(n/4) f(n/4) f(n/4) f(n/4) ← level 2
            ...   ...   ...   ...
            |     |     |     |
           f(1)  f(1)  f(1)  f(1)    ← leaves: base cases
```

### Key Components

| Component | Meaning |
|---|---|
| **Node label** | The argument(s) to the recursive call |
| **Node cost** | Work done at that node (excluding recursive calls) |
| **Branching factor** | Number of children per node (number of recursive calls) |
| **Depth** | Number of levels from root to deepest leaf |
| **Level cost** | Sum of all node costs at a given depth |
| **Total cost** | Sum of level costs across all levels |

### General Method

1. Draw the tree for the recurrence.
2. Compute the **cost at each level**.
3. Count the **number of levels** (the depth).
4. **Sum across all levels** to get the total time.

```
Total time = Σ (cost at level i)   for i = 0, 1, 2, ..., depth
```

---

## 2  Factorial — Linear Recursion

### Code

```python
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)
```

### Recurrence

```
T(n) = T(n-1) + O(1)
T(0) = O(1)
```

### Recursion Tree

```
factorial(5)          cost: O(1)  ← multiply by 5
    │
factorial(4)          cost: O(1)  ← multiply by 4
    │
factorial(3)          cost: O(1)  ← multiply by 3
    │
factorial(2)          cost: O(1)  ← multiply by 2
    │
factorial(1)          cost: O(1)  ← multiply by 1
    │
factorial(0)          cost: O(1)  ← base case, return 1

Depth: n + 1 levels (from n down to 0)
Branching factor: 1 (linear chain)
```

### Level-by-Level Analysis

```
Level    Call           Cost
─────    ────           ────
  0      factorial(5)   O(1)
  1      factorial(4)   O(1)
  2      factorial(3)   O(1)
  3      factorial(2)   O(1)
  4      factorial(1)   O(1)
  5      factorial(0)   O(1)
                        ─────
Total:                  (n+1) × O(1) = O(n)
```

### Complexity

| Metric | Value |
|---|---|
| Time | **O(n)** |
| Space (stack) | **O(n)** — n+1 frames on the call stack |

---

## 3  Fibonacci — Overlapping Binary Recursion

### Code

```python
def fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)
```

### Recurrence

```
T(n) = T(n-1) + T(n-2) + O(1)
T(0) = T(1) = O(1)
```

### Recursion Tree for fib(5)

```
                              fib(5)
                            /        \
                      fib(4)          fib(3)
                     /      \         /     \
                fib(3)    fib(2)   fib(2)  fib(1)
               /     \    /    \   /    \     |
           fib(2) fib(1) fib(1) fib(0) fib(1) fib(0)  1
           /    \    |     |      |      |      |
       fib(1) fib(0) 1     1      0      1      0
          |      |
          1      0
```

### Annotated Level Costs

```
Level  Nodes                                    Count   Cost/node  Level cost
─────  ─────                                    ─────   ─────────  ──────────
  0    fib(5)                                     1       O(1)       O(1)
  1    fib(4), fib(3)                             2       O(1)       O(2)
  2    fib(3), fib(2), fib(2), fib(1)             4       O(1)       O(4)
  3    fib(2), fib(1), fib(1), fib(0),            ≤8      O(1)       O(8)
       fib(1), fib(0), ─
  4    fib(1), fib(0), ...                        ≤16     O(1)       O(16)

Pattern: at most 2^k nodes at level k  →  geometric series
```

### Why the Tree Reveals Exponential Complexity

The tree is a **binary tree** (branching factor 2) with depth approximately
`n`. Although the tree is **not perfectly balanced** (the right subtree is
always one level shallower), the total number of nodes is:

```
Total nodes ≈ 2^0 + 2^1 + 2^2 + ... + 2^n = 2^(n+1) - 1

But more precisely, the number of calls = fib(n+1) - 1
which grows as φ^n / √5  where  φ = (1+√5)/2 ≈ 1.618
```

### Complexity

| Metric | Value |
|---|---|
| Time | **O(φⁿ) ≈ O(1.618ⁿ)** — exponential |
| Space (stack) | **O(n)** — maximum depth of the tree |
| Unique sub-problems | Only O(n) — massive redundancy! |

### The Redundancy Problem

```
fib(5) calls fib(3) ── 2 times
fib(5) calls fib(2) ── 3 times
fib(5) calls fib(1) ── 5 times
fib(5) calls fib(0) ── 3 times

This is why memoization / dynamic programming reduces it to O(n).
```

---

## 4  Binary Search — Logarithmic Recursion

### Code

```python
def binary_search(arr, target, lo, hi):
    if lo > hi:
        return -1
    mid = (lo + hi) // 2
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search(arr, target, mid + 1, hi)
    else:
        return binary_search(arr, target, lo, mid - 1)
```

### Recurrence

```
T(n) = T(n/2) + O(1)
T(1) = O(1)
```

### Recursion Tree for n = 16

Binary search only recurses on **one** side, so the tree is a single path:

```
bs(0..15)    search range = 16    cost: O(1)
    │
bs(0..7)     search range = 8     cost: O(1)
    │
bs(0..3)     search range = 4     cost: O(1)
    │
bs(0..1)     search range = 2     cost: O(1)
    │
bs(0..0)     search range = 1     cost: O(1)   ← base case

Depth: log₂(16) + 1 = 5 levels
Branching factor: 1 (only one recursive call)
```

### Level-by-Level Analysis

```
Level    Search range    Cost
─────    ────────────    ────
  0      n               O(1)
  1      n/2             O(1)
  2      n/4             O(1)
  ...    ...             ...
  k      n/2^k           O(1)

Depth k where n/2^k = 1  →  k = log₂(n)

Total cost = (log₂(n) + 1) × O(1) = O(log n)
```

### Complexity

| Metric | Value |
|---|---|
| Time | **O(log n)** |
| Space (stack) | **O(log n)** — one frame per level |

### Contrast with Linear Search

```
Linear search tree:           Binary search tree:

search(0..n)                  search(0..n)
    │                             │
search(1..n)                  search(0..n/2)
    │                             │
search(2..n)                  search(0..n/4)
    │                             │
   ...                           ...
    │                             │
search(n..n)                  search(k..k)

Depth: n                      Depth: log n
Time:  O(n)                   Time:  O(log n)
```

---

## 5  Merge Sort — Balanced Binary Recursion

### Code

```python
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)       # merge is O(n)
```

### Recurrence

```
T(n) = 2T(n/2) + O(n)
T(1) = O(1)
```

### Recursion Tree for n = 8

```
                        merge_sort([8 elems])             cost: cn    (merge)
                       /                     \
           merge_sort([4 elems])    merge_sort([4 elems])  cost: cn/2 + cn/2 = cn
              /           \            /           \
     ms([2])    ms([2])   ms([2])    ms([2])       cost: 4 × cn/4 = cn
      / \        / \        / \        / \
   ms  ms     ms  ms     ms  ms     ms  ms        cost: 8 × c = cn
   [1] [1]   [1] [1]   [1] [1]   [1] [1]          (base cases)
```

### Detailed Level Costs

```
Level  # nodes  Problem size/node  Cost/node   Level cost
─────  ───────  ─────────────────  ─────────   ──────────
  0       1          n               cn           cn
  1       2          n/2             cn/2         cn
  2       4          n/4             cn/4         cn
  3       8          n/8             cn/8         cn
  ...
  k      2^k        n/2^k           cn/2^k       cn

Depth: k where n/2^k = 1 → k = log₂(n)

Total = cn × (log₂(n) + 1) = O(n log n)
```

### Visual Summary

```
Level 0:  [────────────────────────────]    cn work (merge n elements)
Level 1:  [──────────────] [──────────────]    cn work (merge n/2 + n/2)
Level 2:  [───────] [───────] [───────] [───────]    cn work (merge n/4 × 4)
Level 3:  [──] [──] [──] [──] [──] [──] [──] [──]    cn work (merge n/8 × 8)
          ──────────────────────────────────────
          Each level does exactly cn total work.
          There are log₂(n) + 1 levels.
          Total: O(n log n)
```

### Complexity

| Metric | Value |
|---|---|
| Time | **O(n log n)** — same in best, worst, and average case |
| Space | **O(n)** — auxiliary space for merging + O(log n) stack |

### Why the Tree Proves O(n log n)

The key insight: **the total work at every level is the same (cn)**. This is
because we split into twice as many problems, each half the size, so the work
per level stays constant. Multiply by log₂(n) levels and you get O(n log n).

This is actually the **Master Theorem Case 2**: when `a = b^d` (here `2 = 2^1`),
the result is O(n^d log n) = O(n log n).

---

## 6  Tower of Hanoi — Exponential Recursion

### Code

```python
def hanoi(n, source, target, auxiliary):
    if n == 1:
        print(f"Move disk 1 from {source} to {target}")
        return
    hanoi(n - 1, source, auxiliary, target)       # move n-1 disks out of way
    print(f"Move disk {n} from {source} to {target}")  # move biggest disk
    hanoi(n - 1, auxiliary, target, source)        # move n-1 disks to target
```

### Recurrence

```
T(n) = 2T(n-1) + O(1)
T(1) = O(1)
```

### Recursion Tree for hanoi(4, A, C, B)

```
                              H(4,A,C,B)
                            /            \
                    H(3,A,B,C)          H(3,B,C,A)
                   /          \        /          \
            H(2,A,C,B)   H(2,C,B,A) H(2,B,A,C)  H(2,A,C,B)
            /      \      /      \    /      \     /      \
        H(1,..) H(1,..) H(1,..) H(1,..) H(1,..) H(1,..) H(1,..) H(1,..)
```

### Level-by-Level Analysis

```
Level  # nodes    Cost/node    Level cost
─────  ───────    ─────────    ──────────
  0       1         O(1)         O(1)
  1       2         O(1)         O(2)
  2       4         O(1)         O(4)
  3       8         O(1)         O(8)
  ...
  k      2^k        O(1)        O(2^k)

Depth: k = n - 1  (each level reduces n by 1)

Number of leaf nodes: 2^(n-1)

Total = 2^0 + 2^1 + 2^2 + ... + 2^(n-1)
      = 2^n - 1
      = O(2^n)
```

### Complexity

| Metric | Value |
|---|---|
| Time | **O(2ⁿ)** — optimal (it has been proven that 2ⁿ - 1 moves are required) |
| Space (stack) | **O(n)** — the tree is deep but we only follow one path at a time |

### Full Move Sequence for n = 3

```
                    H(3, A, C, B)
                   /              \
          H(2, A, B, C)      H(2, B, C, A)
           /        \          /        \
     H(1,A,C,B) H(1,C,B,A) H(1,B,A,C) H(1,A,C,B)

In-order traversal gives the move sequence:
  1. Move disk 1: A → C
  2. Move disk 2: A → B
  3. Move disk 1: C → B
  4. Move disk 3: A → C    ← the root's own work
  5. Move disk 1: B → A
  6. Move disk 2: B → C
  7. Move disk 1: A → C

Total moves: 2³ - 1 = 7  ✓
```

---

## 7  Summary — From Tree to Big-O

| Algorithm | Recurrence | Branch | Depth | Level Cost | Total |
|---|---|---|---|---|---|
| Factorial | T(n)=T(n-1)+O(1) | 1 | n | O(1) | **O(n)** |
| Fibonacci | T(n)=T(n-1)+T(n-2)+O(1) | 2 (unbal.) | n | ≤ O(2^k) | **O(φⁿ)** |
| Binary Search | T(n)=T(n/2)+O(1) | 1 | log n | O(1) | **O(log n)** |
| Merge Sort | T(n)=2T(n/2)+O(n) | 2 | log n | O(n) | **O(n log n)** |
| Tower of Hanoi | T(n)=2T(n-1)+O(1) | 2 | n | O(2^k) | **O(2ⁿ)** |

### Quick Rules of Thumb

```
Tree shape              Typical complexity
────────────            ──────────────────
Single chain            O(n) or O(log n) depending on step size
Balanced binary, O(n)
  work per level        O(n log n)
Balanced binary, O(1)
  work per node         O(n)  (n = number of leaves)
Full binary, depth n    O(2^n)
Unbalanced binary,
  depth n               O(φ^n) with golden-ratio branching
```

---

## 8  Deriving Recurrence Relations from Trees

A recursion tree can be "read backwards" to discover the recurrence:

### Step 1: Identify the root's work

Look at what the function does **before/after** its recursive calls.

```
merge_sort:  splits array, recurses, then merges → O(n) work at root
```

### Step 2: Identify the sub-problems

Count how many recursive calls are made and what argument each receives.

```
merge_sort:  2 calls, each on n/2 elements → 2T(n/2)
```

### Step 3: Write the recurrence

Combine: `T(n) = (# calls) × T(sub-problem size) + (root work)`

```
merge_sort:  T(n) = 2T(n/2) + O(n)
```

### Step 4: Solve using the tree (or the Master Theorem)

Draw the tree, compute level costs, and sum.

### Practice — Reading a Mystery Tree

```
                    f(n)           ← does O(n²) work
                   / | \
               f(n/3) f(n/3) f(n/3)    ← 3 sub-problems, each size n/3
              / | \   / | \   / | \
            ...     ...     ...

Recurrence: T(n) = 3T(n/3) + O(n²)

Level 0:  cost = cn²
Level 1:  3 nodes, each costs c(n/3)² = cn²/9  →  total = 3·cn²/9 = cn²/3
Level 2:  9 nodes, each costs c(n/9)² = cn²/81 →  total = 9·cn²/81 = cn²/9
...
Geometric series with ratio 1/3 → converges → dominated by root

Total ≈ cn² · (1 + 1/3 + 1/9 + ...) = cn² · 3/2 = O(n²)

Master Theorem: a=3, b=3, d=2. Since 3 < 3² (a < b^d), case 3 → O(n²)  ✓
```

### The Three Master Theorem Cases — Visualized

```
Case 1: Root-heavy          Case 2: Balanced           Case 3: Leaf-heavy
(work decreases)            (work constant)            (work increases)
─────────────────           ───────────────            ──────────────────

Level 0: ████████████       ████████████               ████
Level 1: ████████           ████████████               ████████
Level 2: ████               ████████████               ████████████████
Level 3: ██                 ████████████               ████████████████████████████████

Total ≈ root cost           Total ≈ height × level     Total ≈ leaf cost
O(n^d)                      O(n^d log n)               O(n^(log_b(a)))

Condition: a < b^d          Condition: a = b^d         Condition: a > b^d
```

---

## Appendix: ASCII Tree Drawing Conventions Used Here

```
Single child:           Binary:              Ternary:
     f(n)                f(n)                 f(n)
      │                 /    \               / | \
     f(n-1)          f(n/2) f(n/2)     f(n/3) f(n/3) f(n/3)

Pruned branch:         Solution leaf:
     ✗                      ✓
  (cut off)             (record it)
```
