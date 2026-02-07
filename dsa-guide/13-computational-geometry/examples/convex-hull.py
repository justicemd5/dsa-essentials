"""
Convex Hull — Graham Scan Implementation
==========================================

Purpose:
    Implement the Graham Scan algorithm to compute the convex hull of a set
    of 2D points.  The convex hull is the smallest convex polygon enclosing
    all given points — imagine stretching a rubber band around nails on a
    board.

Key Concepts:
    - ORIENTATION TEST: The cross-product sign of vectors (P→Q) and (P→R)
      determines whether the triple (P, Q, R) turns left (counter-clockwise),
      right (clockwise), or is collinear.
    - POLAR-ANGLE SORT: All points are sorted by their angle relative to the
      lowest anchor point.  This guarantees a counter-clockwise traversal.
    - STACK-BASED CONSTRUCTION: Points are pushed onto a stack; whenever the
      last three points make a non-left turn, the middle point is popped
      (it cannot be on the hull).

    Time:  O(n log n) — dominated by the polar-angle sort.
    Space: O(n)       — for the sorted list and the output hull.

Expected Output:
    === Orientation Test Demo ===
    (three-point orientation results)

    === Graham Scan — Example 1: Simple Square + Interior ===
    Input points: [...]
    Convex hull (CCW): [...]
    (ASCII visualization)

    === Graham Scan — Example 2: Triangle with Collinear Points ===
    Input points: [...]
    Convex hull (CCW): [...]
    (ASCII visualization)

    === Graham Scan — Example 3: Larger Random-ish Set ===
    Input points: [...]
    Convex hull (CCW): [...]
    (ASCII visualization)

    === Step-by-Step Trace ===
    (detailed push/pop trace for a sample input)

    === All tests passed! ===
"""

from __future__ import annotations
import math


# ──────────────────────────────────────────────────────────────────────────
# Orientation helpers
# ──────────────────────────────────────────────────────────────────────────

def cross(o: tuple, a: tuple, b: tuple) -> float:
    """Return the cross product of vectors OA and OB.

    Positive → counter-clockwise (left turn)
    Zero     → collinear
    Negative → clockwise (right turn)
    """
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def orientation(p: tuple, q: tuple, r: tuple) -> str:
    """Human-readable orientation of the ordered triple (p, q, r)."""
    val = cross(p, q, r)
    if val > 0:
        return "CCW"
    elif val < 0:
        return "CW"
    return "COLLINEAR"


def dist_sq(a: tuple, b: tuple) -> float:
    """Squared Euclidean distance (avoids unnecessary sqrt)."""
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


# ──────────────────────────────────────────────────────────────────────────
# Graham Scan
# ──────────────────────────────────────────────────────────────────────────

def graham_scan(points: list[tuple]) -> list[tuple]:
    """Compute the convex hull using Graham Scan.

    Parameters
    ----------
    points : list of (x, y) tuples
        The input point set (at least 3 non-collinear points expected).

    Returns
    -------
    list of (x, y) tuples
        Vertices of the convex hull in counter-clockwise order, starting
        from the lowest (then leftmost) point.
    """
    # ── Step 0: Trivial cases ─────────────────────────────────────────
    pts = list(set(points))  # remove duplicates
    n = len(pts)
    if n < 3:
        return sorted(pts)  # degenerate: return the points themselves

    # ── Step 1: Find the anchor — lowest y, then leftmost x ──────────
    anchor = min(pts, key=lambda p: (p[1], p[0]))

    # ── Step 2: Sort by polar angle w.r.t. anchor ────────────────────
    def polar_key(p):
        """Sort key: (angle, distance) from anchor."""
        angle = math.atan2(p[1] - anchor[1], p[0] - anchor[0])
        return (angle, dist_sq(anchor, p))

    rest = [p for p in pts if p != anchor]
    rest.sort(key=polar_key)

    # Among points with the same polar angle, keep only the farthest
    # (except for the last group, which we keep the closest — so that
    # the hull closes cleanly).  A simpler approach: just let the main
    # loop handle collinear points by using strict inequality (<= 0).

    # ── Step 3: Stack-based hull construction ─────────────────────────
    hull: list[tuple] = [anchor]

    for p in rest:
        # Pop while the last turn is clockwise or collinear
        while len(hull) >= 2 and cross(hull[-2], hull[-1], p) <= 0:
            hull.pop()
        hull.append(p)

    return hull


