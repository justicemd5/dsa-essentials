# Chapter 16 — Parallel and Distributed Algorithms

## Overview

As single-core clock speeds plateau, exploiting **parallelism** is the primary path to
higher throughput. This chapter covers the theoretical models that let us reason about
parallel algorithms, the fundamental primitives those algorithms are built from, and
the distributed-systems concepts that arise when computation spans many networked
machines.

### What You Will Learn

| Topic | Key Takeaway |
|---|---|
| Models of parallel computation | How to formally analyze parallel algorithms |
| Parallel primitives | Scan, reduce, and map as building blocks |
| Parallel sorting | Merge sort, bitonic sort, sample sort |
| MapReduce paradigm | Large-scale data processing pattern |
| Consistency models | Trade-offs in distributed systems |
| Classic parallel algorithms | Prefix sum, BFS, matrix multiply |

---

## 1  Models of Parallel Computation

### 1.1  PRAM — Parallel Random-Access Machine

The **PRAM** is the parallel analogue of the sequential RAM model.  It assumes:

* *p* processors sharing a single global memory,
* synchronous lock-step execution,
* unit-cost memory access.

Variants differ in how **concurrent access** to the same memory cell is handled:

| Variant | Concurrent Read? | Concurrent Write? | Power |
|---------|------------------|--------------------|-------|
| **EREW** (Exclusive Read Exclusive Write) | ✗ | ✗ | weakest |
| **CREW** (Concurrent Read Exclusive Write) | ✓ | ✗ | moderate |
| **CRCW** (Concurrent Read Concurrent Write) | ✓ | ✓ | strongest |

For CRCW, a **write-conflict resolution** policy must be specified:

* **Common** — all concurrent writers must write the same value.
* **Arbitrary** — one arbitrary writer succeeds.
* **Priority** — lowest-ID processor wins.

```
┌─────────────────────────────────────────────────────┐
│                  PRAM MODEL DIAGRAM                  │
│                                                      │
│   ┌─────┐  ┌─────┐  ┌─────┐       ┌─────┐          │
│   │ P_0 │  │ P_1 │  │ P_2 │  ...  │P_p-1│          │
│   └──┬──┘  └──┬──┘  └──┬──┘       └──┬──┘          │
│      │        │        │              │              │
│   ═══╪════════╪════════╪══════════════╪═══           │
│      │    Shared Memory Bus           │              │
│   ═══╪════════╪════════╪══════════════╪═══           │
│      │        │        │              │              │
│   ┌──┴────────┴────────┴──────────────┴──┐          │
│   │         SHARED  MEMORY  M[0..m-1]    │          │
│   └──────────────────────────────────────┘          │
│                                                      │
│  EREW: each cell accessed by ≤ 1 processor / step   │
│  CREW: many readers OK, but ≤ 1 writer / cell       │
│  CRCW: many readers AND writers (needs resolution)   │
└─────────────────────────────────────────────────────┘
```

> **Simulation hierarchy.**  Any EREW algorithm can run on CREW unchanged; any
> CREW algorithm can run on CRCW unchanged.  Conversely, an EREW machine can
> simulate a CRCW step in O(log p) time.

### 1.2  The Work-Depth (Work-Span) Model

Rather than fixing a processor count, the **work-depth** model describes an
algorithm by two quantities:

| Measure | Symbol | Meaning |
|---------|--------|---------|
| **Work** | W(n) | Total number of operations (sum across all processors) |
| **Depth** (Span) | D(n) | Length of the longest chain of sequential dependencies |

**Brent's Theorem** bridges work-depth to the PRAM:

$$T_p \;\le\; \frac{W(n)}{p} \;+\; D(n)$$

where $T_p$ is the running time on $p$ processors.

Key derived metrics:

* **Parallelism** $= W(n) / D(n)$ — maximum useful processors.
* **Work efficiency** — a parallel algorithm is *work-efficient* if $W(n) = \Theta(T_1(n))$, i.e. total work matches the best sequential algorithm.
* **Speedup** $= T_1 / T_p$; ideal (linear) speedup is $p$.

