"""
Loop Invariant Demonstration — Insertion Sort with Explicit Invariant Checks
=============================================================================

Purpose:
    Demonstrates the concept of a loop invariant by instrumenting insertion
    sort to print and verify the invariant at each iteration.

Key Concepts:
    - Loop invariants: a property that holds before and after each loop iteration
    - How invariants help prove correctness
    - The three parts: Initialization, Maintenance, Termination

Invariant for Insertion Sort:
    At the start of each iteration j of the outer loop, the subarray A[0..j-1]
    consists of the elements originally in A[0..j-1] but in sorted order.

Expected Output:
    Step-by-step trace showing the array state and invariant verification
    at each iteration.
"""


def insertion_sort_with_invariant(arr):
    """
    Insertion sort instrumented to verify and display the loop invariant.
    
    The invariant is: A[0..j-1] is sorted at the start of each outer iteration.
    """
    a = arr.copy()
    n = len(a)

    print(f"Initial array: {a}")
    print(f"{'='*60}")

    for j in range(1, n):
        # ── INVARIANT CHECK (before this iteration) ──
        # A[0..j-1] should be sorted
        is_sorted = all(a[i] <= a[i + 1] for i in range(j - 1))
        print(f"\nIteration j={j}:")
        print(f"  Invariant check: A[0..{j-1}] = {a[:j]} → "
              f"sorted = {is_sorted} {'✓' if is_sorted else '✗ BUG!'}")

        assert is_sorted, f"Invariant violated at j={j}!"

        # ── INSERTION STEP ──
        key = a[j]
        print(f"  Key to insert: {key}")

        i = j - 1
        shifts = 0
        while i >= 0 and a[i] > key:
            a[i + 1] = a[i]
            i -= 1
            shifts += 1

        a[i + 1] = key
        print(f"  Shifted {shifts} element(s), inserted {key} at index {i + 1}")
        print(f"  Array now: {a}")

    # ── TERMINATION ──
    # j = n, so the invariant tells us A[0..n-1] is sorted
    is_sorted = all(a[i] <= a[i + 1] for i in range(n - 1))
    print(f"\n{'='*60}")
    print(f"Termination: full array = {a}")
    print(f"  Final invariant check: sorted = {is_sorted} {'✓' if is_sorted else '✗ BUG!'}")

    return a


def main():
    print("╔══════════════════════════════════════════════════╗")
    print("║  Insertion Sort — Loop Invariant Demonstration   ║")
    print("╚══════════════════════════════════════════════════╝\n")

    test_cases = [
        [5, 2, 4, 6, 1, 3],
        [1],
        [3, 2, 1],
        [1, 2, 3, 4, 5],  # already sorted
    ]

    for i, tc in enumerate(test_cases):
        print(f"\n{'━'*60}")
        print(f"Test Case {i + 1}: {tc}")
        print(f"{'━'*60}")
        result = insertion_sort_with_invariant(tc)
        assert result == sorted(tc), "Sort result is incorrect!"
        print("  ✓ Correctness verified against built-in sort")


if __name__ == "__main__":
    main()