def graham_scan_traced(points: list[tuple]) -> list[tuple]:
    """Graham Scan with a printed step-by-step trace.

    Same algorithm as ``graham_scan`` but prints every push/pop decision
    for educational purposes.  Returns the hull.
    """
    pts = list(set(points))
    n = len(pts)
    if n < 3:
        return sorted(pts)

    anchor = min(pts, key=lambda p: (p[1], p[0]))
    rest = [p for p in pts if p != anchor]
    rest.sort(key=lambda p: (math.atan2(p[1] - anchor[1],
                                         p[0] - anchor[0]),
                              dist_sq(anchor, p)))

    hull = [anchor]
    print(f"  Anchor (start): {anchor}")
    print(f"  Sorted order:   {rest}\n")

    for i, p in enumerate(rest):
        while len(hull) >= 2 and cross(hull[-2], hull[-1], p) <= 0:
            removed = hull.pop()
            turn = orientation(hull[-1] if hull else anchor, removed, p)
            print(f"  Step {i+1}: POP  {removed}  "
                  f"(turn {hull[-1]}→{removed}→{p} is {turn})")
        hull.append(p)
        print(f"  Step {i+1}: PUSH {p}  → hull = {hull}")

    print(f"\n  Final hull: {hull}")
    return hull


# ──────────────────────────────────────────────────────────────────────────
# ASCII Visualization
# ──────────────────────────────────────────────────────────────────────────

def visualize(points: list[tuple], hull: list[tuple],
              width: int = 52, height: int = 20) -> str:
    """Return an ASCII-art plot showing all points and the hull boundary.

    Hull vertices are shown as '*', interior points as '·', and hull edges
    are drawn with a simple rasterization.
    """
    if not points:
        return "(empty point set)"

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    # Avoid division by zero for degenerate ranges
    range_x = max_x - min_x if max_x != min_x else 1
    range_y = max_y - min_y if max_y != min_y else 1

    # Add a small margin
    margin = 2
    plot_w = width - 2 * margin
    plot_h = height - 2

    def to_grid(px, py):
        gx = margin + int((px - min_x) / range_x * (plot_w - 1))
        gy = (height - 1 - margin) - int((py - min_y) / range_y * (plot_h - 1))
        return gx, gy

    grid = [[' '] * width for _ in range(height)]

    # Draw hull edges using Bresenham-like line drawing
    hull_set = set(hull)
    edge_cells = set()
    if len(hull) >= 2:
        for i in range(len(hull)):
            p1 = hull[i]
            p2 = hull[(i + 1) % len(hull)]
            gx1, gy1 = to_grid(p1[0], p1[1])
            gx2, gy2 = to_grid(p2[0], p2[1])
            # Simple line rasterization
            steps = max(abs(gx2 - gx1), abs(gy2 - gy1), 1)
            for s in range(steps + 1):
                t = s / steps
                cx = int(gx1 + t * (gx2 - gx1))
                cy = int(gy1 + t * (gy2 - gy1))
                if 0 <= cx < width and 0 <= cy < height:
                    edge_cells.add((cx, cy))
                    if grid[cy][cx] == ' ':
                        grid[cy][cx] = '-'

    # Plot points
    for p in points:
        gx, gy = to_grid(p[0], p[1])
        if 0 <= gx < width and 0 <= gy < height:
            grid[gy][gx] = '*' if p in hull_set else '·'

    lines = ['  ' + ''.join(row) for row in grid]
    return '\n'.join(lines)


# ──────────────────────────────────────────────────────────────────────────
# Tests
# ──────────────────────────────────────────────────────────────────────────

