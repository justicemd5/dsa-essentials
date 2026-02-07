# Suffix Arrays — Construction, Applications, and Analysis

## Table of Contents

1. [What Is a Suffix Array?](#1-what-is-a-suffix-array)
2. [Notation and Definitions](#2-notation-and-definitions)
3. [Naive Construction — O(n² log n)](#3-naive-construction--on²-log-n)
4. [Practical O(n log n) Construction — Prefix Doubling](#4-practical-on-log-n-construction--prefix-doubling)
5. [The LCP Array](#5-the-lcp-array)
6. [Pattern Matching with Suffix Arrays](#6-pattern-matching-with-suffix-arrays)
7. [Finding the Longest Repeated Substring](#7-finding-the-longest-repeated-substring)
8. [Longest Common Substring of Two Strings](#8-longest-common-substring-of-two-strings)
9. [Counting Distinct Substrings](#9-counting-distinct-substrings)
10. [Connection to Suffix Trees](#10-connection-to-suffix-trees)
11. [Summary](#11-summary)

---

## 1. What Is a Suffix Array?

A **suffix array** is a space-efficient alternative to a suffix tree. For a
string `S` of length `n`, the suffix array `SA` is a permutation of indices
`{0, 1, ..., n-1}` such that the suffixes starting at these positions are in
**lexicographic order**.

In other words, `SA[i] = j` means the `i`-th smallest suffix starts at
position `j` in the original string.

### Why Suffix Arrays?

| Property         | Suffix Tree       | Suffix Array       |
|------------------|-------------------|--------------------|
| Space            | ~20n bytes        | ~4n–8n bytes       |
| Cache behavior   | Poor (pointers)   | Excellent (arrays) |
| Implementation   | Complex           | Moderate           |
| Query capability | O(m)              | O(m log n)*        |

\* Improvable to O(m + log n) with LCP array.

Suffix arrays are the **practical choice** for most applications because of
their small memory footprint and cache-friendly structure.

---

## 2. Notation and Definitions

| Symbol    | Meaning                                               |
|-----------|-------------------------------------------------------|
| `S`       | Input string of length `n`                            |
| `S[i..]`  | Suffix of `S` starting at index `i`                   |
| `$`       | Sentinel character, lexicographically smallest (often appended) |
| `SA[i]`   | Starting index of the `i`-th suffix in sorted order   |
| `rank[i]` | Position of suffix `S[i..]` in the sorted order       |
| `LCP[i]`  | Longest Common Prefix between `SA[i-1]` and `SA[i]`  |

**Key relationship:** `SA` and `rank` are inverses:
```
rank[SA[i]] = i
SA[rank[i]] = i
```

---

## 3. Naive Construction — O(n² log n)

### Idea

Generate all `n` suffixes, then sort them lexicographically.

### Algorithm

```
NAIVE-SUFFIX-ARRAY(S):
    n ← |S|
    suffixes ← [(S[i..], i) for i in 0..n-1]
    sort suffixes lexicographically by their string component
    SA ← [index for (_, index) in sorted suffixes]
    return SA
```

### Complexity Analysis

- There are `n` suffixes.
- Sorting requires O(n log n) comparisons.
- Each comparison takes O(n) in the worst case (comparing two suffixes
  character by character).
- **Total: O(n² log n).**

### Full Worked Example: S = "banana$"

**Step 1:** List all suffixes.

```
Index   Suffix
─────   ──────────
  0     banana$
  1     anana$
  2     nana$
  3     ana$
  4     na$
  5     a$
  6     $
```

**Step 2:** Sort them lexicographically.

```
Sorting comparisons (some shown):

  "$"      vs "a$"      →  "$" < "a$"       ($ < a)
  "a$"     vs "ana$"    →  "a$" < "ana$"    (a=a, then $ < n)
  "ana$"   vs "anana$"  →  "ana$" < "anana$" (a=a, n=n, a=a, then $ < n)
  "anana$" vs "banana$" →  "anana$" < "banana$" (a < b)
  "banana$"vs "na$"     →  "banana$" < "na$" (b < n)
  "na$"    vs "nana$"   →  "na$" < "nana$"  (n=n, a=a, then $ < n)
```

**Step 3:** Build the suffix array.

```
Rank  SA[i]  Suffix
────  ─────  ──────────
  0     6    $
  1     5    a$
  2     3    ana$
  3     1    anana$
  4     0    banana$
  5     4    na$
  6     2    nana$

Suffix Array SA = [6, 5, 3, 1, 0, 4, 2]
```

### Visual Representation

```
Original string: b a n a n a $
Index:           0 1 2 3 4 5 6

After sorting suffixes:

SA index  Start pos   Suffix
────────  ─────────   ──────────────
   0         6        $
   1         5        a  $
   2         3        a  n  a  $
   3         1        a  n  a  n  a  $
   4         0        b  a  n  a  n  a  $
   5         4        n  a  $
   6         2        n  a  n  a  $
                      ↑
                      Sorted by this column first,
                      then by second column, etc.
```

---

## 4. Practical O(n log n) Construction — Prefix Doubling

### Core Idea

Instead of comparing entire suffixes (which costs O(n) per comparison), we
compare suffixes by **progressively longer prefixes**, doubling the prefix
length at each step.

**Key insight:** If we know the relative order of all length-`k` substrings,
we can determine the order of all length-`2k` substrings by treating each
`2k`-substring as a pair of two `k`-substrings (whose relative orders we
already know).

### Algorithm: Karp-Miller-Rosenberg Prefix Doubling

```
PREFIX-DOUBLING-SA(S):
    n ← |S|

    // Phase 0: Rank by single characters
    rank[i] ← ord(S[i]) for all i

    k ← 1
    while k < n:
        // For each suffix i, form the pair (rank[i], rank[i+k])
        // where rank[i+k] = -1 if i+k ≥ n
        // Sort suffixes by these pairs
        // Assign new ranks based on sorted order

        Sort indices 0..n-1 by key (rank[i], rank[i+k])
        Compute new_rank based on sorted pairs:
            new_rank[sorted[0]] ← 0
            for j ← 1 to n-1:
                if pair[sorted[j]] ≠ pair[sorted[j-1]]:
                    new_rank[sorted[j]] ← new_rank[sorted[j-1]] + 1
                else:
                    new_rank[sorted[j]] ← new_rank[sorted[j-1]]
        rank ← new_rank

        // If all ranks are unique, sorting is complete
        if max(rank) = n - 1:
            break

        k ← k * 2

    // Build SA from final ranks
    SA[rank[i]] ← i for all i
    return SA
```

### Worked Example: S = "abaab$"

```
n = 6, S = a b a a b $
Index:     0 1 2 3 4 5

═══════════════════════════════════════════
Phase 0: k = 1 (rank by single characters)
═══════════════════════════════════════════

Characters:  a  b  a  a  b  $
Rank:       [1, 2, 1, 1, 2, 0]

  ($ < a < b, so $ → 0, a → 1, b → 2)

═══════════════════════════════════════════
Phase 1: k = 2 (rank by first 2 characters)
═══════════════════════════════════════════

Form pairs (rank[i], rank[i+1]):
  i=0: (rank[0], rank[1]) = (1, 2)   →  "ab"
  i=1: (rank[1], rank[2]) = (2, 1)   →  "ba"
  i=2: (rank[2], rank[3]) = (1, 1)   →  "aa"
  i=3: (rank[3], rank[4]) = (1, 2)   →  "ab"
  i=4: (rank[4], rank[5]) = (2, 0)   →  "b$"
  i=5: (rank[5],  -∞    ) = (0, -1)  →  "$"

Sort by pairs:
  i=5: (0, -1)  "$"     →  rank 0
  i=2: (1, 1)   "aa"    →  rank 1
  i=0: (1, 2)   "ab"    →  rank 2
  i=3: (1, 2)   "ab"    →  rank 2  (same pair!)
  i=4: (2, 0)   "b$"    →  rank 3
  i=1: (2, 1)   "ba"    →  rank 4

New rank: [2, 4, 1, 2, 3, 0]

Not all unique (rank[0] = rank[3] = 2), so continue.

═══════════════════════════════════════════
Phase 2: k = 4 (rank by first 4 characters)
═══════════════════════════════════════════

Form pairs (rank[i], rank[i+2]):
  i=0: (rank[0], rank[2]) = (2, 1)   →  "abaa"
  i=1: (rank[1], rank[3]) = (4, 2)   →  "baab"
  i=2: (rank[2], rank[4]) = (1, 3)   →  "aab$"
  i=3: (rank[3], rank[5]) = (2, 0)   →  "ab$"
  i=4: (rank[4],  -∞    ) = (3, -1)  →  "b$"
  i=5: (rank[5],  -∞    ) = (0, -1)  →  "$"

Sort by pairs:
  i=5: (0, -1)  →  rank 0
  i=2: (1, 3)   →  rank 1
  i=0: (2, 1)   →  rank 2
  i=3: (2, 0)   →  rank 3
  i=4: (3, -1)  →  rank 4
  i=1: (4, 2)   →  rank 5

New rank: [2, 5, 1, 3, 4, 0]

All ranks unique → DONE!

═══════════════════════════════════════════
Final Result
═══════════════════════════════════════════

SA = [5, 2, 0, 3, 4, 1]

Verification (sorted suffixes):
  SA[0]=5:  $
  SA[1]=2:  aab$
  SA[2]=0:  abaab$
  SA[3]=3:  ab$
  SA[4]=4:  b$
  SA[5]=1:  baab$   ✓ Lexicographic order confirmed.
```

### Complexity

- **Number of phases:** O(log n) — we double `k` each time.
- **Work per phase:** O(n log n) for comparison-based sort, or O(n) with
  radix sort.
- **Total:** O(n log² n) with comparison sort, **O(n log n)** with radix sort.
- **Space:** O(n).

### Optimization: Radix Sort

Since the pairs are integers in range `[0, n)`, we can use **two-pass radix
sort** (sort by second component, then stably by first) to achieve O(n) per
phase, bringing the total to **O(n log n)**.

---

## 5. The LCP Array

The **Longest Common Prefix (LCP) array** stores the length of the longest
common prefix between consecutive suffixes in the sorted suffix array.

```
LCP[i] = length of longest common prefix of
          suffix SA[i-1] and suffix SA[i]

LCP[0] is undefined (often set to 0 or -1).
```

### Example: S = "banana$"

```
SA   Suffix         LCP
──   ──────────     ───
 6   $               —
 5   a$              0     ($ vs a$: no common prefix)
 3   ana$            1     (a$ vs ana$: "a")
 1   anana$          3     (ana$ vs anana$: "ana")
 0   banana$         0     (anana$ vs banana$: none)
 4   na$             0     (banana$ vs na$: none)
 2   nana$           2     (na$ vs nana$: "na")
```

### Kasai's Algorithm — Build LCP in O(n)

**Key insight:** If `LCP(rank[i]) = h`, then `LCP(rank[i+1]) ≥ h - 1`.

In other words, when we move from suffix `S[i..]` to suffix `S[i+1..]`
(removing the first character), the LCP with its neighbor in the sorted
order decreases by at most 1.

```
KASAI-LCP(S, SA):
    n ← |S|
    rank[SA[i]] ← i for all i      // inverse of SA
    LCP ← array of size n
    h ← 0                           // current LCP value
    for i ← 0 to n-1:
        if rank[i] > 0:
            j ← SA[rank[i] - 1]     // previous suffix in sorted order
            while i+h < n and j+h < n and S[i+h] = S[j+h]:
                h ← h + 1
            LCP[rank[i]] ← h
            if h > 0:
                h ← h - 1           // key: LCP decreases by at most 1
        else:
            LCP[0] ← 0
            h ← 0
    return LCP
```

**Time: O(n)** — although there is a nested loop, `h` is incremented at most
`n` times total across all iterations, and decremented at most `n` times.

---

## 6. Pattern Matching with Suffix Arrays

### Approach: Binary Search

Since the suffix array stores suffixes in sorted order, we can find all
occurrences of a pattern `P` of length `m` using **binary search**.

```
SA-SEARCH(SA, S, P):
    lo ← 0, hi ← n - 1
    // Find leftmost match
    while lo < hi:
        mid ← (lo + hi) / 2
        if S[SA[mid]..SA[mid]+m-1] < P:
            lo ← mid + 1
        else:
            hi ← mid
    left ← lo

    hi ← n - 1
    // Find rightmost match
    while lo < hi:
        mid ← (lo + hi + 1) / 2
        if S[SA[mid]..SA[mid]+m-1] > P:
            hi ← mid - 1
        else:
            lo ← mid
    right ← hi

    if S[SA[left]..SA[left]+m-1] = P:
        return SA[left..right]      // all match positions
    else:
        return empty
```

### Example: Search for "an" in "banana$"

```
SA = [6, 5, 3, 1, 0, 4, 2]

Sorted suffixes:
  SA[0]=6:  $
  SA[1]=5:  a$
  SA[2]=3:  ana$        ← starts with "an" ✓
  SA[3]=1:  anana$      ← starts with "an" ✓
  SA[4]=0:  banana$
  SA[5]=4:  na$
  SA[6]=2:  nana$

Binary search:
  1st search (find left boundary):
     lo=0, hi=6, mid=3 → "anana$" ≥ "an" → hi=3
     lo=0, hi=3, mid=1 → "a$" < "an" → lo=2
     lo=2, hi=3, mid=2 → "ana$" ≥ "an" → hi=2
     left = 2

  2nd search (find right boundary):
     lo=2, hi=6, mid=4 → "banana$" > "an" → hi=3
     lo=2, hi=3, mid=3 → "anana$" starts with "an" → lo=3
     right = 3

Matches: SA[2]=3, SA[3]=1  →  "an" found at positions 1 and 3.
```

### Complexity

- **Each binary search step:** O(m) for string comparison.
- **Number of steps:** O(log n).
- **Total: O(m log n).**

### Improving to O(m + log n)

Using the **LCP array** and **LCP information between the query and the
boundary of the search range** (Manber & Myers' technique), we can avoid
redundant character comparisons during binary search, achieving
**O(m + log n)** query time.

The idea: maintain the LCP of the pattern with the left and right boundaries
of the binary search. At each step, start comparing from the minimum of these
two LCP values rather than from position 0.

---

## 7. Finding the Longest Repeated Substring

A **repeated substring** is any substring that occurs at least twice in `S`.

### Algorithm

The longest repeated substring corresponds to the **maximum value in the LCP
array**, because:

- Two suffixes with a long common prefix share a long substring.
- Adjacent suffixes in the sorted order have the longest common prefixes
  captured by the LCP array.
- The maximum LCP value identifies the longest such shared prefix.

### Example: S = "banana$"

```
LCP array: [—, 0, 1, 3, 0, 0, 2]

Maximum LCP = 3, occurring between SA[2]=3 ("ana$") and SA[3]=1 ("anana$")

Longest Repeated Substring: "ana" (length 3)

Verification:
  "ana" occurs at positions 1 and 3 in "banana$".  ✓
```

### Visual Proof

```
String: b a n a n a $
        0 1 2 3 4 5 6

Position 1: a n a n a $
             ─────
             "ana"

Position 3: a n a $
             ─────
             "ana"

Both share the substring "ana" of length 3.
No longer repeated substring exists.
```

### Complexity

- Build suffix array: O(n log n)
- Build LCP array: O(n)
- Find maximum: O(n)
- **Total: O(n log n)**, dominated by suffix array construction.

---

## 8. Longest Common Substring of Two Strings

### Problem

Given two strings `A` and `B`, find the longest substring that appears in both.

### Algorithm

1. Concatenate: `S = A + '#' + B + '$'` where `#` and `$` are distinct
   sentinel characters not in `A` or `B`, and `$` < `#` < any alphabet char.
2. Build the suffix array and LCP array for `S`.
3. Scan the LCP array. For each pair of adjacent suffixes in sorted order,
   if one starts in `A` (index < |A|) and the other starts in `B`
   (index > |A|), consider the LCP value.
4. The maximum such LCP value is the length of the longest common substring.

### Example: A = "abcx", B = "abcy"

```
S = "abcx#abcy$"
n = 10

Indices:  0 1 2 3 4 5 6 7 8 9
String:   a b c x # a b c y $

Suffixes sorted:
  SA  Suffix           Source   LCP
  ──  ───────────────  ──────   ───
   9  $                B         —
   4  #abcy$           —         0
   5  abcy$            B         0
   0  abcx#abcy$       A         3   ← A suffix, preceded by B suffix
   6  bcy$             B         0
   1  bcx#abcy$        A         2   ← A suffix, preceded by B suffix
   7  cy$              B         0
   2  cx#abcy$         A         1   ← A suffix, preceded by B suffix
   3  x#abcy$          A         0
   8  y$               B         0

Maximum LCP between adjacent suffixes from different strings:
  LCP=3 between "abcy$" (B, pos 5) and "abcx#abcy$" (A, pos 0)

Longest Common Substring: "abc" (length 3)  ✓
```

### Complexity

- Concatenation: O(|A| + |B|)
- SA + LCP construction: O((|A| + |B|) log(|A| + |B|))
- Linear scan: O(|A| + |B|)
- **Total: O(n log n)** where `n = |A| + |B| + 2`

---

## 9. Counting Distinct Substrings

### Problem

Count the number of distinct (non-empty) substrings of string `S` of length `n`.

### Approach

Every substring of `S` is a prefix of some suffix of `S`. The total number of
substrings (including duplicates) starting from suffix `SA[i]` is:

```
n - SA[i]   (all prefixes of the suffix starting at SA[i])
```

The LCP array tells us how many of these are **duplicates** of prefixes
already counted in the previous suffix `SA[i-1]`:

```
Duplicates from SA[i] = LCP[i]
```

### Formula

$$\text{Distinct substrings} = \sum_{i=0}^{n-1} (n - SA[i]) - \sum_{i=1}^{n-1} LCP[i]$$

Which simplifies to:

$$\text{Distinct substrings} = \frac{n(n+1)}{2} - \sum_{i=1}^{n-1} LCP[i]$$

(The first sum equals `n + (n-1) + ... + 1 = n(n+1)/2` since SA is a
permutation.)

### Example: S = "banana" (no sentinel)

```
n = 6

SA = [5, 3, 1, 0, 4, 2]

SA   Suffix     LCP   New substrings (prefixes not shared with predecessor)
──   ──────     ───   ──────────────────────────────────────────────────────
 5   a           —    "a"                                          → 1 new
 3   ana         1    "an", "ana"             ("a" already counted)→ 2 new
 1   anana       3    "anan", "anana"   ("a","an","ana" counted)   → 2 new
 0   banana      0    "b","ba","ban","bana","banan","banana"       → 6 new
 4   na          0    "n", "na"                                    → 2 new
 2   nana        2    "nan", "nana"       ("n","na" counted)       → 2 new

Total distinct substrings = 1 + 2 + 2 + 6 + 2 + 2 = 15

Verification with formula:
  n(n+1)/2 = 6·7/2 = 21
  Sum of LCP = 0 + 1 + 3 + 0 + 0 + 2 = 6
  Distinct = 21 - 6 = 15  ✓

Enumeration of all 15 distinct substrings:
  Length 1: a, b, n                            (3)
  Length 2: an, ba, na                         (3)
  Length 3: ana, ban, nan                      (3)
  Length 4: anan, bana, nana                   (3)
  Length 5: anana, banan                       (2)
  Length 6: banana                             (1)
  Total: 3+3+3+3+2+1 = 15  ✓
```

---

## 10. Connection to Suffix Trees

Suffix arrays and suffix trees are **closely related** data structures.
Either can be converted to the other in linear time.

### From Suffix Array + LCP to Suffix Tree

The suffix array gives the **leaf order** (left-to-right traversal of leaves
in the suffix tree). The LCP array encodes the **tree structure**:

```
Suffix Tree (conceptual) for "banana$":

The internal nodes correspond to "ranges" in the suffix array
where adjacent LCP values define branching.

SA:  [6,   5,   3,   1,   0,   4,   2  ]
LCP: [—,   0,   1,   3,   0,   0,   2  ]

LCP = 0 between SA[1] and SA[4]: these are "breaks" where the
tree branches near the root.

LCP = 3 between SA[2] and SA[3]: deep shared prefix "ana"
corresponds to an internal node labeled "ana".

LCP = 2 between SA[5] and SA[6]: shared prefix "na"
corresponds to an internal node labeled "na".
```

### From Suffix Tree to Suffix Array

Simply perform a **depth-first traversal** of the suffix tree, visiting
children in lexicographic order. The leaf labels encountered in order form the
suffix array.

### Equivalence Diagram

```
            Suffix Tree
           /            \
    DFS traversal    Construct from
    (left to right)  SA + LCP (O(n))
         ↓                ↑
       Suffix Array + LCP Array

Both data structures encode the SAME information.
The suffix array + LCP array is the "linearized" version
of the suffix tree.
```

### When to Use Which?

| Use Case                        | Preferred Structure   | Reason                     |
|---------------------------------|-----------------------|----------------------------|
| Pattern matching (one-time)     | Suffix Array          | Less memory, simpler       |
| Pattern matching (many queries) | Suffix Tree           | O(m) per query             |
| Longest repeated substring      | SA + LCP              | Simple max scan            |
| Substring counting              | SA + LCP              | Formula-based              |
| Online construction             | Suffix Tree (Ukkonen) | Processes char by char     |
| Memory-constrained              | Suffix Array          | 4-5x less memory           |
| Bioinformatics (large genomes)  | SA (possibly enhanced)| Genome-scale = GB of data  |

---

## 11. Summary

### Key Takeaways

1. **Suffix arrays** sort all suffixes of a string and store them as an array
   of starting indices — a compact, cache-friendly index over all substrings.

2. **Naive construction** generates and sorts all suffixes in O(n² log n).
   **Prefix doubling** reduces this to O(n log n) by cleverly reusing
   comparisons from shorter prefixes. Linear-time algorithms (SA-IS, DC3)
   exist for O(n) construction.

3. The **LCP array** complements the suffix array by recording shared prefix
   lengths between adjacent sorted suffixes. It can be built in O(n) using
   **Kasai's algorithm** and is essential for most applications.

4. **Pattern matching** with a suffix array uses binary search in
   O(m log n) time, improvable to O(m + log n) with LCP augmentation.

5. **Applications** include:
   - Longest repeated substring → max(LCP)
   - Longest common substring of two strings → concatenate + SA + LCP
   - Counting distinct substrings → n(n+1)/2 − Σ LCP

6. Suffix arrays and suffix trees are **informationally equivalent** — each
   can be converted to the other in O(n) time. Suffix arrays are preferred
   in practice for their lower memory usage and better cache performance.

### Complexity Summary

| Operation                    | Time           | Space  |
|------------------------------|----------------|--------|
| SA construction (naive)      | O(n² log n)    | O(n)   |
| SA construction (prefix dbl) | O(n log n)     | O(n)   |
| SA construction (SA-IS/DC3)  | O(n)           | O(n)   |
| LCP array (Kasai)            | O(n)           | O(n)   |
| Pattern search               | O(m log n)     | O(1)   |
| Pattern search (with LCP)    | O(m + log n)   | O(1)   |
| Longest repeated substring   | O(n log n)*    | O(n)   |
| Longest common substring     | O(n log n)*    | O(n)   |
| Count distinct substrings    | O(n log n)*    | O(n)   |

\* Dominated by suffix array construction; the query itself is O(n).
