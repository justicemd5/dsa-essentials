"""
Combinatorics Counting — Permutations, Combinations, and Catalan Numbers
=========================================================================

Purpose:
    Compute and verify fundamental combinatorial quantities that appear
    throughout algorithm analysis and data structure theory.

Key Concepts:
    - Factorials, permutations P(n,k), combinations C(n,k)
    - Pascal's triangle and its relationship to binomial coefficients
    - Catalan numbers and their appearances in CS (binary trees, parenthesizations)
    - Stirling's approximation for factorials

Expected Output:
    Tables of combinatorial values with verification, Pascal's triangle,
    and Catalan number applications.
"""

import math
from functools import lru_cache


# ── Core combinatorial functions ──

def factorial(n):
    """n! computed iteratively."""
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def permutations(n, k):
    """P(n, k) = n! / (n-k)! — ordered selections of k from n."""
    if k > n or k < 0:
        return 0
    result = 1
    for i in range(n, n - k, -1):
        result *= i
    return result


def combinations(n, k):
    """C(n, k) = n! / (k!(n-k)!) — unordered selections of k from n."""
    if k > n or k < 0:
        return 0
    k = min(k, n - k)  # Optimization: C(n,k) = C(n, n-k)
    result = 1
    for i in range(k):
        result = result * (n - i) // (i + 1)
    return result


@lru_cache(maxsize=None)
def catalan(n):
    """
    nth Catalan number: C_n = C(2n, n) / (n+1)
    
    Also satisfies: C_n = sum_{i=0}^{n-1} C_i * C_{n-1-i}
    """
    if n <= 1:
        return 1
    return combinations(2 * n, n) // (n + 1)


def stirling_approximation(n):
    """Stirling's approximation: n! ≈ √(2πn) * (n/e)^n"""
    if n == 0:
        return 1.0
    return math.sqrt(2 * math.pi * n) * (n / math.e) ** n


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Combinatorics — Counting for Algorithm Analysis         ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── 1. Factorial and Stirling's Approximation ──
    print("1. Factorials and Stirling's Approximation")
    print("─" * 50)
    print(f"  {'n':>4} | {'n! (exact)':>15} | {'Stirling':>15} | {'Ratio':>8}")
    print(f"  {'─'*4}─┼─{'─'*15}─┼─{'─'*15}─┼─{'─'*8}")
    for n in [1, 2, 5, 10, 15, 20]:
        exact = factorial(n)
        approx = stirling_approximation(n)
        ratio = approx / exact if exact > 0 else 0
        print(f"  {n:4d} | {exact:15d} | {approx:15.0f} | {ratio:8.6f}")
    print(f"\n  Note: Stirling's ratio → 1 as n → ∞\n")

    # ── 2. Permutations and Combinations ──
    print("2. Permutations P(n,k) and Combinations C(n,k)")
    print("─" * 50)
    print(f"  {'n':>3} {'k':>3} | {'P(n,k)':>10} | {'C(n,k)':>10} | Verification")
    print(f"  {'─'*3} {'─'*3}─┼─{'─'*10}─┼─{'─'*10}─┼─{'─'*20}")
    test_cases = [(5, 2), (5, 3), (10, 3), (10, 5), (20, 10), (52, 5)]
    for n, k in test_cases:
        p = permutations(n, k)
        c = combinations(n, k)
        # Verify: P(n,k) = C(n,k) * k!
        verify = "✓" if p == c * factorial(k) else "✗"
        print(f"  {n:3d} {k:3d} | {p:10d} | {c:10d} | P = C·k! {verify}")

    # ── 3. Pascal's Triangle ──
    print(f"\n3. Pascal's Triangle (first 8 rows)")
    print("─" * 50)
    print("   Each entry is C(n, k). Row n sums to 2^n.\n")
    for n in range(8):
        row = [combinations(n, k) for k in range(n + 1)]
        padding = " " * (3 * (7 - n))
        values = "  ".join(f"{v:3d}" for v in row)
        row_sum = sum(row)
        print(f"  {padding}{values}   (sum = {row_sum} = 2^{n})")

    # ── 4. Catalan Numbers ──
    print(f"\n4. Catalan Numbers")
    print("─" * 50)
    print("   C_n counts many structures in CS:\n")
    print(f"  {'n':>4} | {'C_n':>10} | Meaning")
    print(f"  {'─'*4}─┼─{'─'*10}─┼─{'─'*30}")

    catalan_meanings = [
        "1 empty tree",
        "1 single node",
        "2 binary trees with 2 nodes",
        "5 full parenthesizations of 4 items",
        "14 binary trees with 4 nodes",
        "42 non-crossing partitions of {1..5}",
        "132 paths in a 6×6 grid below diagonal",
        "429 binary trees with 7 nodes",
        "1430 triangulations of a 10-gon",
        "4862 ways to match 10 parentheses",
    ]
    for n in range(10):
        c = catalan(n)
        meaning = catalan_meanings[n] if n < len(catalan_meanings) else ""
        print(f"  {n:4d} | {c:10d} | {meaning}")

    # Verify Catalan recurrence: C_n = sum_{i=0}^{n-1} C_i * C_{n-1-i}
    print(f"\n  Verifying Catalan recurrence: C_n = Σ C_i · C_(n-1-i)")
    for n in range(1, 11):
        recurrence_sum = sum(catalan(i) * catalan(n - 1 - i) for i in range(n))
        formula = catalan(n)
        status = "✓" if recurrence_sum == formula else "✗"
        print(f"    C_{n:2d} = {formula:6d}  (recurrence = {recurrence_sum:6d}) {status}")

    # ── 5. Algorithmic relevance ──
    print(f"\n5. Why These Numbers Matter in Algorithms")
    print("─" * 50)
    print("""
    - 2^n subsets → brute-force search over all subsets is O(2^n)
    - n! permutations → brute-force TSP is O(n!)
    - C(n,k) → number of ways to choose k items (binomial coefficient)
    - Catalan(n) → number of distinct BSTs with n keys,
                   number of valid parenthesizations,
                   number of paths that don't cross the diagonal
    - Stirling's approximation → log(n!) ≈ n·log(n) - n,
                   which is why comparison sorts need Ω(n log n)
    """)


if __name__ == "__main__":
    main()
