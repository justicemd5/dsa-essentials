#!/usr/bin/env python3
"""
Randomized Quicksort — Complete Implementation Suite
=====================================================

Purpose:
    Demonstrate randomized quicksort and randomized selection (quickselect),
    two fundamental Las Vegas algorithms.  Randomized quicksort achieves
    expected O(n log n) comparisons on ANY input by choosing pivots uniformly
    at random, eliminating adversarial worst cases.  Quickselect finds the
    k-th smallest element in expected O(n) time by recursing on only one
    side of the partition.

Key Concepts:
    1. RANDOMIZED PIVOT SELECTION — defeats adversarial inputs.
    2. LOMUTO PARTITION SCHEME — simple, correct, easy to count comparisons.
    3. COMPARISON COUNTING — empirically verify the 2n·ln(n) ≈ 1.39·n·lg(n)
       expected comparison bound.
    4. DETERMINISTIC vs RANDOMIZED on adversarial inputs — dramatic difference.
    5. QUICKSELECT — expected O(n) selection of the k-th order statistic.
    6. CORRECTNESS VERIFICATION — random testing against Python's sorted().

Expected Output:
    ── Randomized Quicksort Demo ──
    Original : [38, 27, 43, 3, 9, 82, 10]
    Sorted   : [3, 9, 10, 27, 38, 43, 82]

    ── Deterministic vs Randomized on Adversarial Input ──
    Input: sorted array of size 500
    Deterministic QS comparisons : ~124750  (≈ n²/2)
    Randomized QS comparisons    : ~4800    (≈ 1.39·n·lg n)

    ── Comparison Count: Empirical vs Theoretical ──
    n =  1000 | Avg comparisons: ... | 2n·ln(n): ... | Ratio: ~1.0x
    n =  5000 | Avg comparisons: ... | 2n·ln(n): ... | Ratio: ~1.0x
    n = 10000 | Avg comparisons: ... | 2n·ln(n): ... | Ratio: ~1.0x

    ── Quickselect (Randomized Selection) ──
    Array: [7, 2, 9, 4, 1, 5, 8, 3, 6]
    k=1 (min)    → 1
    k=5 (median) → 5
    k=9 (max)    → 9

    ── Quickselect Comparison Count ──
    n = 10000 | Avg comparisons for median: ... | Ratio to n: ~3.4x

    ── Correctness Verification ──
    All 1000 random tests passed ✓
"""

from __future__ import annotations

import math
import random
import time
from typing import List, Tuple


# ─────────────────────────────────────────────────────────────────────────────
# 1.  PARTITION (Lomuto Scheme) with Comparison Counting
# ─────────────────────────────────────────────────────────────────────────────

def partition(arr: List[int], lo: int, hi: int,
              comparisons: List[int]) -> int:
    """
    Lomuto partition: rearrange arr[lo..hi] so that all elements ≤ pivot
    are to its left, and all elements > pivot are to its right.

    The pivot is arr[hi] (caller is responsible for swapping the chosen
    pivot to position hi before calling this function).

    comparisons[0] is incremented for every element-to-pivot comparison.

    Returns the final index of the pivot.

    Invariant maintained at each iteration:
        arr[lo..i]   ≤ pivot
        arr[i+1..j-1] > pivot
        arr[j..hi-1]  unexamined
        arr[hi]       = pivot
    """
    pivot = arr[hi]
    i = lo - 1  # boundary of the "≤ pivot" region

    for j in range(lo, hi):
        comparisons[0] += 1  # count each comparison
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    # Place the pivot in its correct position.
    arr[i + 1], arr[hi] = arr[hi], arr[i + 1]
    return i + 1


# ─────────────────────────────────────────────────────────────────────────────
# 2.  DETERMINISTIC QUICKSORT (first element as pivot)
# ─────────────────────────────────────────────────────────────────────────────

def quicksort_deterministic(arr: List[int], lo: int, hi: int,
                            comparisons: List[int]) -> None:
    """
    Classic quicksort using the FIRST element as pivot.

    This is vulnerable to adversarial inputs: on a sorted array of size n,
    every partition is maximally unbalanced (0 | pivot | n-1), leading to
    O(n²) comparisons.

    Used here for comparison against the randomized version.
    """
    if lo < hi:
        # Use first element as pivot → swap it to the end for Lomuto.
        arr[lo], arr[hi] = arr[hi], arr[lo]
        q = partition(arr, lo, hi, comparisons)
        quicksort_deterministic(arr, lo, q - 1, comparisons)
        quicksort_deterministic(arr, q + 1, hi, comparisons)


