# 12 — String Algorithms

## Overview

String algorithms are fundamental to computer science, powering everything from
text editors and search engines to bioinformatics and data compression. This
chapter covers the major paradigms for **pattern matching**, **text indexing**,
and **multi-pattern search**, progressing from brute-force baselines to the
most efficient known techniques.

---

## Table of Contents

1. [Pattern Matching — Brute Force](#1-pattern-matching--brute-force)
2. [KMP Algorithm](#2-kmp-algorithm)
3. [Rabin-Karp Algorithm](#3-rabin-karp-algorithm)
4. [Boyer-Moore Algorithm](#4-boyer-moore-algorithm)
5. [Suffix Arrays](#5-suffix-arrays)
6. [Suffix Trees](#6-suffix-trees)
7. [Tries for Text Indexing](#7-tries-for-text-indexing)
8. [Aho-Corasick for Multi-Pattern Matching](#8-aho-corasick-for-multi-pattern-matching)
9. [Complexity Comparison](#9-complexity-comparison)
10. [References](#10-references)

---

## 1. Pattern Matching — Brute Force

### Problem Statement

Given a **text** `T[0..n-1]` and a **pattern** `P[0..m-1]`, find all
occurrences of `P` in `T`.

### Naive Algorithm

Slide the pattern one position at a time over the text and compare character
by character.

```
BRUTE-FORCE-SEARCH(T, P)
  n ← |T|, m ← |P|
  for s ← 0 to n − m
      j ← 0
      while j < m and T[s + j] = P[j]
          j ← j + 1
      if j = m
          report match at shift s
```

### Complexity

| Case    | Comparisons       |
|---------|-------------------|
| Best    | O(n)              |
| Average | O(n + m) (random) |
| Worst   | O(n · m)          |

**Worst-case example:** `T = "aaaaaaaab"`, `P = "aaaab"` — the inner loop
runs almost to completion at every shift before failing on the last character.

### When to Use Brute Force

- Pattern is very short (m ≤ 4–5).
- One-shot search where setup cost of advanced algorithms is not justified.
- As a correctness baseline for testing more complex implementations.

---

## 2. KMP Algorithm

The **Knuth-Morris-Pratt** algorithm eliminates redundant comparisons by
precomputing a **prefix function** (also called the **failure function**) for
the pattern.

### Core Insight

When a mismatch occurs at `P[j]` after matching `P[0..j-1]`, the prefix
function tells us the length of the longest **proper prefix** of `P[0..j-1]`
that is also a **suffix**. We can shift the pattern forward so the already-
matched suffix aligns with this prefix, without re-scanning text characters.

### Prefix Function (Failure Function)

```
COMPUTE-PREFIX-FUNCTION(P)
  m ← |P|
  π[0] ← 0          // by definition, no proper prefix for length 1
  k ← 0             // length of current matching prefix
  for q ← 1 to m − 1
      while k > 0 and P[k] ≠ P[q]
          k ← π[k − 1]
      if P[k] = P[q]
          k ← k + 1
      π[q] ← k
  return π
```

### Step-by-Step Prefix Function Computation

```
Pattern:  A  B  A  B  A  C  A  B
Index:    0  1  2  3  4  5  6  7

Step 0: q=0  →  π[0] = 0                        (by definition)
Step 1: q=1  →  P[0]='A' ≠ P[1]='B'  → π[1] = 0
Step 2: q=2  →  P[0]='A' = P[2]='A'  → π[2] = 1
Step 3: q=3  →  P[1]='B' = P[3]='B'  → π[3] = 2
Step 4: q=4  →  P[2]='A' = P[4]='A'  → π[4] = 3
Step 5: q=5  →  P[3]='B' ≠ P[5]='C'
                 k ← π[2] = 1
                 P[1]='B' ≠ P[5]='C'
                 k ← π[0] = 0
                 P[0]='A' ≠ P[5]='C'  → π[5] = 0
Step 6: q=6  →  P[0]='A' = P[6]='A'  → π[6] = 1
Step 7: q=7  →  P[1]='B' = P[7]='B'  → π[7] = 2

Result:
  Index:  0  1  2  3  4  5  6  7
  P:      A  B  A  B  A  C  A  B
  π:      0  0  1  2  3  0  1  2
```

### Diagram: KMP Prefix Function Logic

```
Pattern: A B A B A C A B
         ─────────────────
π[4] = 3 means:

  Matched so far: A B A B A
                  ├─────┤       ← prefix  "ABA" (length 3)
                      ├─────┤   ← suffix  "ABA" (length 3)

  On mismatch at index 5, instead of restarting from 0,
  we know "ABA" is already matched. Resume comparing P[3]
  with the current text character.

  Before shift:   ... A B A B A | C ...   (text)
                      A B A B A C A B     (pattern, mismatch at C)

  After shift:    ... A B A B A | C ...   (text)
                          A B A B A C A B (pattern, compare from P[3])
```

### KMP Search

```
KMP-SEARCH(T, P)
  n ← |T|, m ← |P|
  π ← COMPUTE-PREFIX-FUNCTION(P)
  q ← 0                          // characters matched so far
  for i ← 0 to n − 1
      while q > 0 and P[q] ≠ T[i]
          q ← π[q − 1]
      if P[q] = T[i]
          q ← q + 1
      if q = m
          report match at position i − m + 1
          q ← π[q − 1]          // look for next match
```

### Complexity

- **Preprocessing:** O(m)
- **Searching:** O(n)
- **Total:** O(n + m)
- **Space:** O(m) for the prefix function table

---

## 3. Rabin-Karp Algorithm

Rabin-Karp uses a **rolling hash** to quickly filter candidate positions,
only performing character-by-character comparison when the hashes match.

### Rolling Hash

For a window of `m` characters starting at position `s`, define:

$$h(s) = \left(\sum_{i=0}^{m-1} T[s+i] \cdot d^{m-1-i}\right) \mod q$$

where `d` is the alphabet size and `q` is a large prime. The hash of the
next window can be computed in O(1):

$$h(s+1) = \left(d \cdot \bigl(h(s) - T[s] \cdot d^{m-1}\bigr) + T[s+m]\right) \mod q$$

### Algorithm

```
RABIN-KARP(T, P)
  n ← |T|, m ← |P|
  hp ← hash(P[0..m-1])
  ht ← hash(T[0..m-1])
  for s ← 0 to n − m
      if hp = ht
          if T[s..s+m-1] = P[0..m-1]      // verify to avoid spurious hits
              report match at shift s
      if s < n − m
          ht ← rolling_update(ht, T[s], T[s+m])
```

### Complexity

| Case     | Time       | Notes                              |
|----------|------------|------------------------------------|
| Best     | O(n + m)   | Few hash collisions                |
| Average  | O(n + m)   | Good hash function, large prime    |
| Worst    | O(n · m)   | All hash values collide            |

### Strengths

- Simple to implement.
- Naturally extends to **multi-pattern matching** (compute hashes for all
  patterns, store in a set).
- Extends to **2D pattern matching** with row and column hashes.

---

## 4. Boyer-Moore Algorithm

Boyer-Moore is often the **fastest in practice** for single-pattern search on
natural language text. It scans the pattern **right to left** and uses two
heuristics to determine how far to shift.

### 4.1 Bad Character Rule

When a mismatch occurs between `P[j]` and `T[s+j]`, shift the pattern so
that the **rightmost occurrence** of `T[s+j]` in `P` aligns with position
`s+j` in the text.

```
Text:    ... G O O D _ E X A M P L E ...
Pattern:         E X A M P L E
                         ↑ mismatch: T has '_', P has 'P'

Bad character '_' is not in pattern at all →
Shift entire pattern past the mismatch point.

Text:    ... G O O D _ E X A M P L E ...
Pattern:               E X A M P L E
```

### 4.2 Good Suffix Rule

When a mismatch occurs after matching a suffix `P[j+1..m-1]`, shift the
pattern so that:
1. Another occurrence of the matched suffix in `P` aligns, OR
2. A prefix of `P` that matches a suffix of the matched portion aligns.

```
Text:       ... X A B C A B C ...
Pattern:        C A B C A B
                  ↑ mismatch at j=1, good suffix = "BCAB"

Shift so that the occurrence of "AB" (prefix = suffix of good suffix)
aligns:

Text:       ... X A B C A B C ...
Pattern:                C A B C A B
```

### Preprocessing

- **Bad character table:** O(m + |Σ|) — rightmost position of each
  character in the pattern.
- **Good suffix table:** O(m) — for each position, the safe shift using
  suffix matches.

### Complexity

| Case     | Time              | Notes                              |
|----------|-------------------|------------------------------------|
| Best     | O(n / m)          | Large alphabet, short pattern      |
| Average  | O(n / m) to O(n)  | Sub-linear in practice             |
| Worst    | O(n · m)          | Pathological periodic patterns     |
| Worst*   | O(n + m)          | With Galil's optimization          |

---

## 5. Suffix Arrays

A **suffix array** `SA` of a string `S[0..n-1]` is an array of integers
`[0, 1, ..., n-1]` sorted by the lexicographic order of the suffixes they
represent.

### Example

```
String S = "banana$"   ($ is sentinel, lexicographically smallest)

Index  Suffix
─────  ──────────
  0    banana$
  1    anana$
  2    nana$
  3    ana$
  4    na$
  5    a$
  6    $

Sorted suffixes:
SA[0] = 6   →  $
SA[1] = 5   →  a$
SA[2] = 3   →  ana$
SA[3] = 1   →  anana$
SA[4] = 0   →  banana$
SA[5] = 4   →  na$
SA[6] = 2   →  nana$

Suffix Array: [6, 5, 3, 1, 0, 4, 2]
```

### Construction Algorithms

| Algorithm                     | Time            | Space  |
|-------------------------------|-----------------|--------|
| Naive (sort all suffixes)     | O(n² log n)     | O(n)   |
| Prefix-doubling (Karp-Miller) | O(n log² n)     | O(n)   |
| Prefix-doubling + radix sort  | O(n log n)      | O(n)   |
| SA-IS (Nong et al.)           | O(n)            | O(n)   |
| DC3/Skew                      | O(n)            | O(n)   |

### Applications

- **Pattern matching:** Binary search on the suffix array → O(m log n).
  Can be improved to O(m + log n) with an LCP (Longest Common Prefix) array.
- **Longest Repeated Substring:** Maximum value in the LCP array.
- **Longest Common Substring of two strings:** Concatenate with a separator,
  build suffix array and LCP array, find max LCP between suffixes from
  different strings.
- **Counting distinct substrings:** $\frac{n(n+1)}{2} - \sum \text{LCP}[i]$.

### Diagram: Suffix Array with LCP Array

```
SA   Suffix         LCP
──   ──────────     ───
 6   $                —
 5   a$               0
 3   ana$             1
 1   anana$           3
 0   banana$          0
 4   na$              0
 2   nana$            2

LCP[i] = length of longest common prefix between
         SA[i] and SA[i-1] in sorted order.
```

---

## 6. Suffix Trees

A **suffix tree** for a string `S` is a compressed trie of all suffixes of `S`.
Every internal node (except the root) has at least two children, and each edge
is labeled with a non-empty substring of `S`.

### Properties

- Contains exactly `n` leaves (for a string of length `n` with a unique
  sentinel character).
- At most `n - 1` internal nodes (excluding root).
- Can be built in **O(n)** time using **Ukkonen's algorithm**.
- Enables O(m) pattern matching after O(n) preprocessing.

### Ukkonen's Algorithm — Overview

Ukkonen's algorithm builds the suffix tree **online**, processing one
character at a time from left to right. Key ideas:

1. **Implicit suffix tree:** After processing `S[0..i]`, we have the suffix
   tree for all suffixes of `S[0..i]`.

2. **Three extension rules** for adding character `S[i+1]`:
   - **Rule 1 (Extension):** The current suffix ends at a leaf — extend the
     edge label.
   - **Rule 2 (Branch):** The current suffix ends at an internal position
     where the next character is **not** `S[i+1]` — create a new branch
     (internal node + leaf).
   - **Rule 3 (Already present):** The current suffix continues with
     `S[i+1]` — do nothing (character already in tree).

3. **Optimizations:**
   - **Suffix links:** Pointers from one internal node to another, enabling
     O(1) amortized traversal between consecutive extensions.
   - **Rule 3 is a show-stopper:** Once Rule 3 applies, it applies for all
     remaining extensions in the current phase → stop early.
   - **Leaf edge trick:** Leaf edges use a global end pointer, so Rule 1
     extensions are free (just increment the global end).

### Diagram: Suffix Tree for "banana$"

```
                    (root)
                   / | \  \
                  /  |  \  \
                 $  a   b   n
                 |  |   |   |
                [6] |  an  an
                    |  an  a$
                   / \ a$  |
                  /   \|  [2]
                 $    na    \
                 |   / \    na$
                [5] $  na$   |
                    |   |   [4]
                   [3] [1]

Edges carry substrings. Leaves are labeled with suffix start indices.
(Simplified for readability — actual tree uses edge compression.)

Full edge-label representation:

           (root)
          / |   \     \
     "$" /  |"a" \"b"  \"n"
        /   |     \     \
      [6]  (A)   (B)    (C)
           / \     |      \
     "na" /   \    |"ana" |"ana"
         /  "$"\   |  "$" |  "$"
       (D)    [5] [0]    [4]
       / \
 "na$"/   \"$"
     /     \
   [1]     [3]

Nodes: (root), (A), (B), (C), (D) are internal
Leaves: [0]="banana$", [1]="anana$", [2]="nana$",
        [3]="ana$", [4]="na$", [5]="a$", [6]="$"
```

### Suffix Trees vs. Suffix Arrays

| Feature              | Suffix Tree        | Suffix Array       |
|----------------------|--------------------|--------------------|
| Space                | O(n) but ~20n bytes| O(n), ~4n–8n bytes |
| Construction         | O(n) (Ukkonen)     | O(n) (SA-IS)       |
| Pattern search       | O(m)               | O(m log n) or O(m + log n) |
| Implementation       | Complex            | Moderate           |
| Cache friendliness   | Poor               | Good               |

---

## 7. Tries for Text Indexing

A **trie** (from re**trie**val) is a tree where each edge corresponds to a
character and paths from root to nodes spell out prefixes of the stored strings.

### Structure

```
Words: {"apple", "app", "apt", "bat", "bar", "barn"}

                (root)
               /      \
             a/        \b
             /          \
           (·)          (·)
          / \            |
        p/   \          a/
        /     \          |
      (·)     (·)      (·)
      / \      |       / \
    p/   t\    |     t/   r\
    /     \    |     /     \
  (·)    (·)* (·)  (·)*  (·)
   |           |          |
  l/          |          n/
  /           |          /
(·)          (·)       (·)*
 |
e/
/
(·)*

* marks end-of-word nodes
```

### Operations and Complexity

| Operation     | Time    | Notes                     |
|---------------|---------|---------------------------|
| Insert        | O(m)    | m = length of key         |
| Search        | O(m)    | exact match               |
| Prefix search | O(m+k)  | k = number of matches     |
| Delete        | O(m)    |                           |
| Space         | O(N·|Σ|)| N = total chars, Σ = alphabet |

### Compressed Tries (Patricia / Radix Trees)

To reduce space, merge chains of single-child nodes into one edge carrying
a substring label. This is the same idea behind suffix trees.

```
Standard Trie path:  (root) → a → p → p → l → e
Compressed:          (root) → "app" → "le"
```

### Applications

- **Autocomplete / prefix search** in search engines.
- **Spell checkers** with edit-distance extensions.
- **IP routing** (longest prefix match).
- **Genome indexing** (DNA alphabet Σ = {A, C, G, T}).
- **Symbol tables** in compilers.

---

## 8. Aho-Corasick for Multi-Pattern Matching

The **Aho-Corasick** algorithm finds **all occurrences** of **multiple
patterns** in a text simultaneously in a single pass.

### Problem

Given a set of patterns $\{P_1, P_2, \ldots, P_k\}$ with total length `L`
and a text `T` of length `n`, find all pattern occurrences in `T`.

### Construction

1. **Build a trie** from all patterns — the **goto function**.
2. **Compute failure links** (analogous to KMP's prefix function, but on
   a trie) — using BFS from the root.
3. **Compute output links** (dictionary suffix links) — to efficiently
   report all matching patterns at each state.

### Diagram: Aho-Corasick Automaton

```
Patterns: {"he", "she", "his", "hers"}

Goto Trie:
                   (0)  ← root
                  / | \
               h/  s|   \
               /   |     \
             (1)  (3)    ...
             / \    \
           e/  i\   h\
           /    \    \
         (2)*  (6)  (4)
          |     |    \
         r/    s/    e\
         /     /      \
       (8)   (7)*    (5)*
        |
       s/
       /
     (9)*

* = output (pattern ends here)

State 2  → outputs: {"he"}
State 5  → outputs: {"she", "he"}     (he is suffix of she)
State 7  → outputs: {"his"}
State 9  → outputs: {"hers"}

Failure links (selected):
  State 4 ─fail→ State 1    ("sh" fails, fall back to "h")
  State 5 ─fail→ State 2    ("she" fails, fall back to "he")

Dictionary suffix links:
  State 5 ─dict→ State 2    (after matching "she", also report "he")
```

### Search Phase

```
AC-SEARCH(T, automaton)
  state ← root
  for i ← 0 to |T| − 1
      while state ≠ root and goto(state, T[i]) is undefined
          state ← fail(state)
      if goto(state, T[i]) is defined
          state ← goto(state, T[i])
      temp ← state
      while temp ≠ root
          report all patterns stored at temp
          temp ← dict_suffix_link(temp)   // follow output links
```

### Complexity

| Phase          | Time         | Space      |
|----------------|--------------|------------|
| Build trie     | O(L)         | O(L · |Σ|)|
| Failure links  | O(L)         | O(L)       |
| Search         | O(n + z)     | —          |
| **Total**      | **O(L + n + z)** | **O(L · |Σ|)** |

Where `z` is the total number of pattern occurrences reported.

### Applications

- **Intrusion detection systems** (Snort, Suricata) — scanning network
  packets for thousands of malicious signatures.
- **Bioinformatics** — searching DNA for multiple motifs.
- **Content filtering** — keyword detection in text streams.
- **Plagiarism detection** — multi-pattern document scanning.

---

## 9. Complexity Comparison

### Single-Pattern Matching

| Algorithm    | Preprocessing | Search Time | Worst Case    | Space    | Best For                    |
|-------------|---------------|-------------|---------------|----------|-----------------------------|
| Brute Force | —             | O(n · m)    | O(n · m)      | O(1)     | Very short patterns         |
| KMP         | O(m)          | O(n)        | O(n + m)      | O(m)     | Guaranteed linear time      |
| Rabin-Karp  | O(m)          | O(n + m)*   | O(n · m)      | O(1)     | Multi-pattern, 2D matching  |
| Boyer-Moore | O(m + |Σ|)    | O(n / m)**  | O(n + m)†     | O(m+|Σ|) | Large alphabets, long patterns |

\* Average case with good hash function
\** Best case (sub-linear)
† With Galil's rule

### Multi-Pattern Matching

| Algorithm     | Preprocessing | Search Time  | Space       | Notes                      |
|---------------|---------------|--------------|-------------|----------------------------|
| Aho-Corasick  | O(L)          | O(n + z)     | O(L · |Σ|) | Optimal for multi-pattern  |
| Rabin-Karp    | O(L)          | O(n·k) avg   | O(k)        | Simple, hash-based         |

### Text Indexing (Preprocess Text, Query Patterns)

| Structure     | Build Time    | Query Time      | Space       | Notes                      |
|---------------|---------------|-----------------|-------------|----------------------------|
| Suffix Array  | O(n log n)*   | O(m log n)      | O(n)        | Cache-friendly             |
| Suffix Tree   | O(n)          | O(m)            | O(n)        | High constant, pointer-heavy|
| Trie          | O(N)          | O(m)            | O(N · |Σ|) | Best for prefix queries    |

\* O(n) with SA-IS or DC3

### Variables

- `n` = text length
- `m` = pattern length
- `k` = number of patterns
- `L` = total length of all patterns
- `z` = number of matches reported
- `N` = total characters across all stored strings
- `|Σ|` = alphabet size

---

## 10. References

1. Knuth, D.E., Morris, J.H., Pratt, V.R. (1977). *Fast Pattern Matching
   in Strings*. SIAM Journal on Computing.
2. Karp, R.M., Rabin, M.O. (1987). *Efficient Randomized Pattern-Matching
   Algorithms*. IBM Journal of Research and Development.
3. Boyer, R.S., Moore, J.S. (1977). *A Fast String Searching Algorithm*.
   Communications of the ACM.
4. Aho, A.V., Corasick, M.J. (1975). *Efficient String Matching: An Aid to
   Bibliographic Search*. Communications of the ACM.
5. Ukkonen, E. (1995). *On-Line Construction of Suffix Trees*. Algorithmica.
6. Manber, U., Myers, G. (1993). *Suffix Arrays: A New Method for On-Line
   String Searches*. SIAM Journal on Computing.
7. Nong, G., Zhang, S., Chan, W.H. (2009). *Linear Suffix Array Construction
   by Almost Pure Induced-Sorting*. IEEE DCC.
8. Cormen, T.H., Leiserson, C.E., Rivest, R.L., Stein, C. (2009).
   *Introduction to Algorithms*, 3rd edition, Chapter 32.
9. Gusfield, D. (1997). *Algorithms on Strings, Trees, and Sequences*.
   Cambridge University Press.

---

## Examples

| File | Topic |
|------|-------|
| [examples/kmp.py](examples/kmp.py) | KMP pattern matching with prefix function |
| [examples/suffix-array.md](examples/suffix-array.md) | Suffix array construction and applications |