### 1.3  BSP — Bulk Synchronous Parallel

The **BSP** model (Valiant, 1990) adds communication costs the PRAM ignores:

```
┌──────────────────────────────────────────┐
│             BSP SUPERSTEP                │
│                                          │
│  ┌────────────┐   Each processor does    │
│  │ Local       │   local computation on   │
│  │ Computation │   its own data.          │
│  └─────┬──────┘                          │
│        ▼                                  │
│  ┌────────────┐   Processors exchange     │
│  │ Communica-  │   messages (h-relation). │
│  │ tion Phase  │   Cost: h·g              │
│  └─────┬──────┘                          │
│        ▼                                  │
│  ┌────────────┐   All processors sync     │
│  │ Barrier     │   before next superstep. │
│  │ Synchroniz. │   Cost: L               │
│  └────────────┘                          │
│                                          │
│  Parameters:                              │
│    p = processors                         │
│    g = gap (comm. cost per word)          │
│    L = barrier synchronization latency    │
└──────────────────────────────────────────┘
```

The cost of a BSP superstep is:

$$\text{cost} = w_i + h_i \cdot g + L$$

where $w_i$ is the max local work and $h_i$ is the max number of messages
sent/received by any processor (the *h-relation*).  Total cost is the sum over
all supersteps.

---

## 2  Parallel Primitives

Almost every parallel algorithm is assembled from three core primitives.

### 2.1  Parallel Map

Apply a function $f$ independently to every element of an array.

```
Input:   [ a₀,  a₁,  a₂,  ..., a_{n-1} ]
                 │     │     │           │
                f()   f()   f()  ...    f()
                 │     │     │           │
Output:  [f(a₀),f(a₁),f(a₂),...,f(a_{n-1})]
```

| Measure | Value |
|---------|-------|
| Work    | $\Theta(n)$ |
| Depth   | $\Theta(1)$ |

### 2.2  Parallel Reduce

Combine all elements using an **associative** binary operator $\oplus$:

```
Parallel Reduce Tree  (⊕ = addition example)

Level 0:  a₀    a₁    a₂    a₃    a₄    a₅    a₆    a₇
            \  /        \  /        \  /        \  /
Level 1:   a₀+a₁      a₂+a₃      a₄+a₅      a₆+a₇
               \       /               \       /
Level 2:    a₀+a₁+a₂+a₃           a₄+a₅+a₆+a₇
                    \               /
Level 3:        a₀+a₁+a₂+a₃+a₄+a₅+a₆+a₇
```

| Measure | Value |
|---------|-------|
| Work    | $\Theta(n)$ |
| Depth   | $\Theta(\log n)$ |

### 2.3  Parallel Prefix / Scan

Compute **all prefix sums** (not just the total).  Given $[a_0, a_1, \ldots, a_{n-1}]$
and associative $\oplus$:

* **Inclusive scan:** $y_i = a_0 \oplus a_1 \oplus \cdots \oplus a_i$
* **Exclusive scan:** $y_i = a_0 \oplus a_1 \oplus \cdots \oplus a_{i-1}$  (with $y_0 = \text{identity}$)

```
PARALLEL PREFIX COMPUTATION TREE  (Blelloch scan, n = 8)

          ┌─────────────────────────────────────┐
          │          UP-SWEEP (Reduce)           │
          │                                      │
  Input:  1   3   5   7   2   4   6   8          │
          │\ /│   │\ /│   │\ /│   │\ /│         │
          │ 4 │   │ 12│   │ 6 │   │ 14│  d = 1  │
          │   \  /│   │   \  /│                  │
          │   16  │   │   20  │           d = 2  │
          │       \  /                           │
          │       36                      d = 3  │
          └─────────────────────────────────────┘
                          │
                          ▼
          ┌─────────────────────────────────────┐
          │        DOWN-SWEEP (Distribute)       │
          │                                      │
          │  Replace root with identity (0)      │
          │  At each level, propagate and combine│
          │                                      │
          │  Result (exclusive scan):            │
          │  0   1   4   9  16  18  22  28       │
          └─────────────────────────────────────┘
```

