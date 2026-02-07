# Chapter 19 — Algorithms in Systems and Databases

## Overview

The algorithms studied in earlier chapters do not live in a vacuum — they are the
building blocks of operating systems, database engines, caches, and distributed
infrastructure.  This chapter bridges the gap between *abstract algorithm design*
and *systems-level algorithm engineering*, covering the most important algorithmic
ideas that power modern systems software.

---

## Table of Contents

1. [Caching Algorithms](#1-caching-algorithms)
2. [CPU Scheduling](#2-cpu-scheduling)
3. [Database Indexing](#3-database-indexing)
4. [Concurrency Control](#4-concurrency-control)
5. [Query Optimization](#5-query-optimization)
6. [Write-Ahead Logging and Recovery](#6-write-ahead-logging-and-recovery)
7. [LSM Trees](#7-lsm-trees)
8. [Complexity Reference Tables](#8-complexity-reference-tables)
9. [Examples in This Chapter](#9-examples-in-this-chapter)
10. [Further Reading](#10-further-reading)

---

## 1  Caching Algorithms

A **cache** is a small, fast store placed in front of a larger, slower store.
The central algorithmic question is the **eviction policy**: when the cache is
full and a new item must be inserted, which existing item should be removed?

### 1.1  FIFO (First-In, First-Out)

Evict the item that was *inserted* earliest, regardless of how often or how
recently it was accessed.

| Property       | Value              |
|----------------|--------------------|
| Eviction rule  | Oldest insertion   |
| Data structure | Queue              |
| Lookup         | O(1) with hash map |
| Weakness       | Ignores frequency and recency |

### 1.2  LRU (Least Recently Used)

Evict the item that has not been accessed for the longest time.

**Key idea:** maintain a doubly linked list ordered by access time, with the
most recently used item at the head.  A hash map provides O(1) lookup from key
to the corresponding list node.

```
                     ┌───────────────────────────────────────────┐
                     │           Hash Map (key → node*)          │
                     └──────┬──────────┬──────────┬──────────────┘
                            │          │          │
                            ▼          ▼          ▼
  HEAD ⇄ [ key=A, val=10 ] ⇄ [ key=C, val=30 ] ⇄ [ key=B, val=20 ] ⇄ TAIL
          ── most recent ──────────────────────────── least recent ──▶

  On access(C):
    1. Hash map finds node for C in O(1).
    2. Unlink C from its current position.
    3. Re-insert C right after HEAD.

  On put(D, 40) when cache is full:
    1. Remove node just before TAIL (B) — that is the LRU item.
    2. Delete B from hash map.
    3. Insert new node for D right after HEAD.
```

| Operation | Time  | Space         |
|-----------|-------|---------------|
| `get`     | O(1)  | —             |
| `put`     | O(1)  | O(capacity)   |
| `evict`   | O(1)  | —             |

### 1.3  LFU (Least Frequently Used)

Evict the item with the fewest accesses.  Ties are broken by recency (LRU
among equally-frequent items).

A classic O(1) LFU design (Shah 2010) uses:

* A hash map `key → node`.
* A hash map `freq → doubly linked list of nodes with that frequency`.
* A variable `min_freq` tracking the current minimum frequency.

| Operation | Time | Note                                 |
|-----------|------|--------------------------------------|
| `get`     | O(1) | Increment freq, move node            |
| `put`     | O(1) | Evict min-freq tail if full          |

### 1.4  Clock Algorithm (Second-Chance)

An approximation of LRU used in operating-system page replacement.

* Pages sit in a circular buffer (the "clock").
* Each page has a **reference bit** (initially 1 on access).
* The clock hand sweeps: if reference bit = 1, clear it and advance; if 0,
  evict that page.

```
  Clock hand
      │
      ▼
  ┌──────┐    ┌──────┐    ┌──────┐    ┌──────┐
  │ P1=1 │───▶│ P2=0 │───▶│ P3=1 │───▶│ P4=0 │──┐
  └──────┘    └──────┘    └──────┘    └──────┘   │
      ▲                                           │
      └───────────────────────────────────────────┘

  Step 1: Hand at P1 (bit=1) → clear bit → P1=0, advance.
  Step 2: Hand at P2 (bit=0) → EVICT P2.
```

The clock algorithm is O(1) amortized per eviction (each page is visited at
most twice per full revolution).

### 1.5  Bélády's Optimal Algorithm (OPT)

Evict the item whose next access is *furthest in the future*.  This is
**optimal** (provably fewest misses) but requires knowledge of the future, so
it serves only as a theoretical benchmark.

---

## 2  CPU Scheduling

The **CPU scheduler** decides which ready process/thread gets the CPU next.

### 2.1  First-Come, First-Served (FCFS)

| Aspect         | Detail              |
|----------------|---------------------|
| Policy         | Non-preemptive FIFO |
| Data structure | Simple queue        |
| Weakness       | Convoy effect — short jobs wait behind long ones |
| Turnaround     | Can be very high    |

### 2.2  Shortest Job First (SJF)

Run the process with the smallest *estimated* CPU burst next.

* **Non-preemptive SJF:** once started, a job runs to completion.
* **Preemptive SJF (SRTF):** if a new job arrives with a shorter remaining
  burst, preempt the current job.

SJF is **optimal** for minimizing average waiting time (among non-preemptive
policies) but requires burst-time prediction (often exponential averaging).

### 2.3  Round Robin (RR)

Each process receives a fixed **time quantum** q.  After q time units the
process is preempted and placed at the back of the ready queue.

* Small q → high context-switch overhead.
* Large q → degenerates to FCFS.
* Typical choice: q = 10–100 ms.

### 2.4  Priority Scheduling

Each process has a priority.  The highest-priority ready process runs next.

* **Starvation risk:** low-priority processes may never run.
* **Aging:** gradually increase priority of waiting processes to prevent
  starvation.

### 2.5  Multi-Level Feedback Queue (MLFQ)

MLFQ combines multiple queues with different priorities and time quanta:

```
  ┌────────────────────────────────────────┐
  │  Queue 0  (highest priority, q = 8 ms) │  ◄── new jobs enter here
  ├────────────────────────────────────────┤
  │  Queue 1  (medium priority,  q = 16 ms)│  ◄── demoted if quantum expires
  ├────────────────────────────────────────┤
  │  Queue 2  (low priority,     FCFS)     │  ◄── long-running (CPU-bound)
  └────────────────────────────────────────┘
```

**Rules (Arpaci-Dusseau formulation):**

1. If priority(A) > priority(B), A runs.
2. If priority(A) = priority(B), A and B run in RR within that queue.
3. A new job enters at the highest-priority queue.
4. If a job uses its entire time quantum, it is demoted one level.
5. Periodically, *boost* all jobs back to the top queue (prevents starvation).

### Scheduling Algorithms — Comparison

| Algorithm | Preemptive | Starvation | Optimal avg wait | Complexity      |
|-----------|------------|------------|------------------|-----------------|
| FCFS      | No         | No         | No               | O(1) dispatch   |
| SJF       | No*        | Yes        | Yes (non-pre.)   | O(n) or O(log n)|
| SRTF      | Yes        | Yes        | Yes              | O(log n) w/heap |
| RR        | Yes        | No         | No               | O(1) dispatch   |
| Priority  | Either     | Yes        | No               | O(log n) w/heap |
| MLFQ      | Yes        | No (boost) | Adaptive         | O(1) dispatch   |

---

## 3  Database Indexing

An **index** is an auxiliary data structure that accelerates lookups on a table
without scanning every row.

### 3.1  B-Tree / B+ Tree Indexes

The dominant index structure in relational databases (PostgreSQL, MySQL/InnoDB,
Oracle, SQL Server).

**B-tree** (Bayer & McCreight, 1972): a balanced, multi-way search tree.

**B+ tree** variant (used in practice):

* All actual data pointers (or row IDs) reside in **leaf nodes**.
* Internal nodes store only keys and child pointers (higher fan-out).
* Leaf nodes are linked in a **doubly linked list** for efficient range scans.

```
  B+ Tree Index Lookup:  SELECT * FROM orders WHERE order_id = 42

                          ┌──────────────────────┐
                Level 0   │   [30]   [60]   [90] │        (root — internal)
                          └──┬──────┬──────┬─────┘
                             │      │      │
               ┌─────────────┘      │      └─────────────┐
               ▼                    ▼                     ▼
         ┌───────────┐      ┌───────────┐         ┌───────────┐
  Lvl 1  │ [10] [20] │      │ [40] [50] │         │ [70] [80] │  (internal)
         └──┬────┬───┘      └──┬────┬───┘         └──┬────┬───┘
            │    │             │    │                  │    │
            ▼    ▼             ▼    ▼                  ▼    ▼
         ┌─────┐ ┌─────┐  ┌─────┐ ┌─────┐         ... (leaves)
  Leaves │1–10 │→│11–20│→ │31–40│→│41–50│→ ...
         └─────┘ └─────┘  └─────┘ └─────┘
                                  ▲
                          order_id = 42 found here

  Lookup cost: O(log_B N)  where B = branching factor (often 100–500)
               Typically 3–4 disk I/Os for billions of rows.
```

### 3.2  Hash Indexes

* Map key → bucket via a hash function.
* **O(1)** average-case point lookups.
* **Cannot** support range queries or ordered scans.
* Used in memory-optimized engines (e.g., PostgreSQL hash index,
  MySQL MEMORY engine).

### 3.3  Bitmap Indexes

* One bitmap (bit vector) per distinct value of the indexed column.
* Bit *i* is 1 if row *i* has that value.
* Queries combine bitmaps with bitwise AND / OR — extremely fast for
  **low-cardinality** columns (e.g., `status`, `gender`).
* Common in OLAP / data-warehouse systems (Oracle, Apache Hive).

### 3.4  Covering Indexes

A **covering index** contains all columns required to satisfy a query, so the
database engine can answer the query *entirely from the index* without reading
the base table ("index-only scan").

```sql
-- Composite index on (customer_id, order_date, total)
CREATE INDEX idx_cov ON orders (customer_id, order_date, total);

-- This query is "covered" — no table access needed:
SELECT order_date, total FROM orders WHERE customer_id = 7;
```

**Leftmost prefix rule:** a composite index (A, B, C) can accelerate queries
on (A), (A, B), or (A, B, C) but **not** on (B) or (C) alone.

### Index Complexity Summary

| Index Type | Point Lookup   | Range Query     | Insert        | Space     |
|------------|----------------|-----------------|---------------|-----------|
| B+ tree    | O(log_B N)     | O(log_B N + K)  | O(log_B N)    | O(N)      |
| Hash       | O(1) avg       | Not supported   | O(1) avg      | O(N)      |
| Bitmap     | O(1) per row   | Bitwise scan    | Expensive     | O(N × V)  |

*N* = number of rows, *K* = result size, *B* = branching factor, *V* = number
of distinct values.

---

## 4  Concurrency Control

When multiple transactions access shared data concurrently, the database must
enforce **isolation** (the I in ACID).  Concurrency-control algorithms determine
how to interleave operations safely.

### 4.1  Two-Phase Locking (2PL)

The **two-phase locking protocol** guarantees serializability:

1. **Growing phase:** a transaction may acquire locks but may not release any.
2. **Shrinking phase:** a transaction may release locks but may not acquire new
   ones.

```
  2PL Lock Schedule — Two Transactions T1 and T2

  Time ───────────────────────────────────────────────────▶

  T1:  ──[S(A)]──[X(B)]──────────────────[unlock(A)]──[unlock(B)]──commit
         ◄──── growing phase ────►  ◄───── shrinking phase ──────►

  T2:  ────────────────[S(A)]─wait…………[acquire S(A)]──[unlock(A)]──commit
                         ▲                    ▲
                   T2 requests S(A)     T1 released A,
                   but T1 holds X(B)   T2 can now proceed
                   and hasn't
                   released A yet

  Legend:  S(x) = shared lock on x
           X(x) = exclusive lock on x
```

**Strict 2PL:** hold all locks until commit/abort — avoids cascading rollbacks.

**Deadlock handling:**
* **Detection:** maintain a wait-for graph; cycle → deadlock → abort one
  transaction.
* **Prevention:** wound-wait or wait-die schemes based on timestamps.
* **Timeout:** abort a transaction that waits longer than a threshold.

### 4.2  Optimistic Concurrency Control (OCC)

Assume conflicts are rare.  Each transaction runs in three phases:

1. **Read phase:** execute reads/writes on a private workspace (no locks).
2. **Validation phase:** check whether any other committed transaction
   conflicts with this transaction's read/write sets.
3. **Write phase:** if validation passes, apply changes; otherwise, abort and
   retry.

Best when contention is low; avoids locking overhead entirely.

### 4.3  Multi-Version Concurrency Control (MVCC)

Rather than blocking readers, keep **multiple versions** of each data item:

* Writers create a new version; readers see a *snapshot* consistent with their
  transaction's start time.
* **Readers never block writers; writers never block readers.**
* Used in PostgreSQL, MySQL/InnoDB, Oracle, CockroachDB.

**Garbage collection:** old versions that are no longer visible to any active
transaction must eventually be reclaimed (PostgreSQL's VACUUM, InnoDB's purge
thread).

### Concurrency Control — Trade-offs

| Scheme | Blocking? | Readers block writers? | Deadlock risk | Best for           |
|--------|-----------|------------------------|---------------|--------------------|
| 2PL    | Yes       | Yes                    | Yes           | Write-heavy OLTP   |
| OCC    | No        | No                     | No            | Read-heavy, low contention |
| MVCC   | Partial   | No                     | Reduced       | Mixed workloads    |

---

## 5  Query Optimization

A **query optimizer** transforms a declarative SQL query into an efficient
physical execution plan.

### 5.1  Cost-Based Optimization

The optimizer enumerates candidate plans and estimates the **cost** of each
(measured in I/O pages, CPU operations, or both) using:

* **Catalog statistics:** table sizes, column cardinalities, histograms,
  number of distinct values.
* **Cost formulas** for each physical operator (sequential scan, index scan,
  hash join, etc.).
* **Dynamic programming** (System R style) to find the cheapest join ordering.

### 5.2  Join Algorithms

#### Nested-Loop Join

```
for each row r in R:            ← outer table
    for each row s in S:        ← inner table
        if r.key == s.key:
            emit (r, s)
```

* Cost: O(|R| × |S|) in the worst case.
* **Index nested-loop:** if an index exists on S.key, inner loop is
  O(log N) per outer row → total O(|R| log |S|).

#### Sort-Merge Join

1. Sort R on join key.
2. Sort S on join key.
3. Merge the two sorted streams.

* Cost: O(|R| log |R| + |S| log |S| + |R| + |S|).
* Excellent when inputs are already sorted (e.g., index scan).

#### Hash Join

1. **Build phase:** hash the smaller relation R into an in-memory hash table.
2. **Probe phase:** scan S, probe the hash table for matches.

* Cost: O(|R| + |S|) with sufficient memory.
* **Grace hash join** handles the case where R does not fit in memory by
  partitioning both relations.

### 5.3  Query Plan Tree

```
  Query:  SELECT o.order_id, c.name
          FROM orders o JOIN customers c ON o.cust_id = c.id
          WHERE c.country = 'DE'
          ORDER BY o.order_id;

  Physical Plan Tree:

          ┌─────────────────────┐
          │     Sort            │
          │  (order_id ASC)     │
          └────────┬────────────┘
                   │
          ┌────────┴────────────┐
          │   Hash Join          │
          │  (o.cust_id = c.id) │
          └───┬─────────────┬───┘
              │             │
     ┌────────┴──────┐  ┌──┴──────────────┐
     │  Seq Scan     │  │  Index Scan      │
     │  orders       │  │  customers       │
     │               │  │  idx_country     │
     │               │  │  (country = 'DE')│
     └───────────────┘  └─────────────────┘

  Estimated costs (example):
    Index Scan customers : 4 I/Os  (B+ tree depth) + ~50 rows
    Seq Scan orders      : 1000 pages
    Hash Join            : build 50-row HT + probe 100K rows
    Sort                 : external sort if result > work_mem
```

### Join Algorithm Complexity

| Algorithm          | Time Complexity             | Memory Requirement  | Best When                  |
|--------------------|-----------------------------|---------------------|----------------------------|
| Nested-Loop        | O(\|R\| × \|S\|)           | O(1)                | Small outer, indexed inner |
| Index Nested-Loop  | O(\|R\| × log \|S\|)       | O(1)                | Index on inner join key    |
| Sort-Merge         | O(N log N) (N = \|R\|+\|S\|) | O(N) for sort     | Pre-sorted inputs          |
| Hash Join          | O(\|R\| + \|S\|)           | O(\|R\|) for build  | Equi-joins, large tables   |

---

## 6  Write-Ahead Logging and Recovery

### 6.1  Write-Ahead Logging (WAL)

The **WAL protocol** guarantees durability and atomicity:

> **Before** any modified page is flushed from the buffer pool to disk,
> the corresponding log record **must** be written (and flushed) to the
> log file first.

This ensures that after a crash, the log contains enough information to either
**redo** committed changes that didn't reach disk or **undo** uncommitted
changes that did.

**Log record structure (simplified):**

```
┌──────┬──────┬────────┬───────────┬──────────┬─────────┐
│ LSN  │ TxID │ Type   │ Page ID   │ Before   │ After   │
│      │      │        │           │ Image    │ Image   │
├──────┼──────┼────────┼───────────┼──────────┼─────────┤
│ 101  │ T1   │ UPDATE │ P5        │ val=10   │ val=25  │
│ 102  │ T2   │ UPDATE │ P8        │ val=50   │ val=42  │
│ 103  │ T1   │ COMMIT │ —         │ —        │ —       │
│ 104  │ T2   │ ABORT  │ —         │ —        │ —       │
└──────┴──────┴────────┴───────────┴──────────┴─────────┘
```

### 6.2  ARIES Recovery (Overview)

**ARIES** (Algorithms for Recovery and Isolation Exploiting Semantics) is the
industry-standard recovery algorithm (IBM, 1992).  It proceeds in three passes
after a crash:

1. **Analysis pass:** scan the log from the last checkpoint forward to
   determine:
   * The set of active (uncommitted) transactions at crash time.
   * The set of dirty pages in the buffer pool.

2. **Redo pass:** starting from the earliest LSN of any dirty page, redo
   **all** logged updates to bring the database to the exact state at crash
   time (including uncommitted changes).  This is called "repeating history."

3. **Undo pass:** for each transaction that was active at crash time, undo its
   effects by scanning its log records backward and applying compensating
   actions (CLRs — Compensation Log Records).

```
  Time ──────────────────────────────────────────────────▶

  ... [Checkpoint] ... [updates] ... [CRASH]
                    ▲                     ▲
              Analysis starts       Redo ends here
              here                  then Undo begins
                                    (backward)
```

**Key ARIES properties:**
* **Steal / No-force:** dirty pages may be flushed before commit (steal); pages
  need not be forced to disk at commit (no-force).  This maximizes I/O
  flexibility.
* **Physiological logging:** log records reference a page ID and an operation
  within the page (not physical byte offsets), allowing page-level redo.

---

## 7  LSM Trees

### 7.1  Motivation

B+ trees are read-optimized: random writes incur random I/O.  **Log-Structured
Merge Trees (LSM trees)** are **write-optimized**: all writes go to an
in-memory buffer (memtable), which is periodically flushed as a sorted,
immutable file (SSTable) on disk.

### 7.2  Architecture

```
  Write path:

    put(k, v) ──▶ ┌─────────────┐
                   │  MemTable   │  (in-memory balanced tree / skip list)
                   │  (sorted)   │
                   └──────┬──────┘
                          │  flush when full
                          ▼
                   ┌─────────────┐
                   │  Level 0    │  (SSTables — immutable sorted files)
                   ├─────────────┤
                   │  Level 1    │  ◄── compaction merges L0 → L1
                   ├─────────────┤
                   │  Level 2    │  ◄── compaction merges L1 → L2
                   └─────────────┘

  Read path:

    get(k) ──▶ check MemTable
           ──▶ check L0 SSTables (most recent first)
           ──▶ check L1
           ──▶ ...
           (Bloom filters skip SSTables that definitely don't contain k)
```

### 7.3  Compaction Strategies

| Strategy        | Description                                              | Used by         |
|-----------------|----------------------------------------------------------|-----------------|
| Size-tiered     | Merge similarly-sized SSTables into a larger one         | Cassandra (default) |
| Leveled         | Each level is ~10× the size of the previous; key ranges  | LevelDB, RocksDB    |
|                 | don't overlap within a level                             |                 |
| FIFO            | Drop oldest SSTables (time-series data)                  | RocksDB (option)|

### 7.4  Complexity

| Operation      | B+ Tree         | LSM Tree                         |
|----------------|------------------|----------------------------------|
| Point read     | O(log_B N)       | O(L × log_B N) worst case*       |
| Range read     | O(log_B N + K)   | O(L × log_B N + K) + merge       |
| Write (insert) | O(log_B N)       | O(1) amortized (memtable)        |
| Write amplif.  | Low              | Higher (compaction rewrites data) |
| Space amplif.  | ~1×              | Up to ~10× (before compaction)   |

*L = number of levels.  Bloom filters reduce point-read cost to ≈ 1 SSTable
check in practice.

### 7.5  Systems Using LSM Trees

LevelDB, RocksDB, Apache Cassandra, Apache HBase, ScyllaDB, CockroachDB
(Pebble), TiKV, FoundationDB (variant), SQLite (LSM extension).

---

## 8  Complexity Reference Tables

### Caching Algorithm Complexity

| Algorithm | Lookup | Insert / Evict | Space       | Implementation                   |
|-----------|--------|----------------|-------------|----------------------------------|
| FIFO      | O(1)*  | O(1)           | O(capacity) | Queue + hash map                 |
| LRU       | O(1)   | O(1)           | O(capacity) | Doubly linked list + hash map    |
| LFU       | O(1)   | O(1)           | O(capacity) | Freq-map of DLLs + hash map     |
| Clock     | O(1)†  | O(1) amortized | O(capacity) | Circular buffer + reference bits |

*With hash map augmentation.  †Amortized over clock sweeps.

### Scheduling Algorithm Complexity

| Algorithm | Dispatch | Arrival Handling | Data Structure       |
|-----------|----------|------------------|----------------------|
| FCFS      | O(1)     | O(1) enqueue     | Queue                |
| SJF       | O(log n) | O(log n) insert  | Min-heap             |
| SRTF      | O(log n) | O(log n) insert  | Min-heap             |
| RR        | O(1)     | O(1) enqueue     | Queue                |
| Priority  | O(log n) | O(log n) insert  | Min-heap             |
| MLFQ      | O(1)     | O(1)             | Array of queues      |

### Concurrency Control Summary

| Protocol | Read Latency | Write Latency | Abort Rate     | Deadlock |
|----------|-------------|---------------|----------------|----------|
| 2PL      | May block   | May block     | Low (if no DL) | Possible |
| S2PL     | May block   | May block     | Low            | Possible |
| OCC      | No blocking | No blocking   | Higher         | None     |
| MVCC     | No blocking | May block     | Low–moderate   | Reduced  |

---

## 9  Examples in This Chapter

| File | Description |
|------|-------------|
| [examples/lru-cache.py](examples/lru-cache.py) | O(1) LRU cache with eviction tracking and hit/miss statistics |
| [examples/btree-index.md](examples/btree-index.md) | Detailed walkthrough of B-tree / B+ tree indexing in databases |

---

## 10  Further Reading

* Silberschatz, Galvin, Gagne — *Operating System Concepts* (scheduling, page
  replacement)
* Ramakrishnan, Gehrke — *Database Management Systems* (indexing, query
  optimization, concurrency, recovery)
* Mohan et al. — *ARIES: A Transaction Recovery Method Supporting
  Fine-Granularity Locking* (1992)
* O'Neil et al. — *The Log-Structured Merge-Tree (LSM-Tree)* (1996)
* Arpaci-Dusseau, Arpaci-Dusseau — *Operating Systems: Three Easy Pieces*
  (MLFQ, free online)
* Graefe — *Modern B-Tree Techniques* (Foundations and Trends in Databases,
  2011)
