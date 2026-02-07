# 04 — Linear Data Structures

> *Linear data structures store elements in a sequential arrangement. Mastering them is fundamental — they underpin nearly everything else in this guide.*

---

## Table of Contents

1. [Arrays](#1-arrays)
2. [Strings](#2-strings)
3. [Linked Lists](#3-linked-lists)
4. [Stacks](#4-stacks)
5. [Queues and Deques](#5-queues-and-deques)
6. [Priority Queues (Preview)](#6-priority-queues-preview)
7. [Comparison and Trade-offs](#7-comparison-and-trade-offs)
8. [Examples](#8-examples)

---

## 1. Arrays

An **array** is a contiguous block of memory storing elements of the same type, accessed by integer index.

### Memory Layout

```
Index:    0     1     2     3     4     5     6     7
        ┌─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┐
Data:   │  10 │  20 │  30 │  40 │  50 │  60 │  70 │  80 │
        └─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┘
Address: 0x100 0x108 0x110 0x118 0x120 0x128 0x130 0x138
         ◄──────────── contiguous in memory ───────────────►

Address of element i = base_address + i × element_size
  → O(1) random access (this is the defining property of arrays)
```

### Operations and Complexity

| Operation | Static Array | Dynamic Array (Python list) |
|---|---|---|
| Access by index | O(1) | O(1) |
| Search (unsorted) | O(n) | O(n) |
| Search (sorted) | O(log n) via binary search | O(log n) |
| Insert at end | N/A | O(1) amortized |
| Insert at position i | O(n) — shift elements | O(n) |
| Delete at position i | O(n) — shift elements | O(n) |

⚠️ **Pitfall:** In Python, `list` is a dynamic array, not a linked list. `list.append()` is O(1) amortized, but `list.insert(0, x)` is O(n) because all elements shift.

---

## 2. Strings

A **string** is a sequence of characters. It behaves like an immutable array of characters in most languages.

### Key Properties
- In Python and Java, strings are **immutable** — concatenation creates new objects
- String concatenation in a loop: O(n²) total (each concat copies the growing string)
- Use `str.join()` or `StringBuilder` for O(n) concatenation

```
Immutability trap:

  s = ""
  for i in range(n):
      s += str(i)          # Each += copies the entire string!
      
  Total work: 1 + 2 + 3 + ... + n = O(n²)

Fix:
  parts = []
  for i in range(n):
      parts.append(str(i))  # O(1) amortized
  s = "".join(parts)         # O(n) total → O(n) overall
```

---

## 3. Linked Lists

A **linked list** stores elements in nodes, where each node contains data and a pointer to the next node.

### Singly Linked List

```
  head
   │
   ▼
┌──────┬───┐    ┌──────┬───┐    ┌──────┬───┐    ┌──────┬──────┐
│ data │ ──┼───►│ data │ ──┼───►│ data │ ──┼───►│ data │ None │
│  10  │   │    │  20  │   │    │  30  │   │    │  40  │      │
└──────┴───┘    └──────┴───┘    └──────┴───┘    └──────┴──────┘
  Node 0          Node 1          Node 2          Node 3
```

### Doubly Linked List

```
  head                                                    tail
   │                                                       │
   ▼                                                       ▼
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│None│10│──┼───►│◄──│20│──┼───►│◄──│30│──┼───►│◄──│40│None│
└──────────┘    └──────────┘    └──────────┘    └──────────┘
```

### Operations Comparison

| Operation | Array | Singly Linked | Doubly Linked |
|---|---|---|---|
| Access by index | **O(1)** | O(n) | O(n) |
| Insert at head | O(n) | **O(1)** | **O(1)** |
| Insert at tail | O(1) amort. | O(n)* | **O(1)** |
| Delete at head | O(n) | **O(1)** | **O(1)** |
| Delete at tail | O(1) | O(n) | **O(1)** |
| Search | O(n) | O(n) | O(n) |
| Memory overhead | None | 1 ptr/node | 2 ptrs/node |

*O(1) if tail pointer maintained

💡 **Insight:** Arrays have better **cache locality** because elements are contiguous in memory. Linked list nodes can be scattered across the heap, causing cache misses. In practice, arrays are often faster even for operations where linked lists have better theoretical complexity.

---

## 4. Stacks

A **stack** is a Last-In, First-Out (LIFO) data structure.

```
  Operations:              Stack State:

  push(10)                 │ 10 │ ← top
                           └────┘

  push(20)                 │ 20 │ ← top
                           │ 10 │
                           └────┘

  push(30)                 │ 30 │ ← top
                           │ 20 │
                           │ 10 │
                           └────┘

  pop() → 30               │ 20 │ ← top
                           │ 10 │
                           └────┘

  peek() → 20              │ 20 │ ← top (unchanged)
                           │ 10 │
                           └────┘
```

### Applications
- Function call stack (recursion management)
- Expression evaluation and parsing
- Undo mechanisms
- DFS traversal (iterative)
- Balanced parentheses checking

All operations are **O(1)**.

---

## 5. Queues and Deques

### Queue (FIFO — First-In, First-Out)

```
  enqueue(A)    enqueue(B)    enqueue(C)    dequeue() → A

  ┌───┐        ┌───┬───┐    ┌───┬───┬───┐  ┌───┬───┐
  │ A │        │ A │ B │    │ A │ B │ C │  │ B │ C │
  └───┘        └───┴───┘    └───┴───┴───┘  └───┴───┘
  front=rear    front  rear  front    rear   front rear
```

### Circular Queue (Array-based)

```
Circular buffer (capacity = 5):

    ┌───┬───┬───┬───┬───┐
    │ _ │ B │ C │ D │ _ │    front = 1, rear = 3
    └───┴───┴───┴───┴───┘
      0   1   2   3   4
          ▲           ▲
        front       rear

  After enqueue(E) and enqueue(F):

    ┌───┬───┬───┬───┬───┐
    │ F │ B │ C │ D │ E │    front = 1, rear = 0 (wrapped!)
    └───┴───┴───┴───┴───┘
      0   1   2   3   4
      ▲   ▲
    rear front

  Index arithmetic: next = (current + 1) % capacity
```

### Deque (Double-Ended Queue)

Supports insertion and deletion at both ends in O(1).

```
┌──────────────────────────────────────┐
│             DEQUE                     │
│                                      │
│   push_front ──► ┌───┬───┬───┐ ◄── push_back
│                  │ A │ B │ C │                
│   pop_front ◄── └───┴───┴───┘ ──► pop_back
│                                      │
└──────────────────────────────────────┘
```

### Python's `collections.deque`

Python's `deque` is implemented as a doubly-linked list of fixed-size blocks, giving O(1) operations at both ends.

---

## 6. Priority Queues (Preview)

A **priority queue** serves the highest-priority element first, regardless of insertion order.

| Operation | Unsorted Array | Sorted Array | Binary Heap |
|---|---|---|---|
| Insert | O(1) | O(n) | **O(log n)** |
| Extract-min/max | O(n) | O(1) | **O(log n)** |
| Peek min/max | O(n) | O(1) | **O(1)** |

The binary heap implementation is covered in detail in Section 05 (Nonlinear Data Structures).

---

## 7. Comparison and Trade-offs

```mermaid
graph LR
    subgraph "Choose Your Structure"
        A[Need random access?] -->|Yes| B[Array]
        A -->|No| C[Need fast insert/delete at ends?]
        C -->|Both ends| D[Deque]
        C -->|One end| E[Stack or Queue]
        C -->|Middle| F[Linked List]
        B --> G{Sorted?}
        G -->|Yes| H[Binary Search: O log n]
        G -->|No| I[Linear Search: O n]
    end
```

| Criterion | Array | Linked List | Stack | Queue |
|---|---|---|---|---|
| Random access | ✓ O(1) | ✗ O(n) | ✗ | ✗ |
| Cache-friendly | ✓✓ | ✗ | Depends | Depends |
| Dynamic size | Amortized | ✓ | ✓ | ✓ |
| Insert front | ✗ O(n) | ✓ O(1) | N/A | N/A |
| Memory overhead | Low | High (ptrs) | Low | Low |

---

## 8. Examples

| File | Description |
|---|---|
| [`array-operations.py`](examples/array-operations.py) | Common array operations with complexity analysis |
| [`linked-list-implementation.py`](examples/linked-list-implementation.py) | Full singly and doubly linked list from scratch |
| [`stack-using-array.py`](examples/stack-using-array.py) | Stack implemented with an array, with applications |
| [`queue-implementation.py`](examples/queue-implementation.py) | Queue and circular queue implementations |
| [`deque-demo.py`](examples/deque-demo.py) | Deque operations and sliding window application |

---

[← Previous: 03 Algorithm Analysis](../03-algorithm-analysis/README.md) | [Next: 05 Nonlinear Data Structures →](../05-nonlinear-data-structures/README.md)
