#!/usr/bin/env python3
"""
Merge Sort — Complete Implementation Suite
==========================================

Purpose:
    Demonstrate multiple variants of merge sort, one of the most important
    divide‑and‑conquer sorting algorithms.  Every variant includes detailed
    inline commentary so the reader can follow the splitting and merging
    process step‑by‑step.

Key Concepts:
    1. Top‑down (recursive) merge sort — the textbook approach.
    2. Bottom‑up (iterative) merge sort — avoids recursion overhead.
    3. Inversion counting  — counts (i,j) pairs with i < j and A[i] > A[j]
       in O(n log n) via a modified merge step.
    4. The merge procedure — the heart of every variant.

Expected Output:
    ── Top-Down Merge Sort ──
    Original : [38, 27, 43, 3, 9, 82, 10]
    Sorted   : [3, 9, 10, 27, 38, 43, 82]

    ── Bottom-Up Merge Sort ──
    Original : [38, 27, 43, 3, 9, 82, 10]
    Sorted   : [3, 9, 10, 27, 38, 43, 82]

    ── Inversion Count ──
    Array      : [2, 4, 1, 3, 5]
    Inversions : 3
    Sorted     : [1, 2, 3, 4, 5]
    Pairs      : (2,1), (4,1), (4,3)

    ── Step-by-Step Trace ──
    (detailed trace of each split and merge)

    ── Correctness Verification ──
    All 1000 random tests passed ✓
"""

from __future__ import annotations

import random
from typing import List, Tuple


# ─────────────────────────────────────────────────────────────────────────────
# 1.  THE MERGE PROCEDURE
# ─────────────────────────────────────────────────────────────────────────────

def merge(left: List[int], right: List[int]) -> List[int]:
    """
    Merge two *already sorted* lists into a single sorted list.

    Invariant maintained at every iteration:
        result[:k] is sorted and contains exactly the k smallest elements
        from the combined input that have been examined so far.

    Time : O(n)  where n = len(left) + len(right)
    Space: O(n)  for the result list
    """
    result: List[int] = []
    i = j = 0  # pointers into left and right

    # Compare heads of both halves; append the smaller one.
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:        # ≤ keeps the sort **stable**
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # One of the halves is exhausted — append the remainder of the other.
    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ─────────────────────────────────────────────────────────────────────────────
# 2.  TOP‑DOWN (RECURSIVE) MERGE SORT
# ─────────────────────────────────────────────────────────────────────────────

def merge_sort_topdown(arr: List[int]) -> List[int]:
    """
    Classic recursive merge sort.

    Algorithm:
        1. DIVIDE  — split the list into two halves.
        2. CONQUER — recursively sort each half.
        3. COMBINE — merge the two sorted halves.

    Base case: a list of length 0 or 1 is already sorted.

    Time : Θ(n log n)   in ALL cases (best, average, worst).
    Space: O(n)          auxiliary (the merge buffer at each level).

    Recurrence: T(n) = 2 T(n/2) + Θ(n)
                Master Theorem Case 2 → Θ(n log n).
    """
    n = len(arr)
    if n <= 1:
        return arr[:]  # base case — return a copy

    mid = n // 2

    # ── DIVIDE ──
    left_half = arr[:mid]
    right_half = arr[mid:]

    # ── CONQUER ──
    sorted_left = merge_sort_topdown(left_half)
    sorted_right = merge_sort_topdown(right_half)

    # ── COMBINE ──
    return merge(sorted_left, sorted_right)


# ─────────────────────────────────────────────────────────────────────────────
# 3.  BOTTOM‑UP (ITERATIVE) MERGE SORT
# ─────────────────────────────────────────────────────────────────────────────

def merge_sort_bottomup(arr: List[int]) -> List[int]:
    """
    Iterative merge sort that avoids recursion entirely.

    Idea:
        Start with sub‑arrays of width 1 (trivially sorted).
        Merge adjacent pairs to get sorted sub‑arrays of width 2.
        Double the width and repeat until the entire array is sorted.

    Visual for [38, 27, 43, 3, 9, 82, 10]:

        width=1:  [38] [27] [43] [3] [9] [82] [10]
                    ↘  ↙     ↘ ↙    ↘ ↙     |
        width=2:  [27,38]  [3,43]  [9,82]  [10]
                      ↘    ↙          ↘    ↙
        width=4:  [3,27,38,43]   [9,10,82]
                        ↘          ↙
        width=8:  [3,9,10,27,38,43,82]

    Time : Θ(n log n)   — same as top‑down.
    Space: O(n)          — same auxiliary merge buffer.
    """
    n = len(arr)
    if n <= 1:
        return arr[:]

    # Work on a mutable copy.
    result = arr[:]

    width = 1  # current sub‑array size
    while width < n:
        # Merge adjacent pairs of sub‑arrays of the current width.
        for start in range(0, n, 2 * width):
            mid = min(start + width, n)
            end = min(start + 2 * width, n)

            left_part = result[start:mid]
            right_part = result[mid:end]

            merged = merge(left_part, right_part)
            result[start:start + len(merged)] = merged

        width *= 2  # double the sub‑array size

    return result


