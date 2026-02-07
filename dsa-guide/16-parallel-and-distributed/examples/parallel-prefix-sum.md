# Parallel Prefix Sum (Scan) — Detailed Walkthrough

## Overview

The **prefix sum** (also called **scan**) is one of the most important primitives
in parallel computing.  Given an array of $n$ elements and an associative binary
operator $\oplus$, the scan computes all partial "running totals."

| Variant | Definition | Example ($\oplus = +$, input $[1,3,5,7]$) |
|---------|------------|---------------------------------------------|
| **Inclusive scan** | $y_i = a_0 \oplus a_1 \oplus \cdots \oplus a_i$ | $[1, 4, 9, 16]$ |
| **Exclusive scan** | $y_i = a_0 \oplus a_1 \oplus \cdots \oplus a_{i-1}$, with $y_0 = \text{id}$ | $[0, 1, 4, 9]$ |

The sequential prefix sum runs in $O(n)$ time and $O(1)$ extra space.  The
parallel algorithm matches the $O(n)$ work while reducing the depth (span) to
$O(\log n)$.

---

## Sequential Prefix Sum (Baseline)

```
Algorithm: SequentialInclusiveScan(A, n, ⊕)
    y[0] = A[0]
    for i = 1 to n-1:
        y[i] = y[i-1] ⊕ A[i]
    return y
```

| Measure | Value |
|---------|-------|
| Work    | $n - 1$ operations |
| Depth   | $n - 1$ (fully sequential — each step depends on the previous) |

This is inherently sequential.  We need a different approach for parallelism.

---

## Blelloch's Work-Efficient Parallel Scan

Blelloch (1990) devised a two-phase algorithm that achieves:

| Measure | Value |
|---------|-------|
| Work    | $2(n - 1) = \Theta(n)$ |
| Depth   | $2 \log_2 n = \Theta(\log n)$ |

The algorithm operates **in-place** on the array and consists of:

1. **Up-Sweep (Reduce Phase)** — bottom-up reduction to compute partial sums.
2. **Down-Sweep (Distribution Phase)** — top-down distribution to compute all prefix sums.

We will trace both phases on the 8-element array:

$$A = [1, 3, 5, 7, 2, 4, 6, 8]$$

---

## Phase 1: Up-Sweep (Reduce)

At each level $d$ (from $0$ to $\log_2 n - 1$), for each index $i$ that is a
multiple of $2^{d+1}$:

$$A[i + 2^{d+1} - 1] \;\leftarrow\; A[i + 2^d - 1] \;\oplus\; A[i + 2^{d+1} - 1]$$

This builds a **reduction tree** from the leaves to the root.

### Step-by-Step Trace

**Initial array (indices 0–7):**

```
Index:    0    1    2    3    4    5    6    7
Value:  [ 1    3    5    7    2    4    6    8 ]
```

**Level d = 0** (stride = 2): Combine adjacent pairs.

```
Pairs:  (0,1)  (2,3)  (4,5)  (6,7)

  Index 0   Index 1   Index 2   Index 3   Index 4   Index 5   Index 6   Index 7
  [ 1 ]─────►[ 4 ]    [ 5 ]─────►[ 12]    [ 2 ]─────►[ 6 ]    [ 6 ]─────►[ 14]
         +3=4               +7=12              +4=6                +8=14

Array:  [ 1    4    5   12    2    6    6   14 ]
```

**Level d = 1** (stride = 4): Combine results from level 0.

```
Pairs:  (1,3)  (5,7)

  Index 1   Index 3                Index 5   Index 7
  [ 4 ]─────►[ 16]                [ 6 ]─────►[ 20]
         +12=16                         +14=20

Array:  [ 1    4    5   16    2    6    6   20 ]
```

**Level d = 2** (stride = 8): Combine into root.

```
Pairs:  (3,7)

  Index 3   Index 7
  [ 16]─────►[ 36]
         +20=36

Array:  [ 1    4    5   16    2    6    6   36 ]
```

### Up-Sweep Tree Diagram

