"""
Induction Proofs — Programmatic Verification
==============================================

Purpose:
    Verify well-known summation identities by comparing the closed-form
    expression with the actual computed sum for many values of n.
    This is NOT a substitute for a mathematical proof, but a useful
    sanity check and demonstration of what induction proves.

Key Concepts:
    - Mathematical induction structure (base case → inductive step)
    - Common summation identities used in algorithm analysis
    - Difference between verification and proof

Expected Output:
    Each identity verified for n = 0..999 with pass/fail status.
"""

import math


def verify_identity(name, summation_fn, closed_form_fn, max_n=1000):
    """
    Verify that summation_fn(n) == closed_form_fn(n) for n = 0..max_n-1.
    """
    failures = []
    for n in range(max_n):
        actual = summation_fn(n)
        expected = closed_form_fn(n)
        if abs(actual - expected) > 1e-9:
            failures.append((n, actual, expected))

    status = "✓ PASS" if not failures else "✗ FAIL"
    print(f"  {status}  {name}  (tested n=0..{max_n - 1})")

    if failures:
        for n, a, e in failures[:3]:
            print(f"         n={n}: got {a}, expected {e}")

    return len(failures) == 0


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Programmatic Verification of Summation Identities       ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    results = []

    # ── Identity 1: Sum of first n natural numbers ──
    # ∑_{i=1}^{n} i = n(n+1)/2
    results.append(verify_identity(
        "∑ i  = n(n+1)/2",
        lambda n: sum(range(1, n + 1)),
        lambda n: n * (n + 1) // 2
    ))

    # ── Identity 2: Sum of squares ──
    # ∑_{i=1}^{n} i² = n(n+1)(2n+1)/6
    results.append(verify_identity(
        "∑ i² = n(n+1)(2n+1)/6",
        lambda n: sum(i * i for i in range(1, n + 1)),
        lambda n: n * (n + 1) * (2 * n + 1) // 6
    ))

    # ── Identity 3: Sum of cubes ──
    # ∑_{i=1}^{n} i³ = [n(n+1)/2]²
    results.append(verify_identity(
        "∑ i³ = [n(n+1)/2]²",
        lambda n: sum(i ** 3 for i in range(1, n + 1)),
        lambda n: (n * (n + 1) // 2) ** 2
    ))

    # ── Identity 4: Geometric series ──
    # ∑_{i=0}^{n} 2^i = 2^(n+1) - 1
    results.append(verify_identity(
        "∑ 2^i = 2^(n+1) - 1",
        lambda n: sum(2 ** i for i in range(n + 1)),
        lambda n: 2 ** (n + 1) - 1,
        max_n=30  # Keep manageable for large powers
    ))

    # ── Identity 5: Sum of odd numbers ──
    # ∑_{i=1}^{n} (2i-1) = n²
    results.append(verify_identity(
        "∑ (2i-1) = n²",
        lambda n: sum(2 * i - 1 for i in range(1, n + 1)),
        lambda n: n * n
    ))

    # ── Identity 6: Harmonic number bound ──
    # H_n = ∑_{i=1}^{n} 1/i ≈ ln(n) + γ  (Euler-Mascheroni constant)
    # Not exact, but we verify the sum is between ln(n) and ln(n)+1
    print("\n  ── Harmonic number bounds (not an equality) ──")
    gamma = 0.5772156649  # Euler-Mascheroni constant
    h_failures = 0
    for n in range(1, 1001):
        h_n = sum(1.0 / i for i in range(1, n + 1))
        lower = math.log(n)
        upper = math.log(n) + 1
        if not (lower <= h_n <= upper):
            h_failures += 1
    status = "✓ PASS" if h_failures == 0 else "✗ FAIL"
    print(f"  {status}  ln(n) ≤ H_n ≤ ln(n)+1  (tested n=1..1000)")
    results.append(h_failures == 0)

    # ── Summary ──
    passed = sum(results)
    total = len(results)
    print(f"\n{'='*50}")
    print(f"  {passed}/{total} identities verified")
    print(f"{'='*50}")

    # ── Educational note ──
    print("""
Note: This programmatic verification checks identities for specific values
of n. A mathematical proof by induction establishes the identity for ALL n:

  Proof structure for ∑ i = n(n+1)/2:
  
  Base case (n=1): 1 = 1·2/2 = 1  ✓
  
  Inductive step: Assume ∑_{i=1}^{k} i = k(k+1)/2.
  Then ∑_{i=1}^{k+1} i = k(k+1)/2 + (k+1) = (k+1)(k+2)/2  ✓
  
  By induction, the identity holds for all n ≥ 1.  □
""")


if __name__ == "__main__":
    main()
