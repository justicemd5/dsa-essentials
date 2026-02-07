# Appendix

> *Quick references, notation guides, and pointers for further study.*

---

## Table of Contents

1. [Notation Reference](#1-notation-reference)
2. [Complexity Cheat Sheet](#2-complexity-cheat-sheet)
3. [Data Structure Selection Guide](#3-data-structure-selection-guide)
4. [Algorithm Paradigm Selection Guide](#4-algorithm-paradigm-selection-guide)
5. [Common Recurrences](#5-common-recurrences)
6. [Python Tips for Algorithm Implementation](#6-python-tips-for-algorithm-implementation)
7. [Further Reading](#7-further-reading)
8. [Problem Sets by Topic](#8-problem-sets-by-topic)

---

## 1. Notation Reference

### Asymptotic Notation

| Symbol | Name | Meaning |
|---|---|---|
| $O(f(n))$ | Big-O | Upper bound: grows no faster than $f(n)$ |
| $\Omega(f(n))$ | Big-Omega | Lower bound: grows no slower than $f(n)$ |
| $\Theta(f(n))$ | Big-Theta | Tight bound: grows at the same rate as $f(n)$ |
| $o(f(n))$ | Little-o | Strictly slower than $f(n)$ |
| $\omega(f(n))$ | Little-omega | Strictly faster than $f(n)$ |

### Mathematical Notation

| Symbol | Meaning |
|---|---|
| $\lfloor x \rfloor$ | Floor: greatest integer ≤ x |
| $\lceil x \rceil$ | Ceiling: smallest integer ≥ x |
| $\log n$ | Logarithm base 2 (unless stated otherwise in CS) |
| $\ln n$ | Natural logarithm (base $e$) |
| $n!$ | Factorial: $n \times (n-1) \times \cdots \times 1$ |
| $\binom{n}{k}$ | Binomial coefficient: $\frac{n!}{k!(n-k)!}$ |
| $H_n$ | Harmonic number: $\sum_{i=1}^{n} \frac{1}{i} \approx \ln n$ |
| $\phi$ | Golden ratio: $\frac{1+\sqrt{5}}{2} \approx 1.618$ |
| $\alpha(n)$ | Inverse Ackermann function (grows extremely slowly) |

### Graph Notation

| Symbol | Meaning |
|---|---|
| $G = (V, E)$ | Graph with vertex set $V$ and edge set $E$ |
| $|V| = n$ | Number of vertices |
| $|E| = m$ | Number of edges |
| $\delta(v)$ | Degree of vertex $v$ |
| $w(u,v)$ | Weight of edge $(u,v)$ |

---

## 2. Complexity Cheat Sheet

### Sorting Algorithms

| Algorithm | Best | Average | Worst | Space | Stable? | Notes |
|---|---|---|---|---|---|---|
| Insertion Sort | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | ✓ | Best for small/nearly sorted |
| Merge Sort | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | ✓ | Guaranteed O(n log n) |
| Quick Sort | $O(n \log n)$ | $O(n \log n)$ | $O(n^2)$ | $O(\log n)$ | ✗ | Fastest in practice |
| Heap Sort | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(1)$ | ✗ | In-place, guaranteed |
| Counting Sort | $O(n+k)$ | $O(n+k)$ | $O(n+k)$ | $O(k)$ | ✓ | $k$ = range of values |
| Radix Sort | $O(d(n+k))$ | $O(d(n+k))$ | $O(d(n+k))$ | $O(n+k)$ | ✓ | $d$ = digits |

### Data Structure Operations

| Structure | Search | Insert | Delete | Space |
|---|---|---|---|---|
| Array (unsorted) | $O(n)$ | $O(1)$* | $O(n)$ | $O(n)$ |
| Array (sorted) | $O(\log n)$ | $O(n)$ | $O(n)$ | $O(n)$ |
| Linked List | $O(n)$ | $O(1)$† | $O(1)$† | $O(n)$ |
| Stack/Queue | — | $O(1)$ | $O(1)$ | $O(n)$ |
| Hash Table | $O(1)$‡ | $O(1)$‡ | $O(1)$‡ | $O(n)$ |
| BST (balanced) | $O(\log n)$ | $O(\log n)$ | $O(\log n)$ | $O(n)$ |
| Heap | — | $O(\log n)$ | $O(\log n)$ | $O(n)$ |
| Trie | $O(m)$ | $O(m)$ | $O(m)$ | $O(\Sigma \cdot m \cdot n)$ |

*amortized at end; †if position known; ‡average case, $O(n)$ worst case

### Graph Algorithms

| Algorithm | Time | Space | Notes |
|---|---|---|---|
| BFS | $O(V+E)$ | $O(V)$ | Shortest path (unweighted) |
| DFS | $O(V+E)$ | $O(V)$ | Cycle detection, toposort |
| Dijkstra (binary heap) | $O((V+E)\log V)$ | $O(V)$ | Non-negative weights |
| Dijkstra (Fibonacci heap) | $O(V\log V + E)$ | $O(V)$ | Theoretical improvement |
| Bellman-Ford | $O(VE)$ | $O(V)$ | Handles negative weights |
| Floyd-Warshall | $O(V^3)$ | $O(V^2)$ | All-pairs shortest paths |
| Kruskal's MST | $O(E \log E)$ | $O(V)$ | Uses Union-Find |
| Prim's MST | $O(E \log V)$ | $O(V)$ | Uses priority queue |
| Topological Sort | $O(V+E)$ | $O(V)$ | DAGs only |

---

## 3. Data Structure Selection Guide

```
Question                              → Best Structure
────────────────────────────────────────────────────────────
Need O(1) random access?              → Array
Need O(1) insert/delete at ends?      → Deque
Need LIFO semantics?                  → Stack
Need FIFO semantics?                  → Queue
Need fast search by key?              → Hash Table
Need ordered data + fast search?      → Balanced BST (AVL/RB)
Need fast min/max extraction?         → Heap (Priority Queue)
Need prefix-based search?             → Trie
Need range queries on intervals?      → Segment Tree
Need disjoint set operations?         → Union-Find
Need disk-friendly ordered storage?   → B-tree / B+ tree
Need approximate membership test?     → Bloom Filter
```

---

## 4. Algorithm Paradigm Selection Guide

```mermaid
flowchart TD
    A[Problem] --> B{Optimal substructure?}
    B -->|No| C[Brute Force or<br/>Backtracking]
    B -->|Yes| D{Overlapping<br/>subproblems?}
    D -->|Yes| E[Dynamic Programming]
    D -->|No| F{Greedy choice<br/>property?}
    F -->|Yes| G[Greedy Algorithm]
    F -->|No| H{Can divide into<br/>independent parts?}
    H -->|Yes| I[Divide & Conquer]
    H -->|No| J{Constraint<br/>satisfaction?}
    J -->|Yes| K[Backtracking]
    J -->|No| L[Problem-specific<br/>approach]
```

| Paradigm | When to Use | Example Problems |
|---|---|---|
| **Brute Force** | Small input, need correctness proof | Subset sum (small n) |
| **Greedy** | Optimal substructure + greedy choice property | Huffman, MST, activity selection |
| **Divide & Conquer** | Independent subproblems, combine step | Merge sort, closest pair |
| **Dynamic Programming** | Overlapping subproblems + optimal substructure | Knapsack, LCS, shortest paths |
| **Backtracking** | Constraint satisfaction, combinatorial search | N-Queens, Sudoku, graph coloring |
| **Branch & Bound** | Optimization with pruning | TSP, ILP |
| **Randomized** | Need simplicity or expected-case guarantee | Quicksort, hashing, sampling |

---

## 5. Common Recurrences

| Recurrence | Solution | Example |
|---|---|---|
| $T(n) = T(n-1) + c$ | $\Theta(n)$ | Linear scan |
| $T(n) = T(n-1) + n$ | $\Theta(n^2)$ | Selection sort |
| $T(n) = 2T(n-1) + c$ | $\Theta(2^n)$ | Tower of Hanoi |
| $T(n) = T(n/2) + c$ | $\Theta(\log n)$ | Binary search |
| $T(n) = T(n/2) + n$ | $\Theta(n)$ | Randomized select |
| $T(n) = 2T(n/2) + c$ | $\Theta(n)$ | Tree traversal |
| $T(n) = 2T(n/2) + n$ | $\Theta(n \log n)$ | Merge sort |
| $T(n) = 2T(n/2) + n^2$ | $\Theta(n^2)$ | — |
| $T(n) = 3T(n/2) + n$ | $\Theta(n^{\log_2 3}) \approx \Theta(n^{1.585})$ | Karatsuba |
| $T(n) = 7T(n/2) + n^2$ | $\Theta(n^{\log_2 7}) \approx \Theta(n^{2.807})$ | Strassen |

---

## 6. Python Tips for Algorithm Implementation

### Essential Built-in Data Structures

```python
# List (dynamic array) — use for stacks, general sequences
arr = [1, 2, 3]
arr.append(4)      # O(1) amortized
arr.pop()          # O(1)
arr[i]             # O(1) random access

# Dictionary (hash table) — use for fast lookup
d = {}
d[key] = value     # O(1) average
key in d           # O(1) average

# Set (hash set) — use for membership testing
s = set()
s.add(x)           # O(1) average
x in s             # O(1) average

# collections.deque — use for queues, BFS
from collections import deque
q = deque()
q.append(x)        # O(1) right end
q.appendleft(x)    # O(1) left end
q.popleft()        # O(1)

# heapq — min-heap (use for priority queues, Dijkstra)
import heapq
heapq.heappush(h, x)   # O(log n)
heapq.heappop(h)        # O(log n)

# collections.defaultdict — auto-initializing dict
from collections import defaultdict
graph = defaultdict(list)  # adjacency list

# collections.Counter — frequency counting
from collections import Counter
freq = Counter(arr)
```

### Common Patterns

```python
# Infinity
float('inf')       # positive infinity
float('-inf')      # negative infinity

# Memoization via decorator
from functools import lru_cache
@lru_cache(maxsize=None)
def dp(state):
    ...

# Sorting with custom key
arr.sort(key=lambda x: x[1])        # Sort by second element
arr.sort(key=lambda x: (-x[0], x[1]))  # Sort descending by first, then ascending by second

# Binary search
from bisect import bisect_left, bisect_right
i = bisect_left(sorted_arr, target)   # First position ≥ target

# Enumerate for index + value
for i, val in enumerate(arr):
    ...

# zip for parallel iteration
for a, b in zip(arr1, arr2):
    ...
```

---

## 7. Further Reading

### Textbooks

| Book | Best For |
|---|---|
| CLRS — *Introduction to Algorithms* | Comprehensive reference, formal proofs |
| Skiena — *The Algorithm Design Manual* | Practical problem-solving, war stories |
| Sedgewick & Wayne — *Algorithms* | Clear exposition, Java examples |
| Kleinberg & Tardos — *Algorithm Design* | Paradigm-focused, excellent DP/Greedy coverage |
| Knuth — *The Art of Computer Programming* | Definitive reference, deep mathematical analysis |
| Sipser — *Introduction to the Theory of Computation* | Computability, complexity theory |
| Cormen — *Algorithms Unlocked* | Gentler introduction |

### Online Resources

| Resource | URL | Notes |
|---|---|---|
| MIT 6.006 / 6.046 | [ocw.mit.edu](https://ocw.mit.edu) | Video lectures + problem sets |
| Stanford CS161 | [stanford.edu](https://web.stanford.edu/class/cs161/) | Algorithm design |
| Visualgo | [visualgo.net](https://visualgo.net) | Algorithm visualization |
| CP-Algorithms | [cp-algorithms.com](https://cp-algorithms.com) | Competitive programming algorithms |
| Big-O Cheat Sheet | [bigocheatsheet.com](https://bigocheatsheet.com) | Quick reference |

---

## 8. Problem Sets by Topic

### Foundations & Arrays
- Two Sum (hash map)
- Maximum Subarray (Kadane's algorithm)
- Merge Intervals
- Product of Array Except Self

### Linked Lists
- Reverse a Linked List
- Detect Cycle (Floyd's algorithm)
- Merge Two Sorted Lists
- LRU Cache

### Trees
- Validate BST
- Lowest Common Ancestor
- Serialize/Deserialize Binary Tree
- Diameter of Binary Tree

### Graphs
- Number of Islands (BFS/DFS)
- Course Schedule (topological sort)
- Shortest Path in Binary Matrix
- Network Delay Time (Dijkstra)

### Dynamic Programming
- Climbing Stairs
- 0/1 Knapsack
- Longest Common Subsequence
- Edit Distance
- Coin Change

### Greedy
- Activity Selection
- Jump Game
- Task Scheduler
- Minimum Platforms

### Backtracking
- N-Queens
- Sudoku Solver
- Word Search
- Combination Sum

### String Algorithms
- Longest Palindromic Substring
- Pattern Matching (KMP)
- Group Anagrams
- Minimum Window Substring

---

*This appendix is a living document. Revisit it as you progress through the guide.*

---

[← Back to Main README](../README.md)