| Measure | Value |
|---------|-------|
| Work    | $\Theta(n)$ |
| Depth   | $\Theta(\log n)$ |

> See [examples/parallel-prefix-sum.md](examples/parallel-prefix-sum.md) for a
> complete step-by-step walkthrough.

---

## 3  Parallel Sorting

### 3.1  Parallel Merge Sort

**Idea:** recursively divide the array in half, sort each half in parallel, then
merge.

```
                     [5, 3, 8, 1, 7, 2, 6, 4]
                      /                      \          ← parallel fork
            [5, 3, 8, 1]              [7, 2, 6, 4]
             /        \                /        \       ← parallel fork
          [5,3]     [8,1]          [7,2]     [6,4]
          / \        / \            / \        / \      ← parallel fork
        [5] [3]   [8] [1]       [7] [2]   [6] [4]     ← base cases
          \ /        \ /            \ /        \ /      ← parallel merge
         [3,5]     [1,8]          [2,7]     [4,6]
            \       /                \       /          ← parallel merge
          [1,3,5,8]              [2,4,6,7]
                     \          /                        ← parallel merge
                   [1,2,3,4,5,6,7,8]
```

The recursion has depth $O(\log n)$.  The key challenge is making the **merge**
step parallel.  With a parallel merge running in $O(\log n)$ depth and $O(n)$
work:

| Measure | Value |
|---------|-------|
| Work    | $O(n \log n)$ — work-efficient |
| Depth   | $O(\log^2 n)$ with naive parallel merge, $O(\log n)$ with advanced merge |

### 3.2  Bitonic Sort

A **bitonic sequence** first increases then decreases (or vice versa).  Bitonic
sort works by building bitonic sequences and merging them using **compare-and-swap**
networks.

```
Bitonic Sort Network (n = 8)

Stage 1: sort pairs        Stage 2: sort quads       Stage 3: sort full
  ┌─╳─┐                     ┌─╳───────┐               ┌─╳───────────────┐
  └─╳─┘                     │ ┌─╳─────┘               │ ┌─╳─────────────┘
  ┌─╳─┐  (ascending)        └─┘ ┌─╳─┐  (ascending)    │ │ ┌─╳─────────┘
  └─╳─┘                         └─╳─┘                 │ │ │ ┌─╳───────┘
  ┌─╳─┐                     ┌─╳───────┐               │ │ └─┘ ┌─╳─────┘
  └─╳─┘                     │ ┌─╳─────┘               │ └─────┘ ┌─╳───┘
  ┌─╳─┐  (descending)       └─┘ ┌─╳─┐  (descending)  └─────────┘ ┌─╳─┘
  └─╳─┘                         └─╳─┘                             └─╳─┘

  log(n) stages, each with log(n) steps of compare-and-swap
```

| Measure | Value |
|---------|-------|
| Work    | $O(n \log^2 n)$ — **not** work-efficient |
| Depth   | $O(\log^2 n)$ |

Despite higher work, bitonic sort excels on GPUs due to its **oblivious**
(data-independent) access pattern.

### 3.3  Sample Sort (Overview)

1. **Sample** — draw $s$ random elements; sort them to pick $p - 1$ *splitters*
   that divide the key space into $p$ roughly equal buckets.
2. **Distribute** — each processor sends each of its elements to the correct
   bucket (all-to-all communication).
3. **Local sort** — each processor sorts its bucket independently.

Expected work $O(n \log n)$, depth $O(\frac{n}{p} \log \frac{n}{p} + \log^2 p)$
with $p$ processors and good splitter choice.  Highly practical on distributed
clusters.

---

## 4  The MapReduce Paradigm

MapReduce (Dean & Ghemawat, 2004) abstracts distributed data processing into three
phases: **Map**, **Shuffle**, and **Reduce**.

### 4.1  The Three Phases

1. **Map** — Each input record $(k_1, v_1)$ is transformed into a list of
   intermediate key-value pairs $[(k_2, v_2), \ldots]$.

2. **Shuffle** — The framework **groups** all intermediate pairs by key $k_2$
   so that each unique key and its associated list of values are co-located on
   one reducer.

