# AVL Tree Rotations — Detailed Reference

> A complete visual guide to the four AVL rotation cases, with ASCII diagrams,
> balance-factor calculations, and step-by-step walkthroughs.

---

## Table of Contents

1. [AVL Tree Recap](#avl-tree-recap)
2. [Balance Factor](#balance-factor)
3. [When Are Rotations Needed?](#when-are-rotations-needed)
4. [Rotation 1 — Right Rotation (LL Case)](#rotation-1--right-rotation-ll-case)
5. [Rotation 2 — Left Rotation (RR Case)](#rotation-2--left-rotation-rr-case)
6. [Rotation 3 — Left-Right Rotation (LR Case)](#rotation-3--left-right-rotation-lr-case)
7. [Rotation 4 — Right-Left Rotation (RL Case)](#rotation-4--right-left-rotation-rl-case)
8. [Identifying the Correct Rotation](#identifying-the-correct-rotation)
9. [Worked Example: Sequential Insertions](#worked-example-sequential-insertions)
10. [Complexity Summary](#complexity-summary)

---

## AVL Tree Recap

An **AVL tree** (named after Adelson-Velsky and Landis, 1962) is a
**self-balancing Binary Search Tree** where the heights of the left and
right subtrees of every node differ by at most 1.

This height constraint guarantees that the tree height is always
**O(log n)**, ensuring O(log n) worst-case performance for search,
insert, and delete — unlike a plain BST which can degrade to O(n).

---

## Balance Factor

The **balance factor** of a node is defined as:

```
BF(node) = height(left subtree) - height(right subtree)
```

| Balance Factor | Meaning |
|---|---|
| **+1** | Left subtree is one level taller — OK |
| **0** | Both subtrees have equal height — perfectly balanced |
| **−1** | Right subtree is one level taller — OK |
| **+2** | Left-heavy imbalance — needs rotation |
| **−2** | Right-heavy imbalance — needs rotation |

**Convention:** The height of a `None` (empty) subtree is **−1**. A leaf
node has height **0**.

### Example: Computing Balance Factors

```
             30 [BF=+1]          height = 2
            /  \
    [BF=+1] 20   40 [BF=0]      height = 1, height = 0
           /
   [BF=0] 10                    height = 0
```

- `BF(10) = h(None) - h(None) = -1 - (-1) = 0`
- `BF(20) = h(10) - h(None) = 0 - (-1) = +1`
- `BF(40) = h(None) - h(None) = -1 - (-1) = 0`
- `BF(30) = h(20) - h(40) = 1 - 0 = +1`

All balance factors are in {−1, 0, +1}, so this tree is valid.

---

## When Are Rotations Needed?

After every insertion or deletion, we walk **back up from the affected node
to the root**, updating heights and checking balance factors. If any node
has `BF = +2` or `BF = -2`, we perform a rotation to rebalance.

**Key insight:** Only the nodes on the path from the insertion/deletion
point to the root can have their balance factors changed. We fix the
**first** (deepest) imbalanced node, which is sufficient after insertion.
(Deletion may require fixing multiple ancestors.)

---

## Rotation 1 — Right Rotation (LL Case)

### When It Occurs

The imbalanced node `z` has `BF = +2` (left-heavy), and its left child `y`
has `BF ≥ 0` (the heavy side is also on the left).

This means the insertion happened in the **left subtree of the left child**
— hence **"Left-Left" (LL)** case.

### Diagram

```
  BEFORE (imbalance at z):

           z [BF=+2]
          / \
  [BF≥0] y   T4
        / \
       x   T3
      / \
    T1   T2

  Nodes:  z = imbalanced node (grandparent)
          y = left child of z (parent)
          x = left child of y (child where insertion occurred)

  Subtrees T1, T2, T3, T4 may be empty or non-empty.
```

### Right Rotation Steps

```
  Step 1: y becomes the new root of this subtree.
  Step 2: z becomes y's right child.
  Step 3: y's old right subtree (T3) becomes z's new left child.

  AFTER (right rotation around z):

            y [BF=0]
          /   \
         x     z
        / \   / \
      T1  T2 T3  T4
```

### Why It Works

- **BST property preserved:** T1 < x < T2 < y < T3 < z < T4
  (same ordering before and after).
- **Heights balanced:** Both subtrees of y now have equal or near-equal
  height.

### Pseudocode

```
function right_rotate(z):
    y = z.left
    T3 = y.right

    # Perform rotation
    y.right = z
    z.left = T3

    # Update heights
    z.height = 1 + max(height(z.left), height(z.right))
    y.height = 1 + max(height(y.left), height(y.right))

    return y  # new root of this subtree
```

### Concrete Example

Inserting 5, 10, 15... wait, let's do a left-heavy example.
Insert 30, 20, 10 in that order:

```
  After insert 30:     After insert 20:     After insert 10:

       30                   30 [BF=+1]          30 [BF=+2] ← IMBALANCED
                           /                    /
                          20 [BF=0]           20 [BF=+1]
                                              /
                                            10 [BF=0]

  This is the LL case: z=30, y=20, x=10.
  Apply RIGHT ROTATION around z=30:

           20 [BF=0]
          /  \
   [BF=0] 10  30 [BF=0]
```

---

## Rotation 2 — Left Rotation (RR Case)

### When It Occurs

The imbalanced node `z` has `BF = −2` (right-heavy), and its right child `y`
has `BF ≤ 0` (heavy side also on the right).

Insertion happened in the **right subtree of the right child** — the
**"Right-Right" (RR)** case.

### Diagram

```
  BEFORE (imbalance at z):

     z [BF=-2]
    / \
  T1   y [BF≤0]
      / \
    T2   x
        / \
      T3   T4
```

### Left Rotation Steps

```
  Step 1: y becomes the new root of this subtree.
  Step 2: z becomes y's left child.
  Step 3: y's old left subtree (T2) becomes z's new right child.

  AFTER (left rotation around z):

          y [BF=0]
        /   \
       z     x
      / \   / \
    T1  T2 T3  T4
```

### Why It Works

- **BST property preserved:** T1 < z < T2 < y < T3 < x < T4.
- **Heights balanced.**

### Pseudocode

```
function left_rotate(z):
    y = z.right
    T2 = y.left

    # Perform rotation
    y.left = z
    z.right = T2

    # Update heights
    z.height = 1 + max(height(z.left), height(z.right))
    y.height = 1 + max(height(y.left), height(y.right))

    return y  # new root of this subtree
```

### Concrete Example

Insert 10, 20, 30:

```
  After insert 10:     After insert 20:     After insert 30:

       10                 10 [BF=-1]          10 [BF=-2] ← IMBALANCED
                            \                   \
                           20 [BF=0]           20 [BF=-1]
                                                 \
                                                 30 [BF=0]

  RR case: z=10, y=20, x=30.
  Apply LEFT ROTATION around z=10:

           20 [BF=0]
          /  \
   [BF=0] 10  30 [BF=0]
```

---

## Rotation 3 — Left-Right Rotation (LR Case)

### When It Occurs

The imbalanced node `z` has `BF = +2` (left-heavy), but its left child `y`
has `BF = −1` (y's right subtree is taller).

Insertion happened in the **right subtree of the left child** — a
**"Left-Right" (LR)** zigzag case. A single rotation won't fix this;
we need a **double rotation**.

### Diagram

```
  BEFORE (imbalance at z):

           z [BF=+2]
          / \
  [BF=-1] y   T4
        / \
      T1   x [BF=0 or ±1]
          / \
        T2   T3
```

### Two-Step Fix

**Step 1:** Left-rotate around `y` (straighten the zigzag into LL shape).

```
  After LEFT ROTATION around y:

           z [BF=+2]
          / \
         x   T4
        / \
       y   T3
      / \
    T1   T2
```

**Step 2:** Right-rotate around `z` (standard LL fix).

```
  After RIGHT ROTATION around z:

            x
          /   \
         y     z
        / \   / \
      T1  T2 T3  T4
```

### Why Two Rotations?

The zigzag shape means a single rotation would just shift the imbalance
to the other side. By first straightening with a rotation on `y`, we
convert LR → LL, then apply the standard LL fix.

### Concrete Example

Insert 30, 10, 20:

```
  After insert 30:     After insert 10:     After insert 20:

       30                 30 [BF=+1]          30 [BF=+2] ← IMBALANCED
                         /                    /
                       10 [BF=0]            10 [BF=-1]
                                              \
                                              20 [BF=0]

  LR case: z=30, y=10, x=20.

  Step 1 — Left rotate around y=10:

       30 [BF=+2]
      /
    20
   /
  10

  Step 2 — Right rotate around z=30:

       20 [BF=0]
      /  \
    10    30
```

---

## Rotation 4 — Right-Left Rotation (RL Case)

### When It Occurs

The imbalanced node `z` has `BF = −2` (right-heavy), but its right child `y`
has `BF = +1` (y's left subtree is taller).

Insertion happened in the **left subtree of the right child** — a
**"Right-Left" (RL)** zigzag case.

### Diagram

```
  BEFORE (imbalance at z):

     z [BF=-2]
    / \
  T1   y [BF=+1]
      / \
     x   T4
    / \
  T2   T3
```

### Two-Step Fix

**Step 1:** Right-rotate around `y` (straighten the zigzag into RR shape).

```
  After RIGHT ROTATION around y:

     z [BF=-2]
    / \
  T1   x
      / \
    T2   y
        / \
      T3   T4
```

**Step 2:** Left-rotate around `z` (standard RR fix).

```
  After LEFT ROTATION around z:

          x
        /   \
       z     y
      / \   / \
    T1  T2 T3  T4
```

### Concrete Example

Insert 10, 30, 20:

```
  After insert 10:     After insert 30:     After insert 20:

       10                 10 [BF=-1]          10 [BF=-2] ← IMBALANCED
                            \                   \
                           30 [BF=0]           30 [BF=+1]
                                              /
                                            20 [BF=0]

  RL case: z=10, y=30, x=20.

  Step 1 — Right rotate around y=30:

    10
      \
      20
        \
        30

  Step 2 — Left rotate around z=10:

       20 [BF=0]
      /  \
    10    30
```

---

## Identifying the Correct Rotation

When you find an imbalanced node `z` (with `BF = +2` or `BF = −2`), use
this decision table:

```
  ┌─────────────────────────────────────────────────────────┐
  │            BF(z) = +2 (left-heavy)                      │
  │                                                         │
  │  BF(z.left) ≥ 0 ?                                      │
  │    YES → LL Case → Single Right Rotation                │
  │    NO  → LR Case → Left Rotation on z.left,            │
  │                     then Right Rotation on z            │
  ├─────────────────────────────────────────────────────────┤
  │            BF(z) = -2 (right-heavy)                     │
  │                                                         │
  │  BF(z.right) ≤ 0 ?                                     │
  │    YES → RR Case → Single Left Rotation                 │
  │    NO  → RL Case → Right Rotation on z.right,           │
  │                     then Left Rotation on z             │
  └─────────────────────────────────────────────────────────┘
```

### Quick-Reference Table

| Imbalance at z | Child's BF | Case | Rotation(s) |
|---|---|---|---|
| BF = +2 | BF(left) = +1 or 0 | LL | Right rotation on z |
| BF = +2 | BF(left) = −1 | LR | Left on z.left, then Right on z |
| BF = −2 | BF(right) = −1 or 0 | RR | Left rotation on z |
| BF = −2 | BF(right) = +1 | RL | Right on z.right, then Left on z |

---

## Worked Example: Sequential Insertions

Let's build an AVL tree by inserting: **15, 25, 35, 10, 5, 20, 30, 40**

### Insert 15

```
  15 [BF=0, h=0]
```

### Insert 25

```
  15 [BF=-1, h=1]
    \
    25 [BF=0, h=0]
```

Balanced ✓

### Insert 35

```
  15 [BF=-2] ← IMBALANCED!
    \
    25 [BF=-1]
      \
      35

  RR Case: z=15, y=25, x=35
  Apply LEFT ROTATION around z=15:

      25 [BF=0, h=1]
     /  \
   15    35
 [BF=0] [BF=0]
```

### Insert 10

```
      25 [BF=+1, h=2]
     /  \
   15    35
  /
 10

  BF(15) = 1-(-1) = +1 ✓
  BF(25) = 1-0 = +1 ✓
```

Balanced ✓

### Insert 5

```
        25 [BF=+2] ← IMBALANCED!
       /  \
     15    35
    /
   10
  /
 5

  BF(10) = +1, BF(15) = +2... wait, let's check from bottom:
  BF(5) = 0
  BF(10) = 0 - (-1) = +1
  BF(15) = 1 - (-1) = +2  ← FIRST imbalanced node!

  LL Case: z=15, y=10, x=5
  Apply RIGHT ROTATION around z=15:

        25 [BF=+1, h=2]
       /  \
     10    35
    /  \
   5    15
```

Balanced ✓

### Insert 20

```
        25 [BF=+1, h=2]
       /  \
     10    35
    /  \
   5    15
          \
          20

  BF(15) = -1 - (-1) = -1 ✓
  BF(10) = 0 - 1 = -1 ✓  (left subtree h=0, right subtree h=1)
  BF(25) = 2 - 0 = +2... let me recompute.

  h(5) = 0, h(15) = 1 (because of 20), h(10) = 2
  h(35) = 0
  BF(25) = h(10 subtree) - h(35 subtree) = 2 - 0 = +2 ← IMBALANCED!

  BF(10) = h(5) - h(15) = 0 - 1 = -1

  BF(z=25) = +2, BF(z.left=10) = -1 → LR Case!

  Step 1 — Left rotate around 10:

        25
       /  \
     15    35
    /  \
   10   20
  /
 5

  Step 2 — Right rotate around 25:

        15
       /  \
     10    25
    /     /  \
   5    20    35
```

Balanced ✓

### Insert 30

```
        15
       /  \
     10    25
    /     /  \
   5    20    35
              /
            30

  BF(35) = +1, BF(25) = 1-1 = 0, BF(15) = 1-2 = -1 ✓
```

Balanced ✓

### Insert 40

```
        15
       /  \
     10    25
    /     /  \
   5    20    35
             /  \
           30    40

  BF(35) = 0, BF(25) = 0-2 = -1... recompute:
  h(20) = 0, h(35) = 1
  BF(25) = 0 - 1 = -1 ✓
  h(25 subtree) = 2, h(10 subtree) = 1
  BF(15) = 1 - 2 = -1 ✓
```

Balanced ✓

### Final AVL Tree

```
              15
            /    \
          10      25
         /       /  \
        5      20    35
                    /  \
                  30    40
```

Every node has BF ∈ {−1, 0, +1}. ✓

---

## Complexity Summary

| Operation | Time Complexity | Rotations Needed |
|---|---|---|
| Search | O(log n) | 0 |
| Insert | O(log n) | At most 2 (one single or one double) |
| Delete | O(log n) | At most O(log n) rotations |
| Single Rotation | O(1) | — |
| Double Rotation | O(1) | — |

### Space Complexity

- **O(n)** for the tree itself.
- **O(log n)** for the recursion stack during operations (since the height
  is guaranteed O(log n)).

### Key Takeaway

AVL trees trade slightly more work at insertion/deletion time (rotations)
for a **strict guarantee** that operations remain O(log n). This makes them
ideal for **read-heavy** workloads where consistent search performance is
critical.
