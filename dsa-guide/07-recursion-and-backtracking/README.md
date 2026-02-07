# 07 — Recursion and Backtracking

> *"To understand recursion, one must first understand recursion."*

Recursion is one of the most powerful ideas in computer science. It lets us
express complex problems in terms of simpler sub-problems, and when combined
with **backtracking** it becomes a systematic way to search through enormous
solution spaces while pruning away dead ends early.

---

## Table of Contents

1. [Recursion Mechanics](#1-recursion-mechanics)
2. [How the Call Stack Works](#2-how-the-call-stack-works)
3. [Tail Recursion](#3-tail-recursion)
4. [Backtracking Framework](#4-backtracking-framework)
5. [Classic Problems](#5-classic-problems)
6. [Example Files](#6-example-files)
7. [Further Reading](#7-further-reading)

---

## 1  Recursion Mechanics

Every recursive function has exactly two ingredients:

| Component | Role | Example (factorial) |
|---|---|---|
| **Base case** | Stops the recursion; returns a known value | `if n == 0: return 1` |
| **Recursive case** | Reduces the problem and calls itself | `return n * factorial(n - 1)` |

### 1.1  Anatomy of a Recursive Function

```python
def factorial(n: int) -> int:
    # ── Base case ──────────────────────────
    if n == 0:
        return 1

    # ── Recursive case ─────────────────────
    return n * factorial(n - 1)
```

**How it unfolds for `factorial(4)`:**

```
factorial(4)
│
├─ 4 * factorial(3)
│       │
│       ├─ 3 * factorial(2)
│       │       │
│       │       ├─ 2 * factorial(1)
│       │       │       │
│       │       │       ├─ 1 * factorial(0)
│       │       │       │       │
│       │       │       │       └─ returns 1   ← base case
│       │       │       │
│       │       │       └─ returns 1 * 1 = 1
│       │       │
│       │       └─ returns 2 * 1 = 2
│       │
│       └─ returns 3 * 2 = 6
│
└─ returns 4 * 6 = 24
```

### 1.2  The Three Laws of Recursion

1. **A recursive function must have a base case.**
2. **A recursive function must change its state and move toward the base case.**
3. **A recursive function must call itself, recursively.**

Violating any of these results in infinite recursion → `RecursionError`
(Python's default limit is 1 000 frames).

### 1.3  Direct vs. Indirect Recursion

```
Direct:   f() ──► f()

Indirect: f() ──► g() ──► f()
```

Indirect recursion (mutual recursion) appears in parsers and finite-state
machines. Example — checking even/odd with mutual recursion:

```python
def is_even(n):
    if n == 0:
        return True
    return is_odd(n - 1)

def is_odd(n):
    if n == 0:
        return False
    return is_even(n - 1)
```

---

## 2  How the Call Stack Works

When a function calls another (or itself), the runtime pushes a **stack frame**
onto the **call stack**. Each frame stores:

- Local variables and parameters
- The return address (where to resume after the call returns)
- The partial computation waiting for the result

### 2.1  Stack Frame Visualization

For `factorial(4)`:

```
┌─────────────────────────────────────┐
│  CALL STACK (grows downward)        │
├─────────────────────────────────────┤
│                                     │
│  ┌───────────────────────────────┐  │   Frame 4 (top)
│  │ factorial(0)                  │  │   n = 0
│  │ return 1                     │  │   ← current execution
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │   Frame 3
│  │ factorial(1)                  │  │   n = 1
│  │ waiting for: 1 * factorial(0)│  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │   Frame 2
│  │ factorial(2)                  │  │   n = 2
│  │ waiting for: 2 * factorial(1)│  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │   Frame 1
│  │ factorial(3)                  │  │   n = 3
│  │ waiting for: 3 * factorial(2)│  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │   Frame 0 (bottom)
│  │ factorial(4)                  │  │   n = 4
│  │ waiting for: 4 * factorial(3)│  │
│  └───────────────────────────────┘  │
│                                     │
│  ┌───────────────────────────────┐  │
│  │ main() / global scope        │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

### 2.2  Unwinding the Stack

Once the base case returns, frames are **popped** in reverse order:

```
Step 1:  factorial(0) returns 1         → pop frame 4
Step 2:  factorial(1) computes 1*1 = 1  → pop frame 3
Step 3:  factorial(2) computes 2*1 = 2  → pop frame 2
Step 4:  factorial(3) computes 3*2 = 6  → pop frame 1
Step 5:  factorial(4) computes 4*6 = 24 → pop frame 0
```

### 2.3  Memory Implications

| Aspect | Detail |
|---|---|
| **Space per frame** | O(1) for factorial, O(n) if a frame holds a list of size n |
| **Stack depth** | Equals the maximum number of active frames simultaneously |
| **Stack overflow** | Occurs when depth exceeds the system/runtime limit |
| **Python default** | `sys.getrecursionlimit()` → 1 000 |

**Key insight:** The space complexity of a recursive algorithm is *at least*
O(depth), because each level needs a stack frame.

```
                    Space
Recursion type      complexity      Example
────────────────────────────────────────────────
Linear              O(n)            factorial(n)
Binary (balanced)   O(log n)        binary search
Binary (full tree)  O(n)            fibonacci (naive)
k-ary branching     O(n)            permutations
```

---

## 3  Tail Recursion

### 3.1  Definition

A function is **tail-recursive** if the recursive call is the **very last
operation** — there is no pending computation after the call returns.

```python
# ── NOT tail-recursive ────────────────────────
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)      # multiplication AFTER the call
#          ▲
#          └── pending work: multiply by n

# ── Tail-recursive ────────────────────────────
def factorial_tail(n, accumulator=1):
    if n == 0:
        return accumulator
    return factorial_tail(n - 1, n * accumulator)   # nothing after the call
```

### 3.2  Why It Matters — Tail Call Optimization (TCO)

Languages with TCO (Scheme, Haskell, many compiled languages) can **reuse the
current stack frame** for the tail call, turning recursion into a loop
internally:

```
Without TCO                      With TCO
─────────────                    ─────────
frame 4                          ┌──────────────────┐
frame 3                          │ single frame      │
frame 2                          │ reused each call  │
frame 1                          └──────────────────┘
frame 0                          O(1) space
O(n) space
```

### 3.3  Python and Tail Recursion

> ⚠️ **CPython does NOT perform TCO.** Guido van Rossum chose to preserve
> meaningful stack traces over optimization.

Workarounds in Python:

1. **Rewrite as a loop** (most common and recommended)
2. **Use `sys.setrecursionlimit()`** (bandaid, risks segfault)
3. **Trampoline pattern** — return thunks (callable wrappers) and loop externally

```python
# ── Trampoline pattern ────────────────────────
def trampoline(fn, *args):
    result = fn(*args)
    while callable(result):
        result = result()
    return result

def factorial_tramp(n, acc=1):
    if n == 0:
        return acc
    return lambda: factorial_tramp(n - 1, n * acc)

# Usage: trampoline(factorial_tramp, 100000)   # no stack overflow
```

### 3.4  Tail-Recursive Examples

| Problem | Standard | Tail-recursive |
|---|---|---|
| Factorial | `n * f(n-1)` | `f(n-1, n*acc)` |
| Fibonacci | `f(n-1) + f(n-2)` | `f(n-1, b, a+b)` |
| List sum | `head + sum(tail)` | `sum(tail, acc+head)` |
| GCD | `gcd(b, a%b)` | Already tail-recursive! |

---

## 4  Backtracking Framework

Backtracking is a refined brute-force strategy: **build a solution
incrementally**, and **abandon (backtrack)** a candidate as soon as you
determine it cannot lead to a valid complete solution.

### 4.1  The General Template

```python
def backtrack(candidate, state, ...):
    """
    Generic backtracking template.

    1. Check if `candidate` is a complete solution.
    2. If yes, record/output it.
    3. Otherwise, generate all possible next choices.
    4. For each choice:
       a. Make the choice  (modify state)
       b. Recurse
       c. Undo the choice  (restore state)  ← the "backtrack" step
    """
    if is_solution(candidate):
        process_solution(candidate)
        return

    for choice in generate_choices(state):
        if is_valid(choice, state):        # ← pruning
            make_choice(choice, state)
            backtrack(candidate, state, ...)
            undo_choice(choice, state)       # ← backtrack
```

### 4.2  State-Space Tree

Every backtracking algorithm implicitly explores a **state-space tree** (also
called a decision tree or search tree).

**Example — generating all subsets of {1, 2, 3}:**

```
                            {}
                     ┌──────┴──────┐
                 include 1      exclude 1
                   {1}              {}
               ┌────┴────┐     ┌────┴────┐
            inc 2     exc 2  inc 2     exc 2
            {1,2}     {1}    {2}        {}
           ┌──┴──┐  ┌──┴──┐ ┌──┴──┐  ┌──┴──┐
          i3  e3  i3  e3  i3  e3  i3   e3
        {1,2,3}{1,2}{1,3}{1}{2,3}{2} {3}   {}
```

- **Nodes** = partial candidates (states)
- **Edges** = decisions (include/exclude an element)
- **Leaves** = complete candidates
- **Pruning** = cutting a subtree when a constraint is violated

### 4.3  Pruning

Pruning eliminates branches that **cannot possibly** lead to a valid solution.
Good pruning can reduce exponential time to something practical.

```
         Without pruning              With pruning
         ───────────────              ────────────
              ●                            ●
           /  |  \                      /     \
          ●   ●   ●                    ●       ✗ (pruned)
         /|\ /|\ /|\                  / \
        ● ● ● ● ● ● ● ● ●          ●   ●
                                    / \
                                   ●   ✗
```

**Common pruning strategies:**

| Strategy | Description | Example |
|---|---|---|
| Constraint checking | Reject choices that violate constraints immediately | N-Queens diagonal check |
| Bound testing | Skip branches where an optimistic bound is worse than the best known | Branch and bound |
| Symmetry breaking | Skip symmetric configurations | Place first queen only in left half |
| Ordering heuristics | Try most-constrained choices first | MRV in Sudoku |
| Memoization | Cache seen states to avoid revisiting | Dynamic programming hybrid |

### 4.4  Backtracking vs. Other Strategies

```
┌──────────────────┬──────────────────────────────────────────────┐
│ Strategy         │ Relationship to backtracking                 │
├──────────────────┼──────────────────────────────────────────────┤
│ Brute force      │ Backtracking IS brute force + pruning        │
│ DFS              │ Backtracking uses DFS on the state-space tree│
│ Branch & Bound   │ Backtracking + bounding function (optimize)  │
│ Dynamic Prog.    │ When sub-problems overlap, DP beats BT       │
│ Greedy           │ Greedy commits; BT explores & undoes         │
└──────────────────┴──────────────────────────────────────────────┘
```

### 4.5  Mermaid — Backtracking Decision Flow

```mermaid
flowchart TD
    A[Start with empty candidate] --> B{Is candidate\na complete solution?}
    B -- Yes --> C[Record / output solution]
    B -- No --> D[Generate next choices]
    D --> E{Any choices\nremaining?}
    E -- No --> F[Backtrack:\nundo last choice]
    F --> E
    E -- Yes --> G{Is choice\nvalid? / pruning}
    G -- No --> E
    G -- Yes --> H[Make the choice\nupdate state]
    H --> B
    C --> I{Find all\nsolutions?}
    I -- Yes --> F
    I -- No --> J[Done]
```

---

## 5  Classic Problems

### 5.1  Permutations

**Problem:** Generate all orderings of `n` distinct elements.

- **Count:** `n!`
- **State-space tree:** Each level picks the next element from the remaining set.
- **Time:** O(n · n!)  —  n! leaves, O(n) work per leaf to copy.

```
Permutations of [1, 2, 3]:

Level 0:                    []
                     ┌──────┼──────┐
Level 1:            [1]    [2]    [3]
                   ┌─┴─┐  ┌─┴─┐  ┌─┴─┐
Level 2:         [1,2][1,3][2,1][2,3][3,1][3,2]
                  │    │    │    │    │    │
Level 3:       [1,2,3][1,3,2][2,1,3][2,3,1][3,1,2][3,2,1]
```

See: [examples/permutations-combinations.py](examples/permutations-combinations.py)

### 5.2  Combinations

**Problem:** Choose `k` elements from `n` (order doesn't matter).

- **Count:** $\binom{n}{k} = \frac{n!}{k!(n-k)!}$
- **Key difference from permutations:** We impose an ordering constraint
  (only pick elements in increasing index) to avoid duplicates.

```
C(4,2) — choose 2 from [1,2,3,4]:

                         []
               ┌─────┬─────┬─────┐
              [1]   [2]   [3]   [4]
            ┌──┼──┐  ┌─┴─┐  │
          [1,2][1,3][1,4][2,3][2,4][3,4]
```

### 5.3  Subsets (Power Set)

**Problem:** Generate all 2ⁿ subsets of a set of `n` elements.

- Each element is either **included** or **excluded** → binary decision tree.
- The subset tree from Section 4.2 illustrates this directly.

### 5.4  N-Queens

**Problem:** Place `n` queens on an `n×n` chessboard so no two attack each
other (same row, column, or diagonal).

```
Solution for N = 4:

    . Q . .         . . Q .
    . . . Q         Q . . .
    Q . . .         . . . Q
    . . Q .         . Q . .

  Solution 1        Solution 2
```

**Backtracking approach:**

1. Place queens **one per row** (eliminates row conflicts automatically).
2. For each row, try each column.
3. **Prune** if the column or either diagonal is already occupied.
4. Use three sets to track: `cols`, `diag1` (row-col), `diag2` (row+col).

**State-space tree for N=4:**

```
Row 0:          Try col 0    col 1    col 2    col 3
                   │           │        │        │
Row 1:         Try cols...  Try cols... ...     ...
                   │           │
                 prune if   prune if
                 conflict   conflict
                   ...        ...
```

**Complexity:**

| Metric | Value |
|---|---|
| Upper bound | O(n!) — at most n choices in row 0, n-1 in row 1, … |
| With pruning | Much better in practice |
| Solutions for n=8 | 92 |

See: [examples/n-queens.py](examples/n-queens.py)

### 5.5  Sudoku Solver

**Problem:** Fill a 9×9 grid so every row, column, and 3×3 box contains the
digits 1–9 exactly once.

**Backtracking approach:**

1. Find the first empty cell.
2. Try digits 1–9.
3. **Prune:** Check row, column, and box constraints.
4. Recurse to the next empty cell.
5. If stuck, **backtrack** — reset the cell and try the next digit.

```
┌───────┬───────┬───────┐
│ 5 3 . │ . 7 . │ . . . │    . = empty cell
│ 6 . . │ 1 9 5 │ . . . │
│ . 9 8 │ . . . │ . 6 . │    Backtracking explores:
├───────┼───────┼───────┤     → try 1..9 in each empty cell
│ 8 . . │ . 6 . │ . . 3 │     → prune invalid placements
│ 4 . . │ 8 . 3 │ . . 1 │     → backtrack when stuck
│ 7 . . │ . 2 . │ . . 6 │
├───────┼───────┼───────┤
│ . 6 . │ . . . │ 2 8 . │
│ . . . │ 4 1 9 │ . . 5 │
│ . . . │ . 8 . │ . 7 9 │
└───────┴───────┴───────┘
```

**Optimization — Constraint Propagation:**

Before brute-force backtracking, propagate constraints (naked singles, hidden
singles) to reduce the search space dramatically. This is the idea behind
Peter Norvig's famous Sudoku solver.

---

## 6  Example Files

| File | Description |
|---|---|
| [examples/n-queens.py](examples/n-queens.py) | Complete N-Queens solver with backtracking, pruning, solution counting, and board printing |
| [examples/recursion-tree.md](examples/recursion-tree.md) | ASCII recursion trees for Fibonacci, factorial, binary search, merge sort, Tower of Hanoi; deriving time complexity from tree structure |
| [examples/permutations-combinations.py](examples/permutations-combinations.py) | Generate permutations and combinations — recursive and iterative approaches with state-space tree diagrams |

---

## 7  Further Reading

- *Introduction to Algorithms* (CLRS) — Chapter 7 (Quicksort, recursion),
  Backtracking in supplementary problems
- *The Algorithm Design Manual* (Skiena) — Chapter 7: Combinatorial Search and
  Heuristic Methods
- *Algorithms* (Sedgewick & Wayne) — Section 2.3 (Quicksort / recursion)
- Norvig, Peter — ["Solving Every Sudoku Puzzle"](http://norvig.com/sudoku.html)
- Knuth, Donald — *The Art of Computer Programming*, Volume 4A: Combinatorial
  Algorithms, Section 7.2.2 (Backtrack programming)
- Python docs — [`sys.getrecursionlimit()`](https://docs.python.org/3/library/sys.html#sys.getrecursionlimit)
