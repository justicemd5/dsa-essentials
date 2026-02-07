# Computational Geometry — Diagrams and Visual Explanations

> Detailed ASCII and Mermaid diagrams for the core concepts in
> computational geometry: orientation testing, convex hull construction,
> closest pair of points, and sweep-line intersection detection.

---

## Table of Contents

1. [Cross Product Orientation Test](#1-cross-product-orientation-test)
2. [Convex Hull — Step-by-Step Graham Scan](#2-convex-hull--step-by-step-graham-scan)
3. [Closest Pair of Points — Divide and Conquer](#3-closest-pair-of-points--divide-and-conquer)
4. [Sweep Line for Line Segment Intersection](#4-sweep-line-for-line-segment-intersection)

---

## 1. Cross Product Orientation Test

### 1.1 The Setup

Given three ordered points **P**, **Q**, **R**, we form two vectors from P:

```
  PQ = Q − P = (Q.x − P.x,  Q.y − P.y)
  PR = R − P = (R.x − P.x,  R.y − P.y)
```

The 2D cross product **PQ × PR** is the signed area of the parallelogram
they span:

```
  cross = (Q.x − P.x) * (R.y − P.y)  −  (Q.y − P.y) * (R.x − P.x)
```

### 1.2 Three Outcomes — Visual

```
  ┌──────────────────────────────────────────────────────────────────┐
  │                                                                  │
  │  COUNTER-CLOCKWISE (cross > 0)        CLOCKWISE (cross < 0)     │
  │                                                                  │
  │         R                                     Q                  │
  │        ╱                                     ╱                   │
  │       ╱  ↰ left turn                        ╱                    │
  │      ╱                                     ╱                     │
  │     Q                                     P                      │
  │    ╱                                       ╲                     │
  │   ╱                                         ╲  ↱ right turn     │
  │  P                                           ╲                   │
  │                                                R                 │
  │                                                                  │
  │  COLLINEAR (cross = 0)                                           │
  │                                                                  │
  │  P ─────────── Q ─────────── R                                   │
  │  (all on the same line — could also be P─R─Q or R─P─Q)          │
  │                                                                  │
  └──────────────────────────────────────────────────────────────────┘
```

### 1.3 Numerical Example

```
  P = (0, 0),  Q = (4, 0),  R = (2, 3)

  PQ = (4, 0)     PR = (2, 3)

  cross = 4 * 3  −  0 * 2  =  12  >  0   →  COUNTER-CLOCKWISE

      y
   4  │
   3  │        R(2,3)
   2  │       ╱
   1  │      ╱
   0  P─────Q──── x
      0  1  2  3  4

  Walking P → Q → R, we turn LEFT.  ✓
```

```
  P = (0, 0),  Q = (4, 0),  R = (2, -1)

  cross = 4 * (-1)  −  0 * 2  =  -4  <  0   →  CLOCKWISE

      y
   1  │
   0  P─────Q──── x
  -1  │  R(2,-1)

  Walking P → Q → R, we turn RIGHT.  ✓
```

### 1.4 Mermaid — Orientation Decision Flowchart

```mermaid
flowchart TD
    A["Compute cross = (Q.x−P.x)·(R.y−P.y) − (Q.y−P.y)·(R.x−P.x)"] --> B{cross > 0?}
    B -- Yes --> C["Counter-Clockwise\n(Left Turn)"]
    B -- No --> D{cross < 0?}
    D -- Yes --> E["Clockwise\n(Right Turn)"]
    D -- No --> F["Collinear\n(cross = 0)"]

    style C fill:#cfc,stroke:#393
    style E fill:#fcc,stroke:#933
    style F fill:#ffc,stroke:#993
```

---

## 2. Convex Hull — Step-by-Step Graham Scan

### 2.1 Input

```
  Points:  A(0,0)  B(4,0)  C(5,2)  D(4,4)  E(1,4)  F(2,1)  G(3,3)

      y
   5  │
   4  │  E           D
   3  │        G
   2  │              C
   1  │     F
   0  A─────B──────────── x
      0  1  2  3  4  5
```

### 2.2 Step 1 — Find Anchor

Choose the point with the **lowest y-coordinate** (break ties by leftmost x).

```
  Anchor = A(0,0)   ← lowest y

      y
   4  │  E           D
   3  │        G
   2  │              C
   1  │     F
   0  ★─────B──────────── x      ★ = anchor
      0  1  2  3  4  5
```

### 2.3 Step 2 — Sort by Polar Angle from Anchor

Compute angle of each point relative to A:

```
  Point  │ Angle from A (degrees)  │ Distance from A
  ───────┼─────────────────────────┼────────────────
  B(4,0) │   0.0°                  │  4.00
  F(2,1) │  26.6°                  │  2.24
  C(5,2) │  21.8°                  │  5.39
  G(3,3) │  45.0°                  │  4.24
  D(4,4) │  45.0°                  │  5.66
  E(1,4) │  76.0°                  │  4.12

  Sorted order: B(4,0)  C(5,2)  F(2,1)  G(3,3)  D(4,4)  E(1,4)

  Wait — let's recalculate carefully:
  B: atan2(0,4) = 0°         C: atan2(2,5) ≈ 21.8°
  F: atan2(1,2) ≈ 26.6°     G: atan2(3,3) = 45.0°
  D: atan2(4,4) = 45.0°     E: atan2(4,1) ≈ 76.0°

  Sorted: B(4,0), C(5,2), F(2,1), G(3,3), D(4,4), E(1,4)
  Tie at 45°: G(dist 4.24) before D(dist 5.66)
```

### 2.4 Step 3 — Stack-Based Construction

We process each sorted point and maintain a stack (the hull-so-far).
At each step we check: does adding this point create a **left turn** (CCW)?
If not, pop the previous point.

```
  ┌─────────────────────────────────────────────────────────────────────┐
  │ Step │ Process │ Action            │ Stack (bottom → top)           │
  ├──────┼─────────┼───────────────────┼────────────────────────────────┤
  │  0   │  init   │ push A            │ [A]                            │
  │  1   │  B(4,0) │ push B            │ [A, B]                         │
  │  2   │  C(5,2) │ A→B→C is CCW      │ [A, B, C]                      │
  │      │         │ push C            │                                │
  │  3   │  F(2,1) │ B→C→F is CW       │ pop C → [A, B]                 │
  │      │         │ A→B→F is CCW      │ push F → [A, B, F]             │
  │  4   │  G(3,3) │ B→F→G is CCW      │ [A, B, F, G]                   │
  │      │         │ push G            │                                │
  │  5   │  D(4,4) │ F→G→D is CCW      │ [A, B, F, G, D]                │
  │      │         │ push D            │                                │
  │  6   │  E(1,4) │ G→D→E is CCW      │ push E → [A, B, F, G, D, E]   │
  └─────────────────────────────────────────────────────────────────────┘

  Hmm, F is interior.  The stack-based algorithm using ≤ 0 for the pop
  condition (popping on CW *and* collinear) should handle this.  Let us
  re-examine step 4 more carefully:

  Step 4: process G(3,3)
    cross(B, F, G) = (2-4)*(3-0) - (1-0)*(3-4) = (-2)(3) - (1)(-1) = -6+1 = -5 < 0  → CW
    Pop F.  Stack = [A, B]
    cross(A, B, G) = (4-0)*(3-0) - (0-0)*(3-0) = 12 > 0 → CCW
    Push G.  Stack = [A, B, G]

  Corrected trace:

  ┌─────────────────────────────────────────────────────────────────────┐
  │ Step │ Process │ Cross-product check │ Action     │ Stack           │
  ├──────┼─────────┼─────────────────────┼────────────┼─────────────────┤
  │  0   │  init   │                     │ push A     │ [A]             │
  │  1   │  B(4,0) │                     │ push B     │ [A, B]          │
  │  2   │  C(5,2) │ A→B→C: +8  (CCW)   │ push C     │ [A, B, C]       │
  │  3   │  F(2,1) │ B→C→F: −7  (CW)    │ pop C      │ [A, B]          │
  │      │         │ A→B→F: +4  (CCW)   │ push F     │ [A, B, F]       │
  │  4   │  G(3,3) │ B→F→G: −5  (CW)    │ pop F      │ [A, B]          │
  │      │         │ A→B→G: +12 (CCW)   │ push G     │ [A, B, G]       │
  │  5   │  D(4,4) │ B→G→D: +4  (CCW)   │ push D     │ [A, B, G, D]    │
  │  6   │  E(1,4) │ G→D→E: +12 (CCW)   │ push E     │ [A, B, G, D, E] │
  └─────────────────────────────────────────────────────────────────────┘

  Wait, G is also not on the true hull. The true convex hull of these
  points is A(0,0) B(4,0) C(5,2) D(4,4) E(1,4).

  The issue is that popping C at step 3 was wrong — C IS on the hull.
  Let's recheck: cross(B, C, F):
    B=(4,0) C=(5,2) F=(2,1)
    = (5-4)*(1-0) - (2-0)*(2-4) = 1*1 - 2*(-2) = 1+4 = 5 > 0 → CCW!
    So we should NOT pop C.

  Revised trace with correct arithmetic:

  ┌─────────────────────────────────────────────────────────────────────┐
  │ Step │ Process │ Check (top-2→top-1→new)  │ Action │ Stack          │
  ├──────┼─────────┼──────────────────────────┼────────┼────────────────┤
  │  0   │  init   │                          │push A  │ [A]            │
  │  1   │ B(4,0)  │                          │push B  │ [A, B]         │
  │  2   │ C(5,2)  │ A→B→C = +8  CCW ✓       │push C  │ [A, B, C]      │
  │  3   │ F(2,1)  │ B→C→F = +5  CCW ✓       │push F  │ [A, B, C, F]   │
  │  4   │ G(3,3)  │ C→F→G = −1  CW ✗       │pop F   │ [A, B, C]      │
  │      │         │ B→C→G = +1  CCW ✓       │push G  │ [A, B, C, G]   │
  │  5   │ D(4,4)  │ C→G→D = −2  CW ✗       │pop G   │ [A, B, C]      │
  │      │         │ B→C→D = +2  CCW ✓       │push D  │ [A, B, C, D]   │
  │  6   │ E(1,4)  │ C→D→E = +15 CCW ✓       │push E  │ [A, B, C, D, E]│
  └─────────────────────────────────────────────────────────────────────┘

  Final Hull:  A(0,0) → B(4,0) → C(5,2) → D(4,4) → E(1,4)   ✓
```

### 2.5 Final Hull Visualization

```
      y
   5  │
   4  │  E───────────D
   3  │  │            │
   2  │  │            C
   1  │  │           ╱
   0  A─────────B──╱──── x
      0  1  2  3  4  5

  Hull (CCW): A → B → C → D → E → (back to A)

  Interior points F(2,1) and G(3,3) were correctly excluded.

  Legend:
    Hull vertices ── connected by edges
    F, G          ── interior points (popped from the stack)
```

### 2.6 Mermaid — Graham Scan Algorithm Flow

```mermaid
flowchart TD
    S["Start: n points"] --> A["Find anchor P₀\n(lowest y, then leftmost x)"]
    A --> B["Sort remaining points\nby polar angle w.r.t. P₀"]
    B --> C["Initialize stack = [P₀, sorted₁]"]
    C --> D{"More points?"}
    D -- No --> H["Return stack\nas convex hull"]
    D -- Yes --> E["Take next point Pᵢ"]
    E --> F{"orient(stack[-2],\nstack[-1], Pᵢ)\n<= 0 ?"}
    F -- "Yes (CW or collinear)" --> G["Pop stack[-1]\n(not on hull)"]
    G --> F
    F -- "No (CCW / left turn)" --> I["Push Pᵢ"]
    I --> D

    style A fill:#cff,stroke:#099
    style G fill:#fcc,stroke:#933
    style I fill:#cfc,stroke:#393
    style H fill:#fcf,stroke:#939
```

---

## 3. Closest Pair of Points — Divide and Conquer

### 3.1 Overview

**Problem:** Find the pair among n points with the smallest Euclidean distance.

| Approach          | Time        | Space |
|-------------------|-------------|-------|
| Brute force       | O(n²)       | O(1)  |
| Divide & conquer  | O(n log n)  | O(n)  |

### 3.2 Divide Step

Sort points by x-coordinate. Split into two halves at the median.

```
  All points sorted by x:

  ·   ·  · ·  |  · ·   ·  ·
               |
  ←── Left ──→|←── Right ──→
               |
          median x

  Recursively find:
    δ_L = closest pair in Left
    δ_R = closest pair in Right
    δ   = min(δ_L, δ_R)
```

### 3.3 Combine Step — The Strip

After the recursive calls, the closest pair might still straddle the
dividing line. We only need to check points within distance δ of the
median line — this is the **strip**.

```
  The 2δ-wide strip around the median line:

       δ       δ
    ←──┤  ├──→
       │  │
   ·   │· │ ·       ·
  ·    │  │    ·
       │ ·│ ·
   ·   │· │        ·
       │  │  ·
       │  │
       median

  Only these points (inside the strip) need cross-boundary checking.
```

### 3.4 Why Only 7 Neighbors?

For each point p in the strip (sorted by y), we compare p to at most the
next 7 points. This is because in a δ×2δ rectangle, at most 8 points can
be packed such that all pairwise distances are ≥ δ.

```
  The δ × 2δ bounding box for a point p:

  ┌─────────────────────────┐  ─┬─
  │         δ      │    δ   │   │
  │                │        │   │
  │   at most 4    │ at most│   │  2δ
  │   points in    │ 4 in   │   │
  │   left half    │ right  │   │
  │                │        │   │
  │────────────────p────────│  ─┴─
  │                │        │
  └─────────────────────────┘
       ←── δ ──→ ← δ ─→

  Each δ/2 × δ/2 sub-square can hold at most 1 point
  (since any two points within would be closer than δ,
  contradicting δ being the min from recursive calls).

  Total sub-squares = 2 × 4 = 8  →  at most 8 points
  Excluding p itself → compare with at most 7 others.
```

### 3.5 Full Algorithm — Visual Trace

```
  Example: 8 points

  Points (sorted by x):
  P₁(1,5) P₂(2,2) P₃(3,8) P₄(4,4) | P₅(6,3) P₆(7,7) P₇(8,1) P₈(9,6)

  ════════════════════════════════════════════════════════════════════

  LEVEL 1 — Split at median x = 4.5

  Left:  {P₁, P₂, P₃, P₄}          Right: {P₅, P₆, P₇, P₈}

  ════════════════════════════════════════════════════════════════════

  LEVEL 2 (Left) — Split at x = 2.5

  LL: {P₁(1,5), P₂(2,2)}           LR: {P₃(3,8), P₄(4,4)}
  δ_LL = dist(P₁,P₂)               δ_LR = dist(P₃,P₄)
       = √(1+9) = √10 ≈ 3.16            = √(1+16) = √17 ≈ 4.12

  δ_Left = min(3.16, 4.12) = 3.16
  Strip check: points within 3.16 of x = 2.5  →  all four points
  Check cross-boundary pairs → no closer pair found.
  δ_Left = 3.16

  ════════════════════════════════════════════════════════════════════

  LEVEL 2 (Right) — Split at x = 7.5

  RL: {P₅(6,3), P₆(7,7)}           RR: {P₇(8,1), P₈(9,6)}
  δ_RL = dist(P₅,P₆)               δ_RR = dist(P₇,P₈)
       = √(1+16) = √17 ≈ 4.12           = √(1+25) = √26 ≈ 5.10

  δ_Right = min(4.12, 5.10) = 4.12
  Strip: within 4.12 of x = 7.5 → {P₅, P₆, P₇, P₈}
  Check: dist(P₆,P₈) = √(4+1) = √5 ≈ 2.24  ← CLOSER!
  δ_Right = 2.24

  ════════════════════════════════════════════════════════════════════

  BACK TO LEVEL 1

  δ = min(δ_Left, δ_Right) = min(3.16, 2.24) = 2.24
  Strip: points within 2.24 of x = 4.5 → {P₄(4,4), P₅(6,3)}
  dist(P₄, P₅) = √(4+1) = √5 ≈ 2.24  (tied with current δ)

  ANSWER:  δ = √5 ≈ 2.24   (pair: P₆ & P₈  or  P₄ & P₅)
```

### 3.6 Mermaid — Recursion Diagram

```mermaid
flowchart TD
    A["All 8 points\nsorted by x"] --> B["Left half\nP₁ P₂ P₃ P₄"]
    A --> C["Right half\nP₅ P₆ P₇ P₈"]

    B --> D["LL: P₁ P₂\nδ=√10≈3.16"]
    B --> E["LR: P₃ P₄\nδ=√17≈4.12"]
    B --> F["δ_Left = 3.16"]

    C --> G["RL: P₅ P₆\nδ=√17≈4.12"]
    C --> H["RR: P₇ P₈\nδ=√26≈5.10"]
    C --> I["δ_Right = 2.24\n(strip found P₆,P₈)"]

    F --> J["Merge:\nδ = min(3.16, 2.24) = 2.24\nStrip check → no improvement"]
    I --> J
    J --> K["Answer: δ = √5 ≈ 2.24"]

    style K fill:#cfc,stroke:#393
    style D fill:#eef,stroke:#66c
    style E fill:#eef,stroke:#66c
    style G fill:#eef,stroke:#66c
    style H fill:#eef,stroke:#66c
```

---

## 4. Sweep Line for Line Segment Intersection

### 4.1 Problem

Given **n** line segments in the plane, report all **k** intersection points.

| Approach                | Time             | Space   |
|-------------------------|------------------|---------|
| Brute force (all pairs) | O(n²)            | O(1)    |
| Bentley-Ottmann sweep   | O((n+k) log n)   | O(n+k)  |

### 4.2 Setup

The sweep line moves **left to right**. We maintain two structures:

- **Event Queue** (min-heap or balanced BST, keyed by x):
  Stores left endpoints, right endpoints, and discovered intersection points.
- **Status Structure** (balanced BST, keyed by y at sweep x):
  Stores active segments ordered by their y-coordinate at the sweep line.

### 4.3 Event Types

```
  ┌───────────────────────────────────────────────────────────────┐
  │                                                               │
  │  LEFT ENDPOINT  (segment begins)                              │
  │    → Insert segment into status                               │
  │    → Check intersection with neighbor above                   │
  │    → Check intersection with neighbor below                   │
  │                                                               │
  │  RIGHT ENDPOINT  (segment ends)                               │
  │    → Remove segment from status                               │
  │    → Check if former upper and lower neighbors intersect      │
  │                                                               │
  │  INTERSECTION POINT  (two segments cross)                     │
  │    → Report the intersection                                  │
  │    → Swap the two segments in the status                      │
  │    → Check new upper segment with its new upper neighbor      │
  │    → Check new lower segment with its new lower neighbor      │
  │                                                               │
  └───────────────────────────────────────────────────────────────┘
```

### 4.4 Complete Walkthrough

Consider four segments:

```
  S₁: (1,4)──(8,1)        (slopes down)
  S₂: (2,1)──(7,5)        (slopes up)
  S₃: (3,3)──(9,3)        (horizontal)
  S₄: (5,5)──(10,2)       (slopes down)

      y
   6  │
   5  │  ╲S₄            S₂╱
   4  │ S₁╲           ╱
   3  │    ╲   S₃────────────
   2  │     ╲╱
   1  │   S₂╱  ╲S₁
   0  └──────────────────────── x
      0  1  2  3  4  5  6  7  8  9  10
```

#### Events sorted by x-coordinate:

```
  ┌───────┬──────────────┬────────────────────────┐
  │  x    │ Event Type   │ Segment                │
  ├───────┼──────────────┼────────────────────────┤
  │  1    │ Left endpt   │ S₁                     │
  │  2    │ Left endpt   │ S₂                     │
  │  3    │ Left endpt   │ S₃                     │
  │  5    │ Left endpt   │ S₄                     │
  │  7    │ Right endpt  │ S₂                     │
  │  8    │ Right endpt  │ S₁                     │
  │  9    │ Right endpt  │ S₃                     │
  │ 10    │ Right endpt  │ S₄                     │
  └───────┴──────────────┴────────────────────────┘
  (Intersection events are discovered and inserted dynamically.)
```

#### Processing:

```
  ══════════════════════════════════════════════════════════════════
  EVENT x=1: Left endpoint of S₁
  ══════════════════════════════════════════════════════════════════

  Status (ordered by y at x=1):
  ┌──────────┐
  │ S₁ (y=4) │
  └──────────┘

  No neighbors → no intersection checks.

  ══════════════════════════════════════════════════════════════════
  EVENT x=2: Left endpoint of S₂
  ══════════════════════════════════════════════════════════════════

  S₁ at x=2: y = 4 − (3/7)·1 ≈ 3.57
  S₂ at x=2: y = 1

  Status:
  ┌──────────────┐
  │ S₁ (y≈3.57)  │   ← upper
  │ S₂ (y=1)     │   ← lower
  └──────────────┘

  S₂ is below S₁.  Check S₁ ∩ S₂ → they DO intersect.
  Compute intersection point: approximately (3.2, 3.1)
  Insert intersection event at x≈3.2 into event queue.

  ══════════════════════════════════════════════════════════════════
  EVENT x=3: Left endpoint of S₃
  ══════════════════════════════════════════════════════════════════

  S₁ at x=3: y ≈ 3.14
  S₂ at x=3: y ≈ 1.8
  S₃ at x=3: y = 3

  Status (by y at x=3):
  ┌──────────────┐
  │ S₁ (y≈3.14)  │
  │ S₃ (y=3)     │   ← inserted between S₁ and S₂
  │ S₂ (y≈1.8)   │
  └──────────────┘

  Check S₁ ∩ S₃ → they intersect (S₁ crosses y=3).
  Check S₃ ∩ S₂ → they intersect (S₂ crosses y=3).
  Insert those intersection events into the queue.

  ══════════════════════════════════════════════════════════════════
  EVENT x≈3.2: Intersection of S₁ and S₃
  ══════════════════════════════════════════════════════════════════

  Report intersection.  Swap S₁ and S₃ in status.

  Status after swap:
  ┌──────────────┐
  │ S₃ (now above)│
  │ S₁ (now below)│
  │ S₂            │
  └──────────────┘

  Check new neighbors:
    S₃ has no upper neighbor → nothing.
    S₁ is now adjacent to S₂ → already have that intersection event.

  ══════════════════════════════════════════════════════════════════
  ... (processing continues for remaining events) ...
  ══════════════════════════════════════════════════════════════════
```

### 4.5 Status Structure Transitions — Diagram

```
   x=1          x=2          x=3         x≈3.2        x=5
                                         (S₁∩S₃)
  ┌────┐      ┌────┐      ┌────┐       ┌────┐       ┌────┐
  │ S₁ │      │ S₁ │      │ S₁ │       │ S₃ │       │ S₄ │
  └────┘      │ S₂ │      │ S₃ │       │ S₁ │       │ S₃ │
              └────┘      │ S₂ │       │ S₂ │       │ S₁ │
                          └────┘       └────┘       │ S₂ │
                                                    └────┘
  1 active    2 active    3 active     3 active     4 active
  segment     segments    segments     (swapped)    segments
```

### 4.6 Mermaid — Bentley-Ottmann Flow

```mermaid
flowchart TD
    Init["Initialize:\n- Event queue with all endpoints\n- Empty status BST"] --> Loop{"Event queue\nempty?"}
    Loop -- No --> Extract["Extract next event\n(smallest x)"]
    Extract --> Type{"Event type?"}

    Type -- "Left endpoint\nof segment S" --> Insert["Insert S into status BST\n(ordered by y at sweep x)"]
    Insert --> ChkNbr1["Check S ∩ upper_neighbor\nCheck S ∩ lower_neighbor"]
    ChkNbr1 --> AddEvt1["If intersection found:\nadd to event queue"]
    AddEvt1 --> Loop

    Type -- "Right endpoint\nof segment S" --> FindNbr["Let A = upper_neighbor\nLet B = lower_neighbor"]
    FindNbr --> Remove["Remove S from status"]
    Remove --> ChkNbr2["Check A ∩ B\n(now newly adjacent)"]
    ChkNbr2 --> AddEvt2["If intersection found:\nadd to event queue"]
    AddEvt2 --> Loop

    Type -- "Intersection of\nsegments S₁, S₂" --> Report["Report intersection point"]
    Report --> Swap["Swap S₁, S₂ in status"]
    Swap --> ChkNbr3["Check S₁ with new neighbor\nCheck S₂ with new neighbor"]
    ChkNbr3 --> AddEvt3["If new intersection found:\nadd to event queue"]
    AddEvt3 --> Loop

    Loop -- Yes --> Done["All intersections\nreported ✓"]

    style Done fill:#cfc,stroke:#393
    style Report fill:#fcf,stroke:#939
```

---

## Summary — When to Use Each Technique

```
  ┌────────────────────────┬────────────────────────────────────────┐
  │ Technique              │ Use When                               │
  ├────────────────────────┼────────────────────────────────────────┤
  │ Orientation test       │ Building block for almost everything   │
  │ Convex hull            │ Bounding shapes, collision detection,  │
  │                        │ farthest pair (rotating calipers)      │
  │ Closest pair (D&C)     │ n > ~1000 points; need guaranteed      │
  │                        │ O(n log n)                             │
  │ Sweep line             │ Reporting all intersections among many │
  │                        │ segments efficiently                   │
  │ k-d tree / quadtree    │ Repeated nearest-neighbor or range     │
  │                        │ queries on a (mostly) static set       │
  └────────────────────────┴────────────────────────────────────────┘
```
