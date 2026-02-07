#!/usr/bin/env python3
"""
Binary Search — Standard and Variant Implementations
=====================================================

Purpose:
    Provide clean, well‑documented implementations of binary search and its
    most important variants.  Each function includes a careful description of
    the loop invariant it maintains so the reader can reason about correctness.

Key Concepts:
    1. Standard binary search         — find an exact match or return -1.
    2. Lower bound (first occurrence)  — leftmost index where A[i] >= target.
    3. Upper bound (last occurrence)   — rightmost index where A[i] <= target,
       plus the "first index > target" variant.
    4. Search insert position          — where to insert to keep array sorted.
    5. Search in a rotated sorted array — find target in O(log n).

Expected Output:
    ── Standard Binary Search ──
    Array  : [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    Find 23: found at index 5
    Find 15: not found (-1)

    ── Lower Bound (first occurrence >= target) ──
    Array     : [1, 2, 2, 2, 3, 5, 5, 8]
    lower(2)  : index 1
    lower(4)  : index 5
    lower(0)  : index 0
    lower(9)  : index 8 (past end → not present)

    ── Upper Bound (last occurrence <= target) ──
    Array     : [1, 2, 2, 2, 3, 5, 5, 8]
    upper(2)  : index 3
    upper(5)  : index 6
    upper(0)  : index -1 (before start → not present)

    ── First Index Strictly Greater Than Target ──
    Array          : [1, 2, 2, 2, 3, 5, 5, 8]
    first_gt(2)    : index 4
    first_gt(5)    : index 7

    ── Search Insert Position ──
    Array      : [1, 3, 5, 6]
    insert(5)  : 2
    insert(2)  : 1
    insert(7)  : 4
    insert(0)  : 0

    ── Search in Rotated Sorted Array ──
    Array  : [4, 5, 6, 7, 0, 1, 2]
    Find 0 : index 4
    Find 3 : not found (-1)

    ── Count Occurrences ──
    Array     : [1, 2, 2, 2, 3, 5, 5, 8]
    count(2)  : 3
    count(5)  : 2
    count(9)  : 0

    ── Correctness Verification ──
    All tests passed ✓
"""

from __future__ import annotations

import bisect
import random
from typing import List


# ─────────────────────────────────────────────────────────────────────────────
# 1.  STANDARD BINARY SEARCH
# ─────────────────────────────────────────────────────────────────────────────

def binary_search(arr: List[int], target: int) -> int:
    """
    Classic binary search on a sorted array.

    Returns the index of `target` in `arr`, or -1 if not found.

    Loop invariant:
        If `target` exists in `arr`, it must be within arr[lo..hi].
        In other words:
            • Every element in arr[0..lo-1]   is < target.
            • Every element in arr[hi+1..n-1] is > target.

    Termination:
        The search space [lo, hi] strictly shrinks each iteration.
        When lo > hi, the search space is empty → target is absent.

    Time : O(log n)
    Space: O(1)
    """
    lo, hi = 0, len(arr) - 1

    while lo <= hi:
        # Use (lo + hi) // 2 — safe in Python (arbitrary precision ints).
        # In C/Java, use lo + (hi - lo) // 2 to avoid overflow.
        mid = (lo + hi) // 2

        if arr[mid] == target:
            return mid                 # Found!
        elif arr[mid] < target:
            lo = mid + 1               # Discard left half (including mid).
        else:
            hi = mid - 1               # Discard right half (including mid).

    return -1                          # Not found.


# ─────────────────────────────────────────────────────────────────────────────
# 2.  LOWER BOUND — first index where arr[i] >= target
# ─────────────────────────────────────────────────────────────────────────────

def lower_bound(arr: List[int], target: int) -> int:
    """
    Return the index of the *first* element >= target.

    Equivalent to C++ std::lower_bound and Python bisect.bisect_left.
    If all elements are < target, returns len(arr) (one past the end).

    Loop invariant:
        At the start of each iteration:
            • arr[0..lo-1]    are ALL < target     (excluded from search).
            • arr[hi..n-1]    *may* contain >= target.
            • The answer is in [lo, hi].

        When the loop ends (lo == hi), `lo` is the answer.

    Why `hi = mid` (not `mid - 1`)?
        When arr[mid] >= target, mid itself *could* be the answer (it might
        be the FIRST such element), so we cannot exclude it.

    Time : O(log n)
    Space: O(1)
    """
    lo, hi = 0, len(arr)  # Note: hi starts PAST the end.

    while lo < hi:
        mid = (lo + hi) // 2

        if arr[mid] < target:
            lo = mid + 1   # arr[mid] is too small; exclude it and everything left.
        else:
            hi = mid       # arr[mid] >= target; it might be the answer.

    # Invariant guarantees: lo == hi == first index with arr[i] >= target.
    return lo


