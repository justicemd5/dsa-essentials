# 15 — Advanced Data Structures

> *Standard arrays, lists, and balanced BSTs solve a huge range of problems —
> but when you need near-constant-time merges, disk-friendly search, or the
> ability to "travel back in time" through previous versions of your data,
> you reach for an advanced data structure.*

---

## Table of Contents

1. [Disjoint Set Union (Union-Find)](#1-disjoint-set-union-union-find)
2. [Fibonacci Heaps](#2-fibonacci-heaps)
3. [B-Trees](#3-b-trees)
4. [Skip Lists](#4-skip-lists)
5. [Persistent Data Structures](#5-persistent-data-structures)
6. [Complexity Comparison](#6-complexity-comparison)
7. [Example Files](#7-example-files)
8. [References](#8-references)

---

## 1 — Disjoint Set Union (Union-Find)

### 1.1 The Problem

Maintain a collection of **disjoint sets** under two operations:

| Operation | Description |
|---|---|
| **Find(x)** | Return the canonical representative of the set containing x. |
| **Union(x, y)** | Merge the sets containing x and y into a single set. |

Applications: Kruskal's MST, connected components, cycle detection in
undirected graphs, percolation, image segmentation, equivalence classes.

### 1.2 Naïve Representation

Each set is a rooted tree.  Every element points to its parent; the root
points to itself and serves as the set representative.

```
  Initial (each element is its own set):

    0    1    2    3    4    5
```

After Union(0, 1) and Union(2, 3):

```
    0       2
    |       |
    1       3       4    5
```

After Union(0, 2):

```
        0
       / \
      1   2
          |
          3         4    5
```

**Problem:** Without optimizations, trees can degenerate into long chains,
making Find O(n).

### 1.3 Union by Rank

Attach the **shorter** tree under the root of the **taller** tree.  The
"rank" of a node is an upper bound on the height of its subtree.

```
Union by Rank — Union(4, 5) then Union(0, 4):

  Step 1: Union(4, 5)          Step 2: Union(0, 4)
          4                            0          ← rank 2 > rank 1
          |                          / | \
          5                         1  2  4
                                      |   |
                                      3   5

  (4 has rank 1, 0 has rank 2 → attach 4 under 0)
```

**Guarantee:** With union by rank alone, tree height ≤ log₂ n, so Find is
O(log n).

### 1.4 Path Compression

During **Find(x)**, make every node on the path from x to the root point
**directly** to the root.

```
Before Find(3):                 After Find(3) with path compression:

        0                                 0
       / \                             / / \ \
      1   2                           1 2   3  4
          |                                    |
          3                                    5
```

Every node visited during the traversal (here: 3 → 2 → 0) is reattached
directly to the root.  Future Finds on these nodes are O(1).

### 1.5 Combined: Nearly O(α(n))

When **both** union by rank and path compression are used together, the
amortized cost per operation is **O(α(n))**, where α is the **inverse
Ackermann function** — a function that grows so slowly it is ≤ 4 for all
practical input sizes (n < 10⁸⁰).

```mermaid
graph TD
    subgraph "Before path compression"
        A0[0] --- A1[1]
        A0 --- A2[2]
        A2 --- A3[3]
        A3 --- A6[6]
        A0 --- A4[4]
        A4 --- A5[5]
    end
    subgraph "After Find(6) with path compression"
        B0[0] --- B1[1]
        B0 --- B2[2]
        B0 --- B3[3]
        B0 --- B6[6]
        B0 --- B4[4]
        B4 --- B5[5]
    end
```

### 1.6 Pseudocode

```
MakeSet(x):
    parent[x] = x
    rank[x]   = 0

Find(x):                          # with path compression
    if parent[x] ≠ x:
        parent[x] = Find(parent[x])
    return parent[x]

Union(x, y):                      # with union by rank
    rx = Find(x)
    ry = Find(y)
    if rx == ry: return            # already in same set

    if rank[rx] < rank[ry]: swap(rx, ry)
    parent[ry] = rx               # attach shorter tree under taller
    if rank[rx] == rank[ry]:
        rank[rx] += 1
```

### 1.7 Complexity

| Operation | Naïve | Union by Rank | Path Compression | Both |
|---|---|---|---|---|
| Find | O(n) | O(log n) | O(log n) amortized | **O(α(n))** amortized |
| Union | O(n) | O(log n) | O(log n) amortized | **O(α(n))** amortized |
| Space | O(n) | O(n) | O(n) | O(n) |

---

## 2 — Fibonacci Heaps

### 2.1 Motivation

Binary heaps support insert and extract-min in O(log n), but
**decrease-key** is also O(log n).  Dijkstra's algorithm performs
O(V) extract-min and O(E) decrease-key operations.  With a binary heap the
total is O((V + E) log V).

A **Fibonacci heap** reduces decrease-key to **O(1) amortized**, bringing
Dijkstra to **O(V log V + E)** — a significant improvement for dense graphs.

### 2.2 Structure

A Fibonacci heap is a collection of **heap-ordered trees** (min-heap
property).  Unlike a binomial heap, the trees are not constrained to be
binomial — they can have any shape.

```
Fibonacci Heap (min-pointer → 3):

    ┌───┐   ┌───┐   ┌───┐
    │ 3 │──▸│ 7 │──▸│ 18│──▸ (circular doubly linked root list)
    └─┬─┘   └─┬─┘   └───┘
      │       │
    ┌─┴─┐   ┌─┴─┐
    │ 5 │   │ 9 │
    └─┬─┘   └───┘
      │
    ┌─┴─┐
    │ 8 │
    └───┘

    min-pointer ──→ node with key 3
    n = 7 nodes total
```

### 2.3 Key Operations

| Operation | Amortized Cost | How |
|---|---|---|
| **Insert** | O(1) | Add new tree to root list; update min pointer. |
| **Find-Min** | O(1) | Return the min pointer. |
| **Union** | O(1) | Concatenate the two root lists. |
| **Extract-Min** | O(log n) | Remove min; add its children to root list; **consolidate** trees so no two roots have the same degree. |
| **Decrease-Key** | O(1) | Cut the node from its parent, add to root list; cascading cuts if parent was already marked. |
| **Delete** | O(log n) | Decrease-key to −∞, then extract-min. |

### 2.4 Why "Fibonacci"?

During **consolidation** after extract-min, the heap merges trees of equal
degree (like binomial heap linking).  The **cascading cut** mechanism
guarantees that a node of degree k has at least F(k+2) descendants, where
F(i) is the i-th Fibonacci number.  This bounds the maximum degree of any
node to O(log n).

### 2.5 Decrease-Key and Cascading Cuts

```
Decrease-Key(node 46, new key = 15):

  BEFORE:                               AFTER:
       ┌───┐                               ┌───┐       ┌────┐
       │ 7 │  (marked=false)               │ 7*│       │ 15 │  ← moved to
       └─┬─┘                               └─┬─┘       └────┘    root list
      ┌──┴──┐                                │
    ┌─┴─┐ ┌─┴─┐                           ┌─┴─┐
    │24 │ │46 │  ← decrease to 15         │24 │
    └───┘ └─┬─┘                            └───┘
            │
          ┌─┴─┐
          │ 50│                     node 7 becomes *marked*
          └───┘                     (lost one child)

  If 7 was already marked → cascading cut:
  cut 7 from its parent, add to root list, unmark it.
  Check 7's parent, and repeat if also marked.
```

### 2.6 Practical Considerations

Fibonacci heaps have excellent **asymptotic** performance but large constant
factors and complex implementation.  In practice, simpler structures (binary
heaps, pairing heaps) often win for small to medium inputs.  Fibonacci heaps
shine in theory and in algorithms where the O(1) decrease-key is critical
for the overall complexity bound (Dijkstra, Prim's MST).

---

## 3 — B-Trees

### 3.1 Motivation

When data lives on **disk**, the cost model changes: a single disk read
fetches an entire **block** (e.g., 4 KB).  A binary tree of 1 million keys
has height ≈ 20 — that's 20 disk reads per search.  A B-tree with branching
factor 1000 stores the same keys in height ≈ 2, needing only **2–3 disk
reads**.

### 3.2 Definition

A **B-tree of minimum degree t** (t ≥ 2) satisfies:

1. Every node has at most **2t − 1** keys and **2t** children.
2. Every non-root internal node has at least **t − 1** keys and **t** children.
3. The root has at least **1** key (if the tree is non-empty).
4. All leaves are at the **same depth**.
5. Keys within a node are stored in **sorted order**.

### 3.3 Node Structure

```
B-tree node (t = 3, so max keys = 5):

    ┌─────────────────────────────────────────┐
    │  k₁  │  k₂  │  k₃  │  k₄  │  k₅  │   │   ← up to 2t-1 = 5 keys
    └──┬───┴──┬───┴──┬───┴──┬───┴──┬───┴──┬──┘
       │      │      │      │      │      │       ← up to 2t = 6 child pointers
      c₀     c₁    c₂     c₃    c₄     c₅

    All keys in subtree c₀ < k₁ < all keys in subtree c₁ < k₂ < ...
```

### 3.4 Search

```
B-Tree-Search(node, key):
    i = 0
    while i < node.n and key > node.keys[i]:
        i += 1
    if i < node.n and key == node.keys[i]:
        return (node, i)              # found
    if node.is_leaf:
        return None                   # not found
    DiskRead(node.children[i])
    return B-Tree-Search(node.children[i], key)
```

Time: O(t · log_t(n)) — at each of the O(log_t n) levels, we scan up to
2t − 1 keys.

### 3.5 Insertion with Node Splitting

Insert proceeds top-down.  If we encounter a **full** node (2t − 1 keys)
on the way down, we **split** it preemptively so that we never need to
split going back up.

```
Splitting a full node (t = 3, node has 5 keys):

  BEFORE:
    Parent: [ ... | 20 |  50 | ... ]
                    |
        ┌──────────────────────────────┐
        │  22 | 25 | 30 | 35 | 40     │  ← full (5 keys = 2t-1)
        └──────────────────────────────┘

  AFTER (split at median 30):
    Parent: [ ... | 20 | 30 | 50 | ... ]    ← median 30 promoted
                    |    |    |
                    ↓    ↓    ↓
        ┌────────────┐  ┌────────────┐
        │  22 | 25   │  │  35 | 40   │      ← two nodes with t-1 keys each
        └────────────┘  └────────────┘
```

### 3.6 Insertion Example — Step by Step

Insert keys 10, 20, 5, 6, 12, 30, 7, 17 into a B-tree with t = 3.

```
Step 1: Insert 10
    [10]

Step 2: Insert 20
    [10, 20]

Step 3: Insert 5
    [5, 10, 20]

Step 4: Insert 6
    [5, 6, 10, 20]

Step 5: Insert 12
    [5, 6, 10, 12, 20]    ← full!  (5 keys = 2t-1)

Step 6: Insert 30 — root is full, split first:
    Split root at median (10):

              [10]
             /    \
        [5, 6]   [12, 20]

    Now insert 30 → goes right → [12, 20, 30]

              [10]
             /    \
        [5, 6]   [12, 20, 30]

Step 7: Insert 7 → goes left → [5, 6, 7]

              [10]
             /    \
       [5, 6, 7]  [12, 20, 30]

Step 8: Insert 17 → goes right → [12, 17, 20, 30]

              [10]
             /    \
       [5, 6, 7]  [12, 17, 20, 30]
```

### 3.7 Deletion Cases

Deletion from a B-tree is more complex.  Three main cases:

| Case | Description |
|---|---|
| **1. Key in leaf** | Simply remove the key (if node has ≥ t keys). |
| **2. Key in internal node** | Replace with in-order predecessor or successor (from a child with ≥ t keys), then delete that key from the child. |
| **3. Child has t−1 keys** | Before descending, either **borrow** a key from a sibling (rotation) or **merge** the child with a sibling. |

### 3.8 B-Tree Complexity

| Operation | Time Complexity | Disk Reads |
|---|---|---|
| Search | O(t · log_t n) | O(log_t n) |
| Insert | O(t · log_t n) | O(log_t n) |
| Delete | O(t · log_t n) | O(log_t n) |
| Space | O(n) | — |

Height: $h \leq \log_t\!\left(\frac{n+1}{2}\right)$

### 3.9 B+ Trees

A **B+ tree** is a variant where:
- All data records (or pointers to them) live in the **leaves**.
- Internal nodes only store **keys** (copies used for routing).
- Leaves are linked in a **doubly linked list** for efficient range scans.

```
B+ Tree (t = 3):

    Internal:        [  20  |  50  ]
                    /        |        \
    Leaves:   [5,10,15] ↔ [20,30,40] ↔ [50,60,70]
                 ↕             ↕             ↕
              data ptrs     data ptrs     data ptrs

    Range query [12..55]:  Find leaf with 15, then scan right → 15,20,30,40,50,55 ✓
```

B+ trees are the **standard index structure** in virtually all relational
databases (PostgreSQL, MySQL/InnoDB, SQLite) and file systems (NTFS, ext4,
HFS+).

---

## 4 — Skip Lists

### 4.1 Motivation

Balanced BSTs (AVL, Red-Black) guarantee O(log n) operations but require
complex rotations.  A **skip list** achieves the same expected bounds using
**randomization** — no rotations needed.

### 4.2 Structure

A skip list is a hierarchy of sorted linked lists.  The bottom level (L0)
contains all elements.  Each higher level is a random subset of the level
below, where each element is promoted with probability p (typically ½).

```
Level 3:  HEAD ──────────────────────────────────────→ 78 ─────→ NIL
              │                                         │
Level 2:  HEAD ──────────→ 25 ───────────────→ 55 ──→ 78 ─────→ NIL
              │              │                   │      │
Level 1:  HEAD ───→ 12 ──→ 25 ──→ 37 ────────→ 55 ──→ 78 ─────→ NIL
              │      │      │      │             │      │
Level 0:  HEAD → 6 → 12 → 25 → 37 → 42 → 50 → 55 → 78 → 90 → NIL
```

### 4.3 Search

To search for key k, start at the **top-left** (highest level of HEAD).
Move **right** if the next node's key ≤ k; move **down** if the next node's
key > k or we've reached NIL.

```
Search for 42:

Level 3:  HEAD ─→ [78 > 42, go down]
Level 2:  HEAD ─→ 25 ─→ [55 > 42, go down]
Level 1:         25 ─→ 37 ─→ [55 > 42, go down]
Level 0:              37 ─→ 42 ✓ FOUND
```

Expected comparisons: O(log n).

### 4.4 Insertion

1. Search for the position (recording the "update" vector of predecessors
   at each level).
2. Flip coins to determine the new node's level: keep promoting with
   probability p until you get "tails" or hit max level.
3. Splice the new node into each level up to its chosen level.

```
Insert 45 (coin flips give level 2):

  Before:
    L2: HEAD → 25 → 55 → NIL
    L1: HEAD → 25 → 37 → 55 → NIL
    L0: HEAD → 25 → 37 → 42 → 50 → 55 → NIL

  After:
    L2: HEAD → 25 ─────→ 45 → 55 → NIL       ← spliced at L2
    L1: HEAD → 25 → 37 → 45 → 55 → NIL       ← spliced at L1
    L0: HEAD → 25 → 37 → 42 → 45 → 50 → 55 → NIL   ← spliced at L0
```

### 4.5 Skip List Complexity

| Operation | Expected | Worst Case |
|---|---|---|
| Search | O(log n) | O(n) |
| Insert | O(log n) | O(n) |
| Delete | O(log n) | O(n) |
| Space | O(n) expected | O(n log n) |

Expected height: O(log n).  Expected space per element: 1/(1−p) pointers
(≈ 2 for p = ½).

### 4.6 Skip Lists vs Balanced BSTs

| Aspect | Skip List | AVL / Red-Black Tree |
|---|---|---|
| Implementation | Simple (linked lists + coin flips) | Complex rotations |
| Concurrent access | Easy to make lock-free | Difficult |
| Cache behavior | Pointer-heavy, less cache-friendly | Similar |
| Guarantee | Probabilistic O(log n) | Deterministic O(log n) |
| Range queries | Natural (scan level 0) | In-order traversal |

Used in: Redis sorted sets, LevelDB/RocksDB memtable, Lucene.

---

## 5 — Persistent Data Structures

### 5.1 The Idea

A **persistent** data structure preserves all previous versions of itself
when modified.  After an update, both the old version and the new version
are accessible.

| Type | Access Old Versions | Modify Old Versions |
|---|---|---|
| **Ephemeral** | ✗ | ✗ |
| **Partially persistent** | ✓ (read) | ✗ |
| **Fully persistent** | ✓ (read) | ✓ (branch from any version) |
| **Confluently persistent** | ✓ | ✓ + merge two versions |

### 5.2 Fat Nodes

Store all modifications **inside** each node as a timestamped list.

```
Fat Node for key = 30:

  ┌──────────────────────────────────────────────┐
  │  key = 30                                    │
  │  left:   [(v0, ptr_A), (v3, ptr_B)]          │
  │  right:  [(v0, ptr_C), (v2, ptr_D), (v5, E)] │
  └──────────────────────────────────────────────┘

  To read "right" at version 2: find latest entry ≤ v2 → ptr_D
  To read "right" at version 1: find latest entry ≤ v1 → ptr_C
```

- **Advantage:** O(1) extra space per modification.
- **Disadvantage:** Access time increases (binary search over version list).

### 5.3 Path Copying

When modifying a node, **copy** every node on the **root-to-modified-node
path**.  Unmodified subtrees are **shared** between versions.

```
Persistent BST — Insert 25 into version v0:

  Version v0:                   Version v1 (insert 25):

       ┌───┐                         ┌───┐   (new root copy)
       │ 30│                         │ 30│
       └─┬─┘                         └─┬─┘
      ┌──┴──┐                       ┌──┴──┐
    ┌─┴─┐ ┌─┴─┐                  ┌─┴─┐ ┌─┴─┐
    │ 20│ │ 40│                  │ 20│ │ 40│  ← shared with v0
    └───┘ └───┘                  └─┬─┘ └───┘
                                   │ (new copy)
                                 ┌─┴──┐
                                 │ 20 │
                                 └──┬─┘
                                    │
                                  ┌─┴─┐
                                  │ 25│  ← new node
                                  └───┘

  Shared nodes: 40 (and its entire subtree)
  Copied nodes: 30, 20 (on the path to the insertion point)

  version_roots = [ptr_to_v0_root_30, ptr_to_v1_root_30']
```

```mermaid
graph TD
    subgraph "Version v0"
        V0_30["30 (v0)"]
        V0_20["20 (v0)"]
        V0_40["40"]
        V0_30 --> V0_20
        V0_30 --> V0_40
    end

    subgraph "Version v1 (insert 25)"
        V1_30["30 (v1, copy)"]
        V1_20["20 (v1, copy)"]
        V1_25["25 (new)"]
        V1_30 --> V1_20
        V1_30 --> V0_40
        V1_20 --> V1_25
    end
```

### 5.4 Complexity of Path Copying

For a balanced tree of height h:

| Operation | Time | Extra Space |
|---|---|---|
| Query any version | O(log n) | — |
| Update (insert/delete) | O(log n) | O(log n) new nodes per update |
| Total space for m updates | O(n + m log n) | — |

### 5.5 Persistent Arrays (using Balanced Trees)

A flat array can be made persistent by storing it as a balanced binary tree
(indexed by position).  Get(i) and Set(i, val) both take O(log n) time,
and each Set creates O(log n) new nodes via path copying.

```
Persistent Array [A, B, C, D] as balanced tree:

        ┌───┐
        │ 1 │    (internal index node)
        └─┬─┘
       ┌──┴──┐
     ┌─┴─┐ ┌─┴─┐
     │ 0 │ │ 2 │
     └─┬─┘ └─┬─┘
    ┌──┴──┐ ┌┴──┐
    │  A  ││  C │
    └─────┘└────┘
       │      │
       B      D

  Set(2, X) → copy nodes on path from root to index 2, update leaf to X.
  Old version still points to C; new version points to X.
```

### 5.6 Applications

- **Functional programming:** Immutable data structures in Haskell, Clojure,
  Scala (persistent vectors, hash-array-mapped tries).
- **Version control:** Conceptual basis for Git's object model (trees of
  tree objects sharing subtrees between commits).
- **Computational geometry:** Persistent segment trees for planar point
  location.
- **Retroactive data structures:** Answer queries about "what if we had
  inserted x at time t?"

---

## 6 — Complexity Comparison

### 6.1 Priority Queue Variants

| Operation | Binary Heap | Binomial Heap | Fibonacci Heap | Pairing Heap |
|---|---|---|---|---|
| Insert | O(log n) | O(log n) | **O(1)** | O(1) |
| Find-Min | O(1) | O(1) | O(1) | O(1) |
| Extract-Min | O(log n) | O(log n) | O(log n) | O(log n) amort. |
| Decrease-Key | O(log n) | O(log n) | **O(1)** amort. | O(log n) amort.† |
| Merge | O(n) | O(log n) | **O(1)** | O(1) |

† Pairing heap decrease-key is conjectured O(1) amortized but proven
O(log log n) amortized.

### 6.2 Search Structures

| Operation | BST (balanced) | B-Tree (degree t) | Skip List | Hash Table |
|---|---|---|---|---|
| Search | O(log n) | O(t log_t n) | O(log n) exp. | O(1) exp. |
| Insert | O(log n) | O(t log_t n) | O(log n) exp. | O(1) exp. |
| Delete | O(log n) | O(t log_t n) | O(log n) exp. | O(1) exp. |
| Range query | O(log n + k) | O(log_t n + k) | O(log n + k) | O(n) |
| Ordered iteration | O(n) | O(n) | O(n) | O(n log n) |

### 6.3 Union-Find

| Optimization | Find | Union | Notes |
|---|---|---|---|
| None | O(n) | O(n) | Linked lists or degenerate trees |
| Union by rank | O(log n) | O(log n) | Height bounded by log n |
| Path compression only | O(log n) amort. | O(log n) amort. | Iterated log bound |
| **Both** | **O(α(n))** amort. | **O(α(n))** amort. | Inverse Ackermann |

### 6.4 Persistence Overhead

| Technique | Time Overhead | Space Overhead per Update |
|---|---|---|
| Fat nodes | O(log v) per access (v = #versions) | O(1) |
| Path copying | O(1) (same as ephemeral) | O(log n) |
| Node copying (Driscoll et al.) | O(1) amortized | O(1) amortized |

---

## 7 — Example Files

| File | Description |
|---|---|
| [examples/union-find.py](examples/union-find.py) | Complete Union-Find with union by rank + path compression. Demonstrates Kruskal's MST usage, cycle detection, step-by-step tree traces. |
| [examples/btree-implementation.md](examples/btree-implementation.md) | Detailed walkthrough of B-Tree properties, search, insertion with node splitting, deletion cases, ASCII diagrams at each step, and B+ tree overview. |

---

## 8 — References

1. **Tarjan, R. E.** (1975). "Efficiency of a Good But Not Linear Set Union
   Algorithm." *Journal of the ACM*, 22(2), 215–225.
2. **Fredman, M. L. & Tarjan, R. E.** (1987). "Fibonacci Heaps and Their
   Uses in Improved Network Optimization Algorithms." *JACM*, 34(3),
   596–615.
3. **Bayer, R. & McCreight, E.** (1972). "Organization and Maintenance of
   Large Ordered Indexes." *Acta Informatica*, 1(3), 173–189.
4. **Pugh, W.** (1990). "Skip Lists: A Probabilistic Alternative to
   Balanced Trees." *Communications of the ACM*, 33(6), 668–676.
5. **Driscoll, J. R., Sarnak, N., Sleator, D. D., & Tarjan, R. E.** (1989).
   "Making Data Structures Persistent." *Journal of Computer and System
   Sciences*, 38(1), 86–124.
6. **Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C.** (2022).
   *Introduction to Algorithms* (4th ed.). MIT Press. — Chapters 19
   (Fibonacci Heaps), 18 (B-Trees), 19.x (Disjoint Sets).