# ─────────────────────────────────────────────────────────────────────────────
# 3.  RANDOMIZED QUICKSORT
# ─────────────────────────────────────────────────────────────────────────────

def quicksort_randomized(arr: List[int], lo: int, hi: int,
                         comparisons: List[int]) -> None:
    """
    Randomized quicksort: pick a uniformly random pivot at each level.

    Expected comparisons: ≤ 2n·ln(n) ≈ 1.39·n·lg(n)   (for any input).
    Expected time:        O(n log n).
    Worst-case time:      O(n²) — but this occurs with probability 1/n!
                          for any fixed input.

    The key insight is that each pair of elements z_i, z_j (in sorted order)
    is compared with probability exactly 2/(j - i + 1), and by linearity
    of expectation the total is Σ Σ 2/(j-i+1) ≤ 2n·Hₙ ≈ 2n·ln(n).
    """
    if lo < hi:
        # ── Random pivot selection ──
        pivot_index = random.randint(lo, hi)
        arr[pivot_index], arr[hi] = arr[hi], arr[pivot_index]

        q = partition(arr, lo, hi, comparisons)
        quicksort_randomized(arr, lo, q - 1, comparisons)
        quicksort_randomized(arr, q + 1, hi, comparisons)


def randomized_quicksort(arr: List[int]) -> Tuple[List[int], int]:
    """
    Convenience wrapper: sort a copy of `arr` and return (sorted_arr, comparisons).
    """
    result = arr[:]
    comparisons = [0]
    if len(result) > 1:
        quicksort_randomized(result, 0, len(result) - 1, comparisons)
    return result, comparisons[0]


def deterministic_quicksort(arr: List[int]) -> Tuple[List[int], int]:
    """
    Convenience wrapper: sort a copy using deterministic (first-pivot) quicksort.
    """
    result = arr[:]
    comparisons = [0]
    if len(result) > 1:
        quicksort_deterministic(result, 0, len(result) - 1, comparisons)
    return result, comparisons[0]


# ─────────────────────────────────────────────────────────────────────────────
# 4.  QUICKSELECT (Randomized Selection)
# ─────────────────────────────────────────────────────────────────────────────

def quickselect(arr: List[int], lo: int, hi: int, k: int,
                comparisons: List[int]) -> int:
    """
    Find the k-th smallest element in arr[lo..hi] (1-indexed k).

    Like quicksort, but recurse on ONLY ONE side of the partition.

    Expected comparisons: ≤ 4n  (for median, ≈ 3.39n).
    Expected time:        O(n).
    Worst-case time:      O(n²) — extremely unlikely with random pivots.

    Algorithm:
        1. Pick a random pivot.
        2. Partition around it.
        3. If pivot's rank == k, return it.
        4. If k < rank, recurse LEFT.
        5. If k > rank, recurse RIGHT.
    """
    if lo == hi:
        return arr[lo]

    # ── Random pivot selection ──
    pivot_index = random.randint(lo, hi)
    arr[pivot_index], arr[hi] = arr[hi], arr[pivot_index]

    q = partition(arr, lo, hi, comparisons)
    rank = q - lo + 1  # rank of the pivot in arr[lo..hi]

    if k == rank:
        return arr[q]
    elif k < rank:
        return quickselect(arr, lo, q - 1, k, comparisons)
    else:
        return quickselect(arr, q + 1, hi, k - rank, comparisons)


def randomized_select(arr: List[int], k: int) -> Tuple[int, int]:
    """
    Convenience wrapper: find the k-th smallest element (1-indexed) in `arr`.
    Returns (element, comparison_count).
    """
    work = arr[:]
    comparisons = [0]
    result = quickselect(work, 0, len(work) - 1, k, comparisons)
    return result, comparisons[0]