# ─────────────────────────────────────────────────────────────────────────────
# 3.  UPPER BOUND — last index where arr[i] <= target
# ─────────────────────────────────────────────────────────────────────────────

def upper_bound(arr: List[int], target: int) -> int:
    """
    Return the index of the *last* element <= target.

    If all elements are > target, returns -1 (before the start).

    Strategy: find the first index where arr[i] > target (using a
    lower‑bound style search for target+1), then subtract 1.

    But for non‑integer types or to stay purely with the target value,
    we implement it directly.

    Loop invariant:
        At each iteration:
            • arr[hi+1..n-1]   are ALL > target.
            • arr[0..lo-1]     *may* contain <= target.
            • The answer is in [lo, hi].

    Time : O(log n)
    Space: O(1)
    """
    lo, hi = 0, len(arr) - 1
    result = -1  # Will hold the answer; -1 if no element <= target.

    while lo <= hi:
        mid = (lo + hi) // 2

        if arr[mid] <= target:
            result = mid       # arr[mid] is a candidate; record it.
            lo = mid + 1       # Look for an even later occurrence.
        else:
            hi = mid - 1       # arr[mid] is too large; exclude it.

    return result


# ─────────────────────────────────────────────────────────────────────────────
# 4.  FIRST INDEX STRICTLY GREATER THAN TARGET
# ─────────────────────────────────────────────────────────────────────────────

def first_greater(arr: List[int], target: int) -> int:
    """
    Return the index of the *first* element strictly > target.

    Equivalent to C++ std::upper_bound and Python bisect.bisect_right.
    Returns len(arr) if all elements are <= target.

    Loop invariant:
        • arr[0..lo-1]   are ALL <= target.
        • The answer is in [lo, hi].

    Time : O(log n)
    Space: O(1)
    """
    lo, hi = 0, len(arr)

    while lo < hi:
        mid = (lo + hi) // 2

        if arr[mid] <= target:
            lo = mid + 1   # arr[mid] is <= target; skip it.
        else:
            hi = mid       # arr[mid] > target; it might be the answer.

    return lo


# ─────────────────────────────────────────────────────────────────────────────
# 5.  SEARCH INSERT POSITION
# ─────────────────────────────────────────────────────────────────────────────

def search_insert(arr: List[int], target: int) -> int:
    """
    Given a sorted array of distinct integers and a target value, return the
    index if the target is found.  If not, return the index where it would be
    inserted to keep the array sorted.

    This is exactly lower_bound: the first position where arr[i] >= target.

    Examples:
        [1,3,5,6], target=5  →  2   (found at index 2)
        [1,3,5,6], target=2  →  1   (insert between 1 and 3)
        [1,3,5,6], target=7  →  4   (insert at the end)
        [1,3,5,6], target=0  →  0   (insert at the beginning)

    Time : O(log n)
    Space: O(1)
    """
    return lower_bound(arr, target)


# ─────────────────────────────────────────────────────────────────────────────
# 6.  SEARCH IN ROTATED SORTED ARRAY
# ─────────────────────────────────────────────────────────────────────────────

def search_rotated(arr: List[int], target: int) -> int:
    """
    Search for `target` in a sorted array that has been rotated at some
    unknown pivot.  All elements are distinct.

    Key insight:
        After partitioning at mid, at least ONE half is always sorted.
        We can check whether the target lies within the sorted half.

    Example:
        Original sorted: [0, 1, 2, 4, 5, 6, 7]
        Rotated:          [4, 5, 6, 7, 0, 1, 2]

    Loop invariant:
        If target is in the array, it is within arr[lo..hi].
        At each step we identify which half [lo..mid] or [mid..hi] is
        sorted, and determine if target could be in that half.

    Time : O(log n)
    Space: O(1)
    """
    if not arr:
        return -1

    lo, hi = 0, len(arr) - 1

    while lo <= hi:
        mid = (lo + hi) // 2

        if arr[mid] == target:
            return mid

        # Determine which half is sorted.
        if arr[lo] <= arr[mid]:
            # ── Left half [lo..mid] is sorted ──
            if arr[lo] <= target < arr[mid]:
                # Target is in the sorted left half.
                hi = mid - 1
            else:
                # Target must be in the right half.
                lo = mid + 1
        else:
            # ── Right half [mid..hi] is sorted ──
            if arr[mid] < target <= arr[hi]:
                # Target is in the sorted right half.
                lo = mid + 1
            else:
                # Target must be in the left half.
                hi = mid - 1

    return -1  # Not found.


# ─────────────────────────────────────────────────────────────────────────────
# 7.  FIND MINIMUM IN ROTATED SORTED ARRAY
# ─────────────────────────────────────────────────────────────────────────────

