# Activity Selection / Interval Scheduling — Detailed Walkthrough

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Greedy Strategy: Earliest Finish Time](#2-greedy-strategy-earliest-finish-time)
3. [Complete Worked Example](#3-complete-worked-example)
4. [Proof of Correctness (Exchange Argument)](#4-proof-of-correctness-exchange-argument)
5. [Alternative Greedy Strategies and Why They Fail](#5-alternative-greedy-strategies-and-why-they-fail)
6. [Implementation](#6-implementation)
7. [Weighted Interval Scheduling (Requires DP)](#7-weighted-interval-scheduling-requires-dp)
8. [Summary](#8-summary)

---

## 1. Problem Statement

**Input:** A set $S = \{a_1, a_2, \dots, a_n\}$ of $n$ activities, where each
activity $a_i$ has a start time $s_i$ and a finish time $f_i$ (with $s_i < f_i$).

**Constraint:** Two activities $a_i$ and $a_j$ are **compatible** if their
intervals do not overlap, i.e., $f_i \leq s_j$ or $f_j \leq s_i$.

**Goal:** Select the **maximum-size** subset of mutually compatible activities.

### Real-World Analogies

- Scheduling meetings in a single conference room
- Assigning a single machine to non-overlapping jobs
- Booking a single court for tennis matches
- Allocating a single runway for aircraft landings

### Formal Definition

Find $A \subseteq S$ such that:
- All activities in $A$ are pairwise compatible
- $|A|$ is maximised

---

## 2. Greedy Strategy: Earliest Finish Time

### The Algorithm

```
ACTIVITY-SELECTION(S):
    Sort activities by finish time: f₁ ≤ f₂ ≤ ... ≤ fₙ
    A ← {a₁}                          // always select the first-finishing activity
    last_finish ← f₁

    for i ← 2 to n:
        if sᵢ ≥ last_finish:           // activity i is compatible
            A ← A ∪ {aᵢ}
            last_finish ← fᵢ

    return A
```

### Key Insight

By choosing the activity that finishes earliest, we leave the maximum possible
time remaining for subsequent activities. This is the heart of the **greedy
choice**: finishing early keeps our options open.

### Complexity

| Operation | Time |
|---|---|
| Sort by finish time | $O(n \log n)$ |
| Single pass selection | $O(n)$ |
| **Total** | $O(n \log n)$ |

Space: $O(1)$ extra (beyond storing the input and output).

---

## 3. Complete Worked Example

### Input Activities

```
Activity │ Start │ Finish
─────────┼───────┼───────
   a₁    │   1   │   4
   a₂    │   3   │   5
   a₃    │   0   │   6
   a₄    │   5   │   7
   a₅    │   3   │   9
   a₆    │   5   │   9
   a₇    │   6   │  10
   a₈    │   8   │  11
   a₉    │   8   │  12
   a₁₀   │   2   │  14
   a₁₁   │  12   │  16
```

### Step 1: Sort by Finish Time

Activities are already sorted by finish time in the table above.

### Step 2: Greedy Selection

```
Timeline:

Time:  0  1  2  3  4  5  6  7  8  9  10  11  12  13  14  15  16
       │  │  │  │  │  │  │  │  │  │   │   │   │   │   │   │   │

 a₁    │  [=========]                                          │   (1,4)
 a₂    │        [======]                                       │   (3,5)
 a₃    [===============]                                       │   (0,6)
 a₄    │              [======]                                 │   (5,7)
 a₅    │        [==================]                           │   (3,9)
 a₆    │              [============]                           │   (5,9)
 a₇    │                 [============]                        │   (6,10)
 a₈    │                       [=========]                     │   (8,11)
 a₉    │                       [============]                  │   (8,12)
 a₁₀   │     [=====================================]          │   (2,14)
 a₁₁   │                                [============]        │   (12,16)


Greedy trace:

  Consider a₁  (1, 4):   Always select first.
                          ✓ SELECT.  last_finish = 4

  Consider a₂  (3, 5):   start 3 < last_finish 4  →  overlaps
                          ✗ SKIP

  Consider a₃  (0, 6):   start 0 < last_finish 4  →  overlaps
                          ✗ SKIP

  Consider a₄  (5, 7):   start 5 ≥ last_finish 4  →  compatible
                          ✓ SELECT.  last_finish = 7

  Consider a₅  (3, 9):   start 3 < last_finish 7  →  overlaps
                          ✗ SKIP

  Consider a₆  (5, 9):   start 5 < last_finish 7  →  overlaps
                          ✗ SKIP

  Consider a₇  (6, 10):  start 6 < last_finish 7  →  overlaps
                          ✗ SKIP

  Consider a₈  (8, 11):  start 8 ≥ last_finish 7  →  compatible
                          ✓ SELECT.  last_finish = 11

  Consider a₉  (8, 12):  start 8 < last_finish 11 →  overlaps
                          ✗ SKIP

  Consider a₁₀ (2, 14):  start 2 < last_finish 11 →  overlaps
                          ✗ SKIP

  Consider a₁₁ (12, 16): start 12 ≥ last_finish 11 → compatible
                          ✓ SELECT.  last_finish = 16
```

### Result

```
Selected activities shown on the timeline:

Time:  0  1  2  3  4  5  6  7  8  9  10  11  12  13  14  15  16
       │  │  │  │  │  │  │  │  │  │   │   │   │   │   │   │   │

 a₁    │  [===██████]                                          │  ✓
 a₄    │              [===██████]                              │  ✓
 a₈    │                       [====██████]                    │  ✓
 a₁₁   │                                [====██████████]      │  ✓

Selected: {a₁, a₄, a₈, a₁₁}  →  4 activities (maximum possible)
```

---

## 4. Proof of Correctness (Exchange Argument)

We prove that the greedy algorithm always produces an optimal solution using the
**exchange argument** (also called a "greedy stays ahead" proof).

### Theorem

The greedy algorithm that selects activities in order of earliest finish time
produces a maximum-size set of mutually compatible activities.

### Proof

**Setup:**
- Let $G = \{g_1, g_2, \dots, g_k\}$ be the activities selected by the greedy
  algorithm, ordered by finish time: $f(g_1) \leq f(g_2) \leq \dots \leq f(g_k)$.
- Let $O = \{o_1, o_2, \dots, o_m\}$ be any optimal solution, also ordered by
  finish time, with $m \geq k$.

**We will show that $k \geq m$, meaning the greedy solution is at least as large
as any optimal solution.**

#### Step 1: Greedy Stays Ahead

**Claim:** For all $i = 1, 2, \dots, k$, we have $f(g_i) \leq f(o_i)$.

*Proof by induction on $i$:*

**Base case ($i = 1$):**
The greedy algorithm picks the activity with the earliest finish time among all
activities. Since $o_1 \in S$, we have $f(g_1) \leq f(o_1)$.  ✓

**Inductive step:** Assume $f(g_i) \leq f(o_i)$ for some $i \geq 1$.

- Since $O$ is a valid solution: $s(o_{i+1}) \geq f(o_i) \geq f(g_i)$
  (by inductive hypothesis).
- So $o_{i+1}$ is compatible with $g_i$ — it starts after $g_i$ finishes.
- When the greedy algorithm selects $g_{i+1}$, it chooses the compatible
  activity with the **earliest** finish time.
- Since $o_{i+1}$ is one such compatible activity: $f(g_{i+1}) \leq f(o_{i+1})$.  ✓

```
Visualisation of the exchange argument:

Optimal O:   [===o₁===]      [===o₂===]      [===o₃===]
                  │               │               │
                  │  f(o₁)        │  f(o₂)        │  f(o₃)
                  ▼               ▼               ▼

Greedy G:    [=g₁=]          [==g₂==]        [=g₃=]
                │               │               │
                │  f(g₁)        │  f(g₂)        │  f(g₃)
                ▼               ▼               ▼

             f(g₁) ≤ f(o₁)   f(g₂) ≤ f(o₂)   f(g₃) ≤ f(o₃)

At every step, greedy finishes at least as early as optimal,
leaving at least as much room for future activities.
```

#### Step 2: Greedy Is Optimal

Suppose for contradiction that $m > k$ (the optimal solution has more activities
than greedy).

- By the "stays ahead" lemma: $f(g_k) \leq f(o_k)$.
- Since $m > k$, there exists $o_{k+1}$ in the optimal solution with
  $s(o_{k+1}) \geq f(o_k) \geq f(g_k)$.
- But this means $o_{k+1}$ is compatible with $g_k$, so the greedy algorithm
  should have selected it (or something that finishes even earlier).
- This contradicts the assumption that the greedy algorithm stopped at $g_k$.

Therefore $k \geq m$, and since $O$ was an optimal solution with $|O| = m$,
the greedy solution with $|G| = k \geq m$ is also optimal.  ∎

### Why the Exchange Argument Works Here

The exchange argument succeeds because:

1. **We can compare solutions activity-by-activity** (both are sorted by finish
   time).
2. **Swapping in the greedy choice never makes things worse** — it finishes
   at least as early, preserving room for future activities.
3. **The greedy choice is irrevocable but safe** — the "stays ahead" property
   guarantees we never paint ourselves into a corner.

---

## 5. Alternative Greedy Strategies and Why They Fail

### Strategy A: Earliest Start Time

> "Pick the activity that starts earliest."

**Counterexample:**

```
Time:  0  1  2  3  4  5  6  7  8  9  10

  A:   [=====================================]     (0, 10)
  B:      [=====]                                   (1, 3)
  C:               [=====]                          (4, 6)
  D:                        [=====]                 (7, 9)

Earliest start: Select A (start=0) → only 1 activity.
Optimal: {B, C, D} → 3 activities.  ✗
```

A single long activity that starts early blocks everything.

### Strategy B: Shortest Duration

> "Pick the shortest activity."

**Counterexample:**

```
Time:  0  1  2  3  4  5  6  7  8  9  10

  A:   [=========]                                  (0, 4)
  B:            [===]                               (3, 5)   ← shortest!
  C:               [=========]                      (4, 8)

Shortest first: Select B (duration=2) → blocks both A and C → 1 activity.
Optimal: {A, C} → 2 activities.  ✗
```

A short activity wedged between two others can block both.

### Strategy C: Fewest Conflicts

> "Pick the activity that overlaps with the fewest other activities."

**Counterexample (more subtle):**

```
Time:  0  1  2  3  4  5  6  7  8

Group 1:  [=====]  [=====]                          3 activities overlapping X
              [==X==]                                X has 4 conflicts
Group 2:            [=====]  [=====]                 3 activities overlapping Y
                  [==Y==]                            Y has 4 conflicts
Middle:        [===M===]                             M has 2 conflicts ← fewest!

Fewest conflicts: Select M → blocks optimal pairs from groups 1 and 2.
```

This strategy is computationally harder and still not always optimal.

### Strategy D: Earliest Finish Time ✓

This is the **only** simple greedy strategy that works. The proof in Section 4
demonstrates why.

```
Summary of greedy strategies:

  Strategy             │ Correct? │ Counterexample?
  ─────────────────────┼──────────┼─────────────────
  Earliest finish time │    ✓     │ None (proven)
  Earliest start time  │    ✗     │ Long early task
  Shortest duration    │    ✗     │ Short bridging task
  Fewest conflicts     │    ✗     │ Subtle construction
  Latest start time    │    ✓*    │ (*equivalent to EFT in reverse)
```

---

## 6. Implementation

### Python — Iterative Greedy

```python
def activity_selection(activities: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """
    Select the maximum number of non-overlapping activities.

    Args:
        activities: List of (start_time, finish_time) tuples.

    Returns:
        List of selected (start, finish) tuples, sorted by finish time.

    Time:  O(n log n)
    Space: O(1) extra (beyond output)
    """
    if not activities:
        return []

    # Sort by finish time (break ties by start time)
    sorted_acts = sorted(activities, key=lambda a: (a[1], a[0]))

    selected = [sorted_acts[0]]
    last_finish = sorted_acts[0][1]

    for start, finish in sorted_acts[1:]:
        if start >= last_finish:        # compatible with last selected
            selected.append((start, finish))
            last_finish = finish

    return selected


# ── Example usage ─────────────────────────────────────────────
activities = [
    (1, 4), (3, 5), (0, 6), (5, 7), (3, 9),
    (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)
]

result = activity_selection(activities)
print(f"Selected {len(result)} activities: {result}")
# Output: Selected 4 activities: [(1, 4), (5, 7), (8, 11), (12, 16)]
```

### Python — Recursive Version (CLRS-style)

```python
def activity_selection_recursive(
    activities: list[tuple[int, int]],
    k: int,          # index of last selected activity
    n: int           # total number of activities
) -> list[tuple[int, int]]:
    """
    Recursive greedy activity selection (CLRS style).
    activities must be sorted by finish time.
    """
    # Find the first activity that starts after activity k finishes
    m = k + 1
    while m < n and activities[m][0] < activities[k][1]:
        m += 1

    if m < n:
        return [(activities[m])] + activity_selection_recursive(activities, m, n)
    else:
        return []
```

---

## 7. Weighted Interval Scheduling (Requires DP)

### Problem Variant

What if each activity has an associated **weight** (or profit), and we want to
maximise the **total weight** (not the count) of selected activities?

```
Activity │ Start │ Finish │ Weight
─────────┼───────┼────────┼───────
   A     │   1   │   3    │   5
   B     │   2   │   5    │  10
   C     │   4   │   7    │   3
   D     │   6   │   9    │   7
```

```
Timeline with weights:

Time:  0  1  2  3  4  5  6  7  8  9
       │  │  │  │  │  │  │  │  │  │

  A    │  [====]           w=5       │
  B    │     [========]    w=10      │
  C    │           [========]  w=3   │
  D    │                 [========]  w=7
```

### Why Greedy Fails

```
Greedy (earliest finish):  Select A(w=5), then C(w=3)  → total = 8
Optimal:                   Select B(w=10), then D(w=7) → total = 17  ✗
```

The greedy strategy maximises *count* but not *total weight*. Selecting a
higher-weight activity that finishes later can yield a much better total.

### DP Solution Sketch

1. Sort activities by finish time.
2. For each activity $i$, compute $p(i)$ = the latest activity that finishes
   before $i$ starts (use binary search).
3. Recurrence:
   $$\text{OPT}(i) = \max\bigl(\text{OPT}(i-1),\; w_i + \text{OPT}(p(i))\bigr)$$
   - Either skip activity $i$ (take $\text{OPT}(i-1)$)
   - Or include activity $i$ and add the best solution up to $p(i)$
4. **Time:** $O(n \log n)$ — sort + binary search for each $p(i)$.

```
DP table for the example:

  i  │ Activity │ w_i │ p(i) │ OPT(i)
  ───┼──────────┼─────┼──────┼────────
  0  │    —     │  —  │   —  │   0
  1  │    A     │  5  │   0  │   max(0, 5+0)   = 5
  2  │    B     │ 10  │   0  │   max(5, 10+0)  = 10
  3  │    C     │  3  │   1  │   max(10, 3+5)  = 10
  4  │    D     │  7  │   2  │   max(10, 7+10) = 17  ← optimal

Optimal = 17, achieved by selecting {B, D}.
```

### Comparison: Unweighted vs Weighted

```
  ──────────────────────────────────────────────────────────────
  │              │  Unweighted          │  Weighted             │
  ├──────────────┼──────────────────────┼───────────────────────┤
  │  Objective   │  Max # of activities │  Max total weight     │
  │  Approach    │  Greedy (EFT)        │  DP with binary search│
  │  Time        │  O(n log n)          │  O(n log n)           │
  │  Greedy?     │  ✓ Optimal           │  ✗ Fails              │
  │  Key idea    │  Finish early        │  Include-or-exclude   │
  │              │  = more room         │  recurrence           │
  ──────────────────────────────────────────────────────────────
```

The unweighted version has the **greedy choice property**: picking the
earliest-finishing activity is always safe. The weighted version loses this
property — the best local choice (earliest finish) might have a low weight,
blocking a much more valuable combination.

---

## 8. Summary

| Aspect | Detail |
|---|---|
| **Problem** | Maximum number of non-overlapping intervals |
| **Greedy choice** | Earliest finish time |
| **Why it works** | Finishing early maximises remaining time for future selections |
| **Proof technique** | Exchange argument / "greedy stays ahead" |
| **Time complexity** | $O(n \log n)$ |
| **Space complexity** | $O(1)$ extra |
| **Weighted variant** | Greedy fails; use DP with binary search — $O(n \log n)$ |
| **Related problems** | Interval graph colouring, interval partitioning, job scheduling |

### Key Takeaways

1. **Not all "reasonable" greedy strategies work.** Earliest start, shortest
   duration, and fewest conflicts all fail — only earliest finish time is
   correct.

2. **The exchange argument is essential.** Without a rigorous proof, you cannot
   trust a greedy strategy. Always verify with either a proof or exhaustive
   testing on small inputs.

3. **Adding weights changes everything.** The unweighted problem is greedy;
   the weighted version requires DP. This is a textbook example of how a small
   change in the problem statement can shift the required algorithmic paradigm.

4. **Activity selection is foundational.** It appears in CLRS Chapter 16,
   Kleinberg & Tardos Chapter 4, and virtually every algorithms course. Master
   it to build intuition for all greedy problems.