# ─────────────────────────────────────────────────────────────────────────────
# 5.  COMPARISON COUNT ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def analyze_comparisons(sizes: List[int], trials: int = 20) -> None:
    """
    For each array size, run randomized quicksort `trials` times and compare
    the average comparison count against the theoretical bound 2n·ln(n).

    The theoretical analysis (CLRS Chapter 7 / Section 4.3 of the README)
    shows:
        E[comparisons] ≤ 2n·Hₙ ≈ 2n·ln(n) ≈ 1.386·n·lg(n)

    We expect the empirical average to be close to (but usually slightly
    below) 2n·ln(n), since the bound is not tight.
    """
    print("── Comparison Count: Empirical vs Theoretical ──")
    print(f"{'n':>7} | {'Avg Comps':>12} | {'2n·ln(n)':>12} | {'Ratio':>8}")
    print("-" * 50)

    for n in sizes:
        total_comps = 0
        for _ in range(trials):
            arr = list(range(n))
            random.shuffle(arr)
            _, comps = randomized_quicksort(arr)
            total_comps += comps

        avg_comps = total_comps / trials
        theoretical = 2 * n * math.log(n) if n > 1 else 0
        ratio = avg_comps / theoretical if theoretical > 0 else float('inf')
        print(f"{n:>7} | {avg_comps:>12.1f} | {theoretical:>12.1f} | {ratio:>7.3f}x")

    print()


def analyze_quickselect_comparisons(n: int = 10000, trials: int = 30) -> None:
    """
    Measure average comparisons for quickselect (finding the median)
    and compare to the theoretical expected O(n) bound.

    For the median, the expected number of comparisons is approximately
    3.39n (from the full analysis with harmonic numbers).
    """
    print("── Quickselect Comparison Count ──")
    k = n // 2  # median

    total_comps = 0
    for _ in range(trials):
        arr = list(range(n))
        random.shuffle(arr)
        _, comps = randomized_select(arr, k)
        total_comps += comps

    avg_comps = total_comps / trials
    ratio = avg_comps / n
    print(f"n = {n} | Avg comparisons for median: {avg_comps:.1f} "
          f"| Ratio to n: {ratio:.2f}x")
    print(f"  (Theoretical expected bound: ~3.39n = {3.39 * n:.1f})")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# 6.  ADVERSARIAL INPUT DEMONSTRATION
# ─────────────────────────────────────────────────────────────────────────────

def demonstrate_adversarial(n: int = 500) -> None:
    """
    Show the dramatic difference between deterministic and randomized
    quicksort on a sorted (adversarial) input.

    Deterministic QS with first-element pivot on sorted input:
        Every partition is [0 elements | pivot | n-1 elements]
        Total comparisons: (n-1) + (n-2) + ... + 1 = n(n-1)/2 ≈ n²/2

    Randomized QS on the same input:
        Expected comparisons: ≈ 2n·ln(n) — same as on any other input.
    """
    print("── Deterministic vs Randomized on Adversarial Input ──")
    print(f"Input: sorted array of size {n}")

    sorted_arr = list(range(n))

    # Deterministic (first-element pivot) on sorted input.
    _, det_comps = deterministic_quicksort(sorted_arr)
    expected_worst = n * (n - 1) // 2
    print(f"  Deterministic QS comparisons : {det_comps:>8}  "
          f"(theoretical n²/2 = {expected_worst})")

    # Randomized on the same sorted input (average of a few trials).
    trials = 10
    total = 0
    for _ in range(trials):
        _, rand_comps = randomized_quicksort(sorted_arr)
        total += rand_comps
    avg_rand = total / trials
    theoretical = 2 * n * math.log(n)
    print(f"  Randomized QS comparisons    : {avg_rand:>8.0f}  "
          f"(avg of {trials} trials; 2n·ln(n) ≈ {theoretical:.0f})")
    print(f"  Speedup factor               : {det_comps / avg_rand:>8.1f}x")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# 7.  STEP-BY-STEP TRACE
# ─────────────────────────────────────────────────────────────────────────────

def quicksort_traced(arr: List[int], lo: int, hi: int, depth: int = 0) -> None:
    """
    Randomized quicksort with detailed tracing of every pivot choice and
    partition result, to visualize how random pivots lead to balanced splits.
    """
    indent = "  " * depth
    sub = arr[lo:hi + 1]
    if lo >= hi:
        if lo == hi:
            print(f"{indent}Base case: [{arr[lo]}]")
        return

    pivot_index = random.randint(lo, hi)
    pivot_val = arr[pivot_index]
    print(f"{indent}QSort({sub})  pivot={pivot_val} (index {pivot_index})")

    arr[pivot_index], arr[hi] = arr[hi], arr[pivot_index]
    comps = [0]
    q = partition(arr, lo, hi, comps)
    left_part = arr[lo:q]
    right_part = arr[q + 1:hi + 1]
    print(f"{indent}  → {left_part} | [{arr[q]}] | {right_part}  "
          f"({comps[0]} comparisons)")

    quicksort_traced(arr, lo, q - 1, depth + 1)
    quicksort_traced(arr, q + 1, hi, depth + 1)


