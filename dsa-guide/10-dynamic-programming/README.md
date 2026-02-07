# 10 — Dynamic Programming

> _"Those who cannot remember the past are condemned to repeat it."_
> — George Santayana (and every DP algorithm designer)

Dynamic Programming (DP) is an algorithmic paradigm that solves complex problems
by breaking them into **overlapping subproblems**, solving each subproblem
**only once**, and storing the results for future use. It is one of the most
powerful and widely tested topics in algorithm design and competitive
programming.

---

## Table of Contents

1. [What Is Dynamic Programming?](#1-what-is-dynamic-programming)
2. [Two Key Properties](#2-two-key-properties)
3. [Memoization (Top-Down) vs Tabulation (Bottom-Up)](#3-memoization-top-down-vs-tabulation-bottom-up)
4. [State Design](#4-state-design)
5. [Space Optimization](#5-space-optimization)
6. [Classic Problems](#6-classic-problems)
   - 6.1 [Fibonacci Numbers](#61-fibonacci-numbers)
   - 6.2 [Climbing Stairs](#62-climbing-stairs)
   - 6.3 [0/1 Knapsack](#63-01-knapsack)
   - 6.4 [Unbounded Knapsack](#64-unbounded-knapsack)
   - 6.5 [Longest Common Subsequence (LCS)](#65-longest-common-subsequence-lcs)
   - 6.6 [Longest Increasing Subsequence (LIS)](#66-longest-increasing-subsequence-lis)
   - 6.7 [Edit Distance](#67-edit-distance)
   - 6.8 [Coin Change](#68-coin-change)
   - 6.9 [Matrix Chain Multiplication](#69-matrix-chain-multiplication)
7. [DP on Trees](#7-dp-on-trees)
8. [Bitmask DP](#8-bitmask-dp)
9. [Summary Cheat-Sheet](#9-summary-cheat-sheet)

---

## 1. What Is Dynamic Programming?

Dynamic Programming is **not** a single algorithm — it is a **problem-solving
strategy**. The core idea is deceptively simple:

> If a problem can be decomposed into smaller subproblems, and those
> subproblems overlap (i.e., the same subproblem is solved multiple times),
> then we can **cache** (store) the result of each subproblem the first time
> we compute it and **reuse** it whenever we need it again.

### When to use DP

A problem is a good candidate for DP when:

1. It asks for an **optimum** (min, max, longest, shortest, count).
2. It can be broken into **subproblems** that are themselves smaller instances
   of the same problem.
3. The subproblems **overlap** — a naïve recursive solution would recompute
   the same subproblem many times.
4. The problem has **optimal substructure** — an optimal solution to the whole
   problem contains optimal solutions to its subproblems.

---

## 2. Two Key Properties

### 2.1 Overlapping Subproblems

A problem has overlapping subproblems when the same subproblem appears
multiple times in the recursion tree.

**Example — Fibonacci recursion tree for F(5):**

```
                         F(5)
                       /      \
                    F(4)       F(3)        ← F(3) computed twice
                   /    \      /   \
                F(3)   F(2)  F(2)  F(1)    ← F(2) computed three times
               /   \   / \   / \
            F(2) F(1) F(1) F(0) F(1) F(0)
            / \
         F(1) F(0)
```

Without caching, computing F(n) takes **O(2ⁿ)** time. With DP, it takes
**O(n)** because each subproblem F(0)…F(n) is solved exactly once.

### 2.2 Optimal Substructure

A problem has optimal substructure if an **optimal solution** to the problem
can be constructed from optimal solutions of its subproblems.

**Example — Shortest Path:** If the shortest path from A → C goes through B,
then the sub-path A → B must itself be the shortest path from A to B.

**Counter-example — Longest Simple Path** in a general graph does **not** have
optimal substructure (the longest path from A to C through B does not
guarantee that A → B is the longest path from A to B, since paths must be
simple and share vertices).

---

## 3. Memoization (Top-Down) vs Tabulation (Bottom-Up)

There are two main implementation strategies for DP:

```
┌───────────────────────────────────────────────────────────────────────┐
│                        DP Implementation                             │
│                                                                      │
│   ┌─────────────────────────┐     ┌─────────────────────────────┐   │
│   │  MEMOIZATION (Top-Down) │     │   TABULATION (Bottom-Up)    │   │
│   │                         │     │                             │   │
│   │  • Start from the       │     │  • Start from the smallest  │   │
│   │    original problem     │     │    subproblems              │   │
│   │  • Recurse into sub-   │     │  • Iteratively build up     │   │
│   │    problems             │     │    to the answer            │   │
│   │  • Cache results in a   │     │  • Fill a table row by row  │   │
│   │    memo table / dict    │     │    (or cell by cell)        │   │
│   │  • Only solves needed   │     │  • Solves ALL subproblems   │   │
│   │    subproblems          │     │    (even if not needed)     │   │
│   │  • Recursion overhead   │     │  • No recursion overhead    │   │
│   │    (stack depth)        │     │  • Easier to space-optimize │   │
│   └─────────────────────────┘     └─────────────────────────────┘   │
└───────────────────────────────────────────────────────────────────────┘
```

### Comparison Table

| Aspect              | Memoization (Top-Down)        | Tabulation (Bottom-Up)         |
|---------------------|-------------------------------|--------------------------------|
| Direction           | Starts from `f(n)`            | Starts from `f(0)` or base     |
| Implementation      | Recursion + cache             | Iteration + table              |
| Subproblems solved  | Only those reachable from `n` | All subproblems up to `n`      |
| Stack overhead      | Yes (recursion depth)         | No                             |
| Space optimization  | Harder                        | Often straightforward          |
| Ease of coding      | Often more intuitive          | Sometimes more mechanical      |

### Side-by-Side — Fibonacci

```python
# ── Memoization (Top-Down) ──────────────
def fib_memo(n, memo={}):
    if n <= 1:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1) + fib_memo(n - 2)
    return memo[n]

# ── Tabulation (Bottom-Up) ──────────────
def fib_tab(n):
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]
```

---

## 4. State Design

The hardest part of DP is **defining the state**. A DP state encodes
everything you need to know about a subproblem to solve it. The process is:

### Step-by-Step Framework

```
 ┌──────────────────────────────────────────────────────────────────┐
 │  1. IDENTIFY what changes between subproblems                   │
 │     → These become your state variables (indices, capacities…)  │
 │                                                                  │
 │  2. DEFINE dp[state] = meaning                                  │
 │     → "dp[i] = the minimum cost to reach position i"            │
 │     → "dp[i][w] = max value using items 0..i with capacity w"   │
 │                                                                  │
 │  3. WRITE the recurrence (transition)                           │
 │     → dp[i] = min(dp[j] + cost(j, i)) for all valid j          │
 │                                                                  │
 │  4. IDENTIFY the base cases                                     │
 │     → dp[0] = 0, dp[1] = 1, etc.                               │
 │                                                                  │
 │  5. DETERMINE the evaluation order                              │
 │     → Make sure every state you depend on is computed first     │
 │                                                                  │
 │  6. EXTRACT the answer                                          │
 │     → Often dp[n], dp[n][W], max(dp), etc.                     │
 └──────────────────────────────────────────────────────────────────┘
```

### Common State Patterns

| Pattern                | State Variables       | Example Problems                         |
|------------------------|-----------------------|------------------------------------------|
| Linear (1D)           | `dp[i]`              | Fibonacci, Climbing Stairs, LIS          |
| Two-sequence (2D)     | `dp[i][j]`           | LCS, Edit Distance                       |
| Knapsack-type (2D)    | `dp[i][w]`           | 0/1 Knapsack, Subset Sum, Coin Change    |
| Interval (2D)         | `dp[i][j]` (range)   | Matrix Chain, Palindrome Partitioning    |
| Tree-shaped           | `dp[node]`           | Tree diameter, Independent Set on Trees  |
| Bitmask               | `dp[mask]`           | TSP, Assignment Problem                  |

---

## 5. Space Optimization

Many DP solutions use a 2D table where each row depends only on the
**previous row**. In such cases we can reduce space from O(n × m) to O(m)
by keeping only two rows (or even one row filled in reverse).

### Technique 1: Two-Row Trick

```
Full table:                Optimized (2 rows):
┌───┬───┬───┬───┬───┐     ┌───┬───┬───┬───┬───┐
│   │ 0 │ 1 │ 2 │ 3 │     │cur│   │   │   │   │  ← current row
├───┼───┼───┼───┼───┤     ├───┼───┼───┼───┼───┤
│ 0 │ 0 │ 0 │ 0 │ 0 │     │prv│   │   │   │   │  ← previous row
├───┼───┼───┼───┼───┤     └───┴───┴───┴───┴───┘
│ 1 │ 0 │   │   │   │     After each row, swap:
├───┼───┼───┼───┼───┤       prev, curr = curr, [0]*(m+1)
│ 2 │ 0 │   │   │   │
├───┼───┼───┼───┼───┤
│ 3 │ 0 │   │   │   │
└───┴───┴───┴───┴───┘
```

### Technique 2: Single-Row (Reverse Iteration)

For 0/1 Knapsack, if we iterate capacity **right to left**, we can use a
single 1D array because each cell only depends on values to its left in the
previous row (which haven't been overwritten yet).

```python
# Space-optimized 0/1 Knapsack
dp = [0] * (W + 1)
for i in range(n):
    for w in range(W, weights[i] - 1, -1):   # ← right to left
        dp[w] = max(dp[w], dp[w - weights[i]] + values[i])
```

---

## 6. Classic Problems

### 6.1 Fibonacci Numbers

| Property       | Value                        |
|----------------|------------------------------|
| State          | `dp[i]` = i-th Fibonacci     |
| Recurrence     | `dp[i] = dp[i-1] + dp[i-2]` |
| Base cases     | `dp[0] = 0, dp[1] = 1`      |
| Time           | O(n)                         |
| Space          | O(1) with optimization       |

```
Index:   0   1   2   3   4   5   6   7   8   9   10
Value:   0   1   1   2   3   5   8  13  21  34   55
              ↑   ↑
              └─+─┘ → dp[2] = dp[1] + dp[0] = 1 + 0 = 1
```

---

### 6.2 Climbing Stairs

> You can climb 1 or 2 stairs at a time. How many distinct ways to reach
> step n?

| Property       | Value                        |
|----------------|------------------------------|
| State          | `dp[i]` = ways to reach step i |
| Recurrence     | `dp[i] = dp[i-1] + dp[i-2]` |
| Base cases     | `dp[0] = 1, dp[1] = 1`      |
| Time           | O(n)                         |
| Space          | O(1) with optimization       |

This is structurally identical to Fibonacci!

```
Step:    0    1    2    3    4    5
Ways:    1    1    2    3    5    8
                   ↑
                   └── from step 0 (+2) or step 1 (+1)
```

---

### 6.3 0/1 Knapsack

> Given n items, each with a weight and a value, and a knapsack of capacity W,
> maximize the total value without exceeding W. Each item can be taken at most
> once.

| Property       | Value                                                    |
|----------------|----------------------------------------------------------|
| State          | `dp[i][w]` = max value using first i items, capacity w   |
| Recurrence     | `dp[i][w] = max(dp[i-1][w], dp[i-1][w - wt[i]] + val[i])` |
| Base cases     | `dp[0][w] = 0` for all w                                |
| Time           | O(n × W)                                                 |
| Space          | O(W) with 1D optimization                               |

**State transition diagram:**

```
For each item i, at capacity w, we have two choices:

              ┌─── SKIP item i ──→  dp[i-1][w]
              │
  dp[i][w] = max
              │
              └─── TAKE item i ──→  dp[i-1][w - wt[i]] + val[i]
                   (only if wt[i] ≤ w)
```

**Example DP table** (items: {wt=2,val=3}, {wt=3,val=4}, {wt=4,val=5}, W=5):

```
         Capacity →
         0   1   2   3   4   5
Item 0:  0   0   0   0   0   0    (no items)
Item 1:  0   0   3   3   3   3    (wt=2, val=3)
Item 2:  0   0   3   4   4   7    (wt=3, val=4)
Item 3:  0   0   3   4   5   7    (wt=4, val=5)
                                    ↑
                                    Answer = 7 (items 1 & 2)
```

→ See [examples/knapsack-dp.py](examples/knapsack-dp.py)

---

### 6.4 Unbounded Knapsack

Same as 0/1 Knapsack, but each item can be selected **unlimited** times.

| Property       | Value                                                    |
|----------------|----------------------------------------------------------|
| State          | `dp[w]` = max value achievable with capacity w           |
| Recurrence     | `dp[w] = max(dp[w], dp[w - wt[i]] + val[i])` ∀ items i |
| Base case      | `dp[0] = 0`                                              |
| Time           | O(n × W)                                                 |
| Space          | O(W)                                                     |

The key difference from 0/1 Knapsack: iterate capacity **left to right**
(allowing an item to be picked again).

```python
dp = [0] * (W + 1)
for w in range(1, W + 1):
    for i in range(n):
        if weights[i] <= w:
            dp[w] = max(dp[w], dp[w - weights[i]] + values[i])
```

---

### 6.5 Longest Common Subsequence (LCS)

> Given two strings X and Y, find the length of their longest common
> subsequence.

| Property       | Value                                                          |
|----------------|----------------------------------------------------------------|
| State          | `dp[i][j]` = LCS length of X[0..i-1] and Y[0..j-1]           |
| Recurrence     | If `X[i-1] == Y[j-1]`: `dp[i][j] = dp[i-1][j-1] + 1`        |
|                | Else: `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`               |
| Base cases     | `dp[0][j] = 0, dp[i][0] = 0`                                  |
| Time           | O(m × n)                                                       |
| Space          | O(min(m, n)) with optimization                                 |

**DP table for X = "ABCBDAB", Y = "BDCAB":**

```
        ""  B  D  C  A  B
    ""   0  0  0  0  0  0
     A   0  0  0  0  1  1
     B   0  1  1  1  1  2
     C   0  1  1  2  2  2
     B   0  1  1  2  2  3
     D   0  1  2  2  2  3
     A   0  1  2  2  3  3
     B   0  1  2  2  3  4
                         ↑
                    LCS length = 4  →  "BDAB" or "BCAB"
```

→ See [examples/lcs-table.md](examples/lcs-table.md)

---

### 6.6 Longest Increasing Subsequence (LIS)

> Find the length of the longest strictly increasing subsequence.

| Property       | Value                                              |
|----------------|----------------------------------------------------|
| State          | `dp[i]` = length of LIS ending at index i         |
| Recurrence     | `dp[i] = max(dp[j] + 1)` for all j < i where `a[j] < a[i]` |
| Base case      | `dp[i] = 1` for all i                             |
| Time           | O(n²) basic, O(n log n) with binary search         |
| Space          | O(n)                                               |

**Example: arr = [10, 9, 2, 5, 3, 7, 101, 18]**

```
Index:     0    1    2    3    4    5    6     7
Value:    10    9    2    5    3    7  101    18
dp[i]:     1    1    1    2    2    3    4     4

LIS length = 4  →  e.g., [2, 3, 7, 101] or [2, 5, 7, 18]
```

**O(n log n) approach** — maintain a "tails" array where `tails[i]` is the
smallest possible tail of an increasing subsequence of length `i + 1`:

```
Processing [10, 9, 2, 5, 3, 7, 101, 18]:
  10  → tails = [10]
   9  → tails = [9]          (replace 10)
   2  → tails = [2]          (replace 9)
   5  → tails = [2, 5]       (extend)
   3  → tails = [2, 3]       (replace 5)
   7  → tails = [2, 3, 7]    (extend)
 101  → tails = [2, 3, 7, 101]  (extend)
  18  → tails = [2, 3, 7, 18]   (replace 101)

Length of tails = 4  →  LIS length = 4
```

---

### 6.7 Edit Distance (Levenshtein Distance)

> Minimum number of operations (insert, delete, replace) to transform
> string A into string B.

| Property       | Value                                                          |
|----------------|----------------------------------------------------------------|
| State          | `dp[i][j]` = edit distance between A[0..i-1] and B[0..j-1]   |
| Recurrence     | If `A[i-1] == B[j-1]`: `dp[i][j] = dp[i-1][j-1]`            |
|                | Else: `dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])` |
| Base cases     | `dp[i][0] = i` (delete all), `dp[0][j] = j` (insert all)     |
| Time           | O(m × n)                                                       |
| Space          | O(min(m, n)) with optimization                                 |

**State transition diagram:**

```
                dp[i-1][j-1] ──→ dp[i-1][j]
                     │    ╲           │
                     │     ╲ replace  │ delete
                     │      ╲         ↓
                dp[i][j-1] ──→ dp[i][j]
                    insert
```

**DP table for A = "kitten", B = "sitting":**

```
        ""  s  i  t  t  i  n  g
    ""   0  1  2  3  4  5  6  7
     k   1  1  2  3  4  5  6  7
     i   2  2  1  2  3  4  5  6
     t   3  3  2  1  2  3  4  5
     t   4  4  3  2  1  2  3  4
     e   5  5  4  3  2  2  3  4
     n   6  6  5  4  3  3  2  3
                                ↑
                          Edit distance = 3
                          (substitute k→s, substitute e→i, insert g)
```

---

### 6.8 Coin Change

> Given coin denominations and a target amount, find (a) the minimum number
> of coins needed, or (b) the total number of ways to make that amount.

#### Minimum Coins

| Property       | Value                                                     |
|----------------|-----------------------------------------------------------|
| State          | `dp[a]` = min coins to make amount a                      |
| Recurrence     | `dp[a] = min(dp[a - c] + 1)` for each coin c ≤ a        |
| Base case      | `dp[0] = 0`                                               |
| Time           | O(amount × num_coins)                                     |
| Space          | O(amount)                                                  |

#### Number of Ways (Combinations)

| Property       | Value                                                     |
|----------------|-----------------------------------------------------------|
| State          | `dp[a]` = number of ways to make amount a                 |
| Recurrence     | `dp[a] += dp[a - c]` for each coin c                     |
| Base case      | `dp[0] = 1`                                               |
| Note           | Iterate coins in outer loop to count combinations (not permutations) |

**Example: coins = [1, 3, 4], amount = 6**

```
Minimum coins:

  Amount:  0   1   2   3   4   5   6
  dp:      0   1   2   1   1   2   2
                               ↑
                          dp[6] = 2  →  coins [3, 3]
```

→ See [examples/coin-change.py](examples/coin-change.py)

---

### 6.9 Matrix Chain Multiplication

> Given dimensions of n matrices, find the most efficient way to multiply
> them (minimizing total scalar multiplications).

| Property       | Value                                                             |
|----------------|-------------------------------------------------------------------|
| State          | `dp[i][j]` = min cost to multiply matrices i through j           |
| Recurrence     | `dp[i][j] = min(dp[i][k] + dp[k+1][j] + p[i-1]*p[k]*p[j])` for i ≤ k < j |
| Base case      | `dp[i][i] = 0` (single matrix, no multiplication)                |
| Time           | O(n³)                                                             |
| Space          | O(n²)                                                             |

**This is an interval DP** — we solve for increasingly larger subchains:

```
Chain length = 1:  dp[1][1] = 0,  dp[2][2] = 0,  dp[3][3] = 0, ...

Chain length = 2:  dp[1][2] = p0*p1*p2
                   dp[2][3] = p1*p2*p3

Chain length = 3:  dp[1][3] = min over k ∈ {1,2} of
                     (dp[1][k] + dp[k+1][3] + p0*pk*p3)

   ... and so on until dp[1][n].
```

**Filling order (diagonal by diagonal):**

```
     1    2    3    4
1  [ 0 ] [  ] [  ] [  ]     ← fill diagonal 0 (length 1)
2        [ 0 ] [  ] [  ]
3               [ 0 ] [  ]
4                      [ 0 ]

     1    2    3    4
1  [ 0 ] [L2] [  ] [  ]     ← fill diagonal 1 (length 2)
2        [ 0 ] [L2] [  ]
3               [ 0 ] [L2]
4                      [ 0 ]

     1    2    3    4
1  [ 0 ] [L2] [L3] [  ]     ← fill diagonal 2 (length 3)
2        [ 0 ] [L2] [L3]
3               [ 0 ] [L2]
4                      [ 0 ]

     1    2    3    4
1  [ 0 ] [L2] [L3] [L4]     ← fill diagonal 3 (length 4) — ANSWER
2        [ 0 ] [L2] [L3]
3               [ 0 ] [L2]
4                      [ 0 ]
```

---

## 7. DP on Trees

Tree DP combines DP with tree traversal. The subproblems are defined on
**subtrees**. Typically we do a post-order DFS: compute the answer for
children first, then combine them at the parent.

### Common Pattern

```
def dfs(node, parent):
    dp[node] = base_value
    for child in adj[node]:
        if child != parent:
            dfs(child, node)
            dp[node] = combine(dp[node], dp[child])
```

### Classic Examples

**Maximum Independent Set on a Tree:**

```
State:
  dp[v][0] = max independent set size in subtree(v) if v is NOT selected
  dp[v][1] = max independent set size in subtree(v) if v IS selected

Recurrence:
  dp[v][0] = Σ max(dp[child][0], dp[child][1])   ← children can be in or out
  dp[v][1] = 1 + Σ dp[child][0]                   ← children must be out

Answer: max(dp[root][0], dp[root][1])
```

**Tree Diameter:**

```
At each node v, track the two longest paths going down through children.
diameter = max over all v of (longest_path(v) + second_longest_path(v))
```

**Visualization — DP on a tree:**

```
            1
           / \
          2   3
         / \   \
        4   5   6

Post-order processing: 4 → 5 → 2 → 6 → 3 → 1

dp[4] = base
dp[5] = base
dp[2] = combine(dp[4], dp[5])
dp[6] = base
dp[3] = combine(dp[6])
dp[1] = combine(dp[2], dp[3])   ← final answer
```

---

## 8. Bitmask DP

When the state involves a **subset** of items (up to ~20 items), we can
represent the subset as a bitmask — an integer where bit i is 1 if item i
is in the subset.

### Key Operations

```
Check if item i is in mask:       mask & (1 << i)
Add item i to mask:               mask | (1 << i)
Remove item i from mask:          mask & ~(1 << i)
Iterate over all subsets of mask: submask = mask; while submask > 0:
                                      submask = (submask - 1) & mask
Count items in mask:              bin(mask).count('1')
```

### Classic Example — Travelling Salesman Problem (TSP)

> Find the shortest Hamiltonian cycle visiting all n cities exactly once.

| Property       | Value                                                            |
|----------------|------------------------------------------------------------------|
| State          | `dp[mask][i]` = min cost to visit cities in `mask`, ending at i  |
| Recurrence     | `dp[mask][i] = min(dp[mask ^ (1<<i)][j] + dist[j][i])` for j in mask, j ≠ i |
| Base case      | `dp[1][0] = 0` (start at city 0)                                |
| Time           | O(2ⁿ × n²)                                                      |
| Space          | O(2ⁿ × n)                                                       |

**Bitmask state example (n = 4 cities):**

```
mask = 0b1011 = 11  →  cities {0, 1, 3} visited

dp[0b1011][3] = min cost path visiting cities 0, 1, 3
                and currently at city 3

Transitions from dp[0b1011][3]:
  → dp[0b1111][2] = dp[0b1011][3] + dist[3][2]
    (visit city 2 next, mask becomes 0b1111)
```

### Assignment Problem

> Assign n workers to n jobs, minimizing total cost. Worker i can be
> assigned to job j at cost c[i][j].

```
dp[mask] = min cost to assign first popcount(mask) workers
           to the subset of jobs indicated by mask

dp[mask] = min over j in mask of:
    dp[mask ^ (1 << j)] + cost[popcount(mask) - 1][j]
```

---

## 9. Summary Cheat-Sheet

| Problem                    | State            | Time           | Space  | Key Insight                          |
|----------------------------|------------------|----------------|--------|--------------------------------------|
| Fibonacci / Climbing Stairs| `dp[i]`          | O(n)           | O(1)*  | Only need last two values            |
| 0/1 Knapsack              | `dp[i][w]`       | O(nW)          | O(W)*  | Reverse-iterate for 1D              |
| Unbounded Knapsack         | `dp[w]`          | O(nW)          | O(W)   | Forward-iterate (reuse items)        |
| LCS                        | `dp[i][j]`       | O(mn)          | O(n)*  | Match → diagonal +1, else max       |
| LIS                        | `dp[i]`          | O(n log n)*    | O(n)   | Binary search on tails array         |
| Edit Distance              | `dp[i][j]`       | O(mn)          | O(n)*  | Three operations: ins, del, rep      |
| Coin Change (min)          | `dp[a]`          | O(a × C)       | O(a)   | Try each coin denomination           |
| Coin Change (ways)         | `dp[a]`          | O(a × C)       | O(a)   | Outer loop over coins → combinations |
| Matrix Chain               | `dp[i][j]`       | O(n³)          | O(n²)  | Interval DP: expand chain length     |
| Tree DP                    | `dp[v]`          | O(n)           | O(n)   | Post-order DFS, children → parent    |
| Bitmask DP (TSP)           | `dp[mask][i]`    | O(2ⁿ n²)      | O(2ⁿ n)| Subset as bitmask                    |

*(\* = with space optimization)*

### Recipe for Solving Any DP Problem

```
1. Can I define this problem recursively?                    → Yes
2. Do subproblems overlap?                                   → Yes → Use DP
3. Define the STATE clearly (what dp[...] represents)
4. Write the RECURRENCE (how states relate)
5. Identify BASE CASES
6. Decide DIRECTION (top-down memo or bottom-up table)
7. Consider SPACE OPTIMIZATION
8. If needed, RECONSTRUCT the solution (backtrack through table)
```

---

## Examples in This Section

| File                                          | Description                              |
|-----------------------------------------------|------------------------------------------|
| [examples/knapsack-dp.py](examples/knapsack-dp.py) | 0/1 Knapsack — all approaches + item recovery |
| [examples/lcs-table.md](examples/lcs-table.md)     | LCS table walkthrough with diagrams      |
| [examples/coin-change.py](examples/coin-change.py) | Coin change — min coins & number of ways |

---

## Further Reading

- *Introduction to Algorithms* (CLRS), Chapters 14–15
- *Algorithm Design Manual* (Skiena), Chapter 10
- *Competitive Programming 3* (Halim), Chapter 3 & 4
- [TopCoder DP Tutorial](https://www.topcoder.com/thrive/articles/Dynamic%20Programming:%20From%20Novice%20to%20Advanced)
- [AtCoder Educational DP Contest](https://atcoder.jp/contests/dp)