```
UP-SWEEP (REDUCE) — reading from bottom to top

Level 3 (root):                         [36]
                                       /    \
                                      /      \
Level 2:                        [16]          [20]
                               /    \        /    \
                              /      \      /      \
Level 1:                   [4]      [12]  [6]     [14]
                          / \       / \   / \      / \
                         /   \     /   \ /   \    /   \
Level 0 (leaves):      [1]  [3] [5]  [7][2] [4] [6]  [8]

Each internal node = sum of its two children.
The root (36) holds the total sum of the entire array.
```

### Up-Sweep Work Count

| Level $d$ | Pairs processed | Operations |
|-----------|----------------|------------|
| 0         | $n/2 = 4$      | 4          |
| 1         | $n/4 = 2$      | 2          |
| 2         | $n/8 = 1$      | 1          |
| **Total** |                | $n/2 + n/4 + \cdots + 1 = n - 1 = 7$ |

---

## Phase 2: Down-Sweep (Distribute)

This phase computes the **exclusive** prefix sums by traversing from root to
leaves.

**Initialization:** Set the last element (root) to the identity element (0 for addition).

At each level $d$ (from $\log_2 n - 1$ down to $0$):

```
For each relevant index i:
    temp             = A[i + 2^d - 1]           // save left child
    A[i + 2^d - 1]   = A[i + 2^{d+1} - 1]      // left child ← parent
    A[i + 2^{d+1}-1] = temp ⊕ A[i + 2^{d+1}-1] // right child ← old left + parent
```

### Step-by-Step Trace

**After up-sweep, set root to 0:**

```
Array:  [ 1    4    5   16    2    6    6    0 ]
                                              ▲
                                         root = 0 (identity)
```

**Level d = 2** (stride = 8):

```
  Index 3: temp = 16
           A[3] = A[7] = 0         (left child gets parent)
           A[7] = 16 + 0 = 16      (right child gets old_left + parent)

Array:  [ 1    4    5    0    2    6    6   16 ]
```

```
                           [ 0 ]──────────────►[16]
                          (was 16,              (0 + 16 = 16)
                           now gets 0)
```

**Level d = 1** (stride = 4):

```
  Index 1: temp = 4
           A[1] = A[3] = 0         (left child gets parent)
           A[3] = 4 + 0 = 4        (right child gets old_left + parent)

  Index 5: temp = 6
           A[5] = A[7] = 16        (left child gets parent)
           A[7] = 6 + 16 = 22      (right child gets old_left + parent)

Array:  [ 1    0    5    4    2   16    6   22 ]
```

```
       [ 0 ]                              [16]
      /      \                           /     \
   [ 0 ]   [ 4 ]                     [16]    [22]
  (was 4,  (4+0=4)                  (was 6,  (6+16=22)
   now 0)                            now 16)
```

**Level d = 0** (stride = 2):

```
  Index 0: temp = 1
           A[0] = A[1] = 0
           A[1] = 1 + 0 = 1

  Index 2: temp = 5
           A[2] = A[3] = 4
           A[3] = 5 + 4 = 9

  Index 4: temp = 2
           A[4] = A[5] = 16
           A[5] = 2 + 16 = 18

  Index 6: temp = 6
           A[6] = A[7] = 22
           A[7] = 6 + 22 = 28

Array:  [ 0    1    4    9   16   18   22   28 ]
```

### Down-Sweep Tree Diagram

```
DOWN-SWEEP (DISTRIBUTE) — reading from top to bottom

Start:  Replace root with identity (0)

                             [0]                          (identity)
                            /    \
                           /      \
                        [0]        [16]                   d = 2
                       /    \     /    \
                      /      \   /      \
                   [0]      [4] [16]    [22]              d = 1
                  / \      / \   / \    /  \
                 /   \    /   \ /   \  /    \
               [0]  [1] [4]  [9][16][18][22][28]          d = 0 (result)

Result (exclusive scan):  [0, 1, 4, 9, 16, 18, 22, 28]
```

### Down-Sweep Work Count

| Level $d$ | Pairs processed | Operations (each pair = 1 add + 1 copy) |
|-----------|----------------|-----------------------------------------|
| 2         | 1              | 1 addition                              |
| 1         | 2              | 2 additions                             |
| 0         | 4              | 4 additions                             |
| **Total** |                | $1 + 2 + 4 = n - 1 = 7$ additions      |