# ─────────────────────────────────────────────────────────────────────────────
# 8.  CORRECTNESS VERIFICATION
# ─────────────────────────────────────────────────────────────────────────────

def verify_correctness(num_tests: int = 1000, max_len: int = 200,
                       max_val: int = 100000) -> bool:
    """
    Run extensive random tests to verify both randomized quicksort and
    quickselect against known-correct results.

    For quicksort: compare against Python's sorted().
    For quickselect: compare against sorted(arr)[k-1].
    """
    print("── Correctness Verification ──")
    all_passed = True

    for test_num in range(num_tests):
        length = random.randint(0, max_len)
        arr = [random.randint(-max_val, max_val) for _ in range(length)]
        expected_sorted = sorted(arr)

        # ── Verify randomized quicksort ──
        result, _ = randomized_quicksort(arr)
        if result != expected_sorted:
            print(f"  FAIL (quicksort) test #{test_num}: {arr[:20]}...")
            all_passed = False

        # ── Verify quickselect ──
        if length > 0:
            k = random.randint(1, length)
            selected, _ = randomized_select(arr, k)
            expected_kth = expected_sorted[k - 1]
            if selected != expected_kth:
                print(f"  FAIL (quickselect) test #{test_num}: "
                      f"k={k}, got {selected}, expected {expected_kth}")
                all_passed = False

    if all_passed:
        print(f"All {num_tests} random tests passed ✓")
    else:
        print("Some tests FAILED — see details above.")

    return all_passed


# ─────────────────────────────────────────────────────────────────────────────
# 9.  MAIN — Demonstrations
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    # Increase recursion limit for large deterministic QS on sorted input.
    import sys
    sys.setrecursionlimit(10000)

    # ── Basic Demo ───────────────────────────────────────────────────────
    sample = [38, 27, 43, 3, 9, 82, 10]
    print("── Randomized Quicksort Demo ──")
    print(f"Original : {sample}")
    result, comps = randomized_quicksort(sample)
    print(f"Sorted   : {result}")
    print(f"Comparisons: {comps}")
    assert result == sorted(sample), "Quicksort produced wrong result!"
    print()

    # ── Adversarial Input ────────────────────────────────────────────────
    demonstrate_adversarial(n=500)

    # ── Comparison Count Analysis ────────────────────────────────────────
    analyze_comparisons(sizes=[100, 500, 1000, 5000, 10000], trials=20)

    # ── Quickselect Demo ─────────────────────────────────────────────────
    print("── Quickselect (Randomized Selection) ──")
    qs_arr = [7, 2, 9, 4, 1, 5, 8, 3, 6]
    print(f"Array: {qs_arr}")
    for k, label in [(1, "min"), (5, "median"), (9, "max")]:
        val, comps = randomized_select(qs_arr, k)
        print(f"  k={k} ({label:>6}) → {val}   ({comps} comparisons)")

    # Additional quickselect examples.
    print()
    large_qs = list(range(1, 101))
    random.shuffle(large_qs)
    for k in [1, 25, 50, 75, 100]:
        val, comps = randomized_select(large_qs, k)
        print(f"  n=100, k={k:>3} → {val:>3}   ({comps} comparisons)")
    print()

    # ── Quickselect Comparison Analysis ──────────────────────────────────
    analyze_quickselect_comparisons(n=10000, trials=30)

    # ── Step-by-Step Trace ───────────────────────────────────────────────
    trace_arr = [5, 1, 8, 3, 7, 2]
    print("── Step-by-Step Trace ──")
    print(f"Tracing randomized quicksort on {trace_arr}:\n")
    quicksort_traced(trace_arr, 0, len(trace_arr) - 1)
    print(f"\nFinal result: {trace_arr}")
    assert trace_arr == sorted([5, 1, 8, 3, 7, 2]), "Trace sort failed!"
    print()

    # ── Correctness Verification ─────────────────────────────────────────
    verify_correctness(num_tests=1000, max_len=200, max_val=100000)


if __name__ == "__main__":
    main()