3. **Reduce** — For each unique key $k_2$, the list of values $[v_2, v_2', \ldots]$
   is combined into the final output.

### 4.2  MapReduce Data-Flow Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                     MAPREDUCE DATA FLOW                          │
│                                                                  │
│  INPUT SPLITS          MAP PHASE           SHUFFLE       REDUCE  │
│  ───────────          ─────────           ───────       ──────── │
│                                                                  │
│  ┌──────────┐    ┌──────────────┐                                │
│  │ Split 0   │──▶│  Mapper 0    │──▶ (the,1)(cat,1)             │
│  │"the cat"  │    └──────────────┘        │    │                 │
│  └──────────┘                             │    │                 │
│                                           ▼    ▼                 │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────┐  ┌──────┐ │
│  │ Split 1   │──▶│  Mapper 1    │──▶ │  Group by    │─▶│Red 0 │ │
│  │"the dog"  │    └──────────────┘    │    Key       │  │      │ │
│  └──────────┘          │              │              │  │(cat, │ │
│                        ▼              │ cat → [1]    │  │  1)  │ │
│                   (the,1)(dog,1)      │ dog → [1]    │  └──────┘ │
│                        │    │         │ the → [1,1]  │           │
│                        ▼    ▼         └──────┬───────┘  ┌──────┐ │
│                   ┌───────────┐              │         ─▶│Red 1 │ │
│                   │ Partitioner│              │          │      │ │
│                   │ (hash key  │              └─────────▶│(the, │ │
│                   │  mod R)    │                         │  2)  │ │
│                   └───────────┘                         └──────┘ │
│                                                                  │
│  Output: { cat: 1, dog: 1, the: 2 }                             │
└──────────────────────────────────────────────────────────────────┘
```

```mermaid
flowchart LR
    subgraph Input
        S0["Split 0<br/>'the cat'"]
        S1["Split 1<br/>'the dog'"]
    end
    subgraph Map Phase
        M0["Mapper 0"]
        M1["Mapper 1"]
    end
    subgraph Shuffle
        SH["Group by Key"]
    end
    subgraph Reduce Phase
        R0["Reducer 0"]
        R1["Reducer 1"]
    end

    S0 --> M0
    S1 --> M1
    M0 -->|"(the,1) (cat,1)"| SH
    M1 -->|"(the,1) (dog,1)"| SH
    SH -->|"cat→[1], dog→[1]"| R0
    SH -->|"the→[1,1]"| R1
    R0 -->|"cat:1, dog:1"| Output0["Output Part 0"]
    R1 -->|"the:2"| Output1["Output Part 1"]
```

> See [examples/mapreduce-wordcount.py](examples/mapreduce-wordcount.py) for a
> working single-machine simulation.

### 4.3  MapReduce Complexity

For a problem with input size $N$ using $M$ mappers and $R$ reducers:

| Phase   | Time | Communication |
|---------|------|---------------|
| Map     | $O(N / M)$ per mapper | — |
| Shuffle | — | $O(N)$ total data moved |
| Reduce  | $O(N / R)$ per reducer | — |

The shuffle phase is usually the bottleneck in practice (network I/O).

---

## 5  Consistency Models

When data is replicated across machines, different nodes may see different values
at the same logical instant.  **Consistency models** define the guarantees a
distributed system provides.

### 5.1  Linearizability (Strong Consistency)

Every operation appears to take effect **atomically** at some point between its
invocation and response.  All processes see the same order of operations, and
that order is consistent with real-time ordering.

* **Pro:** Easiest to reason about; behaves like a single copy.
* **Con:** Requires coordination (consensus); increases latency.

### 5.2  Eventual Consistency

If no new updates are made, all replicas will **eventually** converge to the
same value.  No guarantees about what a read returns *during* convergence.

* **Pro:** High availability, low latency.
* **Con:** Stale reads, conflict resolution needed.

### 5.3  The CAP Theorem

Brewer's CAP theorem (proved by Gilbert & Lynch, 2002) states that a distributed
data store can provide **at most two** of the following three guarantees
simultaneously:

```
              Consistency (C)
                  /\
                 /  \
                /    \
               / CP   \
              /  zone   \
             /          \
            /    ________\
           /   /  CA zone \
          /   /   (single  \
         /   /   partition) \
        /   /________________\
       /                      \
      /      AP zone           \
     /_________________________ \
Availability (A) ————————— Partition
                              Tolerance (P)
```

```
┌───────────────────────────────────────────────────┐
│                CAP THEOREM TRIANGLE                │
│                                                    │
│                   C (Consistency)                   │
│                       ╱╲                           │
│                      ╱  ╲                          │
│                     ╱    ╲                         │
│                    ╱  CP  ╲                        │
│                   ╱        ╲                       │
│                  ╱──────────╲                      │
│                 ╱   CA zone  ╲                     │
│                ╱  (impossible  ╲                   │
│               ╱  in distributed ╲                  │
│              ╱    systems w/     ╲                 │
│             ╱     partitions)     ╲                │
│            ╱          AP           ╲               │
│           ╱─────────────────────────╲              │
│     A (Availability)        P (Partition Tolerance)│
│                                                    │
│  In practice, network partitions DO happen, so     │
│  the real choice is between CP and AP.             │
│                                                    │
│  CP systems: HBase, MongoDB (default), Spanner     │
│  AP systems: Cassandra, DynamoDB, CouchDB          │
└───────────────────────────────────────────────────┘
```

```mermaid
graph TD
    C["<b>Consistency</b><br/>Every read receives<br/>the most recent write"]
    A["<b>Availability</b><br/>Every request receives<br/>a non-error response"]
    P["<b>Partition Tolerance</b><br/>System operates despite<br/>network partitions"]

    C ---|"CP Systems<br/>(HBase, Spanner)"| P
    A ---|"AP Systems<br/>(Cassandra, Dynamo)"| P
    C ---|"CA Systems<br/>(single-node RDBMS)"| A

    style C fill:#e8f4fd,stroke:#2196F3
    style A fill:#e8f8e8,stroke:#4CAF50
    style P fill:#fff3e0,stroke:#FF9800
```

> **PACELC extension** (Abadi, 2012): If there is a **P**artition, choose
> **A** or **C**; **E**lse (normal operation) choose **L**atency or
> **C**onsistency.

---

## 6  Classic Parallel Algorithms

### 6.1  Parallel Prefix Sum

The parallel prefix sum is the canonical example of the scan primitive
(Section 2.3).  It is the backbone of:

* Stream compaction (filtering)
* Radix sort
* Polynomial evaluation
* Solving recurrences
* Load balancing

**Blelloch's algorithm** (exclusive scan):

1. **Up-sweep** — build a balanced binary reduction tree, computing partial
   sums from leaves to root.  After this phase the root holds the total sum.
2. **Down-sweep** — traverse from root to leaves, distributing prefix values
   using the partial sums computed in step 1.

| Measure | Value |
|---------|-------|
| Work    | $2(n - 1) = \Theta(n)$ |
| Depth   | $2 \log_2 n = \Theta(\log n)$ |

> Complete walkthrough: [examples/parallel-prefix-sum.md](examples/parallel-prefix-sum.md)

### 6.2  Parallel BFS

**Level-synchronous BFS:**

```
Level 0:  Frontier = { s }
Level 1:  Frontier = neighbors(s) not yet visited
Level 2:  Frontier = neighbors(Level 1) not yet visited
...
```

At each level, we explore **all** frontier vertices in parallel.

```
          s ─────────── Level 0
         / \
        a   b ───────── Level 1  (explore a,b in parallel)
       /|   |\
      c d   e f ──────  Level 2  (explore c,d,e,f in parallel)
```

| Measure | Value |
|---------|-------|
| Work    | $O(V + E)$ — same as sequential BFS |
| Depth   | $O(D \cdot \log V)$ where $D$ = graph diameter |

For sparse, high-diameter graphs the parallelism is limited.  For
low-diameter graphs (e.g., social networks) it can be very effective.

**Direction-optimizing BFS** (Beamer et al., 2012):

* **Top-down** — iterate over the frontier, check adjacency lists.
* **Bottom-up** — iterate over unvisited vertices, check if any neighbor is in
  the frontier.
* Switch strategy based on frontier size vs. remaining edges.

### 6.3  Parallel Matrix Multiplication

Given $A, B \in \mathbb{R}^{n \times n}$, compute $C = A \times B$.

**Naïve parallelization:**

Each $C[i][j] = \sum_{k=0}^{n-1} A[i][k] \cdot B[k][j]$ can be computed
independently (parallel map over $n^2$ entries, each doing an $O(n)$ inner
product).

| Measure | Value |
|---------|-------|
| Work    | $O(n^3)$ |
| Depth   | $O(\log n)$ (reduce the inner product in parallel) |

**Cannon's Algorithm** (2D processor mesh, $p = n^2$):

1. Pre-shift: row $i$ of $A$ shifted left by $i$; column $j$ of $B$ shifted up by $j$.
2. At each of $n$ steps: multiply local elements, accumulate into $C$, shift $A$ left by 1, shift $B$ up by 1.

| Measure | Value |
|---------|-------|
| Communication | $O(n)$ per processor |
| Time | $O(n)$ with $n^2$ processors |

**DNS (Dekel-Nassimi-Sahni) Algorithm** (3D mesh, $p = n^3$):

| Measure | Value |
|---------|-------|
| Time | $O(\log n)$ with $n^3$ processors |
| Work | $O(n^3 \log n)$ — not work-efficient |

---

## 7  Summary of Complexities

| Algorithm | Work $W(n)$ | Depth $D(n)$ | Notes |
|-----------|-------------|--------------|-------|
| Parallel Map | $\Theta(n)$ | $\Theta(1)$ | Embarrassingly parallel |
| Parallel Reduce | $\Theta(n)$ | $\Theta(\log n)$ | Requires associativity |
| Parallel Prefix (Scan) | $\Theta(n)$ | $\Theta(\log n)$ | Work-efficient (Blelloch) |
| Parallel Merge Sort | $O(n \log n)$ | $O(\log^2 n)$ or $O(\log n)$ | Depends on merge |
| Bitonic Sort | $O(n \log^2 n)$ | $O(\log^2 n)$ | Data-oblivious, GPU-friendly |
| Sample Sort | $O(n \log n)$ expected | $O(\frac{n}{p} \log \frac{n}{p})$ | Practical on clusters |
| Parallel BFS | $O(V + E)$ | $O(D \log V)$ | $D$ = diameter |
| Parallel MatMul (naïve) | $O(n^3)$ | $O(\log n)$ | $n^2$ parallelism |
| Parallel MatMul (Cannon) | $O(n^3/p)$ per proc | $O(n)$ | $p = n^2$ mesh |

---

## 8  Key Takeaways

1. **Work-depth analysis** decouples algorithm design from hardware.  Design for
   low depth first, then ensure work-efficiency.

2. **Scan (prefix sum)** is the "secret weapon" of parallel algorithm design —
   surprisingly many problems reduce to a scan.

3. **MapReduce** provides fault tolerance and scalability at the cost of
   restricted programming model (no shared state).

4. **CAP theorem** forces fundamental trade-offs in distributed data stores;
   understanding it prevents unrealistic design expectations.

5. **Amdahl's Law** reminds us that the sequential fraction limits speedup:
   $S(p) = \frac{1}{f + \frac{1-f}{p}}$ where $f$ is the sequential fraction.

---

## Further Reading

* Jájá, J. (1992). *An Introduction to Parallel Algorithms*. Addison-Wesley.
* Blelloch, G.E. (1990). "Prefix Sums and Their Applications." Technical Report CMU-CS-90-190.
* Dean, J. & Ghemawat, S. (2004). "MapReduce: Simplified Data Processing on Large Clusters." OSDI.
* Gilbert, S. & Lynch, N. (2002). "Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services."
* Valiant, L. (1990). "A Bridging Model for Parallel Computation." CACM.
* Cormen, Leiserson, Rivest, Stein (CLRS), Chapter 27 — Multithreaded Algorithms.