---

## Complete Computation Summary

```
PARALLEL PREFIX SUM — FULL TRACE

Input:           [ 1,  3,  5,  7,  2,  4,  6,  8 ]

━━━ UP-SWEEP ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
d=0 (stride 2):  [ 1,  4,  5, 12,  2,  6,  6, 14 ]
d=1 (stride 4):  [ 1,  4,  5, 16,  2,  6,  6, 20 ]
d=2 (stride 8):  [ 1,  4,  5, 16,  2,  6,  6, 36 ]

━━━ SET ROOT = 0 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                  [ 1,  4,  5, 16,  2,  6,  6,  0 ]

━━━ DOWN-SWEEP ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
d=2 (stride 8):  [ 1,  4,  5,  0,  2,  6,  6, 16 ]
d=1 (stride 4):  [ 1,  0,  5,  4,  2, 16,  6, 22 ]
d=0 (stride 2):  [ 0,  1,  4,  9, 16, 18, 22, 28 ]

EXCLUSIVE SCAN:  [ 0,  1,  4,  9, 16, 18, 22, 28 ]

To get INCLUSIVE SCAN, shift left and append total:
INCLUSIVE SCAN:  [ 1,  4,  9, 16, 18, 22, 28, 36 ]
```

---

## Mermaid Diagram — Computation Phases

```mermaid
flowchart TB
    subgraph Input
        I["[1, 3, 5, 7, 2, 4, 6, 8]"]
    end

    subgraph UpSweep["Phase 1: Up-Sweep (Reduce)"]
        direction TB
        U0["d=0: Pair adjacent elements<br/>[1, <b>4</b>, 5, <b>12</b>, 2, <b>6</b>, 6, <b>14</b>]"]
        U1["d=1: Pair stride-4 elements<br/>[1, 4, 5, <b>16</b>, 2, 6, 6, <b>20</b>]"]
        U2["d=2: Final reduction<br/>[1, 4, 5, 16, 2, 6, 6, <b>36</b>]"]
        U0 --> U1 --> U2
    end

    subgraph SetRoot["Set Root = Identity"]
        SR["A[7] ← 0<br/>[1, 4, 5, 16, 2, 6, 6, <b>0</b>]"]
    end

    subgraph DownSweep["Phase 2: Down-Sweep (Distribute)"]
        direction TB
        D2["d=2: [1, 4, 5, <b>0</b>, 2, 6, 6, <b>16</b>]"]
        D1["d=1: [1, <b>0</b>, 5, <b>4</b>, 2, <b>16</b>, 6, <b>22</b>]"]
        D0["d=0: [<b>0</b>, <b>1</b>, <b>4</b>, <b>9</b>, <b>16</b>, <b>18</b>, <b>22</b>, <b>28</b>]"]
        D2 --> D1 --> D0
    end

    subgraph Result
        EX["Exclusive Scan: [0, 1, 4, 9, 16, 18, 22, 28]"]
        IN["Inclusive Scan:  [1, 4, 9, 16, 18, 22, 28, 36]"]
    end

    Input --> UpSweep
    UpSweep --> SetRoot
    SetRoot --> DownSweep
    DownSweep --> Result
```

---

## Converting Between Exclusive and Inclusive Scan

Given one variant, obtaining the other is trivial:

**Exclusive → Inclusive:**

$$\text{inclusive}[i] = \text{exclusive}[i] \oplus A[i]$$

(parallel map — $O(n)$ work, $O(1)$ depth)

**Inclusive → Exclusive:**

$$\text{exclusive}[i] = \begin{cases} \text{identity} & i = 0 \\ \text{inclusive}[i-1] & i > 0 \end{cases}$$

(shift right — $O(n)$ work, $O(1)$ depth)

---

## Hillis-Steele Scan (Alternative — Inclusive Scan)

An older, simpler algorithm (but **not** work-efficient):

```
Algorithm: HillisSteele(A, n, ⊕)
    for d = 0 to ⌈log₂ n⌉ - 1:
        for all i in parallel where i ≥ 2^d:
            A[i] = A[i - 2^d] ⊕ A[i]
```

### Trace (input $[1, 3, 5, 7, 2, 4, 6, 8]$):