def find_rotation_point(arr: List[int]) -> int:
    """
    Find the index of the minimum element in a rotated sorted array.
    This is equivalent to finding how many times the array was rotated.

    All elements are distinct.

    Key insight:
        The minimum is the only element smaller than its predecessor.
        Equivalently, it is the start of the "second sorted segment".

    Loop invariant:
        The minimum is within arr[lo..hi].
        • If arr[lo] <= arr[hi], the sub-array is fully sorted → min is at lo.
        • If arr[mid] >= arr[lo], the left half is sorted (no min there) → go right.
        • Otherwise the rotation point is in the left half → go left.

    Time : O(log n)
    Space: O(1)
    """
    if not arr:
        return -1

    lo, hi = 0, len(arr) - 1

    # If the array is not rotated (or rotated n times), min is at index 0.
    if arr[lo] <= arr[hi]:
        return lo

    while lo < hi:
        mid = (lo + hi) // 2

        if arr[mid] > arr[hi]:
            # Rotation point is to the right of mid.
            lo = mid + 1
        else:
            # Rotation point is at mid or to the left.
            hi = mid

    return lo


# ─────────────────────────────────────────────────────────────────────────────
# 8.  COUNT OCCURRENCES (using lower_bound + first_greater)
# ─────────────────────────────────────────────────────────────────────────────

def count_occurrences(arr: List[int], target: int) -> int:
    """
    Count how many times `target` appears in sorted `arr`.

    Strategy:
        count = first_greater(target) - lower_bound(target)

    Each call is O(log n), so the total is O(log n) — much better than
    linear scanning.

    Time : O(log n)
    Space: O(1)
    """
    left = lower_bound(arr, target)
    right = first_greater(arr, target)
    return right - left


# ─────────────────────────────────────────────────────────────────────────────
# 9.  PEAK ELEMENT (bonus variant)
# ─────────────────────────────────────────────────────────────────────────────

def find_peak_element(arr: List[int]) -> int:
    """
    Find any index `i` such that arr[i] > arr[i-1] and arr[i] > arr[i+1].
    Assume arr[-1] = arr[n] = -∞.

    The array need NOT be sorted.  Binary search works because if
    arr[mid] < arr[mid+1], there must be a peak to the right (the values
    must eventually decrease to -∞).

    Time : O(log n)
    Space: O(1)
    """
    lo, hi = 0, len(arr) - 1

    while lo < hi:
        mid = (lo + hi) // 2

        if arr[mid] < arr[mid + 1]:
            lo = mid + 1   # Peak is to the right.
        else:
            hi = mid       # Peak is at mid or to the left.

    return lo  # lo == hi → peak index.


