# B-Tree / B+ Tree Indexing in Databases

## Table of Contents

1. [Why B-Trees?](#1-why-b-trees)
2. [B-Tree Fundamentals](#2-b-tree-fundamentals)
3. [B+ Tree — The Practical Variant](#3-b-tree--the-practical-variant)
4. [Index Lookup Walkthrough](#4-index-lookup-walkthrough)
5. [Range Queries on B+ Trees](#5-range-queries-on-b-trees)
6. [Index Selectivity](#6-index-selectivity)
7. [Covering Indexes](#7-covering-indexes)
8. [Composite Indexes and the Leftmost Prefix Rule](#8-composite-indexes-and-the-leftmost-prefix-rule)
9. [Query Execution Paths with Indexes](#9-query-execution-paths-with-indexes)
10. [Complexity Summary](#10-complexity-summary)
11. [Practical Guidelines](#11-practical-guidelines)

---

## 1  Why B-Trees?

Databases store data on **disk** (or SSD), where the fundamental unit of I/O is
a **page** (typically 4 KB – 16 KB).  A binary search tree of *N* keys has
height O(log₂ N) — for one billion keys that is ≈ 30 levels, meaning 30 random
disk reads per lookup.  At ~5 ms per seek on HDD, that's 150 ms for a single
point query — far too slow.

B-trees solve this by maximising the **branching factor** (fan-out) of each
node so that a node fills an entire disk page.  A typical B-tree node holds
hundreds of keys, giving a tree height of 3–4 even for billions of rows.

| Tree Type    | Branching Factor | Height for 10⁹ keys | Disk I/Os per lookup |
|--------------|------------------|----------------------|----------------------|
| Binary (BST) | 2               | ~30                  | ~30                  |
| B-tree (B=256)| 256             | ~3.3                 | 3–4                  |
| B-tree (B=512)| 512             | ~2.9                 | 3                    |

---

## 2  B-Tree Fundamentals

A **B-tree of order *m*** (Bayer & McCreight, 1972) satisfies:

1. Every node has at most *m* children.
2. Every non-leaf, non-root node has at least ⌈m/2⌉ children.
3. The root has at least 2 children (unless it is a leaf).
4. All leaves appear on the same level (perfectly balanced).
5. A node with *k* children contains *k − 1* keys in sorted order.

### Node Structure

```
  ┌────────────────────────────────────────────────────┐
  │  P₀ │ K₁ │ P₁ │ K₂ │ P₂ │ K₃ │ P₃ │ ... │ Pₖ   │
  └────────────────────────────────────────────────────┘
    │          │          │          │            │
    ▼          ▼          ▼          ▼            ▼
  keys < K₁   K₁≤..< K₂  K₂≤..< K₃              keys ≥ Kₖ

  Pᵢ = pointer to child subtree
  Kᵢ = key value (separator)
```

In a **B-tree** (as opposed to B+ tree), every key — whether in an internal
node or a leaf — is associated with a data pointer (e.g., a row ID or the
actual record).

---

## 3  B+ Tree — The Practical Variant

Almost all relational databases (PostgreSQL, MySQL/InnoDB, Oracle, SQL Server)
use **B+ trees** rather than plain B-trees.  The key differences:

| Feature               | B-Tree                     | B+ Tree                       |
|-----------------------|----------------------------|-------------------------------|
| Data pointers         | In every node              | **Only in leaf nodes**        |
| Internal node content | Keys + data ptrs + child ptrs | Keys + child ptrs only      |
| Fan-out               | Lower (data ptrs take space)| **Higher** (more keys/page)  |
| Leaf-level linking    | Not required               | **Doubly linked list**        |
| Range queries         | Require in-order traversal | **Sequential leaf scan**      |
| Duplicate keys        | Harder to handle           | Naturally in leaves           |

### B+ Tree Structure (ASCII Diagram)

```
                               ┌───────────────┐
                     Root      │   35  │  70    │
                               └──┬──────┬──────┘
                                  │      │
                     ┌────────────┘      └────────────┐
                     ▼                                 ▼
              ┌────────────┐                    ┌────────────┐
   Internal   │  10 │  20  │                    │  50 │  60  │
              └─┬─────┬─────┘                    └─┬─────┬────┘
                │     │                            │     │
       ┌────────┘  ┌──┘                   ┌────────┘  ┌──┘
       ▼           ▼                      ▼           ▼
  ┌─────────┐ ┌─────────┐           ┌─────────┐ ┌─────────┐
  │ 1  5  8 │→│10 12 18 │→ ... ... →│40 42 48 │→│50 55 58 │→ ...
  └─────────┘ └─────────┘           └─────────┘ └─────────┘
   Leaf nodes (contain keys + row pointers / data)
   ◄────────── linked in sorted order ──────────►
```

**Why higher fan-out matters:**
A 16 KB page with 8-byte keys and 8-byte child pointers can hold roughly
16384 / 16 ≈ 1000 keys in a B+ tree internal node.  With a fan-out of 1000:

* Level 0 (root): 1 page → up to 1,000 children
* Level 1: 1,000 pages → up to 1,000,000 children
* Level 2 (leaves): 1,000,000 pages → up to **1 billion** keys

So **three I/Os** can index a billion rows.  The root page is almost always
cached in the buffer pool, reducing it to **two I/Os** in practice.

---

## 4  Index Lookup Walkthrough

Consider a table `employees` with a B+ tree index on `emp_id`.

```sql
SELECT * FROM employees WHERE emp_id = 427;
```

### Step-by-Step Traversal

```
  Step 1: Read root page (likely cached in buffer pool)
  ┌────────────────────────────┐
  │   200   │   500   │  800   │       Root
  └──┬──────────┬─────────┬────┘
     │          │         │
     │    427 < 500       │
     │    → follow P₁     │
     ▼                    ▼
  Step 2: Read internal page
  ┌──────────────────────────┐
  │  250  │  350  │  450     │
  └──┬────────┬────────┬─────┘
     │        │        │
     │   350 ≤ 427 < 450
     │   → follow P₂
     ▼
  Step 3: Read leaf page
  ┌─────────────────────────────────────────────────┐
  │ 352→rid₁ │ 381→rid₂ │ 427→rid₃ │ 441→rid₄ │...│
  └─────────────────────────────────────────────────┘
                           ▲
                     FOUND: emp_id = 427
                     Row pointer = rid₃

  Step 4: Use rid₃ to fetch the actual row from the heap file
          (1 additional I/O unless it's a covering index)
```

**Total I/Os:** 3 (tree traversal) + 1 (heap fetch) = **4 disk reads**.

If the index is a **clustered index** (InnoDB primary key), the leaf *is* the
data row, so step 4 is eliminated.

---

## 5  Range Queries on B+ Trees

```sql
SELECT * FROM employees WHERE emp_id BETWEEN 300 AND 500;
```

### Execution

1. **Descend** the tree to find the leaf containing the first key ≥ 300.
2. **Scan right** along the leaf-level linked list, collecting all keys ≤ 500.
3. For each matching leaf entry, fetch the corresponding row (unless covering).

```
  Descend to first leaf ≥ 300:

  Leaf₁                  Leaf₂                  Leaf₃
  ┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
  │ 280 290 295 298  │──▶│ 302 310 350 381  │──▶│ 427 441 460 498  │──▶ ...
  └──────────────────┘   └──────────────────┘   └──────────────────┘
                          ▲                                        ▲
                     start scan here                         stop: 498 ≤ 500
                     (first key ≥ 300)                       next leaf starts > 500

  Result keys: 302, 310, 350, 381, 427, 441, 460, 498
```

**Cost:** O(log_B N) to descend + O(K / B_leaf) to scan *K* matching entries
across contiguous leaf pages.  Because leaves are physically sequential on disk
(in a clustered index), this is essentially a **sequential scan** — extremely
efficient.

### Why the Leaf-Level Linked List Is Critical

Without it, a range query would require repeated tree descents (one per key) or
an expensive in-order traversal from the root.  The linked list converts range
scans into a simple pointer-following operation at the leaf level.

---

## 6  Index Selectivity

**Selectivity** measures how well an index narrows down the search:

$$
\text{selectivity} = \frac{\text{number of distinct key values}}{\text{total number of rows}}
$$

| Selectivity | Meaning                          | Example Column    |
|-------------|----------------------------------|-------------------|
| ~1.0        | Highly selective (almost unique)  | `emp_id`, `email` |
| 0.5         | Moderate                         | `department`      |
| ~0.001      | Low (many duplicates)            | `gender`, `active`|

**Rules of thumb:**

* An index is most beneficial when selectivity is **high** (the query returns a
  small fraction of the table).
* For low-selectivity columns, a **full table scan** may actually be faster
  because the index introduces random I/O for each matching row.
* The query optimizer uses selectivity estimates (from catalog statistics) to
  decide whether to use an index or a sequential scan.

**Break-even point:** A common heuristic is that an index scan becomes slower
than a sequential scan when more than ~5–15% of rows match, because of the
random I/O overhead of fetching individual heap pages.

---

## 7  Covering Indexes

A **covering index** includes all columns needed to answer a query, so the
database can satisfy the query entirely from the index without touching the base
table.  This is called an **index-only scan** (PostgreSQL) or **Using index**
(MySQL).

### Example

```sql
-- Table: orders (order_id PK, cust_id, order_date, total, status)

-- Create a covering index for a common query pattern:
CREATE INDEX idx_orders_cov
ON orders (cust_id, order_date, total);

-- This query is fully "covered":
SELECT order_date, total
FROM orders
WHERE cust_id = 42
  AND order_date >= '2025-01-01';
```

### How It Works (Diagram)

```
  B+ Tree Index: idx_orders_cov (cust_id, order_date, total)

  Leaf entries (sorted by cust_id, then order_date):

  ┌──────────────────────────────────────────────────────────────┐
  │ (42, 2025-01-05, 120.00) │ (42, 2025-02-14, 89.50) │ ...   │
  └──────────────────────────────────────────────────────────────┘
    ▲ cust_id=42, date≥2025-01-01 → start here, scan right

  The columns order_date and total are IN the index leaf.
  ➜ No need to read the 'orders' heap table at all!
  ➜ Saves one random I/O per matching row.
```

### Benefits

| Aspect               | Without Covering Index       | With Covering Index     |
|----------------------|------------------------------|-------------------------|
| I/Os per match       | Index lookup + heap fetch    | Index lookup only       |
| Random I/O           | Yes (heap pages scattered)   | No (leaves sequential)  |
| Effective for        | Low-selectivity queries      | Any selectivity         |
| Trade-off            | —                            | Larger index, slower writes |

---

## 8  Composite Indexes and the Leftmost Prefix Rule

A **composite (multi-column) index** sorts entries by the first column, then by
the second within ties of the first, and so on — like a phone book sorted by
(last name, first name, middle initial).

```sql
CREATE INDEX idx_comp ON orders (A, B, C);
```

### Leftmost Prefix Rule

The index can be used to accelerate queries that filter on a **leftmost prefix**
of the index columns:

| Query Filter          | Uses idx_comp? | Explanation                                |
|-----------------------|----------------|--------------------------------------------|
| `WHERE A = 1`         | ✅ Yes          | Matches the first column                   |
| `WHERE A = 1 AND B = 2` | ✅ Yes       | Matches first two columns                  |
| `WHERE A = 1 AND B = 2 AND C = 3` | ✅ Yes | Matches all three columns         |
| `WHERE B = 2`         | ❌ No           | Skips the first column                     |
| `WHERE C = 3`         | ❌ No           | Skips the first two columns                |
| `WHERE A = 1 AND C = 3` | ⚠️ Partial   | Uses A, but cannot skip B to reach C*      |
| `WHERE B = 2 AND C = 3` | ❌ No         | First column is missing                    |

*Some engines can use an "index skip scan" optimisation here if B has very few
distinct values, but it is not the general case.

### Why Does This Rule Exist?

The B+ tree sorts entries lexicographically:

```
  Index on (A, B, C) — Leaf entries in sorted order:

  (1, 1, 5)  (1, 1, 9)  (1, 2, 3)  (1, 2, 7)  (1, 3, 1)
  (2, 1, 4)  (2, 1, 8)  (2, 2, 2)  (2, 3, 6)  (2, 3, 9)
  (3, 1, 1)  (3, 2, 5)  (3, 3, 3)  (3, 3, 7)  (3, 3, 8)
```

* `WHERE A = 2` → entries for A=2 are contiguous → efficient range scan.
* `WHERE B = 1` → entries with B=1 are scattered across all A-groups →
  cannot do a single range scan.
* `WHERE A = 2 AND B = 1` → within the A=2 group, B=1 entries are contiguous.

This is exactly analogous to a phone book: you can look up everyone named
"Smith" (last name), or "Smith, Alice" (last + first), but you **cannot**
efficiently find everyone named "Alice" (first name only) without scanning the
entire book.

### Index Column Ordering Strategy

```
  Rule of thumb for choosing column order in a composite index:

  1. Equality-filtered columns first   (WHERE col = value)
  2. Range-filtered columns next        (WHERE col BETWEEN / > / <)
  3. Columns needed for ORDER BY / covering last

  Example:
    Query: SELECT total FROM orders
           WHERE cust_id = 42 AND status = 'shipped'
           AND order_date >= '2025-01-01'
           ORDER BY order_date;

    Best index: (cust_id, status, order_date, total)
                  equality  equality   range       covering
```

---

## 9  Query Execution Paths with Indexes

### Path 1: Full Table Scan (No Index)

```
  SELECT * FROM employees WHERE department = 'Engineering';

  ┌─────────────────────────────────────────────────────────┐
  │                  Heap File (table)                       │
  │  Page 1    Page 2    Page 3    Page 4   ...  Page N      │
  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐      ┌──────┐    │
  │  │ rows │ │ rows │ │ rows │ │ rows │      │ rows │    │
  │  └──────┘ └──────┘ └──────┘ └──────┘      └──────┘    │
  │    scan →   scan →   scan →   scan →  ...   scan →     │
  └─────────────────────────────────────────────────────────┘
  Reads: ALL N pages.  Filters in memory.  O(N).
```

### Path 2: Index Scan

```
  CREATE INDEX idx_dept ON employees (department);

  SELECT * FROM employees WHERE department = 'Engineering';

  Step 1: Descend B+ tree index (idx_dept) — 2–3 I/Os
  Step 2: Scan matching leaf entries — collect row pointers
  Step 3: For each row pointer, random read from heap — K I/Os

  Total: 2–3 + K I/Os  (good when K is small relative to N)
```

### Path 3: Index-Only Scan (Covering Index)

```
  CREATE INDEX idx_dept_cov ON employees (department, salary);

  SELECT salary FROM employees WHERE department = 'Engineering';

  Step 1: Descend B+ tree index — 2–3 I/Os
  Step 2: Scan matching leaf entries — data is IN the index
  Step 3: No heap access needed!

  Total: 2–3 + K/B_leaf I/Os  (sequential leaf reads — very fast)
```

### Path 4: Clustered Index Scan (InnoDB Primary Key)

```
  -- In InnoDB, the primary key IS the table (clustered index).
  -- Leaf nodes contain the full row data.

  SELECT * FROM employees WHERE emp_id BETWEEN 100 AND 200;

  Step 1: Descend B+ tree (primary key) — 2–3 I/Os
  Step 2: Scan leaf pages — rows are physically in order
  Step 3: Sequential I/O (no random reads!)

  Total: 2–3 + K/B_leaf I/Os  (fastest possible for range queries)
```

### Decision Flow

```
                         ┌──────────────────────┐
                         │  Query arrives        │
                         └──────────┬───────────┘
                                    │
                         ┌──────────▼───────────┐
                         │  Index available?     │
                         └──┬───────────────┬───┘
                            │               │
                          Yes              No
                            │               │
                  ┌─────────▼─────────┐    │
                  │  Selectivity      │    │
                  │  high enough?     │    │
                  └──┬───────────┬────┘    │
                     │           │         │
                   Yes          No         │
                     │           │         │
              ┌──────▼──────┐   │    ┌────▼──────────┐
              │ Covering?   │   └───▶│ Full Table     │
              └──┬──────┬───┘        │ Scan           │
                 │      │            └────────────────┘
               Yes     No
                 │      │
        ┌────────▼───┐ ┌▼────────────┐
        │ Index-Only │ │ Index Scan + │
        │ Scan       │ │ Heap Fetch   │
        └────────────┘ └──────────────┘
```

---

## 10  Complexity Summary

### B+ Tree Operations

| Operation            | I/O Complexity     | CPU Complexity  | Notes                           |
|----------------------|--------------------|-----------------|---------------------------------|
| Point lookup         | O(log_B N)         | O(log_B N)      | B = branching factor            |
| Range query (K rows) | O(log_B N + K/B_L) | O(log_B N + K)  | B_L = leaf capacity             |
| Insert               | O(log_B N)         | O(B) for split  | Amortized; splits propagate up  |
| Delete               | O(log_B N)         | O(B) for merge  | May trigger rebalancing         |
| Bulk load (sorted)   | O(N / B)           | O(N)            | Bottom-up construction          |

### Space Overhead

| Scenario                   | Index Size (approx)     |
|----------------------------|-------------------------|
| Non-clustered, keys only   | ~10–20% of table size   |
| Covering index (extra cols)| 20–50%+ of table size   |
| Clustered index (InnoDB PK)| IS the table            |

### Practical Numbers (InnoDB, 16 KB pages, 8-byte keys)

| Metric                | Value                    |
|-----------------------|--------------------------|
| Keys per internal node| ~1000                    |
| Rows per leaf (if clustered) | ~100 (for 160-byte rows)|
| Tree height (10⁹ rows)| 3–4 levels              |
| I/Os per point lookup | 2–3 (root usually cached)|

---

## 11  Practical Guidelines

1. **Always index primary keys and foreign keys.**  Most databases auto-index
   PKs, but foreign keys often need explicit indexes for efficient joins.

2. **Measure selectivity before creating indexes.**  An index on a boolean
   column usually hurts more than it helps (the optimizer won't use it).

3. **Prefer covering indexes for frequent query patterns.**  The extra space
   is usually worth eliminating random heap I/O.

4. **Column order matters in composite indexes.**  Put equality predicates
   first, then range predicates, following the leftmost prefix rule.

5. **Watch for write amplification.**  Every index on a table adds overhead to
   INSERT, UPDATE, and DELETE operations.  Aim for the minimum set of indexes
   that covers your important query patterns.

6. **Use EXPLAIN / EXPLAIN ANALYZE.**  Always verify that the optimizer is
   actually using your index.  Statistics can be stale — run ANALYZE
   periodically.

7. **Clustered vs. non-clustered matters.**  If your workload is dominated by
   range scans on a particular column, consider making it the clustered
   index (or the InnoDB primary key) for sequential I/O benefits.

8. **Partial indexes** (PostgreSQL) or **filtered indexes** (SQL Server) can
   index only a subset of rows, reducing space and write overhead:
   ```sql
   CREATE INDEX idx_active_orders ON orders (order_date)
   WHERE status = 'active';
   ```

---

*Further reading: Graefe, "Modern B-Tree Techniques" (2011); Ramakrishnan &
Gehrke, "Database Management Systems", Ch. 10–12; Use The Index, Luke
(use-the-index-luke.com).*
