# B-Trees — Detailed Implementation Walkthrough

## Table of Contents

1. [Introduction and Motivation](#1-introduction-and-motivation)
2. [B-Tree Properties](#2-b-tree-properties)
3. [Node Structure](#3-node-structure)
4. [Search](#4-search)
5. [Insertion with Node Splitting — Step by Step](#5-insertion-with-node-splitting--step-by-step)
6. [Deletion — All Three Cases](#6-deletion--all-three-cases)
7. [Complete Insertion Trace (t=2)](#7-complete-insertion-trace-t2)
8. [Complete Insertion Trace (t=3)](#8-complete-insertion-trace-t3)
9. [B+ Trees and Database Indexing](#9-b-trees-and-database-indexing)
10. [Complexity Summary](#10-complexity-summary)
11. [References](#11-references)

---

## 1. Introduction and Motivation

### Why Not Binary Trees for Disk?

A balanced binary search tree (AVL, Red-Black) with $n = 10^6$ keys has
height $\approx 20$.  Each node comparison may require a **disk read**.
A single HDD seek takes $\approx 10$ ms, so searching costs $\approx 200$ ms.

A B-tree with minimum degree $t = 512$ stores up to 1023 keys per node.
The same $10^6$ keys fit in a tree of height **2** — just **2–3 disk reads**,
totaling $\approx 30$ ms.

```
Binary tree:                     B-tree (t=512):

Height ≈ 20                      Height ≈ 2
20 disk reads per search          2-3 disk reads per search

         ●                              ┌─────────────────────┐
        / \                             │ k₁ k₂ ... k₁₀₂₃    │
       ●   ●                            └──┬──┬── ... ──┬──┬──┘
      / \ / \                              │  │         │  │
     ●  ● ●  ●                          1024 child pointers
    ...                                  each child is another fat node
    20 levels deep
```

### Key Insight

B-trees are designed to **minimize disk I/O** by:
1. Packing many keys into each node (matching disk block size).
2. Keeping all leaves at the same depth (perfectly balanced).
3. Maintaining high branching factor → very short height.

---

## 2. B-Tree Properties

A **B-tree of minimum degree t** (where $t \geq 2$) satisfies these
invariants:

| Property | Constraint |
|---|---|
| Max keys per node | $2t - 1$ |
| Max children per node | $2t$ |
| Min keys per non-root internal node | $t - 1$ |
| Min children per non-root internal node | $t$ |
| Min keys in root | $1$ (if tree is non-empty) |
| Leaf depth | All leaves at the **same depth** |
| Key ordering | Keys within a node are in sorted order |

### Concrete Example

For $t = 3$ (a "2-3-4-5 B-tree" — nodes have 2 to 5 keys):

```
  Max keys per node:  2(3) - 1 = 5
  Min keys (non-root): 3 - 1 = 2
  Max children:         2(3) = 6
  Min children (non-root): 3
```

For $t = 2$ (a "2-3-4 tree" / "2-3-4 B-tree"):

```
  Max keys per node:  2(2) - 1 = 3
  Min keys (non-root): 2 - 1 = 1
  Max children:         2(2) = 4
  Min children (non-root): 2
```

### Height Bound

For a B-tree with $n$ keys and minimum degree $t$:

$$h \leq \log_t\!\left(\frac{n + 1}{2}\right)$$

| n | t=2 (height) | t=100 (height) | t=512 (height) |
|---|---|---|---|
| 10³ | 9 | 1 | 1 |
| 10⁶ | 19 | 2 | 2 |
| 10⁹ | 29 | 4 | 3 |
| 10¹² | 39 | 5 | 3 |

---

## 3. Node Structure

### Internal Representation

```
BTreeNode:
    n:          int             # number of keys currently stored
    keys:       [k₀, k₁, ..., k_{n-1}]     # sorted
    children:   [c₀, c₁, ..., c_n]          # n+1 child pointers (None for leaves)
    leaf:       bool            # True if this is a leaf node
```

### Visual Layout

```
Node with n=4 keys and 5 children:

         ┌────┬────┬────┬────┐
  keys:  │ 10 │ 20 │ 30 │ 40 │
         └──┬─┴──┬─┴──┬─┴──┬─┴──┐
  children: c₀   c₁   c₂   c₃   c₄

  Invariant:
    All keys in subtree c₀ < 10
    10 < all keys in subtree c₁ < 20
    20 < all keys in subtree c₂ < 30
    30 < all keys in subtree c₃ < 40
    40 < all keys in subtree c₄
```

### Full vs Non-Full Node

```
Full node (t=3, 2t-1 = 5 keys):

  ┌────┬────┬────┬────┬────┐
  │  5 │ 10 │ 15 │ 20 │ 25 │   ← FULL (5 keys = 2t-1)
  └────┴────┴────┴────┴────┘
  Cannot insert without splitting.

Minimum node (t=3, t-1 = 2 keys):

  ┌────┬────┐
  │ 10 │ 20 │                   ← MINIMUM (2 keys = t-1)
  └────┴────┘
  Cannot delete without borrowing/merging.
```

---

## 4. Search

### Algorithm

```
B-Tree-Search(node, key):
    i = 0
    // Linear scan within the node's keys
    while i < node.n and key > node.keys[i]:
        i += 1

    // Case 1: key found in this node
    if i < node.n and key == node.keys[i]:
        return (node, i)

    // Case 2: reached a leaf without finding the key
    if node.leaf:
        return NOT_FOUND

    // Case 3: recurse into the appropriate child
    DiskRead(node.children[i])
    return B-Tree-Search(node.children[i], key)
```

### Search Example

Search for key **37** in:

```
                    ┌──────┐
                    │  25  │
                    └──┬───┘
               ┌───────┴────────┐
          ┌────┴────┐      ┌────┴────┐
          │  8 | 15 │      │ 30 | 40 │
          └──┬─┬──┬─┘      └──┬─┬──┬─┘
             │ │  │            │ │  │
           ... ... ...       ... │  ...
                                 │
                           ┌─────┴─────┐
                           │ 33 | 35 | 37 │  ← FOUND at index 2
                           └───────────────┘

Step 1: Root [25] → 37 > 25 → go to right child.
Step 2: Node [30, 40] → 37 > 30 and 37 < 40 → go to child c₁ (between 30 and 40).
Step 3: Leaf [33, 35, 37] → scan: 37 found at index 2. ✓
```

**Disk reads: 3** (one per level).

### Time Complexity

At each node, we scan up to $2t - 1$ keys (linear scan, or binary search
for $O(\log t)$).  The tree has height $O(\log_t n)$.

$$T_{\text{search}} = O(t \cdot \log_t n)$$

With binary search within each node:

$$T_{\text{search}} = O(\log t \cdot \log_t n) = O(\log n)$$

---

## 5. Insertion with Node Splitting — Step by Step

### Overview

B-tree insertion uses a **proactive splitting** strategy:

1. Start at the root.
2. If the current node is **full** ($2t - 1$ keys), **split** it before
   descending.  This guarantees we never need to backtrack.
3. Navigate to the correct leaf (all splits handled on the way down).
4. Insert the key into the (non-full) leaf.

### The Split Operation

Split a full child `node.children[i]` that has $2t - 1$ keys:

```
BEFORE split (t=3, full child has 5 keys):

  Parent: [ ... | P | Q | ... ]
                  |
        ┌─────────┴──────────────────────┐
        │  A  |  B  |  C  |  D  |  E     │   ← full child (5 keys)
        └─┬───┴─┬───┴─┬───┴─┬───┴─┬───┬─┘
          c₀    c₁    c₂    c₃    c₄   c₅


AFTER split (median C is promoted to parent):

  Parent: [ ... | P | C | Q | ... ]     ← C promoted
                  |   |   |
                  ↓   ↓   ↓
  Left child:           Right child:
  ┌─────┬─────┐         ┌─────┬─────┐
  │  A  |  B  │         │  D  |  E  │
  └──┬──┴──┬──┴──┐      └──┬──┴──┬──┴──┐
     c₀    c₁    c₂        c₃    c₄    c₅
```

**Mechanics:**
1. Create a new node (the "right half").
2. Move the top $t - 1$ keys (D, E) to the new node.
3. Move the corresponding $t$ children (c₃, c₄, c₅) to the new node.
4. Promote the **median** key (C) into the parent.
5. Insert the new node as a child of the parent (to the right of the
   promoted key).

### Splitting the Root

When the root itself is full:

```
BEFORE (root is full, t=2, max 3 keys):

    ┌────┬────┬────┐
    │ 10 │ 20 │ 30 │   ← root is full
    └────┴────┴────┘

AFTER (new root created):

         ┌────┐
         │ 20 │         ← new root (median promoted)
         └─┬──┘
      ┌────┴────┐
    ┌─┴──┐   ┌──┴─┐
    │ 10 │   │ 30 │    ← left and right halves
    └────┘   └────┘

The tree height increases by 1.
This is the ONLY way a B-tree grows taller.
```

---

## 6. Deletion — All Three Cases

B-tree deletion is more complex than insertion.  Before descending into a
child, ensure it has at least $t$ keys (one more than the minimum $t - 1$).
This guarantees we can always delete without underflow.

### Case 1: Key Is in a Leaf Node

Simply remove the key.

```
Delete 5 from leaf:

  ┌────┬────┬────┐          ┌────┬────┐
  │  3 │  5 │  8 │    →     │  3 │  8 │
  └────┴────┴────┘          └────┴────┘

(Only valid if the leaf has more than t-1 keys, i.e., has a key to spare.)
```

### Case 2: Key Is in an Internal Node

Replace the key with its **in-order predecessor** (largest key in left
subtree) or **in-order successor** (smallest key in right subtree), then
recursively delete that replacement key from the child.

```
Delete 20 from internal node:

          ┌──────┐
          │  20  │
          └──┬───┘
        ┌────┴────┐
   ┌────┴────┐  ┌─┴──────┐
   │ 10 | 15 │  │ 25 | 30│
   └─────────┘  └────────┘

Option A — Replace with predecessor (15):

          ┌──────┐
          │  15  │         ← replaced 20 with 15
          └──┬───┘
        ┌────┴────┐
   ┌────┴────┐  ┌─┴──────┐
   │   10    │  │ 25 | 30│   ← removed 15 from left child
   └─────────┘  └────────┘

Option B — Replace with successor (25):

          ┌──────┐
          │  25  │         ← replaced 20 with 25
          └──┬───┘
        ┌────┴────┐
   ┌────┴────┐  ┌─┴──────┐
   │ 10 | 15 │  │   30   │   ← removed 25 from right child
   └─────────┘  └────────┘
```

Choose whichever child has $\geq t$ keys.  If both children have exactly
$t - 1$ keys, **merge** them first (see Case 3b).

### Case 3: Ensuring Children Have Enough Keys

Before descending into a child to delete, check if the child has at least
$t$ keys.  If it has only $t - 1$:

#### Case 3a: Borrow from a Sibling (Rotation)

If an adjacent sibling has $\geq t$ keys, **rotate** a key through the
parent.

```
Delete from child c₁ which has t-1 keys.  Left sibling c₀ has ≥ t keys.

BEFORE:
            ┌───── 20 ─────┐
            │               │
     ┌──────┴──────┐  ┌────┴────┐
     │  5 | 10 | 15│  │   25    │    ← c₁ has only t-1=1 key
     └─────────────┘  └─────────┘

AFTER (rotate right):
            ┌───── 15 ─────┐       ← parent key 20 replaced by 15
            │               │
     ┌──────┴──────┐  ┌────┴────┐
     │   5 | 10    │  │ 20 | 25 │   ← c₁ now has t=2 keys
     └─────────────┘  └─────────┘

  Steps:
  1. Move parent's key (20) down into c₁.
  2. Move left sibling's largest key (15) up into parent.
  3. Move left sibling's rightmost child to be c₁'s leftmost child.
```

#### Case 3b: Merge with a Sibling

If both adjacent siblings have exactly $t - 1$ keys, **merge** the child
with one sibling and pull down a key from the parent.

```
BEFORE (both children have t-1 = 1 key, t=2):

         ┌──── 20 ────┐
         │             │
     ┌───┴───┐    ┌───┴───┐
     │  10   │    │  30    │
     └───────┘    └────────┘

AFTER (merge):

         ┌──────────────────┐
         │  10  | 20 |  30  │    ← single node with parent key pulled down
         └──────────────────┘

  The parent loses one key.  If the parent was the root and
  is now empty, this merged node becomes the new root
  (tree height decreases by 1).
```

### Deletion Summary

| Situation | Action |
|---|---|
| Key in leaf, leaf has ≥ t keys | Remove directly |
| Key in internal node, left child has ≥ t keys | Replace with predecessor, recurse |
| Key in internal node, right child has ≥ t keys | Replace with successor, recurse |
| Key in internal node, both children have t-1 keys | Merge children, then recurse into merged node |
| Target child has t-1 keys, sibling has ≥ t keys | Rotate (borrow from sibling), then recurse |
| Target child has t-1 keys, all siblings have t-1 keys | Merge with sibling, then recurse |

---

## 7. Complete Insertion Trace (t=2)

Insert keys **10, 20, 30, 40, 50, 60, 70** into an initially empty B-tree
with $t = 2$ (max 3 keys per node).

### Step 1: Insert 10

```
[10]
```

Single node (also the root and a leaf).

### Step 2: Insert 20

```
[10, 20]
```

Room in root.  Just insert in sorted position.

### Step 3: Insert 30

```
[10, 20, 30]      ← root is now FULL (3 = 2t-1)
```

### Step 4: Insert 40

Root is full → **split root first**.

```
Split root at median (20):

         ┌────┐
         │ 20 │           ← new root
         └─┬──┘
      ┌────┴────┐
   ┌──┴──┐   ┌──┴──┐
   │ 10  │   │ 30  │
   └─────┘   └─────┘

Now insert 40 → goes right (40 > 20) → right child [30]:

         ┌────┐
         │ 20 │
         └─┬──┘
      ┌────┴────┐
   ┌──┴──┐   ┌──┴──────┐
   │ 10  │   │ 30 | 40 │
   └─────┘   └─────────┘
```

### Step 5: Insert 50

50 > 20 → go right → child [30, 40]:

```
         ┌────┐
         │ 20 │
         └─┬──┘
      ┌────┴────┐
   ┌──┴──┐   ┌──┴──────────┐
   │ 10  │   │ 30 | 40 | 50│   ← FULL
   └─────┘   └─────────────┘
```

### Step 6: Insert 60

Descend from root.  Right child is full → **split** it before inserting.

```
Split [30, 40, 50] at median (40):

              ┌──────────┐
              │  20 | 40 │       ← 40 promoted to root
              └──┬────┬──┘
           ┌─────┘    └─────┐
        ┌──┴──┐   ┌──┴──┐ ┌┴────┐
        │ 10  │   │ 30  │ │ 50  │
        └─────┘   └─────┘ └─────┘

Now insert 60 → 60 > 40 → rightmost child [50]:

              ┌──────────┐
              │  20 | 40 │
              └──┬────┬──┘
           ┌─────┘    └─────┐
        ┌──┴──┐  ┌──┴──┐ ┌──┴──────┐
        │ 10  │  │ 30  │ │ 50 | 60 │
        └─────┘  └─────┘ └─────────┘
```

### Step 7: Insert 70

70 > 40 → rightmost child [50, 60]:

```
              ┌──────────┐
              │  20 | 40 │
              └──┬────┬──┘
           ┌─────┘    └─────┐
        ┌──┴──┐  ┌──┴──┐ ┌──┴──────────┐
        │ 10  │  │ 30  │ │ 50 | 60 | 70│  ← FULL
        └─────┘  └─────┘ └─────────────┘
```

The tree now has 7 keys across 4 nodes, height 1 (root is level 0).

If we were to insert another key (e.g., 80), the rightmost child would
be split, promoting 60 to the root.  If the root were also full, we'd
split the root too, growing the tree to height 2.

---

## 8. Complete Insertion Trace (t=3)

Insert keys **3, 7, 1, 14, 8, 5, 11, 17, 13, 6, 23, 12, 20, 26, 4, 16, 18, 24, 25, 19**
into an initially empty B-tree with $t = 3$ (max 5 keys per node).

### Steps 1–5: Fill the Root

```
After inserting 3, 7, 1, 14, 8:

  [1, 3, 7, 8, 14]     ← root is now FULL (5 = 2t-1 keys)
```

### Step 6: Insert 5 — Root Split

Root is full → **split at median (7)**, then insert.

```
Split root at median 7:

            ┌────┐
            │  7 │               ← new root
            └─┬──┘
       ┌──────┴──────┐
   ┌───┴───┐     ┌───┴────┐
   │ 1 | 3 │     │ 8 | 14 │
   └───────┘     └────────┘

Insert 5 → 5 < 7 → left child → [1, 3, 5]

            ┌────┐
            │  7 │
            └─┬──┘
       ┌──────┴──────┐
   ┌───┴────────┐  ┌─┴──────┐
   │ 1 | 3 | 5  │  │ 8 | 14 │
   └────────────┘  └────────┘
```

### Steps 7–8: Insert 11, 17

```
Insert 11 → right child (11 > 7) → [8, 11, 14]
Insert 17 → right child (17 > 7) → [8, 11, 14, 17]

            ┌────┐
            │  7 │
            └─┬──┘
       ┌──────┴──────────┐
   ┌───┴────────┐  ┌─────┴──────────┐
   │ 1 | 3 | 5  │  │ 8 | 11 | 14 | 17│
   └────────────┘  └────────────────┘
```

### Step 9: Insert 13

13 > 7 → right child [8, 11, 14, 17] → insert → [8, 11, 13, 14, 17] FULL!

```
            ┌────┐
            │  7 │
            └─┬──┘
       ┌──────┴──────────────┐
   ┌───┴────────┐  ┌────────┴──────────────┐
   │ 1 | 3 | 5  │  │ 8 | 11 | 13 | 14 | 17│  ← FULL
   └────────────┘  └───────────────────────┘
```

### Step 10: Insert 6

6 < 7 → left child [1, 3, 5] → insert → [1, 3, 5, 6]:

```
            ┌────┐
            │  7 │
            └─┬──┘
       ┌──────┴──────────────┐
   ┌───┴──────────┐  ┌──────┴──────────────┐
   │ 1 | 3 | 5 | 6│  │ 8 | 11 | 13 | 14 | 17│
   └──────────────┘  └────────────────────────┘
```

### Step 11: Insert 23

23 > 7 → right child is FULL → **split** right child first.

```
Split [8, 11, 13, 14, 17] at median 13:

              ┌──────────┐
              │  7 | 13  │              ← 13 promoted to root
              └──┬────┬──┘
          ┌──────┘    └──────┐
   ┌──────┴────────┐  ┌─────┴──────┐  ┌────────┐
   │ 1 | 3 | 5 | 6│  │  8 | 11    │  │ 14 | 17│
   └───────────────┘  └───────────┘  └────────┘

Now insert 23 → 23 > 13 → rightmost child → [14, 17, 23]:

              ┌──────────┐
              │  7 | 13  │
              └──┬────┬──┘
          ┌──────┘    └──────┐
   ┌──────┴────────┐ ┌──────┴──┐ ┌──────────────┐
   │ 1 | 3 | 5 | 6│ │ 8 | 11  │ │ 14 | 17 | 23│
   └───────────────┘ └─────────┘ └──────────────┘
```

### Step 12: Insert 12

12 > 7 and 12 < 13 → middle child [8, 11] → [8, 11, 12]:

```
              ┌──────────┐
              │  7 | 13  │
              └──┬────┬──┘
          ┌──────┘    └──────┐
   ┌──────┴────────┐ ┌──────┴──────┐ ┌──────────────┐
   │ 1 | 3 | 5 | 6│ │ 8 | 11 | 12 │ │ 14 | 17 | 23│
   └───────────────┘ └─────────────┘ └──────────────┘
```

### Step 13: Insert 20

20 > 13 → right child [14, 17, 23] → [14, 17, 20, 23]:

```
              ┌──────────┐
              │  7 | 13  │
              └──┬────┬──┘
          ┌──────┘    └──────┐
   ┌──────┴────────┐ ┌──────┴──────┐ ┌──────────────────┐
   │ 1 | 3 | 5 | 6│ │ 8 | 11 | 12 │ │ 14 | 17 | 20 | 23│
   └───────────────┘ └─────────────┘ └──────────────────┘
```

### Step 14: Insert 26

26 > 13 → right child [14, 17, 20, 23] → [14, 17, 20, 23, 26] FULL!

```
              ┌──────────┐
              │  7 | 13  │
              └──┬────┬──┘
          ┌──────┘    └──────┐
   ┌──────┴────────┐ ┌──────┴──────┐ ┌──────────────────────────┐
   │ 1 | 3 | 5 | 6│ │ 8 | 11 | 12 │ │ 14 | 17 | 20 | 23 | 26 │  ← FULL
   └───────────────┘ └─────────────┘ └──────────────────────────┘
```

### Step 15: Insert 4

4 < 7 → left child [1, 3, 5, 6] → [1, 3, 4, 5, 6] FULL!

```
              ┌──────────┐
              │  7 | 13  │
              └──┬────┬──┘
          ┌──────┘    └──────┐
   ┌──────┴──────────────┐ ┌┴─────────┐ ┌──────────────────────────┐
   │ 1 | 3 | 4 | 5 | 6  │ │ 8 |11|12 │ │ 14 | 17 | 20 | 23 | 26 │
   └─────────────────────┘ └──────────┘ └──────────────────────────┘
   ↑ FULL                                ↑ FULL
```

### Step 16: Insert 16

16 > 13 → right child is FULL → **split** it first.

```
Split [14, 17, 20, 23, 26] at median 20:

              ┌────────────────┐
              │  7 | 13 | 20   │         ← 20 promoted
              └──┬────┬────┬───┘
        ┌────────┘    │    └────────┐
  ┌─────┴───────────┐ │  ┌─────┐  ┌┴──────────┐
  │ 1|3|4|5|6       │ │  │14|17│  │ 23 | 26   │
  └─────────────────┘ │  └─────┘  └───────────┘
                  ┌────┴────┐
                  │ 8|11|12 │
                  └─────────┘

Now insert 16 → 16 > 13 and 16 < 20 → child [14, 17] → [14, 16, 17]:

              ┌────────────────┐
              │  7 | 13 | 20   │
              └──┬────┬────┬───┘
        ┌────────┘    │    └────────┐
  ┌─────┴───────────┐ │ ┌────────┐ ┌┴──────────┐
  │ 1|3|4|5|6       │ │ │14|16|17│ │ 23 | 26   │
  └─────────────────┘ │ └────────┘ └───────────┘
                  ┌────┴────┐
                  │ 8|11|12 │
                  └─────────┘
```

### Step 17: Insert 18

18 > 13 and 18 < 20 → child [14, 16, 17] → [14, 16, 17, 18]:

```
              ┌────────────────┐
              │  7 | 13 | 20   │
              └──┬────┬────┬───┘
        ┌────────┘    │    └────────┐
  ┌─────┴───────────┐ │ ┌───────────┐ ┌┴──────────┐
  │ 1|3|4|5|6       │ │ │14|16|17|18│ │ 23 | 26   │
  └─────────────────┘ │ └───────────┘ └───────────┘
                  ┌────┴────┐
                  │ 8|11|12 │
                  └─────────┘
```

### Steps 18–19: Insert 24, 25

24 > 20 → child [23, 26] → [23, 24, 26]
25 > 20 → child [23, 24, 26] → [23, 24, 25, 26]:

```
              ┌────────────────┐
              │  7 | 13 | 20   │
              └──┬────┬────┬───┘
        ┌────────┘    │    └────────┐
  ┌─────┴───────────┐ │ ┌───────────┐ ┌┴──────────────────┐
  │ 1|3|4|5|6       │ │ │14|16|17|18│ │ 23 | 24 | 25 | 26│
  └─────────────────┘ │ └───────────┘ └──────────────────┘
                  ┌────┴────┐
                  │ 8|11|12 │
                  └─────────┘
```

### Step 20: Insert 19

19 > 13 and 19 < 20 → child [14, 16, 17, 18] → [14, 16, 17, 18, 19] FULL!

But wait — we proactively split full nodes on the way down.

First, descend from root [7, 13, 20].  Left child [1,3,4,5,6] is full.
We're going right (19 > 7), so we don't need to split it now.  Continue.
19 > 13 and 19 < 20 → child [14, 16, 17, 18] has 4 keys (not full).
Insert 19 → [14, 16, 17, 18, 19].  Now this child is full, but that's fine
— we only proactively split **before** descending into a child.

```
Final tree after all 20 insertions:

              ┌────────────────┐
              │  7 | 13 | 20   │
              └──┬────┬────┬───┘
        ┌────────┘    │    └────────┐
  ┌─────┴──────────┐  │ ┌───────────────┐ ┌┴──────────────────┐
  │ 1|3|4|5|6      │  │ │14|16|17|18|19 │ │ 23|24|25|26       │
  └────────────────┘  │ └───────────────┘ └───────────────────┘
                  ┌────┴────┐
                  │ 8|11|12 │
                  └─────────┘

  Total keys: 20
  Height: 1
  Nodes: 5
```

---

## 9. B+ Trees and Database Indexing

### What's Different from B-Trees?

| Feature | B-Tree | B+ Tree |
|---|---|---|
| Data location | Keys (with data) in all nodes | Data **only in leaves** |
| Internal nodes | Store keys + data + child pointers | Store keys + child pointers only (routing copies) |
| Leaf linkage | No | Leaves linked as **doubly linked list** |
| Range queries | Must do full traversal | Scan leaf list sequentially |
| Fanout | Lower (data takes space) | Higher (internal nodes are thinner) |
| Duplicate keys | No | Internal keys are "copies" — actual records in leaves |

### B+ Tree Structure

```
B+ Tree (t=3):

  Internal:        ┌─────────────┐
                   │  20  |  50  │      ← routing keys only
                   └──┬────┬──┬──┘
                      │    │  │
           ┌──────────┘    │  └──────────┐
           ↓               ↓             ↓
  Leaves: ┌──────────┐  ┌──────────┐  ┌──────────┐
          │ 5|10|15  │⟷│20|30|40  │⟷│50|60|70  │
          └──────────┘  └──────────┘  └──────────┘
              ↕              ↕              ↕
          data ptrs      data ptrs     data ptrs
          (to rows)      (to rows)     (to rows)

  ⟷ = doubly linked list pointers between leaves
```

### Why Databases Love B+ Trees

1. **Range queries are fast:** Once you find the starting leaf, scan right
   through the linked list.  Example: `SELECT * FROM users WHERE age BETWEEN 25 AND 40`.

2. **High fanout:** Internal nodes hold only keys (no data pointers), so
   more keys fit per disk block → shallower tree → fewer disk reads.

3. **Sequential I/O for scans:** Leaf pages can be laid out sequentially
   on disk, turning random I/O into sequential I/O for range scans.

4. **Consistent leaf-level access:** Every search hits a leaf (no early
   termination at internal nodes), making performance predictable.

### Real-World Parameters

| Database | Default Page Size | Typical Fanout |
|---|---|---|
| PostgreSQL | 8 KB | ~200–500 |
| MySQL/InnoDB | 16 KB | ~500–1200 |
| SQLite | 4 KB | ~100–250 |

A B+ tree with fanout 500 and $10^9$ records has height $\approx 4$.
The root and first internal level are typically cached in RAM, so a lookup
requires only **2 disk reads**.

### Clustered vs Non-Clustered Index

```
Clustered Index (e.g., InnoDB primary key):
  Leaves contain the ACTUAL ROW DATA.
  Table rows are stored in B+ tree order.
  Only ONE clustered index per table.

  [Leaf: id=1, name="Alice", age=30] → [Leaf: id=2, name="Bob", age=25] → ...

Non-Clustered / Secondary Index (e.g., index on 'age'):
  Leaves contain (key, pointer-to-row).
  Lookup requires two steps: index → pointer → actual row ("bookmark lookup").
  Multiple secondary indexes allowed.

  [Leaf: age=25 → row_ptr] → [Leaf: age=30 → row_ptr] → ...
```

---

## 10. Complexity Summary

### B-Tree Operations

| Operation | Time Complexity | Disk I/O |
|---|---|---|
| Search | $O(t \cdot \log_t n)$ | $O(\log_t n)$ |
| Insert | $O(t \cdot \log_t n)$ | $O(\log_t n)$ |
| Delete | $O(t \cdot \log_t n)$ | $O(\log_t n)$ |
| Split | $O(t)$ | $O(1)$ |
| Merge | $O(t)$ | $O(1)$ |
| Range query (k results) | $O(\log_t n + k)$ | $O(\log_t n + k/B)$ |
| Space | $O(n)$ | — |

Where $B$ = keys per leaf page.

### Comparison with Other Structures

| Structure | Search | Insert | Delete | Range | Disk-Friendly? |
|---|---|---|---|---|---|
| Binary Search Tree | O(log n) | O(log n) | O(log n) | O(log n + k) | ✗ |
| Red-Black Tree | O(log n) | O(log n) | O(log n) | O(log n + k) | ✗ |
| Hash Table | O(1) avg | O(1) avg | O(1) avg | O(n) | ✗ |
| **B-Tree** | O(log n) | O(log n) | O(log n) | O(log n + k) | **✓** |
| **B+ Tree** | O(log n) | O(log n) | O(log n) | O(log n + k) | **✓✓** |
| LSM Tree | O(log n) | O(1) amort. | O(log n) | O(log n + k) | ✓ (write-opt.) |

---

## 11. References

1. **Bayer, R. & McCreight, E.** (1972). "Organization and Maintenance of
   Large Ordered Indexes." *Acta Informatica*, 1(3), 173–189.
2. **Comer, D.** (1979). "The Ubiquitous B-Tree." *ACM Computing Surveys*,
   11(2), 121–137.
3. **Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C.** (2022).
   *Introduction to Algorithms* (4th ed.). MIT Press. — Chapter 18: B-Trees.
4. **Graefe, G.** (2011). "Modern B-Tree Techniques." *Foundations and
   Trends in Databases*, 3(4), 203–402.
5. **Ramakrishnan, R. & Gehrke, J.** (2003). *Database Management Systems*
   (3rd ed.). McGraw-Hill. — Chapter 10: Tree-Structured Indexing.
