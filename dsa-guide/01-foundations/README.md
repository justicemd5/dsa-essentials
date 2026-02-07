# 01 — Foundations

> *Before studying any specific algorithm or data structure, we must understand what they are, why they matter, and how we reason about their correctness.*

---

## Table of Contents

1. [What Is an Algorithm?](#1-what-is-an-algorithm)
2. [What Is a Data Structure?](#2-what-is-a-data-structure)
3. [Abstraction and Problem Modeling](#3-abstraction-and-problem-modeling)
4. [Pseudocode — The Language of Algorithms](#4-pseudocode--the-language-of-algorithms)
5. [Correctness and Invariants](#5-correctness-and-invariants)
6. [Basic Programming Paradigms](#6-basic-programming-paradigms)
7. [Common Beginner Anti-Patterns](#7-common-beginner-anti-patterns)
8. [Examples](#8-examples)

---

## 1. What Is an Algorithm?

An **algorithm** is a finite, well-defined sequence of computational steps that transforms input into output.

More precisely, an algorithm must satisfy five properties (Knuth, 1968):

| Property | Meaning |
|---|---|
| **Finiteness** | Terminates after a finite number of steps |
| **Definiteness** | Each step is precisely and unambiguously defined |
| **Input** | Zero or more quantities are externally supplied |
| **Output** | One or more quantities are produced |
| **Effectiveness** | Every operation is basic enough to be carried out exactly in finite time |

💡 **Insight:** A *program* is an implementation of an algorithm in a specific language. An *algorithm* is the abstract idea; it exists independently of any language.

### The Algorithm–Problem Relationship

```
┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│   PROBLEM    │───────▶│  ALGORITHM   │───────▶│   PROGRAM    │
│  (abstract)  │        │  (solution   │        │  (executable │
│              │        │   strategy)  │        │   code)      │
└──────────────┘        └──────────────┘        └──────────────┘
       │                       │                       │
  "Sort a list"         "Compare-and-swap        "merge_sort.py"
                         divide strategy"
```

A single problem (e.g., sorting) can have many algorithms (insertion sort, merge sort, quicksort, …), and each algorithm can have many implementations.

---

## 2. What Is a Data Structure?

A **data structure** is a particular way of organizing, storing, and accessing data so that specific operations can be performed efficiently.

Every data structure defines:
- **The data it holds** (logical structure)
- **The operations it supports** (interface/API)
- **The cost of those operations** (time and space)

### Abstract Data Type (ADT) vs. Data Structure

An **Abstract Data Type** specifies *what* operations are available and *what* they do, without specifying *how* they are implemented.

A **Data Structure** is a *concrete realization* of an ADT.

```
┌─────────────────────────────────────────────┐
│           Abstract Data Type: Stack         │
│                                             │
│   Operations:                               │
│     push(item)   — add to top               │
│     pop()        — remove from top           │
│     peek()       — view top without removal  │
│     is_empty()   — check if empty            │
│                                             │
├─────────────────────────────────────────────┤
│         Possible Implementations:           │
│                                             │
│   ┌─────────────┐    ┌──────────────────┐   │
│   │  Array-based │    │  Linked-list-    │   │
│   │  Stack       │    │  based Stack     │   │
│   └─────────────┘    └──────────────────┘   │
└─────────────────────────────────────────────┘
```

---

## 3. Abstraction and Problem Modeling

Solving a computational problem begins with **modeling**: translating a real-world scenario into mathematical or computational terms.

### Modeling Process

```mermaid
flowchart LR
    A["Real-world problem"] --> B["Identify entities & relationships"]
    B --> C["Choose abstract model<br/>(graph, sequence, set, …)"]
    C --> D["Select data structure<br/>& algorithm"]
    D --> E["Implement & verify"]
    E --> F["Analyze correctness<br/>& performance"]
```

**Example:** "Find the shortest route between two cities."

| Step | Result |
|---|---|
| Identify entities | Cities = nodes, Roads = edges, Distances = weights |
| Choose model | Weighted directed graph |
| Select algorithm | Dijkstra's shortest path |
| Data structure | Adjacency list + priority queue (min-heap) |

💡 **Insight:** Choosing the right *model* is often harder and more important than choosing the right algorithm. A poor model leads to solving the wrong problem efficiently.

---

## 4. Pseudocode — The Language of Algorithms

Pseudocode is a human-readable, language-independent notation for describing algorithms. It sits between natural language and executable code.

### Conventions Used in This Guide

```
ALGORITHM BinarySearch(A, target)
  Input:  Sorted array A[0..n-1], target value
  Output: Index of target in A, or -1 if not found

  low ← 0
  high ← n - 1

  WHILE low ≤ high DO
      mid ← ⌊(low + high) / 2⌋

      IF A[mid] = target THEN
          RETURN mid
      ELSE IF A[mid] < target THEN
          low ← mid + 1
      ELSE
          high ← mid - 1
      END IF
  END WHILE

  RETURN -1
```

### Why Pseudocode Matters

- Separates the **algorithm** from the **implementation**
- Allows reasoning about correctness without syntactic noise
- Can be translated into *any* programming language

⚠️ **Pitfall:** Overly detailed pseudocode becomes indistinguishable from real code and loses its purpose. Overly vague pseudocode is useless. Aim for the sweet spot: precise enough to implement, abstract enough to reason about.

---

## 5. Correctness and Invariants

An algorithm is **correct** if, for every valid input, it terminates and produces the correct output.

### Partial vs. Total Correctness

- **Partial correctness:** IF the algorithm terminates, the output is correct.
- **Total correctness:** The algorithm *always* terminates AND the output is correct.

Total correctness = Partial correctness + Termination.

### Loop Invariants

A **loop invariant** is a property that:
1. **Initialization:** Is true before the first iteration
2. **Maintenance:** If true before an iteration, remains true after it
3. **Termination:** When the loop ends, the invariant gives a useful property that helps prove correctness

This is a form of **mathematical induction** applied to iterative algorithms.

### Example: Insertion Sort Loop Invariant

```
ALGORITHM InsertionSort(A)
  FOR j ← 1 TO length(A) - 1 DO
      key ← A[j]
      i ← j - 1
      WHILE i ≥ 0 AND A[i] > key DO
          A[i+1] ← A[i]
          i ← i - 1
      END WHILE
      A[i+1] ← key
  END FOR
```

**Invariant:** At the start of each iteration of the outer loop, the subarray `A[0..j-1]` contains the same elements as the original `A[0..j-1]` but in sorted order.

📐 **Proof:**
- **Initialization (j = 1):** `A[0..0]` is a single element — trivially sorted. ✓
- **Maintenance:** The inner loop shifts elements > `key` one position right, then inserts `key` in the correct position. After iteration j, `A[0..j]` is sorted. ✓
- **Termination (j = n):** The invariant tells us `A[0..n-1]` is sorted, which is the entire array. ✓

---

## 6. Basic Programming Paradigms

Algorithms broadly fall into several paradigms based on their approach:

```
┌─────────────────────────────────────────────────────────────┐
│                  Algorithm Paradigms                        │
├──────────────────┬──────────────────┬───────────────────────┤
│   Brute Force    │   Divide &       │   Dynamic             │
│   (exhaustive    │   Conquer        │   Programming         │
│    search)       │   (split/solve/  │   (overlapping        │
│                  │    combine)      │    subproblems)       │
├──────────────────┼──────────────────┼───────────────────────┤
│   Greedy         │   Backtracking   │   Randomized          │
│   (local optimal │   (explore &     │   (probabilistic      │
│    choices)      │    prune)        │    decisions)         │
├──────────────────┼──────────────────┼───────────────────────┤
│   Transform &    │   Decrease &     │   Branch &            │
│   Conquer        │   Conquer        │   Bound               │
│   (preprocess)   │   (reduce size)  │   (optimization)      │
└──────────────────┴──────────────────┴───────────────────────┘
```

We will study each of these in dedicated later sections (07–14). For now, the key point is: **the paradigm you choose shapes the entire structure of your solution.**

---

## 7. Common Beginner Anti-Patterns

| Anti-Pattern | What Goes Wrong | Better Approach |
|---|---|---|
| **Jumping to code immediately** | Missing edge cases, wrong model | Spend time modeling the problem first |
| **Ignoring invariants** | Off-by-one errors, infinite loops | State your loop invariant explicitly |
| **Confusing ADT with implementation** | Over-engineering or wrong choice | Decide the *interface* first, then pick a structure |
| **Premature optimization** | Complex code, no measurable gain | Get correctness first, then profile and optimize |
| **Not testing edge cases** | Empty inputs, single elements break code | Always test: empty, one element, duplicates, max size |
| **Memorizing without understanding** | Cannot adapt to novel problems | Understand *why* an algorithm works, not just *how* |

---

## 8. Examples

All runnable examples for this section are in the [`examples/`](examples/) directory:

| File | Description |
|---|---|
| [`problem-modeling.py`](examples/problem-modeling.py) | Demonstrates translating a real-world problem into a graph model |
| [`loop-invariant-demo.py`](examples/loop-invariant-demo.py) | Insertion sort with explicit invariant checking at each step |
| [`correctness-testing.py`](examples/correctness-testing.py) | Simple property-based correctness test for a sorting algorithm |

---

## Further Reading

- Cormen, Leiserson, Rivest, Stein — *Introduction to Algorithms* (CLRS), Chapter 1–2
- Knuth — *The Art of Computer Programming*, Volume 1, §1.1
- Skiena — *The Algorithm Design Manual*, Chapter 1

---

[Next Section → 02 Mathematical Tools](../02-mathematical-tools/README.md)