def run_tests():
    """Verify the Graham Scan implementation against known results."""
    passed = 0
    failed = 0

    def check(name, points, expected_hull_set):
        nonlocal passed, failed
        hull = graham_scan(points)
        if set(hull) == expected_hull_set:
            print(f"  PASS  {name}")
            passed += 1
        else:
            print(f"  FAIL  {name}")
            print(f"        Expected hull vertices: {expected_hull_set}")
            print(f"        Got:                    {set(hull)}")
            failed += 1

    # Test 1: Square
    check("Square",
          [(0, 0), (4, 0), (4, 4), (0, 4), (2, 2)],
          {(0, 0), (4, 0), (4, 4), (0, 4)})

    # Test 2: Triangle
    check("Triangle with interior",
          [(0, 0), (5, 0), (2, 4), (2, 1), (1, 1)],
          {(0, 0), (5, 0), (2, 4)})

    # Test 3: Collinear points on edge
    check("Collinear on bottom edge",
          [(0, 0), (2, 0), (4, 0), (4, 3), (0, 3)],
          {(0, 0), (4, 0), (4, 3), (0, 3)})

    # Test 4: All collinear
    hull_collinear = graham_scan([(0, 0), (1, 1), (2, 2), (3, 3)])
    if len(hull_collinear) <= 2:
        print("  PASS  All collinear (degenerate)")
        passed += 1
    else:
        print("  FAIL  All collinear (degenerate)")
        failed += 1

    # Test 5: Pentagon
    check("Pentagon",
          [(1, 0), (3, 0), (4, 2), (2, 4), (0, 2), (2, 1)],
          {(1, 0), (3, 0), (4, 2), (2, 4), (0, 2)})

    # Test 6: L-shape
    check("L-shape",
          [(0, 0), (3, 0), (3, 1), (1, 1), (1, 3), (0, 3)],
          {(0, 0), (3, 0), (3, 1), (1, 3), (0, 3)})

    print(f"\n  Results: {passed} passed, {failed} failed")
    return failed == 0


# ──────────────────────────────────────────────────────────────────────────
# Main — Demonstrations
# ──────────────────────────────────────────────────────────────────────────

def main():
    separator = "=" * 62

    # ── Demo 0: Orientation test ──────────────────────────────────────
    print(separator)
    print("  Orientation Test Demo")
    print(separator)
    triples = [
        ((0, 0), (4, 0), (2, 3), "should be CCW (left turn)"),
        ((0, 0), (4, 0), (2, -1), "should be CW (right turn)"),
        ((0, 0), (2, 2), (4, 4), "should be COLLINEAR"),
    ]
    for p, q, r, desc in triples:
        result = orientation(p, q, r)
        print(f"  orient{p}, {q}, {r}) = {result:>10}   ({desc})")
    print()

    # ── Demo 1: Simple square with interior point ─────────────────────
    print(separator)
    print("  Graham Scan — Example 1: Simple Square + Interior Point")
    print(separator)
    pts1 = [(0, 0), (4, 0), (4, 4), (0, 4), (2, 2)]
    hull1 = graham_scan(pts1)
    print(f"  Input points:       {pts1}")
    print(f"  Convex hull (CCW):  {hull1}")
    print()
    print(visualize(pts1, hull1))
    print()

    # ── Demo 2: Triangle with collinear points ────────────────────────
    print(separator)
    print("  Graham Scan — Example 2: Triangle with Collinear Points")
    print(separator)
    pts2 = [(0, 0), (6, 0), (3, 0), (3, 6), (1, 2), (5, 2)]
    hull2 = graham_scan(pts2)
    print(f"  Input points:       {pts2}")
    print(f"  Convex hull (CCW):  {hull2}")
    print()
    print(visualize(pts2, hull2))
    print()

    # ── Demo 3: Larger set ────────────────────────────────────────────
    print(separator)
    print("  Graham Scan — Example 3: Larger Point Set")
    print(separator)
    pts3 = [
        (1, 1), (2, 5), (3, 3), (5, 3), (3, 1),
        (6, 6), (7, 2), (8, 5), (0, 3), (4, 7),
        (5, 0), (9, 3), (6, 1), (2, 7), (8, 8),
    ]
    hull3 = graham_scan(pts3)
    print(f"  Input points ({len(pts3)} total):")
    for i in range(0, len(pts3), 5):
        print(f"    {pts3[i:i+5]}")
    print(f"  Convex hull (CCW):  {hull3}")
    print(f"  Hull size:          {len(hull3)} vertices")
    print()
    print(visualize(pts3, hull3))
    print()

    # ── Demo 4: Step-by-step trace ────────────────────────────────────
    print(separator)
    print("  Graham Scan — Step-by-Step Trace")
    print(separator)
    pts4 = [(0, 0), (4, 0), (4, 4), (0, 4), (2, 2), (1, 1)]
    print(f"  Input: {pts4}\n")
    hull4 = graham_scan_traced(pts4)
    print()

    # ── Tests ─────────────────────────────────────────────────────────
    print(separator)
    print("  Correctness Tests")
    print(separator)
    all_ok = run_tests()
    print()

    if all_ok:
        print("  === All tests passed! ===")
    else:
        print("  === Some tests FAILED ===")


if __name__ == "__main__":
    main()
