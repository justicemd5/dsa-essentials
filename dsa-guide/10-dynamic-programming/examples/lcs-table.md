# Longest Common Subsequence (LCS) — Detailed Walkthrough

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Subsequence vs Substring](#2-subsequence-vs-substring)
3. [Recurrence Relation](#3-recurrence-relation)
4. [DP Table Construction — Step by Step](#4-dp-table-construction--step-by-step)
5. [Backtracking to Recover the LCS](#5-backtracking-to-recover-the-lcs)
6. [Time and Space Complexity](#6-time-and-space-complexity)
7. [Space Optimization](#7-space-optimization)
8. [Variants](#8-variants)
   - 8.1 [Longest Common Substring](#81-longest-common-substring)
   - 8.2 [Connection to Edit Distance](#82-connection-to-edit-distance)
   - 8.3 [LCS of Three Strings](#83-lcs-of-three-strings)
   - 8.4 [Shortest Common Supersequence](#84-shortest-common-supersequence)

---

## 1. Problem Statement

Given two strings (or sequences):

```
X = "ABCBDAB"   (length m = 7)
Y = "BDCAB"     (length n = 5)
```

Find the **longest common subsequence** — the longest sequence of characters
that appears in both X and Y **in the same relative order**, but not
necessarily contiguously.

**Answer: LCS = "BCAB" (length 4)**

Other valid LCS of length 4: "BDAB"

---

## 2. Subsequence vs Substring

```
String:      A B C B D A B

Subsequence: A . C . D . B  →  "ACDB"  (chars in order, gaps OK)
Substring:   . B C B . . .  →  "BCB"   (contiguous, no gaps)
```

- **Subsequence**: characters appear in the same order, but may be separated
  by other characters.
- **Substring**: characters must be contiguous.

Every substring is a subsequence, but not every subsequence is a substring.

---

## 3. Recurrence Relation

Define:

```
dp[i][j] = length of LCS of X[0..i-1] and Y[0..j-1]
```

That is, `dp[i][j]` considers the first `i` characters of X and the first
`j` characters of Y.

### Base Cases

```
dp[0][j] = 0   for all j   (empty X → LCS length 0)
dp[i][0] = 0   for all i   (empty Y → LCS length 0)
```

### Recursive Case

```
If X[i-1] == Y[j-1]:
    dp[i][j] = dp[i-1][j-1] + 1          ← characters match: extend LCS

If X[i-1] != Y[j-1]:
    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
                    ↑              ↑
                    skip X[i-1]    skip Y[j-1]
```

### State Transition Diagram

```
              dp[i-1][j-1] ────→ dp[i-1][j]
                   │    ╲              │
                   │     ╲  match      │ skip X[i-1]
                   │      ↘            ↓
              dp[i][j-1]  ────→  dp[i][j]
                skip Y[j-1]
```

When characters match, we take the **diagonal** value + 1.
When they don't match, we take the **max** of top and left.

---

## 4. DP Table Construction — Step by Step

### Strings

```
X = "ABCBDAB"   (indices 1–7)
Y = "BDCAB"     (indices 1–5)
```

### Step 0: Initialize the table with base cases (row 0 and column 0 = 0)

```
          ""    B    D    C    A    B
    j →    0    1    2    3    4    5
  ┌────┬────┬────┬────┬────┬────┬────┐
  │i\j │  0 │  1 │  2 │  3 │  4 │  5 │
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 0  │  0 │  0 │  0 │  0 │  0 │  0 │   ← ""
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 1  │  0 │    │    │    │    │    │   ← A
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 2  │  0 │    │    │    │    │    │   ← B
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 3  │  0 │    │    │    │    │    │   ← C
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 4  │  0 │    │    │    │    │    │   ← B
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 5  │  0 │    │    │    │    │    │   ← D
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 6  │  0 │    │    │    │    │    │   ← A
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 7  │  0 │    │    │    │    │    │   ← B
  └────┴────┴────┴────┴────┴────┴────┘
```

### Step 1: Fill row i = 1 (X[0] = 'A')

```
  j=1: X[0]='A', Y[0]='B' → mismatch → max(dp[0][1], dp[1][0]) = max(0,0) = 0
  j=2: X[0]='A', Y[1]='D' → mismatch → max(dp[0][2], dp[1][1]) = max(0,0) = 0
  j=3: X[0]='A', Y[2]='C' → mismatch → max(dp[0][3], dp[1][2]) = max(0,0) = 0
  j=4: X[0]='A', Y[3]='A' → MATCH!   → dp[0][3] + 1 = 0 + 1 = 1
  j=5: X[0]='A', Y[4]='B' → mismatch → max(dp[0][5], dp[1][4]) = max(0,1) = 1
```

```
  │ 1  │  0 │  0 │  0 │  0 │  1 │  1 │   ← A
```

### Step 2: Fill row i = 2 (X[1] = 'B')

```
  j=1: X[1]='B', Y[0]='B' → MATCH!   → dp[1][0] + 1 = 0 + 1 = 1
  j=2: X[1]='B', Y[1]='D' → mismatch → max(dp[1][2], dp[2][1]) = max(0,1) = 1
  j=3: X[1]='B', Y[2]='C' → mismatch → max(dp[1][3], dp[2][2]) = max(0,1) = 1
  j=4: X[1]='B', Y[3]='A' → mismatch → max(dp[1][4], dp[2][3]) = max(1,1) = 1
  j=5: X[1]='B', Y[4]='B' → MATCH!   → dp[1][4] + 1 = 1 + 1 = 2
```

```
  │ 2  │  0 │  1 │  1 │  1 │  1 │  2 │   ← B
```

### Step 3: Fill row i = 3 (X[2] = 'C')

```
  j=1: X[2]='C', Y[0]='B' → mismatch → max(dp[2][1], dp[3][0]) = max(1,0) = 1
  j=2: X[2]='C', Y[1]='D' → mismatch → max(dp[2][2], dp[3][1]) = max(1,1) = 1
  j=3: X[2]='C', Y[2]='C' → MATCH!   → dp[2][2] + 1 = 1 + 1 = 2
  j=4: X[2]='C', Y[3]='A' → mismatch → max(dp[2][4], dp[3][3]) = max(1,2) = 2
  j=5: X[2]='C', Y[4]='B' → mismatch → max(dp[2][5], dp[3][4]) = max(2,2) = 2
```

```
  │ 3  │  0 │  1 │  1 │  2 │  2 │  2 │   ← C
```

### Step 4: Fill row i = 4 (X[3] = 'B')

```
  j=1: X[3]='B', Y[0]='B' → MATCH!   → dp[3][0] + 1 = 0 + 1 = 1
  j=2: X[3]='B', Y[1]='D' → mismatch → max(dp[3][2], dp[4][1]) = max(1,1) = 1
  j=3: X[3]='B', Y[2]='C' → mismatch → max(dp[3][3], dp[4][2]) = max(2,1) = 2
  j=4: X[3]='B', Y[3]='A' → mismatch → max(dp[3][4], dp[4][3]) = max(2,2) = 2
  j=5: X[3]='B', Y[4]='B' → MATCH!   → dp[3][4] + 1 = 2 + 1 = 3
```

```
  │ 4  │  0 │  1 │  1 │  2 │  2 │  3 │   ← B
```

### Step 5: Fill row i = 5 (X[4] = 'D')

```
  j=1: X[4]='D', Y[0]='B' → mismatch → max(dp[4][1], dp[5][0]) = max(1,0) = 1
  j=2: X[4]='D', Y[1]='D' → MATCH!   → dp[4][1] + 1 = 1 + 1 = 2
  j=3: X[4]='D', Y[2]='C' → mismatch → max(dp[4][3], dp[5][2]) = max(2,2) = 2
  j=4: X[4]='D', Y[3]='A' → mismatch → max(dp[4][4], dp[5][3]) = max(2,2) = 2
  j=5: X[4]='D', Y[4]='B' → mismatch → max(dp[4][5], dp[5][4]) = max(3,2) = 3
```

```
  │ 5  │  0 │  1 │  2 │  2 │  2 │  3 │   ← D
```

### Step 6: Fill row i = 6 (X[5] = 'A')

```
  j=1: X[5]='A', Y[0]='B' → mismatch → max(dp[5][1], dp[6][0]) = max(1,0) = 1
  j=2: X[5]='A', Y[1]='D' → mismatch → max(dp[5][2], dp[6][1]) = max(2,1) = 2
  j=3: X[5]='A', Y[2]='C' → mismatch → max(dp[5][3], dp[6][2]) = max(2,2) = 2
  j=4: X[5]='A', Y[3]='A' → MATCH!   → dp[5][3] + 1 = 2 + 1 = 3
  j=5: X[5]='A', Y[4]='B' → mismatch → max(dp[5][5], dp[6][4]) = max(3,3) = 3
```

```
  │ 6  │  0 │  1 │  2 │  2 │  3 │  3 │   ← A
```

### Step 7: Fill row i = 7 (X[6] = 'B')

```
  j=1: X[6]='B', Y[0]='B' → MATCH!   → dp[6][0] + 1 = 0 + 1 = 1
  j=2: X[6]='B', Y[1]='D' → mismatch → max(dp[6][2], dp[7][1]) = max(2,1) = 2
  j=3: X[6]='B', Y[2]='C' → mismatch → max(dp[6][3], dp[7][2]) = max(2,2) = 2
  j=4: X[6]='B', Y[3]='A' → mismatch → max(dp[6][4], dp[7][3]) = max(3,2) = 3
  j=5: X[6]='B', Y[4]='B' → MATCH!   → dp[6][4] + 1 = 3 + 1 = 4
```

```
  │ 7  │  0 │  1 │  2 │  2 │  3 │  4 │   ← B
```

### Complete Table

```
          ""    B    D    C    A    B
    j →    0    1    2    3    4    5
  ┌────┬────┬────┬────┬────┬────┬────┐
  │i\j │  0 │  1 │  2 │  3 │  4 │  5 │
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 0  │  0 │  0 │  0 │  0 │  0 │  0 │   ""
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 1  │  0 │  0 │  0 │  0 │  1 │  1 │   A
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 2  │  0 │  1 │  1 │  1 │  1 │  2 │   B
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 3  │  0 │  1 │  1 │  2 │  2 │  2 │   C
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 4  │  0 │  1 │  1 │  2 │  2 │  3 │   B
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 5  │  0 │  1 │  2 │  2 │  2 │  3 │   D
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 6  │  0 │  1 │  2 │  2 │  3 │  3 │   A
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 7  │  0 │  1 │  2 │  2 │  3 │  4 │   B
  └────┴────┴────┴────┴────┴────┴────┘
                                   ↑
                          LCS length = dp[7][5] = 4
```

---

## 5. Backtracking to Recover the LCS

The DP table gives us the **length** of the LCS. To recover the actual
subsequence, we backtrack from `dp[m][n]`:

### Algorithm

```
i = m, j = n
lcs = ""

while i > 0 and j > 0:
    if X[i-1] == Y[j-1]:
        lcs = X[i-1] + lcs      ← this character is in the LCS
        i -= 1
        j -= 1                   ← move diagonally
    elif dp[i-1][j] >= dp[i][j-1]:
        i -= 1                   ← move up
    else:
        j -= 1                   ← move left
```

### Trace on Our Example

```
Start: i=7, j=5

  (i=7,j=5): X[6]='B' == Y[4]='B' → MATCH → lcs="B", move to (6,4)
  (i=6,j=4): X[5]='A' == Y[3]='A' → MATCH → lcs="AB", move to (5,3)
  (i=5,j=3): X[4]='D' != Y[2]='C'
             dp[4][3]=2, dp[5][2]=2 → dp[4][3] >= dp[5][2] → move UP to (4,3)
  (i=4,j=3): X[3]='B' != Y[2]='C'
             dp[3][3]=2, dp[4][2]=1 → dp[3][3] >= dp[4][2] → move UP to (3,3)
  (i=3,j=3): X[2]='C' == Y[2]='C' → MATCH → lcs="CAB", move to (2,2)
  (i=2,j=2): X[1]='B' != Y[1]='D'
             dp[1][2]=0, dp[2][1]=1 → dp[2][1] > dp[1][2] → move LEFT to (2,1)
  (i=2,j=1): X[1]='B' == Y[0]='B' → MATCH → lcs="BCAB", move to (1,0)
  (i=1,j=0): j=0 → STOP
```

### Path Through the Table

```
          ""    B    D    C    A    B
  ┌────┬────┬────┬────┬────┬────┬────┐
  │    │  0 │  1 │  2 │  3 │  4 │  5 │
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 0  │  0 │  0 │  0 │  0 │  0 │  0 │
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 1  │  0 │  0 │  0 │  0 │  1 │  1 │
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 2  │  0 │ [1]│  1 │  1 │  1 │  2 │  ← 'B' matched at (2,1)
  ├────┼────┼────┼────┼────┼────┼────┤   ↑ went LEFT from (2,2)
  │ 3  │  0 │  1 │  1 │ [2]│  2 │  2 │  ← 'C' matched at (3,3)
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 4  │  0 │  1 │  1 │  2▲│  2 │  3 │  ← went UP from (4,3)
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 5  │  0 │  1 │  2 │  2▲│  2 │  3 │  ← went UP from (5,3)
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 6  │  0 │  1 │  2 │  2 │ [3]│  3 │  ← 'A' matched at (6,4)
  ├────┼────┼────┼────┼────┼────┼────┤
  │ 7  │  0 │  1 │  2 │  2 │  3 │ [4]│  ← 'B' matched at (7,5) START
  └────┴────┴────┴────┴────┴────┴────┘

  Path: (7,5) →↖ (6,4) →↖ (5,3) →↑ (4,3) →↑ (3,3) →↖ (2,2) →← (2,1) →↖ (1,0) STOP

  Diagonal moves [↖] at match positions → LCS = "BCAB"
```

**Legend:**
- `[n]` = diagonal move (character matched, included in LCS)
- `▲` = upward move (skip character from X)
- `←` = leftward move (skip character from Y)

---

## 6. Time and Space Complexity

| Aspect        | Complexity         | Notes                                |
|---------------|--------------------|--------------------------------------|
| Time          | **O(m × n)**       | Fill every cell once                 |
| Space (basic) | **O(m × n)**       | Full 2D table                        |
| Space (opt.)  | **O(min(m, n))**   | Two-row or single-row technique      |
| Backtracking  | **O(m + n)**       | Walk from corner to edge             |

Where m = |X| and n = |Y|.

**Note:** The LCS problem is known to have no truly sub-quadratic algorithm
in the general case (assuming SETH — the Strong Exponential Time Hypothesis).

---

## 7. Space Optimization

### Two-Row Technique

Since each row only depends on the previous row, we can keep just two arrays:

```
prev = [0] * (n + 1)
curr = [0] * (n + 1)

for i in range(1, m + 1):
    for j in range(1, n + 1):
        if X[i-1] == Y[j-1]:
            curr[j] = prev[j-1] + 1
        else:
            curr[j] = max(prev[j], curr[j-1])
    prev, curr = curr, [0] * (n + 1)

LCS_length = prev[n]
```

**Space: O(n)** — but we lose the ability to backtrack.

### Single-Row with Saved Diagonal

We can further optimize to a single row by saving the diagonal value before
it gets overwritten:

```
dp = [0] * (n + 1)

for i in range(1, m + 1):
    prev_diag = 0                    # dp[i-1][0] = 0
    for j in range(1, n + 1):
        temp = dp[j]                 # save dp[i-1][j] before overwrite
        if X[i-1] == Y[j-1]:
            dp[j] = prev_diag + 1
        else:
            dp[j] = max(dp[j], dp[j-1])
        prev_diag = temp

LCS_length = dp[n]
```

**Space: O(min(m, n))** if we use the shorter string for the column axis.

### Recovering the LCS with Space Optimization

If you need both O(min(m,n)) space AND the actual LCS string, use
**Hirschberg's algorithm** — a divide-and-conquer approach that computes
the LCS in O(mn) time and O(min(m,n)) space. The idea:

1. Split X at the midpoint: X = X_left + X_right
2. Compute LCS lengths from the left (forward) and from the right (backward)
   using single-row DP
3. Find the split point in Y that maximizes the combined LCS length
4. Recurse on (X_left, Y_left) and (X_right, Y_right)

---

## 8. Variants

### 8.1 Longest Common Substring

> Find the longest **contiguous** common substring.

**Key difference from LCS:** When characters don't match, reset to 0 instead
of taking the max.

```
Recurrence:
  If X[i-1] == Y[j-1]:
      dp[i][j] = dp[i-1][j-1] + 1
  Else:
      dp[i][j] = 0                   ← reset! (must be contiguous)

Answer = max over all dp[i][j]
```

**Example: X = "ABCXYZ", Y = "XYZABC"**

```
          ""  X  Y  Z  A  B  C
    ""     0  0  0  0  0  0  0
     A     0  0  0  0  1  0  0
     B     0  0  0  0  0  2  0
     C     0  0  0  0  0  0  3   ← longest common substring = "ABC" (length 3)
     X     0  1  0  0  0  0  0
     Y     0  0  2  0  0  0  0
     Z     0  0  0  3  0  0  0   ← also "XYZ" (length 3)
```

| Property   | LCS (subsequence)            | LC Substring                 |
|------------|------------------------------|------------------------------|
| Contiguous | No                           | Yes                          |
| Mismatch   | `max(dp[i-1][j], dp[i][j-1])` | `0`                         |
| Answer at  | `dp[m][n]`                   | `max(dp[i][j])` over all i,j |
| Time       | O(mn)                        | O(mn)                        |
| Space      | O(n) optimized               | O(n) optimized               |

---

### 8.2 Connection to Edit Distance

LCS and Edit Distance are closely related. If only insertions and deletions
are allowed (no substitutions), then:

```
Edit Distance (ins + del only) = m + n - 2 × LCS(X, Y)
```

**Intuition:** To transform X into Y:
1. Delete characters in X that are NOT in the LCS: `m - LCS` deletions
2. Insert characters in Y that are NOT in the LCS: `n - LCS` insertions

**Example:** X = "ABCBDAB" (m=7), Y = "BDCAB" (n=5), LCS = 4

```
Edit distance (ins+del) = 7 + 5 - 2×4 = 4
  Delete: A, B, D (3 chars from X not in LCS "BCAB")
  Insert: D       (1 char from Y not in LCS "BCAB")
  Wait — let's recount.
  
  X = A B C B D A B     LCS = B C A B
  Keep:  B C . . A B  → delete A (pos 0), B (pos 3), D (pos 4) → 3 deletions
  Y = B D C A B         LCS = B C A B
  Need:  B D C A B     → insert D after B → 1 insertion
  
  Total = 3 + 1 = 4 ✓
```

With the full edit distance (allowing substitutions too), the DP recurrence
is more general — see the Edit Distance section in the main README.

---

### 8.3 LCS of Three Strings

Extend to three dimensions:

```
dp[i][j][k] = LCS of X[0..i-1], Y[0..j-1], Z[0..k-1]

If X[i-1] == Y[j-1] == Z[k-1]:
    dp[i][j][k] = dp[i-1][j-1][k-1] + 1
Else:
    dp[i][j][k] = max(dp[i-1][j][k], dp[i][j-1][k], dp[i][j][k-1])
```

| Property | Value          |
|----------|----------------|
| Time     | O(m × n × p)  |
| Space    | O(m × n × p)  |

---

### 8.4 Shortest Common Supersequence (SCS)

> Find the shortest string that has both X and Y as subsequences.

```
SCS length = m + n - LCS(X, Y)
```

**Intuition:** Merge X and Y, sharing the LCS characters.

**Example:** X = "ABCBDAB", Y = "BDCAB", LCS = "BCAB" (length 4)

```
SCS length = 7 + 5 - 4 = 8

One valid SCS: "ABDCBDAB"
  Contains X = A.B.CBDAB → ✓ (A_BCBDAB as subsequence)
  Contains Y = .BDCA.B.  → ✓ (BDCAB as subsequence)
```

To construct the SCS, backtrack through the LCS table. At each step:
- If characters match (diagonal move): emit the character once
- If moving up: emit the character from X
- If moving left: emit the character from Y

---

## Summary

The LCS problem is a cornerstone of dynamic programming:

| Aspect               | Detail                              |
|----------------------|--------------------------------------|
| Type                 | Two-sequence DP                      |
| State                | `dp[i][j]` on prefixes of X and Y   |
| Core insight         | Match → diagonal + 1, else max(↑,←) |
| Time                 | O(mn)                                |
| Space                | O(min(m,n)) with optimization        |
| Backtracking         | Follow the path of diagonal moves    |
| Key variants         | Substring, Edit Distance, SCS        |
| Real-world uses      | `diff` tools, bioinformatics (DNA sequence alignment), version control |
