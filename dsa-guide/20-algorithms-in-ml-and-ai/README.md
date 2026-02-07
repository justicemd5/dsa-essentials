# Chapter 20 — Algorithms in Machine Learning and AI

## Overview

Machine learning and artificial intelligence are, at their core, built on **algorithms and data structures** studied throughout this guide. This chapter examines the algorithmic foundations that power AI/ML systems — search strategies, optimization routines, graph-based learning, and classical ML algorithms — all through the lens of algorithm design and analysis rather than statistical learning theory.

**Prerequisites:** Chapters 3 (Algorithm Analysis), 5 (Trees/Heaps), 9 (Greedy Algorithms), 10 (Dynamic Programming), 11 (Graph Algorithms)

---

## Table of Contents

1. [Search Algorithms in AI](#1-search-algorithms-in-ai)
2. [Optimization for Machine Learning](#2-optimization-for-machine-learning)
3. [Convex Optimization Basics](#3-convex-optimization-basics)
4. [Graph-Based Learning](#4-graph-based-learning)
5. [Decision Trees and Information Gain](#5-decision-trees-and-information-gain)
6. [k-Nearest Neighbors](#6-k-nearest-neighbors)
7. [Clustering Algorithms](#7-clustering-algorithms)
8. [Dimensionality Reduction](#8-dimensionality-reduction)
9. [Summary and Connections](#9-summary-and-connections)

---

## 1. Search Algorithms in AI

AI search algorithms explore a **state space** — a graph where nodes represent states and edges represent actions/transitions — to find a goal state or an optimal path. The choice of search strategy profoundly impacts completeness, optimality, and efficiency.

### 1.1 Uninformed (Blind) Search

These strategies have no knowledge about how close a state is to the goal.

#### Breadth-First Search (BFS)

- **Strategy:** Expand the shallowest unexpanded node (FIFO frontier).
- **Complete:** Yes (if branching factor *b* is finite).
- **Optimal:** Yes (if all step costs are equal).
- **Time:** O(b^d), where *d* is the depth of the shallowest goal.
- **Space:** O(b^d) — stores all nodes at the current depth level.

#### Depth-First Search (DFS)

- **Strategy:** Expand the deepest unexpanded node (LIFO frontier).
- **Complete:** No (can loop in infinite state spaces; yes with cycle checking in finite spaces).
- **Optimal:** No.
- **Time:** O(b^m), where *m* is the maximum depth.
- **Space:** O(b·m) — only stores nodes along the current path.

#### Iterative Deepening Depth-First Search (IDDFS)

Combines the space efficiency of DFS with the completeness/optimality of BFS.

```
function IDDFS(root, goal):
    for depth_limit = 0, 1, 2, ...:
        result = DLS(root, goal, depth_limit)
        if result ≠ CUTOFF:
            return result

function DLS(node, goal, limit):
    if node == goal: return node
    if limit == 0: return CUTOFF
    cutoff_occurred = false
    for each child of node:
        result = DLS(child, goal, limit - 1)
        if result == CUTOFF: cutoff_occurred = true
        else if result ≠ FAILURE: return result
    return CUTOFF if cutoff_occurred else FAILURE
```

- **Complete:** Yes.
- **Optimal:** Yes (uniform step costs).
- **Time:** O(b^d) — the overhead of re-expanding is bounded by a constant factor.
- **Space:** O(b·d).

**Why the redundant work is acceptable:** At depth limit *d* with branching factor *b*, the number of nodes expanded is:

$$
\sum_{i=0}^{d} (d - i + 1) \cdot b^i
$$

The ratio to BFS is at most $\frac{b}{b-1}$, so for $b = 10$, IDDFS expands only ~11% more nodes than BFS while using $O(b \cdot d)$ memory instead of $O(b^d)$.

### 1.2 Informed (Heuristic) Search

These strategies use a **heuristic function** $h(n)$ estimating the cost from node $n$ to the goal.

#### Greedy Best-First Search

- **Evaluation function:** $f(n) = h(n)$
- Expands the node that *appears* closest to the goal.
- **Not optimal.** Can be led astray by misleading heuristics.
- **Time/Space:** O(b^m) worst case, but a good heuristic can reduce this dramatically.

#### A* Search

The most widely used informed search algorithm. Combines path cost and heuristic:

$$
f(n) = g(n) + h(n)
$$

where:
- $g(n)$ = actual cost from start to node $n$
- $h(n)$ = estimated cost from $n$ to the goal
- $f(n)$ = estimated total cost of the cheapest path through $n$

**Algorithm:**

```
function A_STAR(start, goal, h):
    open_set ← priority queue ordered by f(n)
    open_set.insert(start, f = 0 + h(start))
    came_from ← empty map
    g_score[start] ← 0

    while open_set is not empty:
        current ← open_set.extract_min()

        if current == goal:
            return reconstruct_path(came_from, current)

        for each neighbor of current:
            tentative_g ← g_score[current] + cost(current, neighbor)
            if tentative_g < g_score[neighbor]:   // default: ∞
                came_from[neighbor] ← current
                g_score[neighbor] ← tentative_g
                f_score ← tentative_g + h(neighbor)
                open_set.insert_or_update(neighbor, f_score)

    return FAILURE
```

#### Admissibility and Consistency

A heuristic $h$ is **admissible** if it never overestimates the true cost:

$$
\forall n: \quad 0 \le h(n) \le h^*(n)
$$

where $h^*(n)$ is the true optimal cost from $n$ to the goal.

A heuristic $h$ is **consistent** (monotone) if for every node $n$ and successor $n'$:

$$
h(n) \le c(n, n') + h(n')
$$

> **Theorem:** If $h$ is admissible, A* is **optimal** (finds the least-cost path). If $h$ is also consistent, A* never re-expands a node (the first time a node is popped from the open set, its g-value is optimal).

#### Common Heuristics for Grid Pathfinding

| Heuristic | Formula | Properties |
|-----------|---------|------------|
| Manhattan distance | $\|x_1 - x_2\| + \|y_1 - y_2\|$ | Admissible for 4-directional movement |
| Euclidean distance | $\sqrt{(x_1-x_2)^2 + (y_1-y_2)^2}$ | Admissible for any movement |
| Chebyshev distance | $\max(\|x_1-x_2\|, \|y_1-y_2\|)$ | Admissible for 8-directional movement |
| Zero heuristic | $h(n) = 0$ | Always admissible — reduces A* to Dijkstra's algorithm |

#### A* Search Tree Diagram

```mermaid
graph TD
    S["S<br>g=0, h=7<br><b>f=7</b>"]
    A["A<br>g=1, h=5<br><b>f=6</b>"]
    B["B<br>g=4, h=4<br><b>f=8</b>"]
    C["C<br>g=3, h=3<br><b>f=6</b>"]
    D["D<br>g=6, h=2<br><b>f=8</b>"]
    E["E<br>g=5, h=1<br><b>f=6</b>"]
    G["G ★<br>g=6, h=0<br><b>f=6</b>"]

    S -->|"cost=1"| A
    S -->|"cost=4"| B
    A -->|"cost=2"| C
    A -->|"cost=5"| D
    C -->|"cost=2"| E
    E -->|"cost=1"| G
    B -->|"cost=3"| D

    style S fill:#ffcccc
    style A fill:#ccffcc
    style C fill:#ccffcc
    style E fill:#ccffcc
    style G fill:#ccffff
    style B fill:#ffffcc
    style D fill:#ffffcc
```

**Expansion order:** S → A (f=6) → C (f=6) → E (f=6) → **G (f=6)** ✓  
Node B (f=8) and D (f=8) are never expanded — the heuristic prunes them.

#### Complexity of A*

- **Time and Space:** O(b^(Δ)) where Δ is the effective depth depending on heuristic quality.
- With a perfect heuristic ($h = h^*$): O(d) — linear in solution depth.
- With $h = 0$ (Dijkstra): O(b^d).
- A* is **optimally efficient** among algorithms that extend search paths from the root and use the same heuristic — no other such algorithm expands fewer nodes (Dechter & Pearl, 1985).

---

## 2. Optimization for Machine Learning

At the heart of training most ML models is an optimization problem: find parameters $\theta$ that minimize a **loss function** $\mathcal{L}(\theta)$.

### 2.1 Gradient Descent

The fundamental iterative optimization algorithm:

$$
\theta_{t+1} = \theta_t - \eta \nabla \mathcal{L}(\theta_t)
$$

where $\eta$ is the **learning rate** and $\nabla \mathcal{L}$ is the gradient of the loss.

#### Variants

| Variant | Update Rule | Gradient Computed On |
|---------|-------------|---------------------|
| **Batch (Full)** GD | $\theta \leftarrow \theta - \eta \nabla \mathcal{L}(\theta; X, y)$ | Entire dataset |
| **Stochastic** GD (SGD) | $\theta \leftarrow \theta - \eta \nabla \mathcal{L}(\theta; x_i, y_i)$ | Single sample |
| **Mini-Batch** GD | $\theta \leftarrow \theta - \eta \nabla \mathcal{L}(\theta; X_B, y_B)$ | Batch of *B* samples |

**Comparison:**

| Property | Batch GD | SGD | Mini-Batch |
|----------|----------|-----|------------|
| Per-step cost | O(n·d) | O(d) | O(B·d) |
| Convergence path | Smooth | Very noisy | Moderately noisy |
| Can escape local minima | No | Yes (noise helps) | Somewhat |
| Memory requirement | Full dataset | 1 sample | B samples |
| Parallelizable | Yes | Limited | Yes |

#### Learning Rate Effects

```
Loss                              Loss                              Loss
 │ ╲                               │                                 │╲
 │  ╲                              │  /\  /\  /\                     │ ╲
 │   ╲                             │ /  \/  \/  \                    │  \    /\
 │    ╲                            │/           /\                   │   \  /  \  /
 │     ╲                           │           /  \                  │    \/    \/
 │      ╲╲                         │          /    \                 │
 │        ╲╲                       │         /      ↗ DIVERGE        │
 │          ╲╲_____                │                                 │
 │                                 │                                 │
 └──────────────── Step            └──────────────── Step            └──────────────── Step

   η just right                      η too high                       η too low
   (smooth convergence)              (oscillation/divergence)          (slow, stuck in
                                                                       local minimum)
```

#### Convergence

For a convex, L-smooth function with learning rate $\eta \le \frac{1}{L}$:

$$
\mathcal{L}(\theta_T) - \mathcal{L}(\theta^*) \le \frac{\|\theta_0 - \theta^*\|^2}{2 \eta T}
$$

This gives a convergence rate of $O(1/T)$ — after $T$ steps, the error decreases inversely with the number of iterations.

### 2.2 Momentum and Adaptive Methods

#### Momentum

Accelerates convergence by accumulating a velocity vector:

$$
v_{t+1} = \beta v_t + \nabla \mathcal{L}(\theta_t) \qquad \theta_{t+1} = \theta_t - \eta v_{t+1}
$$

Typical $\beta = 0.9$. Dampens oscillations in ravine-shaped loss surfaces.

#### Adam Optimizer

Combines momentum with per-parameter adaptive learning rates:

$$
m_t = \beta_1 m_{t-1} + (1 - \beta_1) g_t \qquad \text{(1st moment estimate)}
$$
$$
v_t = \beta_2 v_{t-1} + (1 - \beta_2) g_t^2 \qquad \text{(2nd moment estimate)}
$$
$$
\hat{m}_t = \frac{m_t}{1 - \beta_1^t}, \quad \hat{v}_t = \frac{v_t}{1 - \beta_2^t} \qquad \text{(bias correction)}
$$
$$
\theta_{t+1} = \theta_t - \frac{\eta}{\sqrt{\hat{v}_t} + \epsilon} \hat{m}_t
$$

Default hyperparameters: $\beta_1 = 0.9$, $\beta_2 = 0.999$, $\epsilon = 10^{-8}$.

#### Gradient Descent on a Loss Surface

```
              Loss L(θ₁, θ₂)                    Contour View
                                                 
           ╱‾‾‾╲                                θ₂
          ╱      ╲                               │    ╭────────╮
         ╱  HIGH  ╲                              │  ╭─┤        ├─╮
        ╱    ╱‾╲   ╲                             │ ╭┤ │ ╭────╮ │ ├╮
       │    │   │    │                           │ │ │ │ │ ●← │ │ │ │  ● = minimum
       │    │ ● │    │  ← Global                 │ ╰┤ │ ╰────╯ │ ├╯
       │    │min│    │    minimum                 │  ╰─┤        ├─╯
        ╲   ╰───╯  ╱                             │    ╰────────╯
         ╲        ╱                              │
          ╲______╱                               └───────────────── θ₁
                                                 
      GD path:  ×→×→×→×→×→●                     ×─→×─→×
                Start    Min                          ↘
                                                  ×→×→●
                                                  
                                                  Batch GD: smooth spiral
                                                  SGD: noisy zigzag to center
```

> See also: [examples/gradient-descent.md](examples/gradient-descent.md) for an extended walkthrough.

---

## 3. Convex Optimization Basics

A function $f$ is **convex** if for all $x, y$ in its domain and $\lambda \in [0, 1]$:

$$
f(\lambda x + (1 - \lambda) y) \le \lambda f(x) + (1 - \lambda) f(y)
$$

Geometrically: the line segment between any two points on the graph lies above or on the graph.

### Why Convexity Matters

| Property | Convex | Non-Convex |
|----------|--------|------------|
| Local minimum = global minimum | ✓ Yes | ✗ No |
| Gradient descent converges to global optimum | ✓ Yes | Only to local optimum |
| Unique solution (strictly convex) | ✓ Yes | May have many |
| Efficient algorithms exist | ✓ Yes (polynomial time) | ✗ Often NP-hard |

### Key Convex Optimization Concepts

1. **Convex set:** A set $C$ where for any $x, y \in C$, the line segment $\lambda x + (1 - \lambda) y \in C$.

2. **Strong convexity:** $f$ is $\mu$-strongly convex if $f(x) - \frac{\mu}{2}\|x\|^2$ is convex. Guarantees faster convergence:
   $$
   \mathcal{L}(\theta_T) - \mathcal{L}(\theta^*) \le \left(1 - \frac{\mu}{L}\right)^T (\mathcal{L}(\theta_0) - \mathcal{L}(\theta^*))
   $$
   This is **linear convergence** (exponential decrease in error).

3. **Condition number:** $\kappa = L / \mu$. Higher condition number → slower convergence (elongated contours).

### Convex Functions in ML

| ML Model | Loss Function | Convex? |
|----------|--------------|---------|
| Linear regression | Mean Squared Error | ✓ Convex |
| Logistic regression | Cross-entropy | ✓ Convex |
| SVM | Hinge loss | ✓ Convex |
| Neural networks | Various | ✗ Non-convex |
| k-Means | Sum of squared distances | ✗ Non-convex (discrete) |

---

## 4. Graph-Based Learning

Many ML problems have an underlying graph structure. Graph algorithms from Chapter 11 extend naturally into learning frameworks.

### 4.1 PageRank

Originally designed for web page ranking, PageRank models the behavior of a "random surfer" following links.

**Definition:** The PageRank $r(v)$ of node $v$ satisfies:

$$
r(v) = \frac{1 - d}{N} + d \sum_{u \in B(v)} \frac{r(u)}{L(u)}
$$

where:
- $d$ = damping factor (typically 0.85)
- $N$ = total number of nodes
- $B(v)$ = set of nodes linking to $v$
- $L(u)$ = number of outgoing links from $u$

**In matrix form:** $\mathbf{r} = d \cdot M \mathbf{r} + \frac{1-d}{N} \mathbf{1}$

where $M$ is the column-stochastic adjacency matrix (each column sums to 1).

**Power iteration algorithm:**

```
function PageRank(G, d=0.85, tolerance=1e-6):
    N ← number of nodes in G
    r ← vector of size N, all entries = 1/N

    repeat:
        r_new ← (1 - d) / N  · 1⃗
        for each node v:
            for each node u linking to v:
                r_new[v] += d · r[u] / out_degree(u)
        if ‖r_new - r‖₁ < tolerance:
            return r_new
        r ← r_new
```

**Convergence:** The power iteration converges at rate $O(d^t)$, so with $d = 0.85$, roughly 50–100 iterations suffice.

#### PageRank Convergence Diagram

```
Iteration:  0        1        2        3        ...     converged

Node A:   0.250 → 0.150 → 0.183 → 0.176 → ... → 0.178
Node B:   0.250 → 0.350 → 0.312 → 0.321 → ... → 0.319
Node C:   0.250 → 0.200 → 0.218 → 0.213 → ... → 0.214
Node D:   0.250 → 0.300 → 0.287 → 0.290 → ... → 0.289

‖Δr‖₁:     —     0.400   0.152   0.036  ...    < 1e-6  ✓

             ┌─────────────────────────────────────────┐
     0.40 ─  │ B ──────────────────────────── ●        │
             │                                         │
     0.30 ─  │ D ──────────────────────────── ●        │
  r(v)       │                                         │
     0.20 ─  │ C ──────────────────────────── ●        │
             │                                         │
     0.10 ─  │ A ──────────────────────────── ●        │
             │                                         │
     0.00 ─  └─────┬─────┬─────┬─────┬───────────────→│
                    1     2     3     4     Iteration   │
             └─────────────────────────────────────────┘
```

### 4.2 Label Propagation

A semi-supervised learning algorithm on graphs: propagate known labels through graph edges to classify unlabeled nodes.

**Algorithm:**

```
function LabelPropagation(G, labels):
    // labels[v] is set for labeled nodes, None for unlabeled
    repeat until convergence:
        for each unlabeled node v:
            // Count label frequencies among neighbors
            label_counts ← {}
            for each neighbor u of v:
                label_counts[labels[u]] += weight(u, v)
            labels[v] ← argmax(label_counts)
    return labels
```

**Properties:**
- **Time per iteration:** O(|E|)
- **Convergence:** Guaranteed in finite steps for finite graphs
- **Behavior:** Nodes adopt the majority label of their neighborhood — a local consensus algorithm

### 4.3 Graph Neural Networks (Overview)

GNNs generalize neural networks to graph-structured data by implementing a **message-passing** framework.

**Core idea — one layer of a GNN:**

$$
h_v^{(k+1)} = \text{UPDATE}\left(h_v^{(k)}, \text{AGGREGATE}\left(\{h_u^{(k)} : u \in \mathcal{N}(v)\}\right)\right)
$$

where:
- $h_v^{(k)}$ = feature vector of node $v$ at layer $k$
- $\mathcal{N}(v)$ = neighbors of $v$
- AGGREGATE = permutation-invariant function (sum, mean, max)
- UPDATE = learnable transformation (e.g., a neural network layer)

**Popular architectures:**

| Architecture | AGGREGATE | UPDATE | Notes |
|-------------|-----------|--------|-------|
| GCN | Normalized sum | Linear + ReLU | Spectral motivation |
| GraphSAGE | Mean / LSTM / Pool | Concat + Linear | Inductive learning |
| GAT | Attention-weighted sum | Linear | Learned edge importance |
| GIN | Sum | MLP | Maximally expressive |

**Algorithmic insight:** Each GNN layer corresponds to one hop of message passing. With $K$ layers, each node's representation captures information from its $K$-hop neighborhood — directly analogous to $K$ rounds of BFS.

---

## 5. Decision Trees and Information Gain

A decision tree recursively partitions the feature space using axis-aligned splits that maximize **information gain**.

### 5.1 Entropy and Information Gain

**Entropy** of a set $S$ with $c$ classes:

$$
H(S) = -\sum_{i=1}^{c} p_i \log_2 p_i
$$

**Information Gain** from splitting $S$ on attribute $A$:

$$
\text{IG}(S, A) = H(S) - \sum_{v \in \text{values}(A)} \frac{|S_v|}{|S|} H(S_v)
$$

The algorithm greedily selects the attribute with the highest information gain at each node.

### 5.2 Tree Construction (ID3 / C4.5 / CART)

```
function BuildTree(S, attributes):
    if all examples in S have same label:
        return Leaf(label)
    if attributes is empty:
        return Leaf(majority_label(S))

    A* ← argmax_{A ∈ attributes} IG(S, A)
    tree ← new Node(A*)

    for each value v of A*:
        S_v ← {x ∈ S : x.A* = v}
        if S_v is empty:
            tree.add_branch(v, Leaf(majority_label(S)))
        else:
            tree.add_branch(v, BuildTree(S_v, attributes - {A*}))

    return tree
```

### 5.3 Example: Information Gain Calculation

```
Dataset: 14 examples, 9 positive (+), 5 negative (−)
H(S) = −(9/14)log₂(9/14) − (5/14)log₂(5/14) = 0.940 bits

Split on "Outlook":
  Sunny:    2+, 3−  → H = 0.971     (5 examples)
  Overcast: 4+, 0−  → H = 0.000     (4 examples)
  Rain:     3+, 2−  → H = 0.971     (5 examples)

IG(S, Outlook) = 0.940 − (5/14)(0.971) − (4/14)(0.000) − (5/14)(0.971)
               = 0.940 − 0.347 − 0.000 − 0.347
               = 0.247 bits
```

### 5.4 Complexity

- **Training:** O(n · m · depth), where $n$ = samples, $m$ = features, depth ≤ $m$ (or $\log n$ with constraints).
- **Prediction:** O(depth) per sample.
- **Pruning** (post-training): reduces overfitting, adds O(n · nodes) cost.

### 5.5 Gini Impurity (CART)

An alternative splitting criterion:

$$
\text{Gini}(S) = 1 - \sum_{i=1}^{c} p_i^2
$$

CART selects the split that maximizes the decrease in Gini impurity. Computationally simpler than entropy (no logarithms).

---

## 6. k-Nearest Neighbors

k-NN is a **lazy learning** algorithm — it stores the training data and defers computation to query time.

### 6.1 Algorithm

```
function kNN_classify(training_data, query_point, k):
    distances ← []
    for each (x, label) in training_data:
        distances.append( (dist(x, query_point), label) )

    distances.sort()   // or use a selection algorithm for O(n) average
    k_nearest ← distances[:k]

    return majority_vote([label for (_, label) in k_nearest])
```

### 6.2 Distance Metrics

| Metric | Formula | Use Case |
|--------|---------|----------|
| Euclidean ($L_2$) | $\sqrt{\sum_i (x_i - y_i)^2}$ | Default for continuous features |
| Manhattan ($L_1$) | $\sum_i \|x_i - y_i\|$ | High-dimensional, sparse data |
| Minkowski ($L_p$) | $\left(\sum_i \|x_i - y_i\|^p\right)^{1/p}$ | General family |
| Cosine distance | $1 - \frac{x \cdot y}{\|x\|\|y\|}$ | Text / embeddings |

### 6.3 Complexity and Acceleration

| Approach | Build Time | Query Time | Space |
|----------|-----------|------------|-------|
| Brute force | O(1) | O(n·d) | O(n·d) |
| KD-Tree | O(n log n) | O(log n) avg, O(n) worst | O(n·d) |
| Ball Tree | O(n log n) | O(log n) avg | O(n·d) |
| LSH (approx.) | O(n) | O(1) expected | O(n) |

**The curse of dimensionality:** In high dimensions ($d \gg 20$), distances between all pairs of points converge, making nearest-neighbor distinctions meaningless. Dimensionality reduction (Section 8) is often a prerequisite.

---

## 7. Clustering Algorithms

Clustering partitions data into groups such that within-group similarity is high and between-group similarity is low. These are **unsupervised** learning algorithms.

### 7.1 k-Means Clustering

**Objective:** Minimize the within-cluster sum of squares (WCSS):

$$
J = \sum_{k=1}^{K} \sum_{x \in C_k} \|x - \mu_k\|^2
$$

**Lloyd's Algorithm:**

```
function kMeans(data, K, max_iter):
    centroids ← randomly select K points from data

    for iter = 1, ..., max_iter:
        // Assignment step
        for each point x:
            cluster[x] ← argmin_k ‖x − centroids[k]‖²

        // Update step
        for k = 1, ..., K:
            centroids[k] ← mean of all points in cluster k

        if centroids did not change:
            break

    return clusters, centroids
```

#### k-Means Iteration Diagram

```
   Iteration 0 (Init)         Iteration 1               Iteration 2 (Converged)

   ·  ·  ·        ·  ·        ·  ·  ·        ·  ·       ·  ·  ·        ·  ·
   ·  ·  ×  ·     ·  ·        ·  ·  ·  ·     ·  ·       ·  ·  ·  ·     ·  ·
   ·  ·     ·        ·        ·  ·     ·        ·        ·  ·     ·        ·
      ·                          ·                          ·
                  ·  ·                    ·  ·                       ·  ·
   ·  ·     ×  ·  ·  ·        ·  ·        ·  ·  ·       ·  ·        ·  ·  ·
      ·        ·  ·              ·        ·  ·              ·        ·  ·
                                                                          
   × = initial centroids       ──────────────────────────→

   Step 1: Assign each · to     Step 2: Recompute ×       Repeat until ×
           nearest ×             as cluster mean           stops moving

   ┌─────────────────────────────────────────────────────────────────────┐
   │  WCSS:     150.3      →      87.6       →      62.1  (converged)  │
   └─────────────────────────────────────────────────────────────────────┘
```

**Properties:**
- **Time per iteration:** O(n · K · d)
- **Convergence:** Guaranteed to converge (WCSS decreases monotonically), but to a **local** minimum.
- **Initialization:** k-means++ initialization provides an O(log K)-competitive expected approximation.
- **Not convex:** Different initializations yield different results.

### 7.2 Hierarchical Clustering

Builds a **dendrogram** — a tree of nested clusters — either bottom-up (agglomerative) or top-down (divisive).

**Agglomerative algorithm:**

```
function AgglomerativeClustering(data, linkage):
    clusters ← {{x} for each x in data}

    while |clusters| > 1:
        (C_i, C_j) ← pair of clusters with minimum distance
        clusters.remove(C_i)
        clusters.remove(C_j)
        clusters.add(C_i ∪ C_j)
        record merge in dendrogram

    return dendrogram
```

**Linkage criteria:**

| Linkage | Distance Between Clusters | Effect |
|---------|--------------------------|--------|
| Single | $\min_{a \in A, b \in B} d(a, b)$ | Chaining effect, elongated clusters |
| Complete | $\max_{a \in A, b \in B} d(a, b)$ | Compact, spherical clusters |
| Average | $\frac{1}{\|A\|\|B\|}\sum_{a,b} d(a, b)$ | Compromise |
| Ward's | Increase in WCSS upon merging | Minimizes variance, similar to k-means |

**Complexity:** O(n³) time naively, O(n² log n) with a priority queue for single/complete linkage.

**Dendrogram:**

```
Height
  │
4 ─┤           ┌────────────────┐
   │           │                │
3 ─┤     ┌─────┤          ┌─────┤
   │     │     │          │     │
2 ─┤  ┌──┤     │       ┌──┤     │
   │  │  │     │       │  │     │
1 ─┤  │  │     │       │  │     │
   │  │  │     │       │  │     │
0 ─┤──┴──┴─────┴───────┴──┴─────┴──
   A  B  C     D       E  F     G

   Cut at height 3 → 2 clusters: {A,B,C,D} and {E,F,G}
   Cut at height 2 → 3 clusters: {A,B}, {C,D}, {E,F,G}
```

---

## 8. Dimensionality Reduction

### 8.1 Principal Component Analysis (PCA)

PCA finds an orthogonal transformation that projects data onto directions of maximum variance.

**Algorithm:**

```
function PCA(X, k):
    // X is an n × d matrix (n samples, d features)
    X_centered ← X − mean(X, axis=0)

    // Compute covariance matrix
    C ← (1/n) · X_centeredᵀ · X_centered     // d × d matrix

    // Eigen-decomposition
    eigenvalues, eigenvectors ← eigen(C)

    // Sort by eigenvalue (descending)
    top_k_vectors ← eigenvectors for top k eigenvalues

    // Project
    X_reduced ← X_centered · top_k_vectors    // n × k matrix

    return X_reduced, eigenvalues, top_k_vectors
```

**Key points:**
- **Variance explained:** The proportion of variance captured by the top $k$ components is:
  $$
  \frac{\sum_{i=1}^{k} \lambda_i}{\sum_{i=1}^{d} \lambda_i}
  $$
- **Optimal reconstruction:** PCA minimizes the mean squared reconstruction error among all linear projections to $k$ dimensions (Eckart–Young theorem).
- **Complexity:** O(n · d²) for covariance computation, O(d³) for eigendecomposition. For large $d$, use randomized SVD: O(n · d · k).

**Scree plot (choosing $k$):**

```
Eigenvalue
  │
  │ ██
  │ ██
  │ ██ ██
  │ ██ ██
  │ ██ ██ ██
  │ ██ ██ ██ ▄▄
  │ ██ ██ ██ ██ ▄▄ ▄▄ ▄▄ ▄▄ ▄▄ ▄▄   ← "elbow" at k=3
  └─────────────────────────────────→
    1  2  3  4  5  6  7  8  9  10
                Component

  Cumulative variance: 45% 72% 89% 94% 96% 97% 98% 99% 99% 100%
                                  ↑
                            Choose k=3 (89% of variance)
```

### 8.2 Algorithmic Perspective

PCA is fundamentally a **matrix decomposition** problem:

$$
X \approx U_k \Sigma_k V_k^T \qquad \text{(truncated SVD)}
$$

This connects to:
- **Numerical linear algebra** (SVD, eigenvalue solvers)
- **Randomized algorithms** (randomized SVD for large-scale PCA)
- **Streaming algorithms** (incremental PCA for data that doesn't fit in memory)

---

## 9. Summary and Connections

| Topic | Core Algorithm | Complexity | Key Data Structure |
|-------|---------------|------------|-------------------|
| A* Search | Priority-queue BFS with heuristic | O(b^Δ) | Min-heap (open set) |
| Gradient Descent | Iterative parameter update | O(n·d) per step | Vector (parameters) |
| PageRank | Power iteration | O(E) per iteration | Sparse matrix |
| Label Propagation | Neighbor voting | O(E) per iteration | Graph |
| Decision Trees | Greedy recursive splitting | O(n·m·depth) | Binary tree |
| k-NN | Distance computation + selection | O(n·d) query | KD-tree / Ball tree |
| k-Means | Lloyd's algorithm (EM-style) | O(n·K·d) per iter | Centroid array |
| Hierarchical Clustering | Agglomerative merging | O(n² log n) | Dendrogram / heap |
| PCA | Eigendecomposition / SVD | O(n·d² + d³) | Matrix |

### Cross-Chapter Connections

```
Chapter 3  (Analysis)        → Convergence rates of GD, complexity of k-NN
Chapter 5  (Trees/Heaps)     → Decision trees, priority queues in A*
Chapter 9  (Greedy)          → Decision tree construction, greedy heuristic selection
Chapter 10 (DP)              → Viterbi algorithm (HMMs), optimal substructure in search
Chapter 11 (Graphs)          → PageRank, label propagation, A* search, GNNs
Chapter 14 (Randomized)      → SGD (stochastic optimization), k-means++ initialization
Chapter 15 (Advanced DS)     → KD-trees for k-NN acceleration
```

---

## Examples in This Chapter

| File | Description |
|------|-------------|
| [examples/a-star-search.py](examples/a-star-search.py) | A* pathfinding on a grid with obstacles, comparison to Dijkstra |
| [examples/gradient-descent.md](examples/gradient-descent.md) | Detailed gradient descent walkthrough with diagrams |

---

## References

1. Russell, S. & Norvig, P. *Artificial Intelligence: A Modern Approach* (4th ed.), Chapters 3–4 (Search).
2. Boyd, S. & Vandenberghe, L. *Convex Optimization*, Cambridge University Press, 2004.
3. Goodfellow, I., Bengio, Y. & Courville, A. *Deep Learning*, MIT Press, 2016, Chapter 8 (Optimization).
4. Page, L. et al. "The PageRank Citation Ranking: Bringing Order to the Web," Stanford InfoLab, 1999.
5. Kipf, T. & Welling, M. "Semi-Supervised Classification with Graph Convolutional Networks," ICLR 2017.
6. Kingma, D. & Ba, J. "Adam: A Method for Stochastic Optimization," ICLR 2015.
7. Arthur, D. & Vassilvitskii, S. "k-means++: The Advantages of Careful Seeding," SODA 2007.
