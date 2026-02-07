# 03 — Algorithm Analysis

> *How do we measure the efficiency of an algorithm? This section covers the mathematical framework for analyzing time and space complexity.*

---

## Table of Contents

1. [Why Analyze Algorithms?](#1-why-analyze-algorithms)
2. [Time and Space Complexity](#2-time-and-space-complexity)
3. [Asymptotic Notation](#3-asymptotic-notation)
4. [Best, Average, and Worst Case](#4-best-average-and-worst-case)
5. [Amortized Analysis](#5-amortized-analysis)
6. [Empirical Benchmarking](#6-empirical-benchmarking)
7. [Examples](#7-examples)

---

## 1. Why Analyze Algorithms?

Two correct algorithms for the same problem can differ by orders of magnitude in performance:

```
Problem: Sort 1,000,000 elements

┌────────────────────────┬──────────────────┬─────────────┐
│ Algorithm              │ Time Complexity  │ ~Operations │
├────────────────────────┼──────────────────┼─────────────┤
│ Bubble Sort            │ O(n²)            │ 10¹²        │
│ Merge Sort             │ O(n log n)       │ 2 × 10⁷     │
│ Radix Sort (d digits)  │ O(d·n)           │ ~10⁷        │
└────────────────────────┴──────────────────┴─────────────┘

At 10⁹ operations/second:
  Bubble Sort:  ~1000 seconds (17 minutes)
  Merge Sort:   ~0.02 seconds
```

Analysis lets us predict performance *before writing code* and make informed design decisions.

---

## 2. Time and Space Complexity

### Time Complexity

The **time complexity** of an algorithm counts the number of *primitive operations* (comparisons, assignments, arithmetic) as a function of input size $n$.

We care about the **growth rate**, not the exact count. Constants and lower-order terms are absorbed by asymptotic notation.

### Space Complexity

The **space complexity** counts the amount of memory used, typically:
- **Input space:** memory for the input itself
- **Auxiliary space:** additional memory used by the algorithm
- **Total space:** input + auxiliary

```
┌─────────────────────────────────────────────────────────┐
│                Memory Layout Example                     │
│                                                         │
│  Input array (n elements):  [a₀][a₁][a₂]...[aₙ₋₁]     │
│                             ◄─── O(n) input space ───►  │
│                                                         │
│  Merge sort temp array:     [t₀][t₁][t₂]...[tₙ₋₁]     │
│                             ◄── O(n) auxiliary space ──► │
│                                                         │
│  In-place sort (heapsort):  [  no extra array needed  ] │
│                             ◄── O(1) auxiliary space ──► │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Asymptotic Notation

### The Big Three

| Notation | Formal Definition | Intuition |
|---|---|---|
| $O(g(n))$ | $\exists c > 0, n_0: \forall n \geq n_0, f(n) \leq c \cdot g(n)$ | Upper bound (at most) |
| $\Omega(g(n))$ | $\exists c > 0, n_0: \forall n \geq n_0, f(n) \geq c \cdot g(n)$ | Lower bound (at least) |
| $\Theta(g(n))$ | $f(n) = O(g(n))$ and $f(n) = \Omega(g(n))$ | Tight bound (exactly) |

Additionally:
- $o(g(n))$: strictly less than (not tight upper bound)
- $\omega(g(n))$: strictly greater than (not tight lower bound)

### Growth Rate Hierarchy

$$1 \prec \log n \prec \sqrt{n} \prec n \prec n \log n \prec n^2 \prec n^3 \prec 2^n \prec n! \prec n^n$$

```
Growth rates (log scale):

   n^n │                                          ╱
       │                                        ╱
   n!  │                                      ╱
       │                                   ╱╱
   2^n │                                ╱╱
       │                            ╱╱╱
   n³  │                       ╱╱╱
       │                   ╱╱╱
   n²  │               ╱╱
       │           ╱╱╱
  nlogn│        ╱╱
       │     ╱╱
   n   │   ╱╱
       │  ╱
  √n   │╱╱
       │╱
  logn │──────────────────────────────────────
       └──────────────────────────────────────► n
```

### Common Complexity Classes

| Class | Name | Example |
|---|---|---|
| $O(1)$ | Constant | Array index access |
| $O(\log n)$ | Logarithmic | Binary search |
| $O(n)$ | Linear | Linear search |
| $O(n \log n)$ | Linearithmic | Merge sort |
| $O(n^2)$ | Quadratic | Insertion sort |
| $O(n^3)$ | Cubic | Naïve matrix multiplication |
| $O(2^n)$ | Exponential | Subset enumeration |
| $O(n!)$ | Factorial | Permutation enumeration |

⚠️ **Pitfall:** "$O(n)$" means "grows no faster than linearly." It does NOT mean "grows exactly linearly." For tight bounds, use $\Theta(n)$. Saying "the algorithm is $O(n^2)$" when it is actually $\Theta(n)$ is technically correct but misleading.

---

## 4. Best, Average, and Worst Case

For a given algorithm, different inputs of the same size $n$ can lead to different running times:

```
                    Running Time
                         ▲
                         │
     Worst case ─────────│─────────── ████████████████
                         │
                         │        ░░░░░░░░░░░░░░░░
                         │     ░░░░░░░░░░░░░░░░░
     Average case ───────│── ░░░░░░░░░░░░░░░░░░
                         │     ░░░░░░░░░░░░░
                         │
     Best case ──────────│── ▓▓▓▓▓▓▓▓▓▓
                         │
                         └────────────────────────► n
```

### Example: Linear Search

- **Best case:** $O(1)$ — target is the first element
- **Worst case:** $O(n)$ — target is last or absent
- **Average case:** $O(n)$ — target equally likely at any position: $\frac{n+1}{2}$ comparisons

### Example: Quicksort

- **Best case:** $O(n \log n)$ — balanced partitions every time
- **Worst case:** $O(n^2)$ — already sorted input with naïve pivot
- **Average case:** $O(n \log n)$ — expected over random permutations

💡 **Insight:** Worst-case analysis is the default in algorithm analysis because it provides guarantees. Average-case analysis requires assumptions about the input distribution.

---

## 5. Amortized Analysis

**Amortized analysis** determines the average cost of an operation over a sequence of operations, even if individual operations are expensive.

This is NOT average-case analysis (which averages over inputs). Amortized analysis gives a *guarantee* for any sequence.

### Three Methods

```mermaid
flowchart LR
    A[Amortized Analysis] --> B[Aggregate Method]
    A --> C[Accounting Method]
    A --> D[Potential Method]
    
    B --> B1["Total cost of n ops / n"]
    C --> C1["Assign 'charges' to ops<br/>Expensive ops paid by<br/>saved credit"]
    D --> D1["Define potential Φ<br/>Amortized = actual + ΔΦ"]
```

### Example: Dynamic Array (ArrayList) Resizing

When a dynamic array is full, it doubles in size (copies all elements).

```
Operation sequence for n insertions:

Insert 1:  [1]              cost = 1
Insert 2:  [1,2]            cost = 1 + 1 (resize: copy 1, insert 2)
Insert 3:  [1,2,3,_]        cost = 1 + 2 (resize: copy 2, insert 3)
Insert 4:  [1,2,3,4]        cost = 1
Insert 5:  [1,2,3,4,5,_,_,_] cost = 1 + 4 (resize: copy 4, insert 5)
...

Resize happens at sizes: 1, 2, 4, 8, 16, ...
Copy costs:              1 + 2 + 4 + 8 + ... + n/2 = n - 1

Total cost for n insertions = n (inserts) + (n-1) (copies) = 2n - 1
Amortized cost per insertion = (2n-1)/n ≈ 2 = O(1)
```

📐 **Proof (Potential Method):**

Define potential $\Phi = 2 \cdot \text{size} - \text{capacity}$.

- After resize: $\Phi = 2 \cdot (\text{cap}/2 + 1) - \text{cap} = 2$ 
- Non-resize insert: amortized cost $= 1 + \Delta\Phi = 1 + 2 = 3$
- Resize from cap $c$: actual cost $= c + 1$, $\Delta\Phi = 2 - c$, amortized $= (c+1) + (2-c) = 3$

Every operation has amortized cost 3 = $O(1)$. $\square$

---

## 6. Empirical Benchmarking

Theory predicts growth rates; benchmarking measures actual performance:

| What Theory Tells Us | What Benchmarking Reveals |
|---|---|
| Growth rate (order) | Actual constants and lower-order terms |
| Asymptotic behavior | Cache effects, branch prediction, memory hierarchy |
| Worst-case bounds | Typical-case performance on real data |
| Input-independent | Input-dependent optimizations |

### Methodology

1. Vary input size $n$ systematically (powers of 2)
2. Use random inputs to approximate average case
3. Repeat measurements to reduce variance
4. Plot $T(n)$ and $T(n)/f(n)$ for hypothesized $f(n)$
5. If $T(n)/f(n) \to c$ (constant), the hypothesis $\Theta(f(n))$ is confirmed

---

## 7. Examples

| File | Description |
|---|---|
| [`complexity-analysis.md`](examples/complexity-analysis.md) | Step-by-step complexity analysis of several code fragments |
| [`runtime-measurement.py`](examples/runtime-measurement.py) | Empirical benchmarking of sorting algorithms with plots |
| [`amortized-analysis-demo.py`](examples/amortized-analysis-demo.py) | Dynamic array resizing with amortized cost tracking |

---

[← Previous: 02 Mathematical Tools](../02-mathematical-tools/README.md) | [Next: 04 Linear Data Structures →](../04-linear-data-structures/README.md)
