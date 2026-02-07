# Quicksort — In‑Depth Analysis

> A thorough treatment of partitioning schemes, complexity analysis,
> the Dutch National Flag problem, and practical optimisations.

---

## Table of Contents

1. [Quicksort Overview](#1--quicksort-overview)
2. [Lomuto Partitioning](#2--lomuto-partitioning)
3. [Hoare Partitioning](#3--hoare-partitioning)
4. [Lomuto vs Hoare — Head‑to‑Head](#4--lomuto-vs-hoare--headtohead)
5. [Complexity Analysis](#5--complexity-analysis)
6. [Why Randomised Pivot Avoids the Worst Case](#6--why-randomised-pivot-avoids-the-worst-case)
7. [Quicksort vs Merge Sort](#7--quicksort-vs-merge-sort)
8. [The Dutch National Flag Problem (3‑Way Partitioning)](#8--the-dutch-national-flag-problem-3way-partitioning)
9. [Practical Optimisations](#9--practical-optimisations)
10. [Summary](#10--summary)

---

## 1 · Quicksort Overview

Quicksort is a comparison‑based, in‑place, divide‑and‑conquer sorting
algorithm invented by Tony Hoare in 1959.

```
quicksort(A, lo, hi):
    if lo < hi:
        p = partition(A, lo, hi)     ← pick pivot, rearrange
        quicksort(A, lo, p - 1)      ← sort left partition
        quicksort(A, p + 1, hi)      ← sort right partition
```

The key to performance is the **partition** step. Two classic schemes exist:
**Lomuto** and **Hoare**.

---

## 2 · Lomuto Partitioning

### Algorithm

* Choose the **last element** as pivot.
* Maintain index `i` — everything in `A[lo..i-1]` is ≤ pivot.
* Scan `j` from `lo` to `hi-1`. If `A[j] ≤ pivot`, swap `A[j]` with `A[i]`
  and increment `i`.
* Finally, swap pivot (`A[hi]`) into position `i`.

### Pseudocode

```
lomuto_partition(A, lo, hi):
    pivot = A[hi]
    i = lo
    for j = lo to hi - 1:
        if A[j] <= pivot:
            swap(A[i], A[j])
            i += 1
    swap(A[i], A[hi])
    return i
```

### Trace Diagram

```
Array: [7, 2, 1, 6, 8, 5, 3, 4]        pivot = 4
        ^                       ^
        i,j                    pivot

j=0: A[0]=7 > 4  → skip
     [7, 2, 1, 6, 8, 5, 3, 4]
      i  j

j=1: A[1]=2 ≤ 4  → swap A[0]↔A[1], i++
     [2, 7, 1, 6, 8, 5, 3, 4]
         i     j

j=2: A[2]=1 ≤ 4  → swap A[1]↔A[2], i++
     [2, 1, 7, 6, 8, 5, 3, 4]
            i        j

j=3: A[3]=6 > 4  → skip

j=4: A[4]=8 > 4  → skip

j=5: A[5]=5 > 4  → skip

j=6: A[6]=3 ≤ 4  → swap A[2]↔A[6], i++
     [2, 1, 3, 6, 8, 5, 7, 4]
               i              j

Place pivot: swap A[3]↔A[7]
     [2, 1, 3, 4, 8, 5, 7, 6]
               ^
          pivot at index 3

Left:  [2, 1, 3]        (all ≤ 4)
Right: [8, 5, 7, 6]     (all > 4)
```

### Invariant

At every step of the loop:

```
     lo            i            j            hi
      ▼            ▼            ▼             ▼
     ┌─────────┬──────────┬──────────┬───────┐
     │  ≤ piv  │  > piv   │ unseen   │ pivot │
     └─────────┴──────────┴──────────┴───────┘
      lo      i-1   i    j-1   j   hi-1   hi
```

---

## 3 · Hoare Partitioning

### Algorithm

* Choose the **first element** (or any element) as the pivot *value*.
* Two pointers `i` and `j` start from opposite ends.
* `i` moves right until it finds an element ≥ pivot.
* `j` moves left until it finds an element ≤ pivot.
* If `i < j`, swap `A[i]` and `A[j]`.
* When `i ≥ j`, return `j` as the partition boundary.

### Pseudocode

```
hoare_partition(A, lo, hi):
    pivot = A[lo]
    i = lo - 1
    j = hi + 1
    while True:
        do: i += 1  while A[i] < pivot
        do: j -= 1  while A[j] > pivot
        if i >= j:
            return j
        swap(A[i], A[j])
```

### Trace Diagram

```
Array: [7, 2, 1, 6, 8, 5, 3, 4]     pivot value = 7

i starts at -1, j starts at 8  (will be incremented/decremented first)

Round 1:
  i → 0  (A[0]=7 ≥ 7, stop)
  j ← 7  (A[7]=4 ≤ 7, stop)
  i < j → swap A[0]↔A[7]
  [4, 2, 1, 6, 8, 5, 3, 7]
   i                    j

Round 2:
  i → 4  (skip 2,1,6 — all <7; stop at A[4]=8 ≥ 7)
  j ← 6  (A[6]=3 ≤ 7, stop)
  i < j → swap A[4]↔A[6]
  [4, 2, 1, 6, 3, 5, 8, 7]
                  i     j

Round 3:
  i → 5  (A[5]=5 < 7 → skip; wait — 5 < 7 so keep going → i=6, A[6]=8 ≥ 7)
  j ← 5  (A[5]=5 ≤ 7, stop)
  i(6) ≥ j(5) → STOP.  Return j = 5.

  Left partition:  A[0..5] = [4, 2, 1, 6, 3, 5]   (all ≤ 7)
  Right partition: A[6..7] = [8, 7]                 (all ≥ 7)
```

### Invariant

```
     lo                              hi
      ▼                               ▼
     ┌──────────┬────────┬────────────┐
     │  ≤ piv   │ unseen │   ≥ piv    │
     └──────────┴────────┴────────────┘
      lo      i-1  i   j  j+1       hi
```

**Important:** Hoare's partition does NOT place the pivot in its final
position. The recursion must be `quicksort(A, lo, j)` and
`quicksort(A, j+1, hi)`, NOT `quicksort(A, lo, j-1)`.

---

## 4 · Lomuto vs Hoare — Head‑to‑Head

| Property | Lomuto | Hoare |
|----------|--------|-------|
| Pivot position | Last element | First element (typically) |
| Pivot placed correctly? | Yes — at return index | No — only a boundary returned |
| Number of swaps (avg) | ≈ n/2 per partition | ≈ n/6 per partition |
| Number of comparisons | ≈ n per partition | ≈ n per partition |
| Already‑sorted input | O(n²) with last‑element pivot | Better — boundary near middle |
| Equal elements | Poor — all go to one side | Better — split more evenly |
| Ease of implementation | Simpler | Slightly trickier (off‑by‑one) |
| Used in practice | Teaching, simple code | Most production implementations |

### Swap Count Comparison (average case)

```
           Lomuto             Hoare
n=100      ~50 swaps          ~17 swaps
n=1000     ~500 swaps         ~167 swaps
n=10000    ~5000 swaps        ~1667 swaps

Hoare performs ≈ 3× fewer swaps on average.
```

---

## 5 · Complexity Analysis

### 5.1 Best Case — $O(n \log n)$

The pivot always lands at (or near) the median, splitting the array into two
equal halves.

```
Recurrence: T(n) = 2 T(n/2) + Θ(n)
By Master Theorem (Case 2): T(n) = Θ(n log n)
```

Recursion tree:
```
Level 0:  ──────────── n ────────────    cost = cn
Level 1:  ──── n/2 ────  ──── n/2 ────  cost = cn
Level 2:  ─ n/4 ─ ─ n/4 ─ ─ n/4 ─ ─ n/4 ─  cost = cn
  ...                                        ...
Level k:  1 1 1 1 1 1 ... 1 (n leaves)  cost = cn

Height = log₂ n
Total  = cn log n = Θ(n log n)
```

### 5.2 Worst Case — $O(n^2)$

The pivot is always the minimum or maximum element, producing one partition of
size $n-1$ and one of size $0$.

This happens when:
* The array is **already sorted** (with Lomuto, pivot = last = max).
* The array is **reverse sorted** (with Lomuto, pivot = last = min).
* All elements are **equal** (with Lomuto).

```
Recurrence: T(n) = T(n-1) + T(0) + Θ(n)
                  = T(n-1) + Θ(n)
Solution:   T(n) = Θ(n²)

Recursion "tree" (actually a chain):

Level 0:  ──────── n ────────     cost = cn
Level 1:  ─────── n-1 ───────    cost = c(n-1)
Level 2:  ────── n-2 ──────      cost = c(n-2)
  ...                            ...
Level n-1:  ── 1 ──              cost = c

Total = c(n + n-1 + n-2 + ... + 1) = cn(n+1)/2 = Θ(n²)
```

### 5.3 Average Case — $O(n \log n)$

If pivots are chosen uniformly at random, the expected running time is
$\Theta(n \log n)$. The proof uses linearity of expectation:

$$E[\text{comparisons}] = \sum_{i=1}^{n} \sum_{j=i+1}^{n} \frac{2}{j - i + 1} = O(n \ln n)$$

Intuitively, even "bad" pivots (outside the middle 50%) occur only half the
time. On average, after a constant number of partitions, the problem size halves.

### 5.4 Space Complexity

| Case | Stack Depth | Space |
|------|-------------|-------|
| Best | $O(\log n)$ | $O(\log n)$ |
| Worst | $O(n)$ | $O(n)$ |
| Average | $O(\log n)$ | $O(\log n)$ |

**Tail‑call optimisation** (always recurse on the smaller partition first, then
iterate on the larger) guarantees $O(\log n)$ stack space even in the worst
case.

---

## 6 · Why Randomised Pivot Avoids the Worst Case

### The Problem

Deterministic pivot selection (e.g. always first or always last) is vulnerable
to adversarial inputs. A malicious user (or just bad luck) can construct an
input that forces $O(n^2)$.

### The Solution

**Pick the pivot uniformly at random** from `A[lo..hi]`.

```
randomised_partition(A, lo, hi):
    r = random integer in [lo, hi]
    swap(A[r], A[hi])            ← move random pivot to end
    return lomuto_partition(A, lo, hi)
```

### Why It Works

* For **any** fixed input, the *expected* number of comparisons is
  $O(n \log n)$.
* No specific input can consistently trigger worst‑case behaviour because the
  pivot is chosen *after* the input is fixed.
* The probability of getting a "bad" split (e.g. 1:n−1) in any single
  partition is at most $2/n$. The probability of getting $k$ consecutive bad
  splits is $(2/n)^k$, which is exponentially small.

### Probability of Worst Case

$$P\!\left[\text{all } n \text{ partitions are worst-case}\right] = \left(\frac{2}{n}\right)^n \to 0$$

In practice, randomised quicksort is almost always $O(n \log n)$.

---

## 7 · Quicksort vs Merge Sort

| Property | Quicksort | Merge Sort |
|----------|-----------|------------|
| **Best case** | $O(n \log n)$ | $\Theta(n \log n)$ |
| **Average case** | $O(n \log n)$ | $\Theta(n \log n)$ |
| **Worst case** | $O(n^2)$ | $\Theta(n \log n)$ |
| **Space** | $O(\log n)$ in-place | $O(n)$ auxiliary |
| **Stable** | No (standard) | Yes |
| **Adaptive** | No (standard) | No (standard) |
| **Cache performance** | Excellent — sequential access | Good, but copies data |
| **Constant factor** | Small (~1.39 n lg n comparisons avg) | Larger (~n lg n comparisons) |
| **Parallelism** | Partition is sequential | Merge is easily parallelised |
| **Use case** | General‑purpose in‑memory sort | External sort, stable sort needed |

### Why Quicksort Is Often Faster in Practice

1. **Cache locality:** Quicksort accesses elements sequentially in memory.
   Merge sort copies data to auxiliary arrays, causing extra cache misses.
2. **Fewer data movements:** Quicksort performs swaps; merge sort performs
   copies to/from a buffer. Swaps are often cheaper.
3. **Branch prediction:** The inner loop of quicksort (`while A[i] < pivot`)
   is very predictable to modern CPUs.
4. **No allocation overhead:** Quicksort needs no auxiliary array.

### When to Prefer Merge Sort

* When **worst‑case O(n log n)** is required (safety‑critical systems).
* When **stability** is required.
* For **external sorting** (data on disk) — merge sort's sequential I/O
  pattern maps well to disk.
* For **linked lists** — merge sort needs no random access; quicksort does.

---

## 8 · The Dutch National Flag Problem (3‑Way Partitioning)

### 8.1 Motivation

When the input contains many **duplicate keys**, two‑way partitioning degrades:

```
Array: [4, 4, 4, 4, 4, 4, 4]    pivot = 4

Lomuto puts ALL elements in the "≤ pivot" partition.
Result: partition of size n-1 and size 0 → O(n²)!
```

### 8.2 The Algorithm (Dijkstra)

Maintain three regions: `< pivot`, `= pivot`, `> pivot`.

```
dutch_national_flag(A, lo, hi):
    pivot = A[lo]     (or use median-of-three, random, etc.)
    lt = lo           ← boundary of "< pivot"
    gt = hi           ← boundary of "> pivot"
    mid = lo          ← current pointer

    while mid <= gt:
        if A[mid] < pivot:
            swap(A[lt], A[mid])
            lt += 1
            mid += 1
        elif A[mid] > pivot:
            swap(A[mid], A[gt])
            gt -= 1
            # don't advance mid — the swapped element is unseen
        else:  # A[mid] == pivot
            mid += 1

    # Now: A[lo..lt-1] < pivot, A[lt..gt] == pivot, A[gt+1..hi] > pivot
    return lt, gt
```

### 8.3 Trace Diagram

```
Array: [4, 9, 4, 4, 1, 9, 4, 1]    pivot = 4

Initial:
   lt=0  mid=0                     gt=7
    ▼     ▼                          ▼
   [4,    9,   4,   4,   1,   9,   4,   1]

Step 1: A[0]=4 == pivot → mid++
   lt=0       mid=1                 gt=7
    ▼          ▼                     ▼
   [4,    9,   4,   4,   1,   9,   4,   1]

Step 2: A[1]=9 > pivot → swap A[1]↔A[7], gt--
   lt=0       mid=1            gt=6
    ▼          ▼                ▼
   [4,    1,   4,   4,   1,   9,   4,   9]

Step 3: A[1]=1 < pivot → swap A[0]↔A[1], lt++, mid++
      lt=1       mid=2            gt=6
       ▼          ▼                ▼
   [1,    4,   4,   4,   1,   9,   4,   9]

Step 4: A[2]=4 == pivot → mid++
      lt=1            mid=3       gt=6
       ▼               ▼          ▼
   [1,    4,   4,   4,   1,   9,   4,   9]

Step 5: A[3]=4 == pivot → mid++
      lt=1                 mid=4  gt=6
       ▼                    ▼     ▼
   [1,    4,   4,   4,   1,   9,   4,   9]

Step 6: A[4]=1 < pivot → swap A[1]↔A[4], lt++, mid++
         lt=2                 mid=5  gt=6
          ▼                    ▼     ▼
   [1,    1,   4,   4,   4,   9,   4,   9]

Step 7: A[5]=9 > pivot → swap A[5]↔A[6], gt--
         lt=2                 mid=5  gt=5
          ▼                    ▼  ▼
   [1,    1,   4,   4,   4,   4,   9,   9]

Step 8: A[5]=4 == pivot → mid++
         lt=2                      mid=6  gt=5
          ▼                         ▼
   [1,    1,   4,   4,   4,   4,   9,   9]

mid(6) > gt(5) → STOP.

Result:  < pivot: [1, 1]       (indices 0..1)
         = pivot: [4, 4, 4, 4] (indices 2..5)
         > pivot: [9, 9]       (indices 6..7)
```

### 8.4 Complexity with 3‑Way Partitioning

| Scenario | Two‑Way | Three‑Way |
|----------|---------|-----------|
| All distinct | $O(n \log n)$ | $O(n \log n)$ |
| $O(1)$ distinct values | $O(n^2)$ | $O(n)$ |
| $k$ distinct values | $O(n \log n)$ | $O(n \log k)$ |

Three‑way partitioning is entropy‑optimal for duplicate‑heavy inputs.

---

## 9 · Practical Optimisations

### 9.1 Median‑of‑Three Pivot Selection

Instead of picking the first, last, or random element, use the **median of
the first, middle, and last** elements.

```
median_of_three(A, lo, hi):
    mid = (lo + hi) // 2
    if A[lo] > A[mid]:  swap(A[lo], A[mid])
    if A[lo] > A[hi]:   swap(A[lo], A[hi])
    if A[mid] > A[hi]:  swap(A[mid], A[hi])
    # Now A[lo] ≤ A[mid] ≤ A[hi]
    swap(A[mid], A[hi-1])  # place pivot at hi-1 for Lomuto-like partition
    return A[hi-1]
```

Benefits:
* Avoids worst case on **sorted, reverse‑sorted, and pipe‑organ** inputs.
* Costs only 3 comparisons — negligible overhead.
* Reduces average comparisons by ~5% compared to random pivot.

### 9.2 Insertion Sort for Small Sub‑arrays

Below a threshold (typically 10–20 elements), insertion sort outperforms
quicksort due to lower overhead (no recursion, no partitioning, good cache
behaviour).

```
quicksort_optimised(A, lo, hi):
    if hi - lo < INSERTION_THRESHOLD:
        insertion_sort(A, lo, hi)
        return
    p = partition(A, lo, hi)
    quicksort_optimised(A, lo, p - 1)
    quicksort_optimised(A, p + 1, hi)
```

Typical speed improvement: **10–15%** on random data.

### 9.3 Tail‑Call Elimination

Always recurse on the **smaller** partition first, then **iterate** on the
larger one. This guarantees $O(\log n)$ stack depth.

```
quicksort_tail(A, lo, hi):
    while lo < hi:
        p = partition(A, lo, hi)
        if p - lo < hi - p:
            quicksort_tail(A, lo, p - 1)
            lo = p + 1       ← iterate instead of recurse
        else:
            quicksort_tail(A, p + 1, hi)
            hi = p - 1       ← iterate instead of recurse
```

### 9.4 Introspective Sort (Introsort)

Used by many standard libraries (C++ `std::sort`, .NET `Array.Sort`).

1. Start with quicksort.
2. If recursion depth exceeds $2 \lfloor \log_2 n \rfloor$, **switch to
   heapsort** to guarantee $O(n \log n)$ worst case.
3. For small sub‑arrays, switch to **insertion sort**.

```
introsort(A, lo, hi, depth_limit):
    n = hi - lo + 1
    if n < 16:
        insertion_sort(A, lo, hi)
    elif depth_limit == 0:
        heapsort(A, lo, hi)
    else:
        p = partition(A, lo, hi)
        introsort(A, lo, p - 1, depth_limit - 1)
        introsort(A, p + 1, hi, depth_limit - 1)
```

### 9.5 Summary of Optimisations

| Optimisation | Benefit | Overhead |
|-------------|---------|----------|
| Median‑of‑three | Better pivots, avoids sorted‑input worst case | 3 comparisons |
| Insertion sort cutoff | Faster on small arrays | Threshold tuning |
| Tail‑call elimination | $O(\log n)$ guaranteed stack depth | Minor code change |
| 3‑way partitioning | Handles duplicates efficiently | Slightly more complex partition |
| Introsort | $O(n \log n)$ worst‑case guarantee | Heapsort fallback |

---

## 10 · Summary

```
┌──────────────────────────────────────────────────────────────────┐
│                        QUICKSORT                                 │
│                                                                  │
│  Average: O(n log n)    Worst: O(n²)    Space: O(log n)         │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  PARTITIONING SCHEMES                                    │    │
│  │                                                          │    │
│  │  Lomuto:   simple, more swaps, poor on duplicates        │    │
│  │  Hoare:    fewer swaps, faster, slightly tricky          │    │
│  │  3‑Way:    handles duplicates, entropy‑optimal           │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  PIVOT SELECTION                                         │    │
│  │                                                          │    │
│  │  Fixed:            vulnerable to adversarial input        │    │
│  │  Random:           O(n log n) expected for any input      │    │
│  │  Median‑of‑three:  good practical choice, avoids sorted   │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  OPTIMISATIONS                                           │    │
│  │                                                          │    │
│  │  Insertion sort cutoff  →  10–15% speedup                │    │
│  │  Tail‑call elimination  →  O(log n) stack guarantee      │    │
│  │  Introsort fallback     →  O(n log n) worst‑case         │    │
│  └─────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

**Key Takeaways:**

1. Quicksort is the fastest *general‑purpose* comparison sort in practice.
2. Randomised pivot or median‑of‑three eliminates adversarial worst cases.
3. 3‑way partitioning is essential for inputs with duplicate keys.
4. Combining quicksort with insertion sort and heapsort (introsort) yields a
   robust, production‑quality algorithm.
5. Despite its $O(n^2)$ worst case, randomised quicksort's **expected** time
   is $O(n \log n)$ for **any** input distribution.
