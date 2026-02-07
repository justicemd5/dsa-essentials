# Data Structures & Algorithms — A Comprehensive Learning Guide

> **A structured, rigorous, and practical guide to Data Structures and Algorithms for deep understanding — not just interview memorization.**

---

## Purpose

This repository is a self-contained, incrementally structured learning resource covering data structures, algorithms, and the core computer science foundations they rest upon. It is designed for:

- Software engineers seeking to solidify their CS fundamentals
- Computer science students wanting a cohesive reference alongside coursework
- Self-taught developers building a rigorous foundation from the ground up

**Assumed prerequisites:** Basic programming ability in at least one language (Python is used for examples) and familiarity with fundamental mathematics (arithmetic, basic algebra). No prior formal CS training is required.

---

## 🚀 Getting Started

| Document | What It Covers |
|----------|----------------|
| **[Tool Setup Guide](TOOL-SETUP.md)** | Python installation, VS Code config, extensions, debugging, virtual environments, optional packages |
| **[20-Week Learning Plan](LEARNING-PLAN.md)** | Week-by-week schedule, daily study template, section-by-section tips, practice strategy, self-assessment checkpoints |

**Start here →** Read the [Tool Setup Guide](TOOL-SETUP.md) first, then follow the [Learning Plan](LEARNING-PLAN.md).

---

## Repository Structure

```
dsa-guide/
│
├── README.md                              ← You are here
├── LEARNING-PLAN.md                       ← 20-week study plan with daily actions
├── TOOL-SETUP.md                          ← Environment & tool setup guide
│
├── 01-foundations/                         ← What algorithms & data structures are
├── 02-mathematical-tools/                 ← Discrete math, proofs, recurrences
├── 03-algorithm-analysis/                 ← Big-O, amortized analysis, benchmarking
├── 04-linear-data-structures/             ← Arrays, linked lists, stacks, queues
├── 05-nonlinear-data-structures/          ← Trees, heaps, tries, segment trees
├── 06-hashing-and-indexing/               ← Hash tables, Bloom filters, DB indexing
├── 07-recursion-and-backtracking/         ← Recursion, call stacks, N-Queens
├── 08-divide-and-conquer/                 ← Merge sort, quicksort, binary search
├── 09-greedy-algorithms/                  ← Greedy choice, Huffman, MSTs
├── 10-dynamic-programming/                ← Memoization, tabulation, classic DP
├── 11-graph-theory-and-graph-algorithms/  ← BFS, DFS, shortest paths, flow
├── 12-string-algorithms/                  ← KMP, suffix arrays, text indexing
├── 13-computational-geometry/             ← Convex hulls, closest pair, sweep line
├── 14-randomized-and-probabilistic/       ← Monte Carlo, Las Vegas, random sampling
├── 15-advanced-data-structures/           ← Union-Find, B-trees, skip lists
├── 16-parallel-and-distributed/           ← Map-reduce, parallel prefix, consistency
├── 17-optimization-and-approximation/     ← NP-hard, approximation ratios, heuristics
├── 18-complexity-theory-and-computability/← P, NP, reductions, decidability
├── 19-algorithms-in-systems-and-databases/← Caching, scheduling, query optimization
├── 20-algorithms-in-ml-and-ai/            ← A*, gradient descent, graph learning
└── appendix/                              ← Notation reference, further reading
```

---

## How to Use This Guide

1. **Study sequentially** — Sections are ordered by increasing conceptual complexity. Foundations (01–03) lay the groundwork; core structures and algorithms (04–11) form the bulk; advanced and applied topics (12–20) extend and deepen.

2. **Read the theory first** — Each section's `README.md` contains the core exposition: definitions, theorems, correctness arguments, and diagrams.

3. **Run the examples** — Every code example lives in its own file inside the section's `examples/` directory. Read the file's header comment for context, then execute it.

4. **Draw your own diagrams** — The Mermaid and ASCII diagrams throughout are meant to be starting points. Redraw them by hand or extend them.

5. **Revisit and cross-reference** — Later sections frequently reference earlier ones. Use this as a living reference, not a one-pass read.

---

## Conventions

| Convention | Meaning |
|---|---|
| `examples/` subdirectory | All runnable code lives here — never inline in prose |
| `.py` files | Python 3.10+ examples with detailed comments |
| `.md` files | Conceptual explanations, proofs, or analysis write-ups |
| Mermaid diagrams | Rendered by GitHub/GitLab; view in any Mermaid-compatible viewer |
| ASCII diagrams | Viewable in any text editor or terminal |
| ⚠️ **Pitfall** | Common mistakes or misconceptions highlighted |
| 💡 **Insight** | Key intuition or non-obvious observation |
| 📐 **Proof** | Formal or semi-formal correctness argument |

---

## Running Examples

All Python examples are self-contained. To run any example:

```bash
cd dsa-guide/04-linear-data-structures/examples
python3 array-operations.py
```

No external dependencies are required unless explicitly noted in a file's header.

---

## Diagram Rendering

Mermaid diagrams can be rendered:
- **On GitHub/GitLab** — natively in Markdown
- **In VS Code** — with the "Markdown Preview Mermaid Support" extension
- **Online** — at [mermaid.live](https://mermaid.live)

---

## Topics at a Glance

| # | Section | Key Topics |
|---|---------|-----------|
| 01 | Foundations | Abstraction, modeling, correctness, invariants |
| 02 | Mathematical Tools | Sets, logic, proofs, induction, recurrences, probability |
| 03 | Algorithm Analysis | Big-O/Θ/Ω, amortized analysis, empirical benchmarking |
| 04 | Linear Data Structures | Arrays, strings, linked lists, stacks, queues, deques |
| 05 | Nonlinear Data Structures | BSTs, AVL, red-black trees, heaps, tries, segment trees |
| 06 | Hashing & Indexing | Hash functions, collision resolution, Bloom filters |
| 07 | Recursion & Backtracking | Call stacks, tail recursion, permutations, N-Queens |
| 08 | Divide & Conquer | Merge sort, quicksort, binary search, Master Theorem |
| 09 | Greedy Algorithms | Greedy choice property, matroids, Huffman coding |
| 10 | Dynamic Programming | Overlapping subproblems, memoization, tabulation |
| 11 | Graph Theory & Algorithms | BFS, DFS, Dijkstra, Bellman-Ford, max-flow, matching |
| 12 | String Algorithms | KMP, suffix arrays/trees, Rabin-Karp |
| 13 | Computational Geometry | Convex hulls, sweep line, closest pair |
| 14 | Randomized & Probabilistic | Monte Carlo, Las Vegas, probabilistic analysis |
| 15 | Advanced Data Structures | Union-Find, Fibonacci heaps, B-trees, skip lists |
| 16 | Parallel & Distributed | Parallel prefix, map-reduce, consistency models |
| 17 | Optimization & Approximation | NP-hard problems, approximation, local search |
| 18 | Complexity & Computability | P vs NP, reductions, decidability, Turing machines |
| 19 | Algorithms in Systems & DBs | Caching, scheduling, B-tree indexing, concurrency |
| 20 | Algorithms in ML & AI | A* search, gradient descent, graph-based learning |

---

## License

This guide is provided for educational purposes. Feel free to fork, modify, and share with attribution.

---

*"An algorithm must be seen to be believed." — Donald Knuth*