# ─────────────────────────────────────────────────────────────────────────────
# 4.  IN‑PLACE MERGE SORT (top‑down, modifies array directly)
# ─────────────────────────────────────────────────────────────────────────────

def _merge_inplace(arr: List[int], aux: List[int],
                   lo: int, mid: int, hi: int) -> None:
    """
    Merge arr[lo..mid) and arr[mid..hi) using auxiliary buffer `aux`.
    After the call, arr[lo..hi) is sorted.
    """
    # Copy the segment to aux.
    for k in range(lo, hi):
        aux[k] = arr[k]

    i, j = lo, mid
    for k in range(lo, hi):
        if i >= mid:
            # Left half exhausted — take from right.
            arr[k] = aux[j]
            j += 1
        elif j >= hi:
            # Right half exhausted — take from left.
            arr[k] = aux[i]
            i += 1
        elif aux[i] <= aux[j]:
            # Prefer left for stability.
            arr[k] = aux[i]
            i += 1
        else:
            arr[k] = aux[j]
            j += 1


def _merge_sort_inplace_helper(arr: List[int], aux: List[int],
                               lo: int, hi: int) -> None:
    """Recursively sort arr[lo..hi)."""
    if hi - lo <= 1:
        return
    mid = (lo + hi) // 2
    _merge_sort_inplace_helper(arr, aux, lo, mid)
    _merge_sort_inplace_helper(arr, aux, mid, hi)
    # Optimisation: skip merge if already in order.
    if arr[mid - 1] <= arr[mid]:
        return
    _merge_inplace(arr, aux, lo, mid, hi)


def merge_sort_inplace(arr: List[int]) -> None:
    """
    Sort `arr` in‑place using merge sort.

    Although we still need O(n) auxiliary space for the merge buffer,
    the original list is modified directly — no new list is returned.
    """
    aux = [0] * len(arr)
    _merge_sort_inplace_helper(arr, aux, 0, len(arr))


# ─────────────────────────────────────────────────────────────────────────────
# 5.  INVERSION COUNTING VIA MERGE SORT
# ─────────────────────────────────────────────────────────────────────────────

def merge_count(left: List[int], right: List[int]) -> Tuple[List[int], int]:
    """
    Merge two sorted lists and count **split inversions**.

    A split inversion is a pair (a, b) where a ∈ left, b ∈ right, and a > b.
    When we pick an element from the right half, *every remaining element*
    in the left half forms an inversion with it.

    Returns:
        (merged_list, inversion_count)
    """
    result: List[int] = []
    inversions = 0
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            # All left[i], left[i+1], ..., left[-1] are > right[j].
            inversions += len(left) - i
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result, inversions


def count_inversions(arr: List[int]) -> Tuple[List[int], int]:
    """
    Return (sorted_array, number_of_inversions) using merge‑sort counting.

    An inversion is a pair (i, j) with i < j and arr[i] > arr[j].

    Time : O(n log n)
    Space: O(n)

    Brute‑force inversion counting is O(n²); this D&C approach matches the
    sorting lower bound.

    Example:
        [2, 4, 1, 3, 5]
        Inversions: (2,1), (4,1), (4,3) → count = 3
    """
    n = len(arr)
    if n <= 1:
        return arr[:], 0

    mid = n // 2
    sorted_left, left_inv = count_inversions(arr[:mid])
    sorted_right, right_inv = count_inversions(arr[mid:])
    sorted_all, split_inv = merge_count(sorted_left, sorted_right)

    total = left_inv + right_inv + split_inv
    return sorted_all, total


# ─────────────────────────────────────────────────────────────────────────────
# 6.  STEP‑BY‑STEP TRACE (for educational purposes)
# ─────────────────────────────────────────────────────────────────────────────

def merge_sort_traced(arr: List[int], depth: int = 0) -> List[int]:
    """
    Merge sort with detailed printing of every split and merge operation.
    `depth` controls indentation to visualise the recursion tree.
    """
    indent = "  " * depth
    print(f"{indent}merge_sort({arr})")

    if len(arr) <= 1:
        print(f"{indent}  → base case: {arr}")
        return arr[:]

    mid = len(arr) // 2
    left_half = arr[:mid]
    right_half = arr[mid:]
    print(f"{indent}  split → left={left_half}, right={right_half}")

    sorted_left = merge_sort_traced(left_half, depth + 1)
    sorted_right = merge_sort_traced(right_half, depth + 1)

    merged = merge(sorted_left, sorted_right)
    print(f"{indent}  merge({sorted_left}, {sorted_right}) → {merged}")
    return merged


# ─────────────────────────────────────────────────────────────────────────────
# 7.  BRUTE‑FORCE HELPERS (for verification)
# ─────────────────────────────────────────────────────────────────────────────