```
Initial:   [ 1,  3,  5,  7,  2,  4,  6,  8 ]

d = 0 (offset 1):
  i=1: 1+3=4    i=2: 3+5=8    i=3: 5+7=12   i=4: 7+2=9
  i=5: 2+4=6    i=6: 4+6=10   i=7: 6+8=14
Result:    [ 1,  4,  8, 12,  9,  6, 10, 14 ]

d = 1 (offset 2):
  i=2: 1+8=9    i=3: 4+12=16  i=4: 8+9=17   i=5: 12+6=18
  i=6: 9+10=19  i=7: 6+14=20
Result:    [ 1,  4,  9, 16, 17, 18, 19, 20 ]

d = 2 (offset 4):
  i=4: 1+17=18  i=5: 4+18=22  i=6: 9+19=28  i=7: 16+20=36
Result:    [ 1,  4,  9, 16, 18, 22, 28, 36 ]  ✓ inclusive scan
```

| Measure | Value |
|---------|-------|
| Work    | $O(n \log n)$ — **not** work-efficient |
| Depth   | $O(\log n)$ |

Hillis-Steele is simpler but performs $\log n$ times more work.  Blelloch's
algorithm is preferred when processor count is limited.

---

## Comparison of Scan Algorithms

| Algorithm | Work | Depth | Work-Efficient? | Scan Type |
|-----------|------|-------|-----------------|-----------|
| Sequential | $O(n)$ | $O(n)$ | Yes | Inclusive |
| Hillis-Steele | $O(n \log n)$ | $O(\log n)$ | No | Inclusive |
| Blelloch (up/down sweep) | $O(n)$ | $O(\log n)$ | Yes | Exclusive |

---

## Applications of Parallel Prefix Sum

1. **Stream compaction / filtering:**
   Given a boolean predicate array, compute prefix sum to get destination
   indices, then scatter matching elements.

2. **Radix sort:**
   At each bit position, use scan to compute target positions for 0-bits and
   1-bits.

3. **Carry-lookahead addition:**
   Hardware adders use a form of parallel prefix to compute carries in
   $O(\log n)$ gate delay.

4. **Polynomial evaluation:**
   Horner's rule is sequential; segmented scan enables parallel evaluation.

5. **Solving tridiagonal systems:**
   Cyclic reduction uses scan-like patterns.

6. **Run-length encoding / decoding:**
   Scan provides destination offsets for expansion or compression.

---

## Pseudocode — Blelloch Scan (Complete)

```
Algorithm: BlellochExclusiveScan(A, n, ⊕, identity)

    // ─── Phase 1: Up-Sweep (Reduce) ───
    for d = 0 to log₂(n) - 1:
        stride = 2^(d+1)
        for all k in parallel where k < n / stride:
            i = k * stride
            A[i + stride - 1] = A[i + stride/2 - 1] ⊕ A[i + stride - 1]

    // ─── Phase 2: Down-Sweep ───
    A[n - 1] = identity

    for d = log₂(n) - 1 down to 0:
        stride = 2^(d+1)
        for all k in parallel where k < n / stride:
            i = k * stride
            temp              = A[i + stride/2 - 1]
            A[i + stride/2 - 1] = A[i + stride - 1]
            A[i + stride - 1]   = temp ⊕ A[i + stride - 1]

    return A   // now contains the exclusive scan
```

### Converting to Inclusive Scan

After the exclusive scan, compute in one parallel step:

```
    for all i in parallel:
        inclusive[i] = A[i] ⊕ original_input[i]
```

---

## Key Insight

> The parallel prefix sum is not just an algorithm — it is a **design pattern**.
> Whenever a problem looks inherently sequential because "each step depends on the
> previous step," ask: *"Can I reformulate this as a scan over an associative
> operator?"*  If yes, you immediately get $O(\log n)$ depth.

Examples of "hidden scans":

| Problem | Operator $\oplus$ |
|---------|--------------------|
| Prefix sum | $+$ |
| Running max | $\max$ |
| Line-of-sight | custom: $(max\_height, visible?)$ |
| Finite automaton simulation | function composition |
| Polynomial evaluation | matrix multiplication |
