# 06 — Hashing and Indexing

> *"A hash function is any function that can be used to map data of arbitrary
> size to fixed-size values."* — Wikipedia

Hashing is one of the most practically important ideas in computer science.
It powers dictionaries, sets, caches, databases, blockchains, and countless
networking protocols.  This chapter covers the theory and practice of hash
functions, hash tables, Bloom filters, and database indexing structures.

---

## Table of Contents

1. [Hash Functions](#1-hash-functions)
2. [Collision Resolution](#2-collision-resolution)
3. [Hash Tables](#3-hash-tables)
4. [Bloom Filters](#4-bloom-filters)
5. [Database Indexing](#5-database-indexing)
6. [Complexity Summary](#6-complexity-summary)
7. [Key Takeaways](#7-key-takeaways)
8. [Further Reading](#8-further-reading)

---

## 1. Hash Functions

A **hash function** `h` maps a universe of keys `U` to a fixed range of
integers `{0, 1, …, m − 1}`, where `m` is the size of the hash table.

```
h : U  →  {0, 1, …, m − 1}
```

### 1.1 Desirable Properties

| Property             | Description                                                        |
|----------------------|--------------------------------------------------------------------|
| **Deterministic**    | Same key always produces the same hash value.                      |
| **Uniform**          | Keys are spread as evenly as possible across the range.            |
| **Efficient**        | Computable in O(1) time (or O(len(key)) for variable-length keys). |
| **Avalanche effect** | A small change in input causes a large change in output.           |
| **Minimal clustering** | Nearby keys should not map to nearby slots.                     |

### 1.2 The Division Method

```
h(k) = k mod m
```

- Simple and fast.
- Sensitive to the choice of `m`.  Avoid powers of 2 (only low-order bits
  matter) and values near powers of 10.
- **Best practice:** choose `m` as a prime not too close to a power of 2.

**Example:**

```
m = 13

h(26) = 26 mod 13 = 0
h(41) = 41 mod 13 = 2
h(53) = 53 mod 13 = 1
h(97) = 97 mod 13 = 6
```

### 1.3 The Multiplication Method

```
h(k) = ⌊ m · ( k · A  mod 1 ) ⌋       where  0 < A < 1
```

Knuth suggests **A ≈ (√5 − 1) / 2 ≈ 0.6180339887** (the golden ratio
conjugate).  The value of `m` is not critical — powers of 2 work fine.

**Step-by-step (k = 123456, m = 16384, A = 0.6180339887):**

```
1.  k · A         = 123456 × 0.6180339887  = 76300.0041…
2.  k · A mod 1   = 0.0041…
3.  m × 0.0041…   = 67.18…
4.  h(k)           = ⌊67.18⌋ = 67
```

### 1.4 Universal Hashing

To defend against adversarial inputs, we pick a hash function **at random**
from a carefully designed family $\mathcal{H}$.

A family $\mathcal{H}$ of hash functions is **universal** if for any two
distinct keys $k_1 \neq k_2$:

$$
\Pr_{h \in \mathcal{H}}[h(k_1) = h(k_2)] \leq \frac{1}{m}
$$

**Carter–Wegman construction** (for integer keys):

```
h_{a,b}(k) = ((a · k + b) mod p) mod m
```

- `p` is a prime larger than any key in `U`.
- `a ∈ {1, 2, …, p − 1}` and `b ∈ {0, 1, …, p − 1}` are chosen randomly.

This guarantees worst-case **expected** O(1) operations regardless of the
input distribution.

### 1.5 Hash Functions for Strings

A common approach — **polynomial rolling hash**:

```
h(s) = ( s[0]·b^(n-1) + s[1]·b^(n-2) + … + s[n-1]·b^0 ) mod m
```

where `b` is a base (e.g. 31 or 37) and `n = len(s)`.

Using Horner's method this computes in O(n) with no exponentiation:

```python
def poly_hash(s, b=37, m=1000000007):
    h = 0
    for ch in s:
        h = (h * b + ord(ch)) % m
    return h
```

---

## 2. Collision Resolution

Since |U| ≫ m, collisions are inevitable (pigeonhole principle).  Two broad
strategies exist: **chaining** and **open addressing**.

### 2.1 Separate Chaining

Each slot holds a pointer to a linked list (or other collection) of all
elements that hash to that slot.

```
Index   Chains
┌─────┐
│  0  │ → [ 26 ] → [ 39 ] → ∅
├─────┤
│  1  │ → [ 53 ] → ∅
├─────┤
│  2  │ → [ 41 ] → [ 15 ] → [ 67 ] → ∅
├─────┤
│  3  │ → ∅
├─────┤
│  4  │ → [ 30 ] → ∅
├─────┤
│  5  │ → ∅
├─────┤
│  6  │ → [ 97 ] → ∅
└─────┘
```

**Operations:**

| Operation | Average Case | Worst Case |
|-----------|-------------|------------|
| Insert    | O(1)        | O(1)*      |
| Search    | O(1 + α)    | O(n)       |
| Delete    | O(1 + α)    | O(n)       |

*Insert at the head of the chain is O(1); α = n/m is the **load factor**.

**Advantages:**
- Simple to implement.
- Graceful performance degradation as load factor grows.
- Deletion is straightforward.

**Disadvantages:**
- Extra memory for pointers.
- Poor cache locality (linked list nodes scattered in memory).

### 2.2 Open Addressing

All elements are stored **directly** in the table.  On collision we **probe**
for the next open slot.  The probe sequence is a permutation of {0, …, m − 1}.

General form:

```
h(k, i) = ( h'(k) + f(i) ) mod m        i = 0, 1, 2, …
```

where `h'(k)` is the initial hash and `f(i)` is the probing function.

#### 2.2.1 Linear Probing

```
f(i) = i          →   h(k, i) = ( h'(k) + i ) mod m
```

```
Insert 41 (h'=2), 15 (h'=2), 67 (h'=2) into table of size 7:

Step 1: Insert 41          Step 2: Insert 15          Step 3: Insert 67
┌───┬──────┐               ┌───┬──────┐               ┌───┬──────┐
│ 0 │      │               │ 0 │      │               │ 0 │      │
│ 1 │      │               │ 1 │      │               │ 1 │      │
│ 2 │  41  │ ← direct      │ 2 │  41  │               │ 2 │  41  │
│ 3 │      │               │ 3 │  15  │ ← probe +1    │ 3 │  15  │
│ 4 │      │               │ 4 │      │               │ 4 │  67  │ ← probe +2
│ 5 │      │               │ 5 │      │               │ 5 │      │
│ 6 │      │               │ 6 │      │               │ 6 │      │
└───┴──────┘               └───┴──────┘               └───┴──────┘
```

- **Primary clustering:** long runs of occupied slots form clusters that grow
  and merge, degrading performance.
- Expected probes for unsuccessful search: $\frac{1}{2}\left(1 + \frac{1}{(1-\alpha)^2}\right)$

#### 2.2.2 Quadratic Probing

```
f(i) = c₁·i + c₂·i²
```

Common choice: `c₁ = 0, c₂ = 1` → `f(i) = i²`.

```
Probe sequence for h'(k) = 2,  m = 11:

i:    0    1    2    3    4    5   …
slot: 2    3    6    0    7    5   …
      +0   +1   +4   +9   +16  +25  (mod 11)
```

- Eliminates primary clustering.
- **Secondary clustering:** keys with the same initial hash follow the same
  probe sequence.
- Guarantee: if `m` is prime and α < 0.5, insertion always succeeds.

#### 2.2.3 Double Hashing

```
f(i) = i · h₂(k)
h(k, i) = ( h₁(k) + i · h₂(k) ) mod m
```

A common choice:

```
h₁(k) = k mod m
h₂(k) = 1 + (k mod (m − 1))
```

- Eliminates both primary and secondary clustering.
- Produces $m^2$ distinct probe sequences (vs. m for linear/quadratic).
- `h₂(k)` must never return 0, hence the `1 +` term.
- Best open-addressing method in practice for general use.

### 2.3 Comparison of Collision Resolution Strategies

| Criterion             | Chaining       | Linear Probing | Quadratic Probing | Double Hashing |
|-----------------------|---------------|----------------|-------------------|----------------|
| Clustering            | None          | Primary        | Secondary         | None           |
| Cache performance     | Poor          | Excellent      | Good              | Poor           |
| Extra memory          | Pointers      | None           | None              | None           |
| Load factor limit     | Any (α > 1 OK)| α < 1         | α < 0.5 (prime m) | α < 1         |
| Deletion complexity   | Simple        | Needs tombstones| Needs tombstones | Needs tombstones|
| Probe sequences       | —             | m              | m                 | m²             |

### 2.4 Deletion in Open Addressing — Tombstones

Naively clearing a slot breaks probe chains.  Instead, mark deleted slots
with a **tombstone** sentinel:

```
SEARCH for key k:
  if slot is EMPTY     → key not found (stop)
  if slot is TOMBSTONE → skip, keep probing
  if slot holds k      → found!

INSERT key k:
  Treat TOMBSTONE slots as available for insertion.
```

Accumulated tombstones degrade performance; periodic **rehashing** cleans
them up.

---

## 3. Hash Tables

A **hash table** (or hash map) is a data structure that combines a hash
function with an array and a collision resolution policy.

### 3.1 Load Factor

$$
\alpha = \frac{n}{m}
$$

where `n` = number of stored elements, `m` = number of slots.

| Load Factor | Meaning                                        |
|-------------|------------------------------------------------|
| α < 0.5     | Table is under-utilized; memory is wasted.     |
| α ≈ 0.7     | Good balance of speed and memory.              |
| α → 1.0     | Collisions increase rapidly (open addressing). |
| α > 1.0     | Only possible with chaining.                   |

### 3.2 Dynamic Resizing

When α exceeds a threshold, **grow** the table:

1. Allocate a new array of size `m' = 2m` (or next prime > 2m).
2. Recompute `h(k)` for every existing key and insert into the new array.
3. Free the old array.

Similarly, **shrink** when α drops below a lower threshold (e.g. α < 0.25).

```
BEFORE resize (m = 4, n = 3, α = 0.75):

┌───┬─────────────┐
│ 0 │  "apple"    │
│ 1 │  "banana"   │
│ 2 │             │
│ 3 │  "cherry"   │
└───┴─────────────┘

AFTER resize (m = 8, n = 3, α = 0.375):

┌───┬─────────────┐
│ 0 │  "apple"    │     Keys are rehashed to
│ 1 │             │     new positions — their
│ 2 │             │     slots may change!
│ 3 │             │
│ 4 │  "banana"   │
│ 5 │             │
│ 6 │  "cherry"   │
│ 7 │             │
└───┴─────────────┘
```

**Amortized cost of n insertions with table doubling:**

Each element is rehashed at most O(log n) times total.  The **amortized**
cost per insertion is **O(1)**.

### 3.3 Hash Table Operation Flow

```mermaid
flowchart TD
    A[Insert key k, value v] --> B{Compute h k}
    B --> C{Slot occupied?}
    C -- No --> D[Place k,v in slot]
    C -- Yes --> E{Same key?}
    E -- Yes --> F[Update value]
    E -- No --> G[Resolve collision]
    G --> H{Chaining?}
    H -- Yes --> I[Append to chain]
    H -- No --> J[Probe next slot]
    J --> C
    D --> K{α > threshold?}
    F --> K
    I --> K
    K -- Yes --> L[Resize & rehash]
    K -- No --> M[Done]
    L --> M
```

### 3.4 Python's `dict` Under the Hood

CPython's `dict` uses **open addressing with a custom probe sequence**
(perturbed linear probing).  Key details:

- Initial size: 8 slots.
- Growth factor: ×2 (small tables) or ×4 (large tables).
- Resize trigger: α > 2/3.
- Since Python 3.6: insertion-ordered (compact dict layout).
- Hash randomization (`PYTHONHASHSEED`) defends against hash-flooding DoS.

---

## 4. Bloom Filters

A **Bloom filter** is a space-efficient probabilistic data structure that
answers set-membership queries:

- **"Possibly in set"** — may be a false positive.
- **"Definitely not in set"** — guaranteed correct (no false negatives).

### 4.1 Structure

A Bloom filter is a **bit array** of `m` bits, plus `k` independent hash
functions h₁, h₂, …, hₖ, each mapping to {0, …, m − 1}.

```
Bit array (m = 16, all zeros initially):

Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  0  0  0  0  0  0  0  0  0  0  0  0  0  0 ]
```

### 4.2 Operations

**INSERT(x):** compute h₁(x), h₂(x), …, hₖ(x) and set those bits to 1.

```
Insert "apple"  →  h₁ = 2, h₂ = 5, h₃ = 11

Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  1  0  0  1  0  0  0  0  0  1  0  0  0  0 ]
                ^        ^                 ^

Insert "banana" →  h₁ = 3, h₂ = 5, h₃ = 14

Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  1  1  0  1  0  0  0  0  0  1  0  0  1  0 ]
                   ^     ^                          ^
```

**QUERY(x):** compute h₁(x), h₂(x), …, hₖ(x).  If **all** those bits are 1,
answer "possibly yes"; if **any** bit is 0, answer "definitely no".

```
Query "cherry"  →  h₁ = 2, h₂ = 9, h₃ = 14

Check bits 2, 9, 14:
  bit[2]  = 1  ✓
  bit[9]  = 0  ✗  ← at least one zero!
  bit[14] = 1  ✓

Result: DEFINITELY NOT in set  ✓  (correct negative)

Query "grape"   →  h₁ = 2, h₂ = 3, h₃ = 5

Check bits 2, 3, 5:
  bit[2] = 1  ✓
  bit[3] = 1  ✓
  bit[5] = 1  ✓

Result: POSSIBLY in set  ⚠  (false positive — "grape" was never inserted!)
```

**DELETE:** Not directly supported.  Use a **counting Bloom filter** (replace
each bit with a counter) to support deletions.

### 4.3 False Positive Probability

After inserting `n` elements with `k` hash functions into `m` bits:

$$
P(\text{false positive}) \approx \left(1 - e^{-kn/m}\right)^k
$$

### 4.4 Optimal Number of Hash Functions

Given `m` bits and `n` elements, the number of hash functions that minimizes
the false positive rate is:

$$
k_{\text{opt}} = \frac{m}{n} \ln 2 \approx 0.693 \cdot \frac{m}{n}
$$

At this optimum the false positive probability becomes:

$$
P_{\text{opt}} \approx \left(\frac{1}{2}\right)^k = (0.6185)^{m/n}
$$

### 4.5 Sizing a Bloom Filter

Given a desired false positive rate `p` and `n` expected elements:

$$
m = -\frac{n \ln p}{(\ln 2)^2}
$$

**Example:** n = 1,000,000 elements, desired p = 1% (0.01):

```
m = -(1,000,000 × ln 0.01) / (ln 2)²
  = -(1,000,000 × (−4.6052)) / 0.4805
  ≈ 9,585,059 bits  ≈ 1.14 MiB

k_opt = (m/n) × ln 2 = 9.59 × 0.693 ≈ 7 hash functions
```

### 4.6 Bloom Filter Diagram

```mermaid
flowchart LR
    subgraph Input
        X["Element x"]
    end
    subgraph Hash Functions
        H1["h₁(x)"]
        H2["h₂(x)"]
        H3["h₃(x)"]
    end
    subgraph Bit Array m bits
        B["0 0 1 1 0 1 0 0 0 0 0 1 0 0 1 0"]
    end
    X --> H1
    X --> H2
    X --> H3
    H1 -->|"Set/Check bit"| B
    H2 -->|"Set/Check bit"| B
    H3 -->|"Set/Check bit"| B
```

### 4.7 Applications

| Application                  | Why Bloom Filters?                                    |
|------------------------------|-------------------------------------------------------|
| Web browsers (safe browsing) | Check URL against malicious-URL database without downloading the full list. |
| Database query optimization  | Avoid expensive disk reads for non-existent rows.     |
| Network routers              | Packet deduplication and loop detection.              |
| Spell checkers               | Quickly reject correctly-spelled words before consulting a full dictionary. |
| Distributed caches           | Determine which cache node may hold a key.            |
| Blockchain / Bitcoin         | SPV (Simplified Payment Verification) filters.        |

---

## 5. Database Indexing

An **index** is an auxiliary data structure that speeds up data retrieval at
the cost of additional storage and slower writes.

### 5.1 B-Tree Indexes

A **B-tree of order t** (minimum degree) satisfies:

- Every node has at most `2t − 1` keys and `2t` children.
- Every non-root node has at least `t − 1` keys.
- All leaves are at the same depth.

```
B-Tree of order t = 2  (each node holds 1–3 keys, 2–4 children)

                    ┌──────────┐
                    │    17    │
                    └────┬─────┘
               ┌─────────┴──────────┐
          ┌────┴─────┐        ┌─────┴────┐
          │  5 │ 11  │        │ 23 │ 31  │
          └──┬───┬───┘        └──┬───┬───┘
          ┌──┘   │   └──┐    ┌──┘   │   └──┐
         ┌┴┐   ┌─┴┐   ┌─┴┐ ┌┴─┐  ┌─┴┐  ┌──┴──┐
         │2│   │7 │   │13│ │19│  │27│  │37│41 │
         │3│   │8 │   │14│ │20│  │29│  │38│43 │
         └─┘   └──┘   └──┘ └──┘  └──┘  └──┴──┘
```

**Why B-trees for databases?**

| Property            | Benefit                                          |
|---------------------|--------------------------------------------------|
| Balanced            | Guaranteed O(log n) search depth.                |
| High branching      | Shallow tree → fewer disk I/O operations.        |
| Sorted keys         | Efficient range queries and ORDER BY.            |
| Node size = page    | One disk read per level traversal.               |

**Complexity (n keys, order t):**

| Operation       | Time Complexity    | Disk I/Os       |
|-----------------|--------------------|-----------------|
| Search          | O(t · log_t n)     | O(log_t n)      |
| Insert          | O(t · log_t n)     | O(log_t n)      |
| Delete          | O(t · log_t n)     | O(log_t n)      |
| Range query     | O(t · log_t n + k) | O(log_t n + k/t)|

*k = number of results in the range.*

**B+ Tree variant** (most common in practice):

- All actual data pointers reside in **leaf nodes**.
- Internal nodes contain only keys (separator values).
- Leaf nodes are linked as a **doubly linked list** for fast range scans.

```
B+ Tree — internal nodes store keys only; leaves store data & are linked.

         ┌─────────────┐
         │   17  │  31  │                ← Internal (keys only)
         └───┬───┴───┬──┘
      ┌──────┘       └──────┐
┌─────┴──────┐     ┌────────┴────────┐
│ 5 │ 11│ 14 │     │ 19│ 23│ 27│ 31  │  ← Leaves (keys + data ptrs)
│ → │ → │ →  │ ←──→│ → │ → │ → │ →   │
└────────────┘     └─────────────────┘
      linked list of leaves
```

### 5.2 Hash Indexes

Some databases support **hash indexes** for exact-match lookups.

```
Hash Index:

Key "alice"  ──h()──→  Bucket 3  → [ row ptr ]
Key "bob"    ──h()──→  Bucket 7  → [ row ptr ]
Key "charlie"──h()──→  Bucket 3  → [ row ptr ] → [ row ptr ]
```

**Hash Index vs. B-Tree Index:**

| Feature              | Hash Index       | B-Tree Index       |
|----------------------|------------------|--------------------|
| Exact match (=)      | O(1) average     | O(log n)           |
| Range queries (<, >) | ✗ Not supported  | ✓ Efficient        |
| ORDER BY             | ✗ Not supported  | ✓ Efficient        |
| Prefix search        | ✗ Not supported  | ✓ Supported        |
| Space overhead       | Low–moderate     | Moderate           |
| Write performance    | Fast             | Moderate           |

**When to use each:**

- **Hash index:** high-throughput exact-match lookups (caches, session stores).
- **B-tree index:** general-purpose; supports equality, range, sorting, and
  prefix queries.  This is the **default index type** in most RDBMS (PostgreSQL,
  MySQL/InnoDB, SQLite).

### 5.3 Index Selection Flow

```mermaid
flowchart TD
    A[Query pattern analysis] --> B{Range or ORDER BY?}
    B -- Yes --> C[B-Tree / B+ Tree Index]
    B -- No --> D{Only exact match?}
    D -- Yes --> E{Very high throughput needed?}
    E -- Yes --> F[Hash Index]
    E -- No --> C
    D -- No --> G{Full-text search?}
    G -- Yes --> H[Inverted Index / GIN]
    G -- No --> I{Spatial data?}
    I -- Yes --> J[R-Tree / GiST Index]
    I -- No --> C
```

---

## 6. Complexity Summary

### 6.1 Hash Table Operations

| Operation | Chaining (avg) | Chaining (worst) | Open Addressing (avg) | Open Addressing (worst) |
|-----------|---------------|-------------------|-----------------------|-------------------------|
| Insert    | O(1)          | O(n)              | O(1/(1−α))            | O(n)                    |
| Search    | O(1 + α)      | O(n)              | O(1/(1−α))            | O(n)                    |
| Delete    | O(1 + α)      | O(n)              | O(1/(1−α))            | O(n)                    |
| Space     | O(n + m)      | O(n + m)          | O(m)                  | O(m)                    |

*α = n/m (load factor);  average cases assume uniform hashing.*

### 6.2 Bloom Filter Operations

| Operation | Time       | Space  |
|-----------|-----------|--------|
| Insert    | O(k)      | O(m)   |
| Query     | O(k)      | —      |
| Delete    | N/A*      | —      |

*k = number of hash functions; m = bit-array size.*
*Deletion requires a counting Bloom filter (O(k) per delete).*

### 6.3 Index Structures

| Structure    | Search       | Insert       | Delete       | Range Query   |
|-------------|-------------|-------------|-------------|---------------|
| Hash table  | O(1) avg    | O(1) avg    | O(1) avg    | O(n)          |
| B-tree      | O(log n)    | O(log n)    | O(log n)    | O(log n + k)  |
| B+ tree     | O(log n)    | O(log n)    | O(log n)    | O(log n + k)  |

---

## 7. Key Takeaways

1. **Hash functions** must be uniform, deterministic, and efficient.
   Universal hashing provides provable guarantees against worst-case inputs.

2. **Chaining** is simple and tolerates high load factors; **open addressing**
   has better cache performance but requires careful load-factor management
   and tombstone handling.

3. **Load factor** is the single most important parameter governing hash table
   performance.  Keep α ≈ 0.5–0.75 for open addressing and resize
   proactively.

4. **Bloom filters** trade a tunable false-positive rate for dramatic space
   savings — often 10× less memory than storing the actual set.

5. **B-trees** are the workhorse of database indexing because their high
   branching factor minimizes disk I/O.  Hash indexes are niche — useful only
   for pure equality lookups.

6. **Know your access patterns** before choosing a data structure.  A hash
   table is not always the answer (no ordering), and a B-tree is not always
   the answer (overhead for tiny datasets).

---

## 8. Further Reading

- Cormen, Leiserson, Rivest, Stein — *Introduction to Algorithms* (CLRS),
  Chapters 11–12.
- Knuth — *The Art of Computer Programming*, Vol. 3, §6.4.
- Bloom, B. H. (1970) — "Space/Time Trade-offs in Hash Coding with
  Allowable Errors."
- Bayer, R. & McCreight, E. (1972) — "Organization and Maintenance of
  Large Ordered Indexes" (original B-tree paper).
- Mitzenmacher & Upfal — *Probability and Computing*, Ch. 5 (Bloom filters).
- PostgreSQL Documentation — [Index Types](https://www.postgresql.org/docs/current/indexes-types.html).