# ─────────────────────────────────────────────────────────────────────────────
# 10. MAIN — Demonstrations and Verification
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    # ── Standard Binary Search ───────────────────────────────────────────
    print("── Standard Binary Search ──")
    arr1 = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    print(f"Array  : {arr1}")
    idx = binary_search(arr1, 23)
    print(f"Find 23: found at index {idx}")
    idx = binary_search(arr1, 15)
    print(f"Find 15: not found ({idx})")
    print()

    # ── Lower Bound ──────────────────────────────────────────────────────
    print("── Lower Bound (first occurrence >= target) ──")
    arr2 = [1, 2, 2, 2, 3, 5, 5, 8]
    print(f"Array     : {arr2}")
    for target, expected in [(2, 1), (4, 5), (0, 0), (9, 8)]:
        result = lower_bound(arr2, target)
        note = " (past end → not present)" if result == len(arr2) else ""
        print(f"lower({target})  : index {result}{note}")
        assert result == expected, f"lower_bound({target}) = {result}, expected {expected}"
    print()

    # ── Upper Bound ──────────────────────────────────────────────────────
    print("── Upper Bound (last occurrence <= target) ──")
    print(f"Array     : {arr2}")
    for target, expected in [(2, 3), (5, 6), (0, -1)]:
        result = upper_bound(arr2, target)
        note = " (before start → not present)" if result == -1 else ""
        print(f"upper({target})  : index {result}{note}")
        assert result == expected, f"upper_bound({target}) = {result}, expected {expected}"
    print()

    # ── First Greater ────────────────────────────────────────────────────
    print("── First Index Strictly Greater Than Target ──")
    print(f"Array          : {arr2}")
    for target, expected in [(2, 4), (5, 7)]:
        result = first_greater(arr2, target)
        print(f"first_gt({target})    : index {result}")
        assert result == expected, f"first_greater({target}) = {result}, expected {expected}"
    print()

    # ── Search Insert Position ───────────────────────────────────────────
    print("── Search Insert Position ──")
    arr3 = [1, 3, 5, 6]
    print(f"Array      : {arr3}")
    for target, expected in [(5, 2), (2, 1), (7, 4), (0, 0)]:
        result = search_insert(arr3, target)
        print(f"insert({target})  : {result}")
        assert result == expected, f"search_insert({target}) = {result}, expected {expected}"
    print()

    # ── Search in Rotated Sorted Array ───────────────────────────────────
    print("── Search in Rotated Sorted Array ──")
    arr4 = [4, 5, 6, 7, 0, 1, 2]
    print(f"Array  : {arr4}")
    idx = search_rotated(arr4, 0)
    print(f"Find 0 : index {idx}")
    assert idx == 4
    idx = search_rotated(arr4, 3)
    print(f"Find 3 : not found ({idx})")
    assert idx == -1
    print()

    # ── Find Rotation Point ──────────────────────────────────────────────
    print("── Find Rotation Point ──")
    print(f"Array  : {arr4}")
    rp = find_rotation_point(arr4)
    print(f"Min at index {rp} (value {arr4[rp]}), array rotated {rp} times")
    assert rp == 4
    print()

    # ── Count Occurrences ────────────────────────────────────────────────
    print("── Count Occurrences ──")
    print(f"Array     : {arr2}")
    for target, expected in [(2, 3), (5, 2), (9, 0)]:
        result = count_occurrences(arr2, target)
        print(f"count({target})  : {result}")
        assert result == expected
    print()

    # ── Peak Element ─────────────────────────────────────────────────────
    print("── Peak Element ──")
    arr5 = [1, 3, 20, 4, 1, 0]
    print(f"Array : {arr5}")
    peak = find_peak_element(arr5)
    print(f"Peak at index {peak} (value {arr5[peak]})")
    # Verify it's a valid peak.
    left_ok = (peak == 0) or (arr5[peak] > arr5[peak - 1])
    right_ok = (peak == len(arr5) - 1) or (arr5[peak] > arr5[peak + 1])
    assert left_ok and right_ok, f"Index {peak} is not a valid peak!"
    print()

    # ── Correctness Verification ─────────────────────────────────────────
    print("── Correctness Verification ──")
    num_tests = 2000
    all_passed = True

    for _ in range(num_tests):
        n = random.randint(0, 200)
        arr = sorted(random.randint(-100, 100) for _ in range(n))
        target = random.randint(-110, 110)

        # Verify lower_bound against bisect.bisect_left.
        lb = lower_bound(arr, target)
        expected_lb = bisect.bisect_left(arr, target)
        if lb != expected_lb:
            print(f"  FAIL lower_bound: arr={arr}, target={target}, "
                  f"got={lb}, expected={expected_lb}")
            all_passed = False

        # Verify first_greater against bisect.bisect_right.
        fg = first_greater(arr, target)
        expected_fg = bisect.bisect_right(arr, target)
        if fg != expected_fg:
            print(f"  FAIL first_greater: arr={arr}, target={target}, "
                  f"got={fg}, expected={expected_fg}")
            all_passed = False

        # Verify count_occurrences.
        cnt = count_occurrences(arr, target)
        expected_cnt = arr.count(target)
        if cnt != expected_cnt:
            print(f"  FAIL count: arr={arr}, target={target}, "
                  f"got={cnt}, expected={expected_cnt}")
            all_passed = False

        # Verify search_insert on distinct arrays.
        distinct = sorted(set(arr))
        si = search_insert(distinct, target)
        expected_si = bisect.bisect_left(distinct, target)
        if si != expected_si:
            print(f"  FAIL search_insert: arr={distinct}, target={target}, "
                  f"got={si}, expected={expected_si}")
            all_passed = False

    # Verify search_rotated on random rotations.
    for _ in range(num_tests):
        n = random.randint(1, 100)
        arr = sorted(random.sample(range(-500, 500), n))  # distinct
        k = random.randint(0, n - 1)
        rotated = arr[k:] + arr[:k]  # rotate left by k
        target = random.choice(arr) if random.random() < 0.7 else random.randint(-600, 600)

        result = search_rotated(rotated, target)
        if target in rotated:
            if result == -1 or rotated[result] != target:
                print(f"  FAIL search_rotated: target={target} in {rotated}, "
                      f"got index={result}")
                all_passed = False
        else:
            if result != -1:
                print(f"  FAIL search_rotated: target={target} NOT in array, "
                      f"but got index={result}")
                all_passed = False

    # Verify find_rotation_point.
    for _ in range(num_tests // 2):
        n = random.randint(1, 100)
        arr = sorted(random.sample(range(-500, 500), n))
        k = random.randint(0, n - 1)
        rotated = arr[k:] + arr[:k]
        rp = find_rotation_point(rotated)
        if rotated[rp] != min(rotated):
            print(f"  FAIL find_rotation_point: rotated={rotated}, "
                  f"got index={rp}, value={rotated[rp]}, min={min(rotated)}")
            all_passed = False

    if all_passed:
        print(f"All {num_tests} random tests passed ✓")
    else:
        print("Some tests FAILED — see details above.")


if __name__ == "__main__":
    main()
