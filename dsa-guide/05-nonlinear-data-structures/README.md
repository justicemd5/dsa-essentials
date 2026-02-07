# 05 — Non-Linear Data Structures

> Trees, heaps, tries, and segment trees — the backbone of hierarchical and
> priority-based data organization.

---

## Table of Contents

1. [Introduction](#introduction)
2. [Tree Fundamentals](#tree-fundamentals)
3. [Binary Trees](#binary-trees)
4. [Binary Search Trees (BST)](#binary-search-trees-bst)
5. [AVL Trees](#avl-trees)
6. [Red-Black Trees](#red-black-trees)
7. [Heaps](#heaps)
8. [Tries (Prefix Trees)](#tries-prefix-trees)
9. [Segment Trees](#segment-trees)
10. [Complexity Comparison](#complexity-comparison)
11. [Example Files](#example-files)

---

## Introduction

Linear structures (arrays, linked lists, stacks, queues) arrange data
sequentially. **Non-linear structures** organize data hierarchically or in
graph-like relationships, enabling faster search, efficient priority access,
and powerful range queries.

This chapter covers the most essential non-linear structures you will
encounter in algorithm design and software engineering interviews.

---

## Tree Fundamentals

### Terminology

```
            ┌───┐
            │ A │  ← Root
            └─┬─┘
         ┌────┴────┐
       ┌─┴─┐     ┌─┴─┐
       │ B │     │ C │  ← Internal nodes
       └─┬─┘     └─┬─┘
      ┌──┴──┐      │
    ┌─┴─┐ ┌─┴─┐  ┌─┴─┐
    │ D │ │ E │  │ F │  ← Leaves
    └───┘ └───┘  └───┘
```

| Term | Definition |
|---|---|
| **Root** | The topmost node with no parent (A above). |
| **Parent** | A node that has one or more children (B is parent of D, E). |
| **Child** | A node directly connected below another node. |
| **Sibling** | Nodes sharing the same parent (D and E are siblings). |
| **Leaf** | A node with no children (D, E, F). |
| **Internal node** | A node with at least one child (A, B, C). |
| **Edge** | The connection between a parent and a child. |
| **Depth** | Number of edges from the root to a node (depth of E = 2). |
| **Height** | Number of edges on the longest path from a node to a leaf. |
| **Level** | Depth + 1 (root is level 1). |
| **Subtree** | A node and all its descendants. |
| **Degree** | Number of children a node has. |

### Key Properties

- A tree with **n** nodes has exactly **n − 1** edges.
- There is exactly **one** path between any two nodes.
- A tree is an **acyclic connected graph**.

---

## Binary Trees

A **binary tree** is a tree where every node has **at most two children**,
called the **left child** and the **right child**.

### Types of Binary Trees

```
  Full                Complete              Perfect             Degenerate
  ────                ────────              ───────             ──────────

    1                   1                     1                    1
   / \                /   \                 /   \                   \
  2   3              2     3               2     3                  2
 / \                / \   /               / \   / \                  \
4   5              4   5 6               4   5 6   7                 3
                                                                      \
                                                                       4
```

| Type | Definition |
|---|---|
| **Full** (Strict) | Every node has 0 or 2 children. |
| **Complete** | All levels fully filled except possibly the last, which is filled left-to-right. |
| **Perfect** | All internal nodes have 2 children and all leaves are at the same level. |
| **Balanced** | Height is O(log n). |
| **Degenerate** | Every internal node has exactly 1 child (essentially a linked list). |

### Binary Tree Properties

| Property | Formula |
|---|---|
| Max nodes at level *l* | $2^{l}$ (root is level 0) |
| Max nodes in tree of height *h* | $2^{h+1} - 1$ |
| Min height for *n* nodes | $\lfloor \log_2 n \rfloor$ |
| Number of leaves in a full binary tree with *n* internal nodes | $n + 1$ |

### Traversal Methods

```
        1
       / \
      2   3
     / \
    4   5
```

| Traversal | Order | Result |
|---|---|---|
| **Pre-order** | Root → Left → Right | 1, 2, 4, 5, 3 |
| **In-order** | Left → Root → Right | 4, 2, 5, 1, 3 |
| **Post-order** | Left → Right → Root | 4, 5, 2, 3, 1 |
| **Level-order** | Level by level (BFS) | 1, 2, 3, 4, 5 |

---

## Binary Search Trees (BST)

A **Binary Search Tree** maintains the **BST invariant**: for every node *x*,
all keys in the left subtree are **less than** *x.key*, and all keys in the
right subtree are **greater than** *x.key*.

```
         8
        / \
       3   10
      / \    \
     1   6    14
        / \   /
       4   7 13
```

### Core Operations

| Operation | Average | Worst (Degenerate) |
|---|---|---|
| Search | O(log n) | O(n) |
| Insert | O(log n) | O(n) |
| Delete | O(log n) | O(n) |
| Min / Max | O(log n) | O(n) |
| In-order traversal | O(n) | O(n) |

### Deletion — Three Cases

**Case 1: Leaf node** — Simply remove it.

```
  Delete 4:
       5              5
      / \    →       / \
     3   7          3   7
    / \            /
   2   4          2
```

**Case 2: One child** — Replace the node with its child.

```
  Delete 3:
       5              5
      / \    →       / \
     3   7          2   7
    /
   2
```

**Case 3: Two children** — Replace with the in-order successor (smallest in
right subtree) or in-order predecessor (largest in left subtree), then delete
that successor/predecessor node.

```
  Delete 5 (replace with in-order successor 6):
       5              6
      / \    →       / \
     3   8          3   8
    / \ /          / \   \
   2  4 6         2   4   9
         \
          9
```

📄 **See:** [examples/bst-implementation.py](examples/bst-implementation.py)

---

## AVL Trees

An **AVL tree** (Adelson-Velsky and Landis, 1962) is a self-balancing BST
where the **balance factor** of every node is in {−1, 0, +1}.

$$
\text{Balance Factor}(n) = \text{height}(\text{left subtree}) - \text{height}(\text{right subtree})
$$

### Why Balance Matters

An unbalanced BST can degrade to O(n) operations. AVL trees guarantee
O(log n) height, thus O(log n) for search, insert, and delete.

### Rotations

When an insertion or deletion causes a balance factor to become ±2, we
restore balance using **rotations**.

#### Case 1 — Left-Left (LL): Right Rotation

Trigger: Inserted into the **left subtree of the left child**.

```
  Before (LL imbalance at z):       After Right Rotation:

        z (+2)                          y (0)
       / \                            /   \
      y   T4                        x      z
     / \              →            / \    / \
    x   T3                      T1  T2  T3  T4
   / \
  T1  T2
```

#### Case 2 — Right-Right (RR): Left Rotation

Trigger: Inserted into the **right subtree of the right child**.

```
  Before (RR imbalance at z):       After Left Rotation:

    z (-2)                              y (0)
   / \                                /   \
  T1   y                            z      x
      / \            →             / \    / \
     T2  x                      T1  T2  T3  T4
        / \
       T3  T4
```

#### Case 3 — Left-Right (LR): Left Rotation then Right Rotation

Trigger: Inserted into the **right subtree of the left child**.

```
  Before (LR imbalance at z):

        z (+2)
       / \
      y   T4           Step 1: Left Rotate y       Step 2: Right Rotate z
     / \
    T1  x                    z (+2)                       x (0)
       / \                  / \                          /   \
      T2  T3              x   T4                       y      z
                         / \             →           / \    / \
                        y   T3                     T1  T2  T3  T4
                       / \
                      T1  T2
```

#### Case 4 — Right-Left (RL): Right Rotation then Left Rotation

Trigger: Inserted into the **left subtree of the right child**.

```
  Before (RL imbalance at z):

    z (-2)
   / \
  T1  y                Step 1: Right Rotate y      Step 2: Left Rotate z
     / \
    x   T4                 z (-2)                        x (0)
   / \                    / \                           /   \
  T2  T3                T1   x                        z      y
                            / \          →           / \    / \
                           T2  y                   T1  T2  T3  T4
                              / \
                             T3  T4
```

### Operation Complexity

| Operation | Time | Space |
|---|---|---|
| Search | O(log n) | O(log n) recursion stack |
| Insert | O(log n) | O(log n) |
| Delete | O(log n) | O(log n) |
| Rotation | O(1) | O(1) |

📄 **See:** [examples/avl-rotations.md](examples/avl-rotations.md)

---

## Red-Black Trees

A **Red-Black Tree** is a self-balancing BST with an extra bit per node:
its **color** (red or black). The coloring constraints ensure the tree
remains approximately balanced.

### Five Properties

1. Every node is either **red** or **black**.
2. The **root** is always **black**.
3. Every **leaf (NIL)** is **black**.
4. If a node is **red**, then both its children are **black** (no two
   consecutive red nodes).
5. For each node, all simple paths from the node to descendant leaves
   contain the **same number of black nodes** (black-height).

```
         8(B)
        /    \
      4(R)   12(R)
      / \     / \
    2(B) 6(B) 10(B) 14(B)
```

*(B) = black, (R) = red*

### Height Guarantee

A red-black tree with *n* internal nodes has height at most:

$$
h \leq 2 \log_2(n + 1)
$$

### Fixing Violations After Insertion

New nodes are always inserted as **red**. This may violate property 4.

| Case | Situation | Fix |
|---|---|---|
| **Case 1** | Uncle is **red** | Recolor parent, uncle → black; grandparent → red. Move up. |
| **Case 2** | Uncle is **black**, node is inner child | Rotate node's parent (transforms to Case 3). |
| **Case 3** | Uncle is **black**, node is outer child | Rotate grandparent, swap colors of parent and grandparent. |

### Comparison: AVL vs Red-Black

| Feature | AVL Tree | Red-Black Tree |
|---|---|---|
| Balance strictness | Stricter (±1) | Looser (≤ 2× height) |
| Search speed | Slightly faster | Slightly slower |
| Insert/Delete | More rotations | Fewer rotations |
| Use cases | Read-heavy workloads | Insert/delete-heavy workloads |
| Implementations | Databases | `std::map` (C++), `TreeMap` (Java) |

---

## Heaps

A **heap** is a **complete binary tree** satisfying the **heap property**.

### Types

| Type | Property | Root |
|---|---|---|
| **Min-Heap** | Parent ≤ Children | Minimum element |
| **Max-Heap** | Parent ≥ Children | Maximum element |

### Array Representation

A complete binary tree maps naturally to an array (0-indexed):

```
            1
          /   \
        3       5
       / \     / \
      7   9   8   6

  Array: [1, 3, 5, 7, 9, 8, 6]
  Index:  0  1  2  3  4  5  6
```

| Relationship | Formula (0-indexed) |
|---|---|
| Parent of node *i* | $(i - 1) / 2$ |
| Left child of node *i* | $2i + 1$ |
| Right child of node *i* | $2i + 2$ |

### Insert (Sift-Up / Bubble-Up)

1. Append the new element at the end of the array.
2. Compare with parent; swap if heap property is violated.
3. Repeat until the heap property is restored or the root is reached.

```
  Insert 2 into min-heap:

  [1, 3, 5, 7, 9, 8, 6]  →  [1, 3, 5, 7, 9, 8, 6, 2]
                                                      ↑ appended

  Sift-up: compare 2 with parent 7 → swap
  [1, 3, 5, 2, 9, 8, 6, 7]

  Sift-up: compare 2 with parent 3 → swap
  [1, 2, 5, 3, 9, 8, 6, 7]

  Sift-up: compare 2 with parent 1 → stop (1 ≤ 2)
  Final: [1, 2, 5, 3, 9, 8, 6, 7]
```

### Extract-Min (Sift-Down / Bubble-Down)

1. Replace the root with the last element in the array.
2. Remove the last element.
3. Sift-down: swap with the smaller child until heap property holds.

```
  Extract min from [1, 2, 5, 3, 9, 8, 6, 7]:

  Move last to root: [7, 2, 5, 3, 9, 8, 6]
  Sift-down: compare 7 with children 2, 5 → swap with 2
  [2, 7, 5, 3, 9, 8, 6]
  Sift-down: compare 7 with children 3, 9 → swap with 3
  [2, 3, 5, 7, 9, 8, 6]
  Sift-down: 7 has no children smaller → stop
  Final: [2, 3, 5, 7, 9, 8, 6]   (extracted 1)
```

### Heapify (Build Heap)

Build a heap from an unsorted array in **O(n)** time by sifting down from
the last internal node to the root.

### Heap Sort

1. Build a max-heap from the array — O(n).
2. Repeatedly extract the max (swap root with last, reduce size, sift down) — O(n log n).

**Total: O(n log n)**, in-place, not stable.

### Operation Complexity

| Operation | Time |
|---|---|
| Insert | O(log n) |
| Extract-min/max | O(log n) |
| Peek (find min/max) | O(1) |
| Build heap (heapify) | O(n) |
| Heap sort | O(n log n) |

📄 **See:** [examples/heap-implementation.py](examples/heap-implementation.py)

---

## Tries (Prefix Trees)

A **trie** (from re**trie**val) is a tree-like structure where each node
represents a **character** of a string. Paths from root to marked nodes
form stored strings.

### Structure Example

Storing: `{"cat", "car", "card", "do", "dog"}`

```
           (root)
           /    \
          c      d
          |      |
          a      o
         / \     |  \
        t*  r*   ∅*  g*
            |
            d*

  * = end of word
```

### Operations

| Operation | Time | Space |
|---|---|---|
| Insert word of length *m* | O(m) | O(m) new nodes worst case |
| Search word of length *m* | O(m) | O(1) |
| Prefix search | O(p) | O(1) |
| Delete word of length *m* | O(m) | O(1) |

### Applications

- **Autocomplete** and type-ahead suggestions.
- **Spell checkers**.
- **IP routing** (longest prefix matching).
- **Word games** (Boggle, Scrabble solvers).
- **Dictionary implementations** for string keys.

### Space Optimization

- **Compressed trie (Radix tree):** Merge chains of single-child nodes into
  one node storing a substring.
- **Ternary search trie:** Each node stores a character and has three children
  (less, equal, greater). Uses less memory.

---

## Segment Trees

A **segment tree** is a binary tree used for storing information about
**intervals (segments)** of an array, enabling efficient range queries
and point updates.

### Motivation

Given an array of *n* elements, answer range queries like "sum of elements
from index *l* to *r*" while supporting element updates.

| Approach | Query | Update |
|---|---|---|
| Brute force | O(n) | O(1) |
| Prefix sums | O(1) | O(n) |
| **Segment tree** | **O(log n)** | **O(log n)** |

### Structure

For array `[1, 3, 5, 7, 9, 11]` (range sum):

```
                       [36]              ← sum of [0..5]
                      /    \
                [9]          [27]        ← [0..2] and [3..5]
               /   \        /    \
            [4]    [5]   [16]    [11]    ← [0..1],[2..2],[3..4],[5..5]
           /  \          /   \
         [1]  [3]      [7]   [9]        ← individual elements
```

### Array Representation

The segment tree for an array of size *n* uses an array of size **4n** (safe
upper bound). For node at index *i*:
- Left child: $2i$
- Right child: $2i + 1$

### Build — O(n)

Recursively build the tree bottom-up. Each leaf holds one array element;
each internal node holds the result of merging its children (e.g., sum,
min, max).

### Query — O(log n)

To query range [l, r]:
1. If the current segment is completely inside [l, r], return its stored value.
2. If the current segment is completely outside [l, r], return the identity
   (0 for sum, ∞ for min).
3. Otherwise, split and recurse on both children, then merge results.

### Update — O(log n)

To update index *i*:
1. Traverse to the leaf corresponding to index *i*.
2. Update the leaf value.
3. Propagate the change up to the root by recomputing each ancestor.

### Lazy Propagation

For **range updates** (e.g., add *v* to all elements in [l, r]):
- Store pending updates ("lazy" values) at internal nodes.
- Propagate lazily: only push updates down when a child is actually visited.
- Achieves **O(log n)** for both range updates and range queries.

### Applications

- Range sum / min / max / GCD queries.
- Count of elements in a range satisfying a condition.
- Computational geometry (e.g., area of union of rectangles).
- Competitive programming (a fundamental building block).

---

## Complexity Comparison

### Search / Insert / Delete

| Structure | Search (avg) | Insert (avg) | Delete (avg) | Search (worst) | Space |
|---|---|---|---|---|---|
| BST | O(log n) | O(log n) | O(log n) | O(n) | O(n) |
| AVL Tree | O(log n) | O(log n) | O(log n) | O(log n) | O(n) |
| Red-Black Tree | O(log n) | O(log n) | O(log n) | O(log n) | O(n) |
| Min/Max Heap | O(n) | O(log n) | O(log n) | O(n) | O(n) |
| Trie (string len m) | O(m) | O(m) | O(m) | O(m) | O(ALPHABET × m × n) |
| Segment Tree | O(log n) | — | — | O(log n) | O(n) |

### Special Operations

| Structure | Special Operation | Complexity |
|---|---|---|
| Min-Heap | Find min | O(1) |
| Max-Heap | Find max | O(1) |
| BST | In-order traversal (sorted output) | O(n) |
| Trie | Prefix search (prefix length p) | O(p) |
| Segment Tree | Range query | O(log n) |
| Segment Tree | Point update | O(log n) |
| Segment Tree + Lazy | Range update | O(log n) |

---

## Example Files

| File | Description |
|---|---|
| [examples/bst-implementation.py](examples/bst-implementation.py) | Complete BST with insert, search, delete, traversal, min/max |
| [examples/avl-rotations.md](examples/avl-rotations.md) | Detailed AVL rotation cases with ASCII diagrams |
| [examples/heap-implementation.py](examples/heap-implementation.py) | Min-heap with sift-up, sift-down, heapify, and heap sort |

---

## Further Reading

- *Introduction to Algorithms* (CLRS), Chapters 6 (Heapsort), 12 (BST),
  13 (Red-Black Trees).
- *Algorithm Design Manual* (Skiena), Chapter 3 (Data Structures),
  Chapter 12 (Data Structures Reference).
- Visualizations: [VisuAlgo](https://visualgo.net/en),
  [USF Data Structure Visualizations](https://www.cs.usfca.edu/~galles/visualization/).
