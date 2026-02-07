# 📚 DSA Learning Plan — From Zero to Mastery

> **A structured 20-week plan with concrete daily actions, tool setup, study techniques, and self-assessment milestones.**

---

## Table of Contents

1. [Before You Begin — Environment Setup](#1-before-you-begin--environment-setup)
2. [Study Philosophy & Ground Rules](#2-study-philosophy--ground-rules)
3. [The 20-Week Plan](#3-the-20-week-plan)
4. [How to Approach Each Section](#4-how-to-approach-each-section)
5. [Practice & Problem-Solving Strategy](#5-practice--problem-solving-strategy)
6. [Self-Assessment Checkpoints](#6-self-assessment-checkpoints)
7. [What to Do When You're Stuck](#7-what-to-do-when-youre-stuck)
8. [Supplementary Resources](#8-supplementary-resources)

---

## 1. Before You Begin — Environment Setup

### 1.1 Python Installation

All examples in this guide use **Python 3.10+**. Check your version:

```bash
python3 --version
```

**If you need to install or upgrade:**

| OS | Command |
|----|---------|
| Ubuntu/Debian | `sudo apt update && sudo apt install python3 python3-pip python3-venv` |
| Fedora | `sudo dnf install python3 python3-pip` |
| macOS (Homebrew) | `brew install python@3.12` |
| Windows | Download from [python.org](https://www.python.org/downloads/) — check "Add to PATH" |

### 1.2 Create a Virtual Environment (Recommended)

```bash
cd /path/to/dsa-essentials/dsa-guide
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows
```

This keeps your DSA experiments isolated from system packages.

### 1.3 VS Code Setup

**Install VS Code** from [code.visualstudio.com](https://code.visualstudio.com/) if you haven't.

**Essential extensions** — install these from the Extensions panel (`Ctrl+Shift+X`):

| Extension | Why You Need It |
|-----------|-----------------|
| **Python** (ms-python.python) | Syntax highlighting, linting, debugging, IntelliSense |
| **Pylance** (ms-python.vscode-pylance) | Fast type-checking & autocomplete |
| **Markdown Preview Mermaid Support** (bierner.markdown-mermaid) | Render Mermaid diagrams inside VS Code |
| **Code Runner** (formulahendry.code-runner) | Run any file with a single click |
| **Error Lens** (usernamehw.errorlens) | Show errors inline as you type |

**Recommended settings** — add to your `.vscode/settings.json`:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python3",
    "editor.fontSize": 14,
    "editor.wordWrap": "on",
    "markdown.preview.fontSize": 14,
    "files.autoSave": "afterDelay"
}
```

### 1.4 Terminal Setup

You'll run Python examples directly from the terminal. Make sure you're comfortable with:

```bash
cd <section>/examples/      # navigate to a section
python3 <filename>.py        # run an example
python3 -i <filename>.py     # run, then drop into interactive REPL (great for exploration)
```

💡 **Pro tip:** Use `python3 -i` to run a file and then interactively play with the functions and data structures it defines.

### 1.5 Optional but Helpful Tools

| Tool | Purpose | Install |
|------|---------|---------|
| **ipython** | Better REPL with tab-completion, history, `%timeit` magic | `pip install ipython` |
| **matplotlib** | Visualize algorithm performance curves | `pip install matplotlib` |
| **graphviz** | Render tree/graph diagrams programmatically | `pip install graphviz` + system package |
| **jupyter** | Interactive notebooks for exploratory analysis | `pip install jupyter` |
| **pytest** | Write your own test cases for implementations | `pip install pytest` |

Install the optional helpers in one go:

```bash
pip install ipython matplotlib pytest
```

### 1.6 Verify Everything Works

Run this quick smoke test:

```bash
cd dsa-guide
python3 01-foundations/examples/loop-invariant-demo.py
python3 04-linear-data-structures/examples/stack-using-array.py
```

If both produce output without errors, you're ready to go.

---

## 2. Study Philosophy & Ground Rules

### The Three Pillars

```
        ┌─────────────┐
        │   THEORY     │  ← Read the README, understand the "why"
        └──────┬───────┘
               │
        ┌──────▼───────┐
        │   CODE        │  ← Run examples, modify them, break them
        └──────┬───────┘
               │
        ┌──────▼───────┐
        │   PRACTICE    │  ← Solve problems on your own, from scratch
        └──────────────┘
```

### Ground Rules

1. **Never copy-paste and move on.** Type every algorithm by hand at least once. Muscle memory matters.
2. **Draw it first.** Before coding any data structure, draw it on paper. Trace the operations step by step.
3. **Explain it out loud.** If you can't explain an algorithm to a rubber duck, you don't understand it.
4. **Break things on purpose.** Modify examples to see what happens. Remove a line. Change a sign. Feed bad input.
5. **Time-box your sessions.** 90 minutes of focused work beats 4 hours of distracted half-study.
6. **Sleep on it.** Spaced repetition is real. Revisit yesterday's topic briefly before starting today's.

### Daily Study Template (90 minutes)

| Minutes | Activity |
|---------|----------|
| 0–10 | **Review:** Re-read yesterday's key concepts, re-run one example from memory |
| 10–35 | **Theory:** Read the section README, take notes, draw diagrams |
| 35–60 | **Code:** Run all examples, trace through them, modify and experiment |
| 60–85 | **Practice:** Implement something from scratch or solve a related problem |
| 85–90 | **Reflect:** Write 3 bullet points — what you learned, what confused you, what to revisit |

---

## 3. The 20-Week Plan

### Phase 1: Foundations (Weeks 1–3) — "Learn to Think"

> **Goal:** Build the mental framework for reasoning about algorithms.

| Week | Section | Focus Areas | Daily Actions |
|------|---------|-------------|---------------|
| 1 | **01 – Foundations** | What algorithms are, problem modeling, correctness, loop invariants | • Read README thoroughly<br>• Run all 3 examples<br>• Pick a simple problem (e.g., find max in array) and write a formal loop invariant for it<br>• Practice writing pseudocode before Python |
| 2 | **02 – Mathematical Tools** | Discrete math, induction, recurrences, counting | • Run `induction-proofs.py` — write your own inductive proof for sum of first n numbers<br>• Use `recurrence-solver.py` to check recurrences by hand<br>• Work through `combinatorics-counting.py` — make sure you can derive C(n,k) from scratch |
| 3 | **03 – Algorithm Analysis** | Big-O, Theta, Omega, amortized analysis | • Read `complexity-analysis.md` carefully — memorize the growth hierarchy<br>• Run `runtime-measurement.py` — add your own functions and measure them<br>• Study `amortized-analysis-demo.py` — understand the dynamic array argument |

**✅ Phase 1 Checkpoint:**
- [ ] Can you explain what a loop invariant is to someone else?
- [ ] Can you solve a simple recurrence like T(n) = 2T(n/2) + n by hand?
- [ ] Can you rank O(1), O(log n), O(n), O(n log n), O(n²), O(2ⁿ) and explain why?

---

### Phase 2: Core Data Structures (Weeks 4–6) — "Build the Toolkit"

> **Goal:** Implement and deeply understand the structures that underpin everything.

| Week | Section | Focus Areas | Daily Actions |
|------|---------|-------------|---------------|
| 4 | **04 – Linear Structures** | Arrays, linked lists, stacks, queues, deques | • Implement a dynamic array from scratch (don't peek at the example first)<br>• Implement a singly linked list with insert, delete, search, reverse<br>• Solve 3 stack problems (balanced brackets, min-stack, postfix eval)<br>• Implement a queue using two stacks |
| 5 | **05 – Nonlinear Structures** | BSTs, AVL trees, heaps, tries | • Implement BST insert/search/delete — draw the tree after each operation<br>• Read `avl-rotations.md` and trace a left-rotation and right-rotation by hand<br>• Implement a min-heap from scratch using an array<br>• Build a trie and insert 10 words, then search for them |
| 6 | **06 – Hashing & Indexing** | Hash tables, collision handling, Bloom filters | • Implement a hash table with chaining (linked list buckets)<br>• Implement open addressing (linear probing)<br>• Read `bloom-filter.md` — understand false positives vs false negatives<br>• Measure collision rates with different hash functions |

**✅ Phase 2 Checkpoint:**
- [ ] Can you implement a linked list from memory in under 15 minutes?
- [ ] Can you explain why a balanced BST gives O(log n) operations?
- [ ] Can you explain what happens when a hash table's load factor exceeds 0.75?

---

### Phase 3: Algorithmic Paradigms (Weeks 7–11) — "Master the Patterns"

> **Goal:** Learn the major algorithm design paradigms and when to apply each.

| Week | Section | Focus Areas | Daily Actions |
|------|---------|-------------|---------------|
| 7 | **07 – Recursion & Backtracking** | Recursion mechanics, call stack, pruning, N-Queens | • Draw recursion trees for Fibonacci, factorial, power(x, n)<br>• Run `n-queens.py` — modify it for N=12, count all solutions<br>• Study `recursion-tree.md` — draw trees for merge sort's recursion<br>• Implement permutations and combinations both recursively and iteratively |
| 8 | **08 – Divide & Conquer** | Merge sort, quicksort, binary search variants | • Implement merge sort from scratch — trace it on [38, 27, 43, 3, 9, 82, 10]<br>• Implement quicksort with Lomuto and Hoare partition schemes<br>• Study `quicksort-analysis.md` — understand why average is O(n log n)<br>• Run `binary-search-variants.py` — implement "first occurrence" and "last occurrence" variants |
| 9 | **09 – Greedy Algorithms** | Greedy choice property, exchange arguments, Huffman coding | • Read `activity-selection.md` — prove the greedy choice property yourself<br>• Run `huffman-coding.py` — encode/decode a custom message<br>• Implement fractional knapsack (greedy) and compare with 0/1 (needs DP)<br>• Identify 3 problems where greedy fails and explain why |
| 10 | **10 – Dynamic Programming** | Memoization, tabulation, state design | • Start with `coin-change.py` — trace the DP table by hand first<br>• Implement 0/1 knapsack with both memoization and tabulation<br>• Read `lcs-table.md` — fill in an LCS table on paper before running code<br>• Solve 5 classic DP problems: Fibonacci, stairs, rod cutting, edit distance, LIS |
| 11 | **11 – Graph Algorithms** | BFS, DFS, shortest paths, MSTs, flow | • Implement an adjacency list and adjacency matrix representation<br>• Run `bfs-dfs.py` — trace both traversals on a sample graph<br>• Implement Dijkstra's algorithm from scratch using a min-heap<br>• Study `bellman-ford.md` — understand negative cycle detection<br>• Run `max-flow.py` — trace augmenting paths in Ford-Fulkerson |

**✅ Phase 3 Checkpoint:**
- [ ] Given a new problem, can you identify whether it needs recursion, D&C, greedy, or DP?
- [ ] Can you implement BFS and DFS from memory?
- [ ] Can you explain why greedy works for Huffman but not for 0/1 knapsack?
- [ ] Can you trace Dijkstra on a graph with 6 nodes by hand?

---

### Phase 4: Specialized Algorithms (Weeks 12–15) — "Go Deeper"

> **Goal:** Tackle domain-specific algorithms and advanced structures.

| Week | Section | Focus Areas | Daily Actions |
|------|---------|-------------|---------------|
| 12 | **12 – String Algorithms** | KMP, Rabin-Karp, suffix arrays | • Run `kmp.py` — trace the failure function construction by hand<br>• Implement naive string search first, then compare performance with KMP<br>• Read `suffix-array.md` — build a suffix array for "banana" by hand<br>• Solve: longest palindromic substring, string matching problems |
| 13 | **13 – Computational Geometry** | Convex hull, closest pair, sweep line | • Run `convex-hull.py` — visualize the result (plot points on paper)<br>• Read `geometry-diagrams.md` — understand cross-product orientation test<br>• Implement the closest-pair divide & conquer algorithm<br>• Solve: point-in-polygon, line segment intersection |
| 14 | **14 – Randomized Algorithms** | Probabilistic analysis, sampling | • Run `randomized-quicksort.py` — compare pivot strategies empirically<br>• Run `reservoir-sampling.py` — verify uniformity with large runs<br>• Implement random selection (quickselect) for kth element<br>• Study: expected vs worst-case analysis for randomized algorithms |
| 15 | **15 – Advanced Data Structures** | Union-Find, B-trees, skip lists | • Run `union-find.py` — trace path compression and union by rank<br>• Read `btree-implementation.md` — draw a B-tree insertion sequence<br>• Implement Union-Find from scratch with both optimizations<br>• Study skip lists — understand probabilistic balancing |

**✅ Phase 4 Checkpoint:**
- [ ] Can you explain KMP's failure function and why it avoids redundant comparisons?
- [ ] Can you explain Union-Find's near-O(1) amortized performance?
- [ ] Can you describe when you'd use a randomized algorithm over a deterministic one?

---

### Phase 5: Theory & Systems (Weeks 16–18) — "See the Big Picture"

> **Goal:** Understand computational limits, parallelism, and where algorithms meet real systems.

| Week | Section | Focus Areas | Daily Actions |
|------|---------|-------------|---------------|
| 16 | **16 – Parallel & Distributed** | PRAM, parallel prefix, MapReduce, consistency | • Read `parallel-prefix-sum.md` — trace the algorithm on an 8-element array<br>• Run `mapreduce-wordcount.py` — modify it for a different aggregation<br>• Study: Amdahl's Law — calculate speedup for various parallel fractions<br>• Think about: which algorithms you've learned are parallelizable? |
| 17 | **17 – Optimization & Approximation** | NP-hard problems, approximation ratios | • Read `vertex-cover-approximation.md` — prove the 2-approximation ratio<br>• Run `tsp-approximation.py` — compare approximate vs brute-force for small inputs<br>• Study: what makes a problem NP-hard? List 5 NP-hard problems you know<br>• Implement a simple local search heuristic (e.g., 2-opt for TSP) |
| 18 | **18 – Complexity Theory** | P, NP, NP-complete, reductions, decidability | • Read `sat-reduction.md` — trace a reduction from 3-SAT to Independent Set<br>• Read `complexity-classes-overview.md` — draw the inclusion hierarchy<br>• Study: what does it mean to "reduce" problem A to problem B?<br>• Think about: halting problem — why can't we solve it? |

**✅ Phase 5 Checkpoint:**
- [ ] Can you explain P vs NP in your own words?
- [ ] Can you describe what an approximation ratio means?
- [ ] Can you give an example of a polynomial-time reduction?

---

### Phase 6: Applied Algorithms (Weeks 19–20) — "Connect to Reality"

> **Goal:** See how algorithms power real systems — databases, operating systems, ML, AI.

| Week | Section | Focus Areas | Daily Actions |
|------|---------|-------------|---------------|
| 19 | **19 – Algorithms in Systems & DBs** | Caching, scheduling, B-tree indexing, concurrency | • Run `lru-cache.py` — implement LRU cache using dict + doubly linked list<br>• Read `btree-index.md` — understand how databases use B-trees for indexing<br>• Study: CPU scheduling algorithms (FCFS, SJF, Round Robin)<br>• Think about: how does your OS decide which process runs next? |
| 20 | **20 – Algorithms in ML & AI** | A* search, gradient descent, graph-based learning | • Run `a-star-search.py` — modify the heuristic function and observe the effect<br>• Read `gradient-descent.md` — implement gradient descent for a simple function<br>• Study: how BFS/DFS relate to uninformed search in AI<br>• Think about: what role do graphs play in social networks, recommendation engines? |

**✅ Phase 6 Checkpoint:**
- [ ] Can you explain how an LRU cache works and why it's O(1)?
- [ ] Can you explain A* search and what makes a heuristic "admissible"?
- [ ] Can you connect at least 5 algorithms from this guide to real-world systems?

---

## 4. How to Approach Each Section

### Step-by-Step Protocol for Every Section

```
┌──────────────────────────────────────────────────────────┐
│  Step 1: READ THE README                                  │
│  ─────────────────────────                                │
│  • Read the entire section README.md slowly               │
│  • Take handwritten notes (pen > keyboard for retention)  │
│  • Circle terms you don't understand — look them up       │
│  • Redraw every diagram by hand                           │
│                                                           │
│  Step 2: TRACE BEFORE RUNNING                             │
│  ────────────────────────────                             │
│  • Open each example file and READ the code               │
│  • Trace through it on paper with small input             │
│  • Predict the output BEFORE running it                   │
│  • Then run it and compare                                │
│                                                           │
│  Step 3: RUN AND EXPERIMENT                               │
│  ──────────────────────────                               │
│  • Run each example: python3 examples/<file>.py           │
│  • Use python3 -i examples/<file>.py to explore           │
│  • Change inputs, add print statements, break things      │
│  • Add edge cases: empty input, single element, huge N    │
│                                                           │
│  Step 4: IMPLEMENT FROM SCRATCH                           │
│  ──────────────────────────────                           │
│  • Close the example file                                 │
│  • Open a blank file                                      │
│  • Implement the algorithm/data structure from memory      │
│  • Only peek at the example if you're truly stuck         │
│                                                           │
│  Step 5: SOLVE RELATED PROBLEMS                           │
│  ──────────────────────────────                           │
│  • Find 3-5 problems on LeetCode/Codeforces/HackerRank   │
│  • Apply what you just learned                            │
│  • Time yourself — aim for correctness first, speed later │
│                                                           │
│  Step 6: WRITE A SUMMARY                                  │
│  ────────────────────────                                 │
│  • In your own words, write a 5-line summary of the topic │
│  • Include: what it is, when to use it, time complexity   │
│  • Store these summaries — they become your cheat sheet   │
└──────────────────────────────────────────────────────────┘
```

### Section-Specific Tips

#### Sections 01–03 (Foundations & Math)
- **Don't rush these.** They're "boring" but they're the foundation everything rests on.
- **Tools:** Paper and pencil are your best tools here. Practice proofs by hand.
- **Common mistake:** Skipping mathematical tools and struggling later with DP recurrences and graph proofs.

#### Sections 04–06 (Data Structures)
- **Draw everything.** Every linked list operation, every tree rotation, every hash collision.
- **Tools:** Use Python's built-in `id()` function to see actual memory addresses. Use `sys.getsizeof()` to measure memory.
- **Implementation order:** Array → Linked List → Stack → Queue → BST → Heap → Hash Table. Each builds on the previous.

```python
# Quick memory exploration
import sys
lst = [1, 2, 3]
print(f"List size: {sys.getsizeof(lst)} bytes")
print(f"List id: {id(lst)}")
lst.append(4)
print(f"After append - size: {sys.getsizeof(lst)}, id: {id(lst)}")
```

#### Sections 07–11 (Algorithm Paradigms)
- **Pattern recognition is key.** For each problem ask: does it have overlapping subproblems (→ DP)? Optimal substructure with greedy choice (→ Greedy)? Independent halves (→ D&C)?
- **Tools:** Use Python's `@functools.lru_cache` to quickly prototype memoized solutions, then convert to tabulation.
- **Common mistake:** Jumping to DP for everything. Try greedy first — it's simpler when it works.

```python
# Quick memoization template
from functools import lru_cache

@lru_cache(maxsize=None)
def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)
```

#### Sections 12–15 (Specialized Topics)
- **These are harder. It's OK to slow down.** Spend extra days if needed.
- **Tools:** For string algorithms, print the partial match table. For geometry, plot points (even on graph paper).
- **Focus on intuition** before memorizing code.

#### Sections 16–18 (Theory)
- **This is conceptual, not just coding.** Read, think, discuss.
- **Tools:** Whiteboard or large paper for drawing reduction chains and complexity class diagrams.
- **Don't memorize proofs — understand the argument.** Can you recreate the structure of the proof?

#### Sections 19–20 (Applications)
- **Connect to things you use daily.** How does your browser cache work? How does Google Maps find routes?
- **Tools:** Profile real systems — use `time` command, `cProfile`, observe cache behavior.
- **Build something real.** A mini database with B-tree indexing, a pathfinding visualizer, a simple scheduler.

---

## 5. Practice & Problem-Solving Strategy

### The UMPIRE Method (for every problem)

| Step | Action | Details |
|------|--------|---------|
| **U**nderstand | Read the problem | Restate it in your own words. What are the inputs? Outputs? Constraints? |
| **M**atch | Identify the pattern | Does this look like a known problem? What data structure fits? |
| **P**lan | Write pseudocode | Sketch the algorithm before writing any code. Define the approach. |
| **I**mplement | Write the code | Translate pseudocode to Python. Keep it clean. |
| **R**eview | Test & debug | Run on examples. Try edge cases. Check off-by-one errors. |
| **E**valuate | Analyze complexity | What's the time and space complexity? Can you do better? |

### Recommended Problem Platforms

| Platform | Best For | Link |
|----------|----------|------|
| **LeetCode** | Structured by topic, company tags, difficulty levels | [leetcode.com](https://leetcode.com) |
| **Codeforces** | Competitive programming, timed contests | [codeforces.com](https://codeforces.com) |
| **HackerRank** | Beginner-friendly, guided tracks | [hackerrank.com](https://hackerrank.com) |
| **NeetCode** | Curated 150 problems with video explanations | [neetcode.io](https://neetcode.io) |
| **Project Euler** | Mathematical/algorithmic challenges | [projecteuler.net](https://projecteuler.net) |

### Weekly Problem Targets

| Phase | Problems/Week | Difficulty |
|-------|---------------|------------|
| Weeks 1–3 | 3–5 | Easy |
| Weeks 4–6 | 5–7 | Easy → Medium |
| Weeks 7–11 | 7–10 | Medium |
| Weeks 12–15 | 5–7 | Medium → Hard |
| Weeks 16–20 | 3–5 | Hard (conceptual problems) |

---

## 6. Self-Assessment Checkpoints

### The Feynman Test

For every major topic, test yourself:

1. **Can you explain it to a 12-year-old?** (You truly understand it)
2. **Can you implement it on a whiteboard?** (You know the details)
3. **Can you identify when to use it?** (You have algorithmic intuition)
4. **Can you analyze its complexity?** (You understand performance)

### Checkpoint Questions by Section

<details>
<summary><strong>01 – Foundations</strong></summary>

- What is the difference between an algorithm and a program?
- What is a loop invariant? Give an example.
- Why do we model problems abstractly before coding?
</details>

<details>
<summary><strong>02 – Mathematical Tools</strong></summary>

- Prove by induction that 1 + 2 + ... + n = n(n+1)/2.
- Solve T(n) = 2T(n/2) + n using the Master Theorem.
- How many ways can you choose 3 items from 10?
</details>

<details>
<summary><strong>03 – Algorithm Analysis</strong></summary>

- What's the difference between O, Θ, and Ω?
- Why is O(n log n) better than O(n²) for large n?
- Explain amortized analysis for dynamic array append.
</details>

<details>
<summary><strong>04 – Linear Data Structures</strong></summary>

- When would you use a linked list over an array?
- Implement a stack that supports getMin() in O(1).
- How does a circular buffer (deque) work?
</details>

<details>
<summary><strong>05 – Nonlinear Data Structures</strong></summary>

- Why can an unbalanced BST degrade to O(n)?
- How does an AVL rotation restore balance?
- When would you choose a heap over a BST?
</details>

<details>
<summary><strong>06 – Hashing & Indexing</strong></summary>

- What makes a good hash function?
- Compare chaining vs. open addressing.
- What is a Bloom filter and when would you use one?
</details>

<details>
<summary><strong>07 – Recursion & Backtracking</strong></summary>

- Draw the recursion tree for fib(5).
- How does backtracking differ from brute force?
- Solve N-Queens for N=8. How many solutions exist?
</details>

<details>
<summary><strong>08 – Divide & Conquer</strong></summary>

- Why is merge sort O(n log n)?
- What's quicksort's worst case and how do you avoid it?
- Name 3 variants of binary search.
</details>

<details>
<summary><strong>09 – Greedy Algorithms</strong></summary>

- What is the greedy choice property?
- Prove greedy works for activity selection.
- Give an example where greedy fails.
</details>

<details>
<summary><strong>10 – Dynamic Programming</strong></summary>

- What two properties must a problem have for DP to apply?
- Convert a recursive Fibonacci to tabulation.
- Trace the DP table for coin change with coins [1,3,4] and amount 6.
</details>

<details>
<summary><strong>11 – Graph Algorithms</strong></summary>

- What's the difference between BFS and DFS? When do you use each?
- Why can't Dijkstra handle negative edges?
- What is a topological sort and when is it useful?
</details>

<details>
<summary><strong>12-20 – Advanced Topics</strong></summary>

- Explain KMP's advantage over naive string matching.
- What is a convex hull and name an algorithm to compute it.
- Explain P vs NP in plain English.
- How does an LRU cache work?
- What makes A* optimal?
</details>

---

## 7. What to Do When You're Stuck

### The 30-Minute Rule

1. **Struggle for 30 minutes.** This is where learning happens.
2. **After 30 minutes, get a hint** — read the first few lines of the solution approach (not the code).
3. **Try again for 15 minutes** with the hint.
4. **If still stuck, study the full solution** — but don't just read it. Trace through it. Then close it and rewrite from memory.

### Debugging Checklist

```
□ Did I trace through my code by hand with a small example?
□ Did I check edge cases (empty, single element, duplicates, negative)?
□ Did I check off-by-one errors (< vs <=, 0-indexed vs 1-indexed)?
□ Did I print intermediate values to find where it diverges?
□ Did I re-read the problem statement? (Misreading is the #1 bug)
□ Am I using the right data structure for this problem?
```

### Common Pitfalls by Topic

| Topic | Pitfall | Fix |
|-------|---------|-----|
| Recursion | Stack overflow | Add base case; consider iteration or tail recursion |
| DP | Wrong state definition | Start with brute force, then identify repeated subproblems |
| Graphs | Infinite loops | Track visited nodes; check for cycles first |
| Trees | Null pointer errors | Always check `if node is None` before accessing children |
| Binary search | Off-by-one | Use `left <= right` and `mid = left + (right - left) // 2` |
| Sorting | Instability | Know which sorts are stable (merge) vs unstable (quicksort) |

---

## 8. Supplementary Resources

### Books (in recommended reading order)

| Book | Why |
|------|-----|
| **Grokking Algorithms** — Bhargava | Visual, beginner-friendly introduction |
| **Introduction to Algorithms (CLRS)** — Cormen et al. | The definitive reference — dense but comprehensive |
| **Algorithm Design Manual** — Skiena | Practical, with real-world "war stories" |
| **Algorithms** — Sedgewick & Wayne | Excellent visualizations, Java-based |
| **The Art of Computer Programming** — Knuth | Deep dive for the truly dedicated |

### Video Courses

| Course | Platform | Style |
|--------|----------|-------|
| **MIT 6.006** | YouTube/OCW | Rigorous, lecture-based |
| **Abdul Bari's Algorithms** | YouTube | Intuitive whiteboard explanations |
| **William Fiset's Graph Theory** | YouTube | Best graph theory walkthrough |
| **NeetCode 150** | YouTube/neetcode.io | LeetCode patterns explained |
| **Algorithms Specialization** — Stanford | Coursera | Tim Roughgarden's excellent course |

### Visualization Tools

| Tool | URL | Best For |
|------|-----|----------|
| **VisuAlgo** | [visualgo.net](https://visualgo.net) | Animating sorting, trees, graphs |
| **Algorithm Visualizer** | [algorithm-visualizer.org](https://algorithm-visualizer.org) | Step-through code + visualization |
| **Python Tutor** | [pythontutor.com](https://pythontutor.com) | Visualize Python execution step-by-step |
| **Big-O Cheat Sheet** | [bigocheatsheet.com](https://bigocheatsheet.com) | Quick complexity reference |

---

## Final Advice

```
"The only way to learn algorithms is to DO algorithms."

Week 1 you:  "I have no idea what I'm doing."
Week 5 you:  "I can implement basic structures from memory."
Week 10 you: "I can recognize which paradigm a problem needs."
Week 15 you: "I can solve medium LeetCode problems consistently."
Week 20 you: "I can discuss trade-offs, prove correctness, and build real systems."

The curve is steep at the start. That's normal. Keep going.
```

---

*Created as part of the [DSA Essentials Guide](README.md). Start with [Section 01 – Foundations](01-foundations/README.md).*