def brute_force_inversions(arr: List[int]) -> int:
    """O(n²) brute‑force inversion count for verification."""
    count = 0
    n = len(arr)
    for i in range(n):
        for j in range(i + 1, n):
            if arr[i] > arr[j]:
                count += 1
    return count


def find_inversion_pairs(arr: List[int]) -> List[Tuple[int, int]]:
    """Return all inversion pairs (value, value) for display."""
    pairs = []
    n = len(arr)
    for i in range(n):
        for j in range(i + 1, n):
            if arr[i] > arr[j]:
                pairs.append((arr[i], arr[j]))
    return pairs


# ─────────────────────────────────────────────────────────────────────────────
# 8.  MAIN — Demonstrations and Verification
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    sample = [38, 27, 43, 3, 9, 82, 10]

    # ── Top‑Down Merge Sort ──────────────────────────────────────────────
    print("── Top-Down Merge Sort ──")
    print(f"Original : {sample}")
    sorted_td = merge_sort_topdown(sample)
    print(f"Sorted   : {sorted_td}")
    assert sorted_td == sorted(sample), "Top-down sort failed!"
    print()

    # ── Bottom‑Up Merge Sort ─────────────────────────────────────────────
    print("── Bottom-Up Merge Sort ──")
    print(f"Original : {sample}")
    sorted_bu = merge_sort_bottomup(sample)
    print(f"Sorted   : {sorted_bu}")
    assert sorted_bu == sorted(sample), "Bottom-up sort failed!"
    print()

    # ── In‑Place Merge Sort ──────────────────────────────────────────────
    print("── In-Place Merge Sort ──")
    inplace_copy = sample[:]
    print(f"Original : {inplace_copy}")
    merge_sort_inplace(inplace_copy)
    print(f"Sorted   : {inplace_copy}")
    assert inplace_copy == sorted(sample), "In-place sort failed!"
    print()

    # ── Inversion Counting ───────────────────────────────────────────────
    inv_arr = [2, 4, 1, 3, 5]
    print("── Inversion Count ──")
    print(f"Array      : {inv_arr}")
    sorted_inv, inv_count = count_inversions(inv_arr)
    pairs = find_inversion_pairs(inv_arr)
    print(f"Inversions : {inv_count}")
    print(f"Sorted     : {sorted_inv}")
    print(f"Pairs      : {', '.join(f'({a},{b})' for a, b in pairs)}")
    assert inv_count == brute_force_inversions(inv_arr), \
        "Inversion count mismatch!"
    print()

    # ── Additional Inversion Examples ────────────────────────────────────
    print("── Additional Inversion Examples ──")
    test_arrays = [
        [1, 2, 3, 4, 5],           # 0 inversions (sorted)
        [5, 4, 3, 2, 1],           # 10 inversions (reverse sorted)
        [1, 3, 5, 2, 4, 6],       # 3 inversions
    ]
    for arr in test_arrays:
        _, count = count_inversions(arr)
        expected = brute_force_inversions(arr)
        status = "✓" if count == expected else "✗"
        print(f"  {arr}  →  inversions = {count}  {status}")
    print()

    # ── Step‑by‑Step Trace ───────────────────────────────────────────────
    trace_arr = [5, 1, 4, 2]
    print("── Step-by-Step Trace ──")
    print(f"Tracing merge sort on {trace_arr}:\n")
    traced_result = merge_sort_traced(trace_arr)
    print(f"\nFinal result: {traced_result}")
    print()

    # ── Correctness Verification ─────────────────────────────────────────
    print("── Correctness Verification ──")
    num_tests = 1000
    max_len = 100
    max_val = 10000
    all_passed = True

    for test_num in range(num_tests):
        length = random.randint(0, max_len)
        test_arr = [random.randint(-max_val, max_val) for _ in range(length)]

        expected = sorted(test_arr)

        # Verify all three sort variants.
        result_td = merge_sort_topdown(test_arr)
        result_bu = merge_sort_bottomup(test_arr)
        inplace = test_arr[:]
        merge_sort_inplace(inplace)

        if result_td != expected:
            print(f"  FAIL (top-down)    test #{test_num}: {test_arr}")
            all_passed = False
        if result_bu != expected:
            print(f"  FAIL (bottom-up)   test #{test_num}: {test_arr}")
            all_passed = False
        if inplace != expected:
            print(f"  FAIL (in-place)    test #{test_num}: {test_arr}")
            all_passed = False

        # Verify inversion counting against brute force (small arrays only).
        if length <= 30:
            _, merge_inv = count_inversions(test_arr)
            brute_inv = brute_force_inversions(test_arr)
            if merge_inv != brute_inv:
                print(f"  FAIL (inversions)  test #{test_num}: "
                      f"merge={merge_inv}, brute={brute_inv}")
                all_passed = False

    if all_passed:
        print(f"All {num_tests} random tests passed ✓")
    else:
        print("Some tests FAILED — see details above.")


if __name__ == "__main__":
    main()
