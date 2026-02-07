# 13 — Computational Geometry

> Computational geometry deals with algorithms for solving geometric problems —
> from determining whether two line segments intersect to building the smallest
> enclosing polygon around a point set. These techniques underpin computer
> graphics, robotics, GIS, CAD/CAM systems, and collision detection in games.

---

## Table of Contents

1. [Geometric Primitives](#1-geometric-primitives)
2. [Orientation Test](#2-orientation-test)
3. [Line Segment Intersection](#3-line-segment-intersection)
4. [Convex Hull](#4-convex-hull)
5. [Closest Pair of Points](#5-closest-pair-of-points)
6. [Sweep Line Algorithms](#6-sweep-line-algorithms)
7. [Spatial Partitioning](#7-spatial-partitioning)
8. [Complexity Cheat-Sheet](#8-complexity-cheat-sheet)
9. [References](#9-references)

---

## 1 — Geometric Primitives

Every computational geometry algorithm builds on a small set of primitives:
**points**, **vectors**, **lines**, and the algebraic operations that relate
them.

### 1.1 Points and Vectors

A **point** P = (x, y) identifies a location in the 2D plane.
A **vector** **v** = (v_x, v_y) represents a displacement — the difference
between two points.

```
  Given points A = (1, 2) and B = (4, 6):

  Vector AB = B − A = (4−1, 6−2) = (3, 4)

         y
     6   ·  B(4,6)
     5  /
     4 /     ← vector AB = (3,4)
     3/
     2·  A(1,2)
     1
     0 1 2 3 4   x
```

### 1.2 Dot Product (Scalar Product)

For two vectors **u** = (u_x, u_y) and **v** = (v_x, v_y):

$$\mathbf{u} \cdot \mathbf{v} = u_x v_x + u_y v_y = |\mathbf{u}||\mathbf{v}|\cos\theta$$

| Dot Product Value | Geometric Meaning                |
|-------------------|----------------------------------|
| > 0               | Angle θ < 90° (acute)            |
| = 0               | Angle θ = 90° (perpendicular)    |
| < 0               | Angle θ > 90° (obtuse)           |

**Uses:** projection of one vector onto another, checking perpendicularity,
computing angles.

```
  u · v > 0        u · v = 0         u · v < 0
  (acute)           (right angle)     (obtuse)

    v               v                     v
   ↗               ↑                    ↖
  · → u            · → u               · → u
  θ < 90°          θ = 90°             θ > 90°
```

### 1.3 Cross Product (in 2D)

The 2D cross product yields a **scalar** (the z-component of the 3D cross
product when both vectors lie in the xy-plane):

$$\mathbf{u} \times \mathbf{v} = u_x v_y - u_y v_x$$

| Cross Product Value | Geometric Meaning                       |
|---------------------|-----------------------------------------|
| > 0                 | **v** is counter-clockwise from **u**   |
| = 0                 | **u** and **v** are collinear (parallel) |
| < 0                 | **v** is clockwise from **u**           |

The **magnitude** |**u** × **v**| equals the area of the parallelogram
spanned by **u** and **v**.

```
  Cross product orientation diagram
  ──────────────────────────────────

  u × v > 0                u × v = 0              u × v < 0
  (v is CCW of u)          (collinear)             (v is CW of u)

       v                                                u
      ↗                    u → → → v                 ↗
     /                     (same direction            /
    · → u                   or opposite)             · 
                                                      ↘
                                                       v
```

### 1.4 Line Representations

| Form | Equation | Notes |
|---|---|---|
| Slope-intercept | y = mx + b | Fails for vertical lines |
| Standard | ax + by + c = 0 | General; normalize so a²+b²=1 for distance formulas |
| Parametric | P(t) = A + t·(B − A) | t ∈ [0,1] for segment AB; t ∈ ℝ for full line |
| Two-point | Given A, B | Direction vector d = B − A |

**Signed distance** from point P to line ax + by + c = 0:

$$d = \frac{ax_P + by_P + c}{\sqrt{a^2 + b^2}}$$

---

## 2 — Orientation Test

The orientation test is the **single most important primitive** in
computational geometry. It determines the turn direction formed by an ordered
triplet of points (P, Q, R).

### 2.1 Definition

Given three points P = (x₁, y₁), Q = (x₂, y₂), R = (x₃, y₃), compute:

$$\text{orient}(P, Q, R) = (x_2 - x_1)(y_3 - y_1) - (y_2 - y_1)(x_3 - x_1)$$

This is the cross product of vectors PQ and PR.

| Value of orient(P,Q,R) | Meaning                                |
|------------------------|----------------------------------------|
| > 0                    | P → Q → R makes a **left turn** (CCW)  |
| = 0                    | P, Q, R are **collinear**               |
| < 0                    | P → Q → R makes a **right turn** (CW)  |

### 2.2 Visual Explanation

```
  Left Turn (CCW)           Collinear              Right Turn (CW)
  orient > 0                orient = 0             orient < 0

       R                                                    Q
      ·                    P · · · Q · · · R               ·
     / (left)                                             / (right)
    /                                                    /
   P · · · · Q                                    P · · ·
                                                          \
                                                           R
```

### 2.3 Pseudocode

```
ORIENTATION(P, Q, R)
  val ← (Q.x − P.x) * (R.y − P.y) − (Q.y − P.y) * (R.x − P.x)
  if val > 0  → return COUNTER_CLOCKWISE
  if val < 0  → return CLOCKWISE
  return COLLINEAR
```

### 2.4 Robustness Note

Floating-point arithmetic can cause misclassification near the collinear
boundary. Strategies include:
- **Exact integer arithmetic** — use integer coordinates and big integers.
- **Epsilon tolerance** — treat |val| < ε as collinear (simple but fragile).
- **Adaptive precision** — libraries like Shewchuk's predicates compute just
  enough extra precision to guarantee a correct sign.

---

## 3 — Line Segment Intersection

### 3.1 Problem

Given two segments P₁P₂ and P₃P₄, determine whether they intersect.

### 3.2 Algorithm Using Orientation Tests

Two segments intersect if and only if one of two conditions holds:

**General case:** the endpoints of each segment straddle the line containing
the other segment.

```
SEGMENTS-INTERSECT(p1, p2, p3, p4)
  d1 ← ORIENTATION(p3, p4, p1)
  d2 ← ORIENTATION(p3, p4, p2)
  d3 ← ORIENTATION(p1, p2, p3)
  d4 ← ORIENTATION(p1, p2, p4)

  // General case: segments straddle each other
  if d1 and d2 have opposite signs AND d3 and d4 have opposite signs
      return TRUE

  // Special cases: collinear — check if one endpoint lies on the other segment
  if d1 = 0 and ON-SEGMENT(p3, p4, p1)  → return TRUE
  if d2 = 0 and ON-SEGMENT(p3, p4, p2)  → return TRUE
  if d3 = 0 and ON-SEGMENT(p1, p2, p3)  → return TRUE
  if d4 = 0 and ON-SEGMENT(p1, p2, p4)  → return TRUE

  return FALSE
```

### 3.3 Straddle Diagram

```
  Segment AB and Segment CD intersect (general case):

           B
          /
    C----/----D         orient(C,D,A) and orient(C,D,B) have opposite signs
        / ×             orient(A,B,C) and orient(A,B,D) have opposite signs
       /
      A

  Segment AB and Segment CD do NOT intersect:

    A----B

              C----D    (no straddling)
```

### 3.4 Complexity

- **Single pair:** O(1) — constant number of orientation tests.
- **n segments, all pairs:** O(n²) brute force.
- **n segments, sweep line (Bentley-Ottmann):** O((n + k) log n) where
  k = number of intersection points.

---

## 4 — Convex Hull

### 4.1 Definition

The **convex hull** of a point set S is the smallest convex polygon that
contains every point in S. Intuitively, it is the shape formed by stretching
a rubber band around all the points.

```
  Points:                    Convex Hull:

  ·       ·                  ·-------·
     ·          ·           / ·       \  ·
  ·    ·                   /    ·      \
        ·       ·         ·      ·      ·
     ·                     \   ·       /
  ·          ·              ·--------·
```

### 4.2 Graham Scan

**Time:** O(n log n) — dominated by the initial sort.

#### Algorithm

1. Find the point P₀ with the lowest y-coordinate (break ties by smallest x).
2. Sort all other points by **polar angle** with respect to P₀.
3. Initialize a stack with P₀ and the first sorted point.
4. For each subsequent point Pᵢ:
   - While the last two points on the stack and Pᵢ make a **clockwise turn**
     (or are collinear), pop the stack.
   - Push Pᵢ onto the stack.
5. The stack contains the convex hull vertices in counter-clockwise order.

#### Pseudocode

```
GRAHAM-SCAN(points)
  p0 ← point with lowest y (then lowest x)
  sort remaining points by polar angle w.r.t. p0

  stack ← [p0, sorted[0]]

  for i ← 1 to |sorted| − 1
      while |stack| ≥ 2 AND orientation(stack[-2], stack[-1], sorted[i]) ≤ 0
          stack.pop()
      stack.push(sorted[i])

  return stack          // convex hull in CCW order
```

#### Step-by-Step Example

```
  Points: A(0,0)  B(4,0)  C(4,4)  D(0,4)  E(2,2)  F(1,3)

  Step 1: Anchor = A(0,0) — lowest y-coordinate.
  Step 2: Sort by polar angle from A:  B(4,0), C(4,4), E(2,2), F(1,3), D(0,4)

  Process B: stack = [A, B]           → push B
  Process C: A→B→C is CCW             → push C.   stack = [A, B, C]
  Process E: B→C→E is CW              → pop C
             A→B→E is CCW             → push E.   stack = [A, B, E]
  Wait — let's redo with correct sort. After sorting by polar angle from A:

  Sorted: B(4,0)  C(4,4)  E(2,2)  F(1,3)  D(0,4)
  Actually, polar angles: B=0°, C≈45°, E≈45°, F≈71.6°, D=90°.
  Tie-break C and E by distance: E(dist=2√2) < C(dist=4√2), so E before C.

  Sorted: B(4,0)  E(2,2)  C(4,4)  F(1,3)  D(0,4)

  stack = [A, B]
  Process E: orient(A,B,E) > 0 (CCW) → push E.   stack = [A, B, E]
  Process C: orient(B,E,C) > 0 (CCW) → push C.   stack = [A, B, E, C]
  Process F: orient(E,C,F) > 0 (CCW) → push F.   stack = [A, B, E, C, F]
  Process D: orient(C,F,D) > 0 (CCW) → push D.   stack = [A, B, E, C, F, D]

  Hmm, the hull should only be A, B, C, D. Let's use a cleaner example:

  Clean example — Points: (0,0) (2,0) (4,0) (4,4) (2,3) (0,4)

  Anchor = (0,0)
  Sorted by polar angle: (2,0) (4,0) (4,4) (2,3) (0,4)

  stack = [(0,0), (2,0)]
  (4,0): orient((0,0),(2,0),(4,0)) = 0 (collinear) → pop (2,0), push (4,0)
         stack = [(0,0), (4,0)]
  (4,4): orient((0,0),(4,0),(4,4)) > 0 → push
         stack = [(0,0), (4,0), (4,4)]
  (2,3): orient((4,0),(4,4),(2,3)) > 0 → push
         stack = [(0,0), (4,0), (4,4), (2,3)]
  (0,4): orient((4,4),(2,3),(0,4)) > 0 → push
         stack = [(0,0), (4,0), (4,4), (2,3), (0,4)]

  Result hull: (0,0)→(4,0)→(4,4)→(2,3)→(0,4)
  But (2,3) is NOT on the convex hull of these points.
  The correct hull is (0,0)→(4,0)→(4,4)→(0,4).

  Let's look more carefully. orient((4,0),(4,4),(2,3)):
  = (4−4)(3−0) − (4−0)(2−4) = 0*3 − 4*(−2) = 8 > 0 → CCW → push. ✓

  orient((4,4),(2,3),(0,4)):
  = (2−4)(4−4) − (3−4)(0−4) = (−2)(0) − (−1)(−4) = −4 < 0 → CW → pop (2,3)
  orient((4,0),(4,4),(0,4)):
  = (4−4)(4−0) − (4−0)(0−4) = 0 − (−16) = 16 > 0 → CCW → push
  stack = [(0,0), (4,0), (4,4), (0,4)] ✓
```

### 4.3 Jarvis March (Gift Wrapping)

**Time:** O(nh) where h = number of hull vertices.

#### Algorithm

1. Start from the leftmost point.
2. At each step, find the point that makes the **smallest counter-clockwise
   angle** from the current direction — equivalently, the point such that all
   others lie to its left.
3. Repeat until we return to the starting point.

#### Pseudocode

```
JARVIS-MARCH(points)
  start ← leftmost point
  hull ← []
  current ← start

  repeat
      hull.append(current)
      candidate ← points[0]
      for each point p in points
          if p = current → skip
          o ← ORIENTATION(current, candidate, p)
          if candidate = current OR o > 0
            OR (o = 0 AND dist(current,p) > dist(current,candidate))
              candidate ← p
      current ← candidate
  until current = start

  return hull
```

```
  Jarvis March — "wrapping" around the point set:

   Step 1: Start at leftmost     Step 2: Wrap to next       Step 3: Continue
           point L                       hull vertex H₁              wrapping

       ·  ·                          ·  ·                        ·  ·
      ·       ·                     ·       ·                   · ------·
     ·    ·                        ·    ·                      ·    ·   |
    L─────────── scan →           L────────H₁                L        H₂
     ·       ·                     ·       ·                   ·       ·
      ·  ·                          ·  ·                        ·  ·
```

### 4.4 Comparison

| Algorithm    | Time Complexity | Best When                   |
|--------------|-----------------|-----------------------------|
| Graham Scan  | O(n log n)      | General purpose              |
| Jarvis March | O(n h)          | h is very small (h ≪ log n) |
| Chan's       | O(n log h)      | Optimal output-sensitive     |
| Quickhull    | O(n log n) avg  | Practical, cache-friendly    |

---

## 5 — Closest Pair of Points

### 5.1 Problem

Given n points in the plane, find the two points with the smallest Euclidean
distance between them.

### 5.2 Brute Force

Check all $\binom{n}{2}$ pairs → **O(n²)**.

### 5.3 Divide and Conquer — O(n log n)

#### High-Level Strategy

1. **Sort** all points by x-coordinate.
2. **Divide** the point set in half by a vertical line through the median.
3. **Conquer** — recursively find the closest pair in each half.
   Let δ = min(δ_left, δ_right).
4. **Combine** — check pairs that straddle the dividing line. Only points
   within a **2δ-wide strip** centered on the dividing line need examination.

#### The Key Insight — O(n) Merge

Within the strip, sort points by y-coordinate. For each point, compare it
only to the next **at most 7** points in y-order (a geometric packing
argument proves this). Thus the merge step is O(n), and the overall
recurrence is T(n) = 2T(n/2) + O(n) = **O(n log n)**.

```
  Closest Pair — Divide and Conquer

  All points                   Divide                    Strip
  ·   · ·                   ·   · | ·               ·   · | ·
  · ·     ·                 · ·   |   ·                ·  |  ·
    ·   ·                     ·   | ·                  ·  | ·
  ·    ·  ·                 ·    ·|  ·                  · | ·
  ·  ·      ·               ·  · |    ·               ·  |   ·
                                  ↑                  ←2δ→
                            median x             Check strip for
                                                 cross-boundary pairs
```

#### Pseudocode

```
CLOSEST-PAIR(P sorted by x)
  if |P| ≤ 3
      return brute-force result

  mid ← |P| / 2
  L ← P[0..mid-1],  R ← P[mid..|P|-1]

  δ_L ← CLOSEST-PAIR(L)
  δ_R ← CLOSEST-PAIR(R)
  δ   ← min(δ_L, δ_R)

  // Build strip: points within δ of the dividing x-coordinate
  strip ← [p ∈ P : |p.x − P[mid].x| < δ]
  sort strip by y-coordinate

  for i ← 0 to |strip| − 1
      for j ← i+1 to min(i+7, |strip|−1)
          δ ← min(δ, dist(strip[i], strip[j]))

  return δ
```

### 5.4 Complexity

| Approach         | Time        | Space  |
|------------------|-------------|--------|
| Brute force      | O(n²)       | O(1)   |
| Divide & conquer | O(n log n)  | O(n)   |
| Randomized       | O(n) expected | O(n) |

---

## 6 — Sweep Line Algorithms

### 6.1 Concept

A **sweep line** (or scan line) is an imaginary vertical line that moves from
left to right across the plane. Events occur when the sweep line encounters
a geometric feature (an endpoint, an intersection, etc.). An auxiliary
**status structure** (typically a balanced BST) tracks which objects the sweep
line currently intersects.

```
  Sweep Line — conceptual illustration

  ┌──────────────────────────────────┐
  │  ╲         ╱                     │
  │   ╲       ╱   ╲                  │
  │    ╲     ╱     ╲                 │
  │     ╲   ╱       ╲               │
  │      ╲ ╱         ╲              │
  │       ╳ ← intersection event    │
  │      ╱ ╲         ╱              │
  │     ╱   ╲       ╱               │
  │                                  │
  │  ↑ sweep line moves →           │
  └──────────────────────────────────┘

  Event Queue (sorted by x):        Status (active segments):
  ┌────────────┐                     Balanced BST ordered by y
  │ left endpt │                     at current sweep x
  │ right endpt│
  │ intersection│
  └────────────┘
```

### 6.2 Bentley-Ottmann Algorithm (Line Segment Intersections)

**Problem:** Given n line segments, find all k intersection points.

**Idea:**
1. Put all segment endpoints in a priority queue (event queue), sorted by x.
2. Maintain a balanced BST of **active segments** ordered by their
   y-coordinates at the current sweep position.
3. **Left endpoint:** Insert the segment into the status. Check for
   intersections with its new neighbors.
4. **Right endpoint:** Remove the segment. Check if its former neighbors
   now intersect each other.
5. **Intersection event:** Swap the two intersecting segments in the status
   structure. Check for new intersections with their new neighbors.

**Time:** O((n + k) log n) — where k is the number of intersections.
**Space:** O(n + k).

### 6.3 Other Sweep-Line Applications

| Problem                  | Sweep Style    | Complexity           |
|--------------------------|----------------|----------------------|
| Line segment intersection (Bentley-Ottmann) | Left-to-right | O((n+k) log n) |
| Closest pair of points   | Left-to-right  | O(n log n)           |
| Rectangle union area     | Bottom-to-top  | O(n log n)           |
| Voronoi diagram (Fortune's) | Left-to-right | O(n log n)        |
| Convex hull (Andrew's monotone chain) | Left-to-right | O(n log n) |

---

## 7 — Spatial Partitioning

When geometric queries (nearest neighbor, range search, point location) are
performed repeatedly, we build **spatial index** structures to speed them up.

### 7.1 k-d Trees

A **k-d tree** is a binary space-partitioning tree that recursively divides
k-dimensional space using axis-aligned hyperplanes, alternating the split
dimension at each level.

#### Construction (2D)

```
BUILD-KD-TREE(points, depth=0)
  if points is empty → return NIL
  axis ← depth mod 2       // 0 = x-axis, 1 = y-axis
  sort points by axis
  mid ← |points| / 2

  node.point  ← points[mid]
  node.left   ← BUILD-KD-TREE(points[0..mid-1], depth+1)
  node.right  ← BUILD-KD-TREE(points[mid+1..], depth+1)
  return node
```

```
  k-d Tree Example (2D)

  Points: A(2,3) B(5,4) C(9,6) D(4,7) E(8,1) F(7,2)

  Depth 0 — split on x (median = F(7,2)):
              F(7,2)
             /       \
  {A,B,D}           {C,E}

  Depth 1 — split on y:
              F(7,2)
           /           \
        B(5,4)        E(8,1)
       /     \            \
    A(2,3)  D(4,7)       C(9,6)
```

#### Complexity

| Operation          | Average     | Worst       |
|--------------------|-------------|-------------|
| Build              | O(n log n)  | O(n log n)  |
| Nearest neighbor   | O(log n)    | O(n)        |
| Range search       | O(√n + k)   | O(n)        |
| Insert / Delete    | O(log n)    | O(n)        |

### 7.2 Quadtrees

A **quadtree** recursively subdivides a 2D region into four equal quadrants
(NW, NE, SW, SE). Each internal node has exactly four children.

```
  Quadtree decomposition:

  ┌───────┬───────┐
  │ NW    │ NE    │
  │   ·   │       │
  │       │  ·    │
  ├───────┼───────┤
  │ SW    │ SE    │
  │       │       │
  │  · ·  │  ·    │
  └───────┴───────┘

  If a quadrant has more than capacity points,
  subdivide it into four children:

  ┌───────┬───────┐
  │ NW    │ NE    │
  │   ·   │       │
  │       │  ·    │
  ├───┬───┼───────┤
  │   │ · │ SE    │
  │───┤───│       │
  │ · │   │  ·    │
  └───┴───┴───────┘
  ↑ SW subdivided because it had 2 points
```

#### When to Use What

| Structure  | Best For                               | Dimension |
|------------|----------------------------------------|-----------|
| k-d tree   | Static point sets, nearest neighbor    | Any k     |
| Quadtree   | Dynamic insertions, spatial hashing    | 2D        |
| Octree     | 3D spatial queries (games, simulations)| 3D        |
| R-tree     | Rectangles / bounding boxes, databases | Any k     |

---

## 8 — Complexity Cheat-Sheet

| Algorithm / Operation            | Time Complexity    | Space    | Notes                                  |
|----------------------------------|--------------------|----------|----------------------------------------|
| Orientation test                 | O(1)               | O(1)     | Cross product of two vectors           |
| Segment intersection (one pair)  | O(1)               | O(1)     | Constant number of orientation tests   |
| Segment intersections (Bentley-Ottmann) | O((n+k) log n) | O(n+k) | k = number of intersections           |
| Convex hull — Graham Scan        | O(n log n)         | O(n)     | Sort-dominated                         |
| Convex hull — Jarvis March       | O(n h)             | O(h)     | h = hull vertices; output-sensitive    |
| Convex hull — Chan's algorithm   | O(n log h)         | O(n)     | Optimal output-sensitive               |
| Closest pair — brute force       | O(n²)              | O(1)     |                                        |
| Closest pair — divide & conquer  | O(n log n)         | O(n)     | 7-point strip argument                 |
| k-d tree build                   | O(n log n)         | O(n)     |                                        |
| k-d tree nearest neighbor        | O(log n) avg       | O(log n) | O(n) worst case                        |
| Quadtree build                   | O(n log n) avg     | O(n)     | Depends on point distribution          |
| Point-in-convex-polygon          | O(log n)           | O(n)     | Binary search on hull edges            |
| Point-in-simple-polygon          | O(n)               | O(1)     | Ray casting                            |

---

## 9 — References

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein,
   *Introduction to Algorithms* (CLRS), 4th ed., MIT Press, 2022 —
   Chapter 33: Computational Geometry.
2. M. de Berg, O. Cheong, M. van Kreveld, and M. Overmars,
   *Computational Geometry: Algorithms and Applications*, 3rd ed.,
   Springer, 2008.
3. J. O'Rourke, *Computational Geometry in C*, 2nd ed., Cambridge
   University Press, 1998.
4. F. P. Preparata and M. I. Shamos, *Computational Geometry: An
   Introduction*, Springer, 1985.
5. S. Fortune, "A sweepline algorithm for Voronoi diagrams,"
   *Algorithmica*, vol. 2, pp. 153–174, 1987.
6. J. L. Bentley and T. A. Ottmann, "Algorithms for Reporting and
   Counting Geometric Intersections," *IEEE Trans. Computers*, 1979.
