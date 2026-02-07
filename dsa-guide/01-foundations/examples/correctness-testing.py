"""
Correctness Testing — Property-Based Testing of a Sorting Algorithm
====================================================================

Purpose:
    Demonstrates how to verify algorithm correctness using property-based
    testing. Instead of checking specific input/output pairs, we verify
    that the output satisfies the *properties* that define a correct sort.

Key Concepts:
    - Property-based testing vs. example-based testing
    - The three properties of a correct sort:
        1. Output is a permutation of the input (same elements)
        2. Output is in non-decreasing order
        3. Output has the same length as input
    - Using random test generation for broader coverage

Expected Output:
    A report showing property verification across many random test cases,
    including edge cases.
"""

import random
from collections import Counter


# ── The algorithm under test ──
def selection_sort(arr):
    """
    Selection sort: repeatedly find the minimum and place it at the front.
    
    Time: O(n²)  Space: O(1)
    
    We deliberately use a simple sort so the focus is on *testing*, not the
    algorithm itself.
    """
    a = arr.copy()
    n = len(a)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if a[j] < a[min_idx]:
                min_idx = j
        a[i], a[min_idx] = a[min_idx], a[i]
    return a


# ── Property checks ──

def is_sorted(arr):
    """Property 1: The array is in non-decreasing order."""
    return all(arr[i] <= arr[i + 1] for i in range(len(arr) - 1))


def is_permutation(original, result):
    """Property 2: The result contains exactly the same elements as the input."""
    return Counter(original) == Counter(result)


def same_length(original, result):
    """Property 3: The result has the same length as the input."""
    return len(original) == len(result)


def verify_sort(sort_fn, test_input):
    """
    Verify all three properties of a correct sort.
    Returns (passed: bool, details: str).
    """
    result = sort_fn(test_input)

    checks = {
        "same_length":   same_length(test_input, result),
        "is_permutation": is_permutation(test_input, result),
        "is_sorted":     is_sorted(result),
    }

    all_passed = all(checks.values())
    return all_passed, checks, result


# ── Test generators ──

def generate_random_tests(num_tests=100, max_size=50, max_val=1000):
    """Generate random arrays for testing."""
    tests = []
    for _ in range(num_tests):
        size = random.randint(0, max_size)
        arr = [random.randint(-max_val, max_val) for _ in range(size)]
        tests.append(arr)
    return tests


def generate_edge_cases():
    """Generate known edge cases that often reveal bugs."""
    return [
        [],                          # empty array
        [1],                         # single element
        [2, 1],                      # two elements, reversed
        [1, 2],                      # two elements, sorted
        [5, 5, 5, 5],               # all duplicates
        [1, 2, 3, 4, 5],            # already sorted
        [5, 4, 3, 2, 1],            # reverse sorted
        [1, 3, 2, 3, 1],            # duplicates with unsorted
        list(range(100)),            # large sorted
        list(range(100, -1, -1)),    # large reverse sorted
        [0],                         # zero
        [-1, -2, -3, 0, 1, 2, 3],   # negative numbers
    ]


def main():
    print("╔══════════════════════════════════════════════════╗")
    print("║  Property-Based Correctness Testing for Sort     ║")
    print("╚══════════════════════════════════════════════════╝\n")

    random.seed(42)  # Reproducible results

    # ── Phase 1: Edge cases ──
    print("Phase 1: Edge Cases")
    print("-" * 40)
    edge_cases = generate_edge_cases()
    edge_pass = 0

    for i, tc in enumerate(edge_cases):
        passed, checks, result = verify_sort(selection_sort, tc)
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  Edge case {i+1:2d} (size={len(tc):3d}): {status}")
        if not passed:
            print(f"    Input:  {tc}")
            print(f"    Output: {result}")
            print(f"    Checks: {checks}")
        edge_pass += passed

    print(f"\n  Edge cases: {edge_pass}/{len(edge_cases)} passed\n")

    # ── Phase 2: Random tests ──
    print("Phase 2: Random Tests (100 cases)")
    print("-" * 40)
    random_tests = generate_random_tests(num_tests=100)
    random_pass = 0
    failures = []

    for i, tc in enumerate(random_tests):
        passed, checks, result = verify_sort(selection_sort, tc)
        random_pass += passed
        if not passed:
            failures.append((i, tc, result, checks))

    print(f"  Random tests: {random_pass}/{len(random_tests)} passed")

    if failures:
        print(f"\n  Failures:")
        for idx, inp, out, chk in failures[:5]:
            print(f"    Test {idx}: input={inp[:10]}... checks={chk}")
    else:
        print("  No failures detected.")

    # ── Summary ──
    total = len(edge_cases) + len(random_tests)
    total_pass = edge_pass + random_pass
    print(f"\n{'='*40}")
    print(f"TOTAL: {total_pass}/{total} tests passed")
    print(f"{'='*40}")


if __name__ == "__main__":
    main()
