# Bloom Filters — A Deep Dive

> *"A Bloom filter is a space-efficient probabilistic data structure that is
> used to test whether an element is a member of a set.  False positive
> matches are possible, but false negatives are not."*
> — Burton Howard Bloom, 1970

---

## Table of Contents

1. [What Is a Bloom Filter?](#1-what-is-a-bloom-filter)
2. [How It Works — Step by Step](#2-how-it-works--step-by-step)
3. [Why False Positives Occur](#3-why-false-positives-occur)
4. [Why False Negatives Never Occur](#4-why-false-negatives-never-occur)
5. [The Mathematics](#5-the-mathematics)
6. [Choosing Optimal Parameters](#6-choosing-optimal-parameters)
7. [Worked Example](#7-worked-example)
8. [Variants and Extensions](#8-variants-and-extensions)
9. [Practical Applications](#9-practical-applications)
10. [Comparison with Other Data Structures](#10-comparison-with-other-data-structures)
11. [Summary](#11-summary)

---

## 1. What Is a Bloom Filter?

A Bloom filter answers one question:

> **"Is element *x* in the set *S*?"**

It gives two possible answers:

| Answer                    | Meaning                                           |
|---------------------------|---------------------------------------------------|
| **"Definitely not in S"** | 100 % correct — guaranteed no false negatives.    |
| **"Possibly in S"**       | Might be wrong — there is a tunable probability of false positives. |

A Bloom filter consists of two components:

1. **A bit array** `B` of `m` bits, all initialised to 0.
2. **`k` independent hash functions** `h₁, h₂, …, hₖ`, each mapping an
   element to a uniform random position in `{0, 1, …, m − 1}`.

That's it.  No pointers, no linked lists, no stored keys — just bits.

```
┌───────────────────────────────────────────────┐
│  Bloom Filter: m = 16 bits, k = 3 functions   │
├───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┬───┤
│ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │ 0 │
├───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┤
│ Index: 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15 │
└───────────────────────────────────────────────────────────────────┘
```

---

## 2. How It Works — Step by Step

### 2.1 Insertion

To insert element `x`:

1. Compute `h₁(x)`, `h₂(x)`, …, `hₖ(x)`.
2. Set bits at those `k` positions to **1**.

```
INSERT "apple"  →  h₁("apple") = 2,  h₂("apple") = 7,  h₃("apple") = 11

BEFORE:
Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  0  0  0  0  0  0  0  0  0  0  0  0  0  0 ]

AFTER:
Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  1  0  0  0  0  1  0  0  0  1  0  0  0  0 ]
              ↑                 ↑              ↑
              h₁                h₂             h₃

INSERT "banana"  →  h₁ = 3,  h₂ = 7,  h₃ = 14

AFTER:
Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  1  1  0  0  0  1  0  0  0  1  0  0  1  0 ]
                 ↑              ↑                    ↑
                 h₁          (already 1)             h₃
```

Notice that bit 7 was already set by "apple", so inserting "banana" does not
change it.  This **overlap** is what causes false positives.

### 2.2 Query (Membership Test)

To check if `x` is in the set:

1. Compute `h₁(x)`, `h₂(x)`, …, `hₖ(x)`.
2. Check if **all** those bits are 1.
   - If **any** bit is 0 → **definitely not in set**.
   - If **all** bits are 1 → **possibly in set** (may be a false positive).

```
QUERY "cherry"  →  h₁ = 2,  h₂ = 9,  h₃ = 14

Check:
  bit[2]  = 1  ✓
  bit[9]  = 0  ✗  ← ZERO FOUND!
  bit[14] = 1  ✓

Result: DEFINITELY NOT in set.  ✓ Correct!


QUERY "dragonfruit"  →  h₁ = 2,  h₂ = 3,  h₃ = 7

Check:
  bit[2] = 1  ✓
  bit[3] = 1  ✓
  bit[7] = 1  ✓

Result: POSSIBLY in set.  ⚠ FALSE POSITIVE!
("dragonfruit" was never inserted; these bits were set by "apple" and "banana")
```

### 2.3 Deletion?

Standard Bloom filters **do not support deletion**.  Setting a bit to 0
might remove evidence for other elements that share that bit position.

```
Suppose we "delete" apple by clearing bits 2, 7, 11:

  bit[7] was also set by "banana"!
  → Clearing bit 7 would cause "banana" to be reported as NOT in the set.
  → This creates a FALSE NEGATIVE, which Bloom filters must never have.
```

**Solution:** Use a **Counting Bloom Filter** (see Section 8).

---

## 3. Why False Positives Occur

False positives happen because of **bit collisions** — different elements
can hash to overlapping bit positions.

### The Mechanism

After inserting `n` elements, many bits are set to 1.  When we query an
element `y` that was *never* inserted, each of its `k` hash positions might
*coincidentally* land on bits that were set by *other* elements.

```
Visual: How false positives arise

Inserted: "apple" (bits 2, 7, 11) and "banana" (bits 3, 7, 14)

Bit array:
Index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
Bits: [ 0  0  1  1  0  0  0  1  0  0  0  1  0  0  1  0 ]
              ↑  ↑           ↑           ↑        ↑
              A  B          A+B          A        B

Query: "dragonfruit" → h₁=2, h₂=3, h₃=7

All three bits are 1 (set by apple/banana), but "dragonfruit" was never
added.  The filter cannot distinguish this from a real member.

            ┌─────────────────────────────────────────────┐
            │  Once a bit is set, we lose track of WHICH  │
            │  element set it.  This information loss is  │
            │  the fundamental source of false positives.  │
            └─────────────────────────────────────────────┘
```

### Key Insight

The **more elements** you insert, the **more bits** become 1, and the
**higher** the false positive probability.  This is why `m` (bit-array size)
and `k` (number of hash functions) must be chosen carefully.

---

## 4. Why False Negatives Never Occur

A false negative would mean: element `x` **was** inserted, but the query
says "definitely not in set."

This is **impossible** because:

1. When `x` was inserted, bits at positions `h₁(x), h₂(x), …, hₖ(x)` were
   all set to **1**.
2. Bits are **never cleared** (there is no delete operation in a standard
   Bloom filter).
3. Therefore, when we later query `x`, those same `k` positions are still **1**.
4. The query sees all 1s and answers "possibly in set" — never "definitely
   not."

```
Proof by contradiction:

Assume: x was inserted AND query(x) says "not in set."

query(x) says "not in set"
  ⟹  ∃ some position i where bit[hᵢ(x)] = 0
  ⟹  bit[hᵢ(x)] was never set to 1
  ⟹  But insert(x) set bit[hᵢ(x)] = 1  (and bits are never cleared)

Contradiction!  ∎

Therefore: If x was inserted, query(x) ALWAYS returns "possibly in set."
           False negatives are impossible.  □
```

**Important caveat:** This guarantee holds only if:
- The hash functions are deterministic (same input → same output).
- The bit array is not corrupted or reset between insert and query.
- No deletion operation clears bits.

---

## 5. The Mathematics

### 5.1 Probability That a Specific Bit Is Still 0

After one hash function maps one element:

$$
P(\text{bit } j \text{ is 0}) = 1 - \frac{1}{m}
$$

After `k` hash functions map one element:

$$
P(\text{bit } j \text{ is 0}) = \left(1 - \frac{1}{m}\right)^k
$$

After inserting `n` elements (each using `k` hash functions):

$$
P(\text{bit } j \text{ is 0}) = \left(1 - \frac{1}{m}\right)^{kn}
$$

Using the approximation $(1 - 1/m)^m \approx e^{-1}$ for large $m$:

$$
P(\text{bit } j \text{ is 0}) \approx e^{-kn/m}
$$

### 5.2 False Positive Probability

A false positive occurs when all `k` bit positions for a non-member are 1.
The probability that a *specific* bit is 1 is:

$$
P(\text{bit is 1}) = 1 - e^{-kn/m}
$$

For a false positive, all `k` independent bits must be 1:

$$
\boxed{P(\text{false positive}) \approx \left(1 - e^{-kn/m}\right)^k}
$$

This is the **fundamental formula** for Bloom filter analysis.

### 5.3 The Bit Density

Let $\rho$ denote the fraction of bits that are 1:

$$
\rho = 1 - e^{-kn/m}
$$

The false positive probability is simply $\rho^k$.  If the filter is half
full ($\rho = 0.5$), then with $k = 10$ hash functions:

$$
P_{\text{fp}} = 0.5^{10} \approx 0.001 = 0.1\%
$$

### 5.4 Optimal Number of Hash Functions

We want to minimise $P_{\text{fp}} = (1 - e^{-kn/m})^k$ with respect to $k$.

Taking the natural log and differentiating:

$$
\ln P = k \cdot \ln(1 - e^{-kn/m})
$$

Setting $\frac{d(\ln P)}{dk} = 0$ and solving (substituting $p = e^{-kn/m}$)
yields:

$$
\boxed{k_{\text{opt}} = \frac{m}{n} \ln 2 \approx 0.6931 \cdot \frac{m}{n}}
$$

At this optimum, exactly **half** of all bits are 1 ($\rho = 0.5$), and the
false positive rate is:

$$
P_{\text{opt}} = \left(\frac{1}{2}\right)^k = 2^{-k} = (0.6185)^{m/n}
$$

### 5.5 Required Bit-Array Size

Given a desired false positive probability $p$ and $n$ elements, the required
number of bits is:

$$
\boxed{m = -\frac{n \ln p}{(\ln 2)^2} \approx -1.4427 \cdot n \cdot \ln p}
$$

And the number of bits per element is:

$$
\frac{m}{n} = -\frac{\ln p}{(\ln 2)^2} \approx -1.4427 \cdot \ln p
$$

---

## 6. Choosing Optimal Parameters

### 6.1 Reference Table

| Desired FP Rate (p) | Bits per element (m/n) | Optimal k | Actual FP Rate |
|---------------------:|-----------------------:|----------:|---------------:|
| 50%                  | 1.44                   | 1         | 39.3%          |
| 25%                  | 2.89                   | 2         | 23.6%          |
| 10%                  | 4.79                   | 3         | 9.2%           |
| 5%                   | 6.24                   | 4         | 4.8%           |
| 1%                   | 9.59                   | 7         | 0.82%          |
| 0.1%                 | 14.38                  | 10        | 0.082%         |
| 0.01%                | 19.17                  | 13        | 0.0082%        |
| 0.001%               | 23.96                  | 17        | 0.00082%       |

### 6.2 The Design Process

```
Step 1:  Determine n (expected number of elements).
Step 2:  Choose desired false positive rate p.
Step 3:  Compute m = ceil( -n · ln(p) / (ln 2)² ).
Step 4:  Compute k = round( (m / n) · ln 2 ).
Step 5:  Allocate m bits (≈ m/8 bytes) and implement k hash functions.
```

### 6.3 Generating k Hash Functions Efficiently

In practice, you do **not** need `k` independent hash functions.  Kirsch and
Mitzenmacher (2004) showed that two hash functions suffice:

$$
g_i(x) = h_1(x) + i \cdot h_2(x) \pmod{m}, \quad i = 0, 1, \dots, k-1
$$

This **double hashing** technique produces the same asymptotic false positive
rate as `k` truly independent functions.

```
Example: k = 5 hash functions from two base hashes

h₁("apple") = 17342
h₂("apple") = 8951

g₀ = (17342 + 0 × 8951) mod m = 17342 mod m
g₁ = (17342 + 1 × 8951) mod m = 26293 mod m
g₂ = (17342 + 2 × 8951) mod m = 35244 mod m
g₃ = (17342 + 3 × 8951) mod m = 44195 mod m
g₄ = (17342 + 4 × 8951) mod m = 53146 mod m
```

---

## 7. Worked Example

### Scenario

A web browser wants to check URLs against a list of **100,000 known
malicious URLs** with a false positive rate of at most **0.1%**.

### Step-by-Step Calculation

```
Given:
  n = 100,000  (number of malicious URLs)
  p = 0.001    (desired false positive rate = 0.1%)

Step 1: Compute required bits (m)
  m = -n · ln(p) / (ln 2)²
    = -100,000 × ln(0.001) / (0.6931)²
    = -100,000 × (-6.9078) / 0.4805
    = 100,000 × 14.378
    ≈ 1,437,759 bits
    ≈ 175.5 KiB

Step 2: Compute optimal k
  k = (m / n) · ln 2
    = 14.378 × 0.6931
    ≈ 10 hash functions

Step 3: Verify false positive rate
  P_fp = (1 - e^(-kn/m))^k
       = (1 - e^(-10 × 100000 / 1437759))^10
       = (1 - e^(-0.6955))^10
       = (1 - 0.4988)^10
       = 0.5012^10
       ≈ 0.00098
       ≈ 0.098%  ✓ (below our 0.1% target)
```

### Space Comparison

| Approach                     | Memory Required |
|------------------------------|-----------------|
| Store full URLs (~60 bytes avg) | ~5.7 MiB      |
| Hash set (Python `set`)     | ~5–10 MiB       |
| **Bloom filter (p=0.1%)**   | **~175.5 KiB**  |

The Bloom filter uses **33–57× less memory** than storing the actual data!

---

## 8. Variants and Extensions

### 8.1 Counting Bloom Filter

Replace each bit with a **small counter** (typically 3–4 bits).

- **Insert:** increment counters at `k` positions.
- **Delete:** decrement counters at `k` positions.
- **Query:** check if all `k` counters are ≥ 1.

```
Standard Bloom filter (1 bit per position):
[ 0  1  1  0  1  0  0  1  0  1  1  0 ]

Counting Bloom filter (4 bits per position):
[ 0  2  3  0  1  0  0  2  0  1  1  0 ]
       ↑  ↑              ↑
     Two elements   Three elements   Two elements
     hashed here    hashed here      hashed here
```

**Trade-off:** 4× more space than a standard Bloom filter, but supports
deletion.

### 8.2 Scalable Bloom Filter

A series of Bloom filters of increasing size.  When the current filter
reaches its capacity, a new (larger) one is created.  Queries check all
filters.  This avoids needing to know `n` in advance.

```
┌──────────────┐   ┌──────────────────┐   ┌──────────────────────┐
│ Filter 0     │   │ Filter 1         │   │ Filter 2             │
│ m₀ = 1024   │   │ m₁ = 2048       │   │ m₂ = 4096           │
│ (full)       │   │ (full)           │   │ (active, filling)    │
└──────────────┘   └──────────────────┘   └──────────────────────┘

Insert: goes into the active (latest) filter.
Query:  check ALL filters; "not in set" only if ALL say no.
```

### 8.3 Cuckoo Filter

An alternative that supports deletion and often achieves better space
efficiency for low false positive rates.

- Uses **cuckoo hashing** with fingerprints stored in a bucket array.
- Supports insert, query, and **delete**.
- Better locality than Bloom filters (fewer cache misses).

### 8.4 Quotient Filter

- Cache-friendly (all data in a contiguous array).
- Supports deletion, merging, and resizing.
- Slightly more complex to implement.

### 8.5 XOR Filter

- A recent (2020) development.  Immutable (built once from a known set).
- Faster queries and smaller size than Bloom filters.
- Cannot support insertions after construction.

---

## 9. Practical Applications

### 9.1 Spell Checkers

**Problem:** You have a dictionary of 200,000 correctly-spelled words.  For
each word the user types, you want to quickly check if it's in the
dictionary.

**Bloom filter solution:**
- Insert all 200,000 words.
- For each typed word, query the filter:
  - "Definitely not in set" → flag as misspelled.
  - "Possibly in set" → likely correct (small chance of false positive,
    which would just mean a misspelled word is *not* flagged — acceptable).

```
Dictionary: {"apple", "banana", "cherry", …}

User types "aple":
  Query("aple") → "Definitely not in set"
  → Flag as misspelled  ✓

User types "apple":
  Query("apple") → "Possibly in set"
  → Accept as correct  ✓

User types "xyzzy" (misspelled):
  Query("xyzzy") → "Possibly in set"  (false positive, 0.1% chance)
  → Not flagged — minor, acceptable error
```

### 9.2 Network Routers — Packet Deduplication

**Problem:** High-speed routers need to detect duplicate packets in real-time
with minimal memory.

**Solution:** Maintain a Bloom filter of recently seen packet hashes.
- New packet arrives → query filter.
  - "Definitely not seen" → forward the packet; insert its hash.
  - "Possibly seen" → drop as potential duplicate.
- Periodically clear the filter (or use a time-windowed variant).

**Why Bloom filters?**
- Wire-speed lookups in constant time.
- A few false positives (dropping non-duplicate packets) is acceptable;
  false negatives (forwarding duplicates) don't occur.

### 9.3 Database Query Optimization

**Problem:** In a distributed database (e.g., Apache Cassandra, HBase), a
query might hit an SSTable (on-disk sorted file) that doesn't contain the
requested key — wasting an expensive disk I/O.

**Solution:** Each SSTable has an associated Bloom filter.
- Before reading from disk, check the Bloom filter.
- "Definitely not" → skip this SSTable entirely (saved a disk read!).
- "Possibly in" → do the disk read (occasionally a false positive
  triggers an unnecessary read, but this is rare).

```
                     ┌──────────────┐
  Query: "user_42"   │  Bloom Filter │
  ──────────────────→│  for SSTable  │
                     │  #17          │
                     └──────┬───────┘
                            │
                     ┌──────┴───────┐
                     │   "Possibly  │ ──→  Read SSTable #17 from disk
                     │    in set"   │
                     └──────────────┘

                     ┌──────────────┐
  Query: "user_99"   │  Bloom Filter │
  ──────────────────→│  for SSTable  │
                     │  #17          │
                     └──────┬───────┘
                            │
                     ┌──────┴───────┐
                     │ "Definitely  │ ──→  Skip! (saved a disk read)
                     │  not in set" │
                     └──────────────┘
```

### 9.4 Web Browser Safe Browsing

Google Chrome and Firefox use Bloom filters (or similar structures) to check
URLs against a list of known phishing/malware sites:

1. The browser maintains a local Bloom filter (~1 MB) of malicious URL hashes.
2. For every URL visited, it checks the local filter.
3. "Definitely not malicious" → proceed (most URLs, fast path).
4. "Possibly malicious" → send the hash to Google's server for
   confirmation (slower but accurate — eliminates false positives).

This architecture means:
- 99.9%+ of lookups are resolved locally in microseconds.
- Privacy is preserved — only suspected URLs are sent to the server.
- The filter is updated periodically (every ~30 minutes).

### 9.5 Content Delivery Networks (CDNs)

CDNs like Akamai use Bloom filters to decide whether to cache a resource:

- First request for a URL → insert into Bloom filter but **don't** cache.
- Second request → check filter; "possibly seen" → now cache it.
- This "second-hit caching" avoids filling the cache with one-time
  resources, dramatically improving cache hit rates.

### 9.6 Blockchain (Bitcoin SPV Clients)

Lightweight Bitcoin clients use Bloom filters to request only relevant
transactions from full nodes, reducing bandwidth by orders of magnitude.

---

## 10. Comparison with Other Data Structures

| Feature                | Bloom Filter   | Hash Set       | Sorted Array  | Trie          |
|------------------------|---------------|----------------|---------------|---------------|
| Space                  | O(m) bits     | O(n · key_size)| O(n · key_size)| O(n · key_size)|
| Membership query       | O(k)          | O(1) avg       | O(log n)      | O(key_len)    |
| False positives        | Yes (tunable) | No             | No            | No            |
| False negatives        | No            | No             | No            | No            |
| Insert                 | O(k)          | O(1) avg       | O(n)          | O(key_len)    |
| Delete                 | No*           | O(1) avg       | O(n)          | O(key_len)    |
| Stores actual data     | No            | Yes            | Yes           | Yes           |
| Enumerate members      | No            | Yes            | Yes           | Yes           |

*Standard Bloom filter.  Counting variants support deletion at the cost of
4× space.

### When to Use a Bloom Filter

✅ **Use when:**
- You need to test membership in a very large set.
- False positives are acceptable (and you can tolerate the rate).
- Memory is constrained.
- You don't need to enumerate or retrieve the actual elements.
- The set is mostly static (few or no deletions).

❌ **Don't use when:**
- You need zero false positives.
- You need to delete elements frequently (use a Cuckoo filter instead).
- You need to retrieve the actual stored values.
- The set is very small (a hash set is simpler and barely uses more memory).

---

## 11. Summary

```
┌──────────────────────────────────────────────────────────────────┐
│                    BLOOM FILTER CHEAT SHEET                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Structure:  m-bit array + k hash functions                      │
│                                                                  │
│  Insert(x):  Set bits h₁(x), h₂(x), …, hₖ(x) to 1            │
│  Query(x):   Check bits h₁(x), …, hₖ(x)                       │
│              All 1 → "possibly in set"                           │
│              Any 0 → "definitely not in set"                     │
│                                                                  │
│  False positives:  YES  (tunable via m and k)                    │
│  False negatives:  NO   (guaranteed)                             │
│                                                                  │
│  Key formulas:                                                   │
│    FP rate    ≈ (1 - e^(-kn/m))^k                               │
│    Optimal k  = (m/n) · ln 2                                     │
│    Required m = -n · ln(p) / (ln 2)²                             │
│                                                                  │
│  Space:  ~10 bits/element for 1% FP rate                         │
│          ~15 bits/element for 0.1% FP rate                       │
│                                                                  │
│  Time:   O(k) per insert and query                               │
│                                                                  │
│  No deletion (standard) — use counting variant if needed.        │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## References

1. Bloom, B. H. (1970). *"Space/Time Trade-offs in Hash Coding with
   Allowable Errors."*  Communications of the ACM, 13(7), 422–426.
2. Broder, A. & Mitzenmacher, M. (2004). *"Network Applications of Bloom
   Filters: A Survey."*  Internet Mathematics, 1(4), 485–509.
3. Kirsch, A. & Mitzenmacher, M. (2006). *"Less Hashing, Same Performance:
   Building a Better Bloom Filter."*  Proc. 14th ESA, 456–467.
4. Fan, B. et al. (2014). *"Cuckoo Filter: Practically Better Than Bloom."*
   Proc. 10th ACM CoNEXT, 75–88.
5. Graf, T. M. & Lemire, D. (2020). *"Xor Filters: Faster and Smaller
   Than Bloom and Cuckoo Filters."*  ACM Journal of Experimental
   Algorithmics, 25, 1–16.
