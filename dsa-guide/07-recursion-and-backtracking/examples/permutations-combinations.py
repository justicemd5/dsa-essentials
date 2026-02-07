"""
Permutations and Combinations — Backtracking & Iterative Approaches
====================================================================

Purpose:
    Generate all permutations and combinations of a given set using both
    recursive (backtracking) and iterative strategies. This module demonstrates
    how the backtracking template applies to classic combinatorial enumeration
    problems and visualizes the state-space trees for small inputs.

Key Concepts:
    - Permutations: all orderings of n elements (n! total)
    - Combinations: all k-element subsets of n elements (C(n,k) total)
    - Backtracking template: choose → explore → unchoose
    - State-space trees for combinatorial enumeration
    - Iterative generation using incremental construction
    - Heap's algorithm for permutations
    - Handling duplicates

Expected Output:
    === Permutations & Combinations Generator ===

    --- Permutations of [1, 2, 3] (recursive backtracking) ---
    [1, 2, 3]
    [1, 3, 2]
    [2, 1, 3]
    [2, 3, 1]
    [3, 1, 2]
    [3, 2, 1]
    Total: 6

    --- Combinations C(4, 2) (recursive backtracking) ---
    [1, 2]
    [1, 3]
    [1, 4]
    [2, 3]
    [2, 4]
    [3, 4]
    Total: 6

    (... and more demonstrations)
"""

from typing import List, Any
from math import factorial, comb
import itertools


# ═════════════════════════════════════════════════════════════════════════════
# PART 1: PERMUTATIONS
# ═════════════════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────────────────────
# 1a. Recursive Backtracking — Swap-based Permutations
# ─────────────────────────────────────────────────────────────────────────────

def permutations_swap(arr: List[Any]) -> List[List[Any]]:
    """
    Generate all permutations by swapping elements in-place.

    Strategy:
        For each position i (from left to right), try every remaining element
        in that position by swapping arr[i] with arr[j] for j in [i, n).
        After recursing, swap back (backtrack).

    State-space tree for [1, 2, 3]:

        Start: [1, 2, 3]
        ┌──────────────────┼────────────────────┐
        swap(0,0)       swap(0,1)            swap(0,2)
        [1, 2, 3]      [2, 1, 3]            [3, 2, 1]
        ┌─────┐        ┌─────┐              ┌─────┐
     swap(1,1) swap(1,2) swap(1,1) swap(1,2) swap(1,1) swap(1,2)
     [1,2,3] [1,3,2]  [2,1,3] [2,3,1]    [3,2,1] [3,1,2]

    Time:  O(n · n!) — n! permutations, O(n) to copy each
    Space: O(n) for recursion stack (result storage is separate)
    """
    result = []
    _perm_swap_helper(list(arr), 0, result)
    return result


def _perm_swap_helper(arr: List[Any], start: int, result: List[List[Any]]) -> None:
    """
    Recursive helper for swap-based permutation generation.

    Args:
        arr:    The array being permuted (modified in-place, then restored).
        start:  The current index — elements before this are "fixed".
        result: Accumulator for complete permutations.
    """
    # ── Base case ─────────────────────────────────────────────────────────
    # All positions are fixed → we have a complete permutation.
    if start == len(arr):
        result.append(arr[:])  # copy the current arrangement
        return

    # ── Recursive case ────────────────────────────────────────────────────
    for i in range(start, len(arr)):
        # CHOOSE: put arr[i] in position 'start'
        arr[start], arr[i] = arr[i], arr[start]

        # EXPLORE: fix position 'start' and permute the rest
        _perm_swap_helper(arr, start + 1, result)

        # UNCHOOSE (backtrack): restore the original arrangement
        arr[start], arr[i] = arr[i], arr[start]


# ─────────────────────────────────────────────────────────────────────────────
# 1b. Recursive Backtracking — Used-set Permutations
# ─────────────────────────────────────────────────────────────────────────────

def permutations_used_set(arr: List[Any]) -> List[List[Any]]:
    """
    Generate all permutations using a 'used' boolean array.

    Strategy:
        Build the permutation one element at a time. At each step, choose an
        unused element, mark it as used, recurse, then unmark it.

    This approach is sometimes preferred because:
      - It doesn't modify the input array.
      - It's easier to adapt for constraints (e.g., skip certain elements).

    Time:  O(n · n!)
    Space: O(n) for the recursion stack + O(n) for the 'used' array
    """
    result = []
    used = [False] * len(arr)
    _perm_used_helper(arr, used, [], result)
    return result


def _perm_used_helper(arr: List[Any], used: List[bool],
                      current: List[Any], result: List[List[Any]]) -> None:
    """
    Recursive helper using a used-set to track which elements are placed.

    Args:
        arr:     The original elements to permute.
        used:    Boolean array — used[i] is True if arr[i] is in 'current'.
        current: The permutation being built.
        result:  Accumulator for complete permutations.
    """
    # ── Base case ─────────────────────────────────────────────────────────
    if len(current) == len(arr):
        result.append(current[:])
        return

    # ── Recursive case ────────────────────────────────────────────────────
    for i in range(len(arr)):
        if used[i]:
            continue  # skip already-used elements

        # CHOOSE
        used[i] = True
        current.append(arr[i])

        # EXPLORE
        _perm_used_helper(arr, used, current, result)

        # UNCHOOSE (backtrack)
        current.pop()
        used[i] = False


# ─────────────────────────────────────────────────────────────────────────────
# 1c. Heap's Algorithm — Efficient Iterative Permutation Generation
# ─────────────────────────────────────────────────────────────────────────────

def permutations_heap(arr: List[Any]) -> List[List[Any]]:
    """
    Generate all permutations using Heap's algorithm.

    Heap's algorithm generates each permutation from the previous one by a
    single swap, which is optimal (you can't do fewer swaps). It's iterative
    but uses a stack-like counter array to simulate the recursion.

    The algorithm:
        - Maintain a counter array c[0..n-1], all initialized to 0.
        - Loop i from 0 to n-1 repeatedly:
            - If c[i] < i: swap, increment c[i], reset i to 0.
            - Else: reset c[i] to 0, move to i+1.

    Time:  O(n · n!)
    Space: O(n) for the counter array
    """
    arr = list(arr)
    n = len(arr)
    result = [arr[:]]  # the identity permutation

    # Counter array — c[i] counts how many swaps have been made at level i
    c = [0] * n

    i = 0
    while i < n:
        if c[i] < i:
            # Swap: if i is even, swap arr[0] and arr[i];
            #        if i is odd, swap arr[c[i]] and arr[i].
            if i % 2 == 0:
                arr[0], arr[i] = arr[i], arr[0]
            else:
                arr[c[i]], arr[i] = arr[i], arr[c[i]]
            result.append(arr[:])
            c[i] += 1
            i = 0  # reset to the beginning
        else:
            c[i] = 0
            i += 1

    return result


# ─────────────────────────────────────────────────────────────────────────────
# 1d. Next Permutation — Lexicographic Iterative Generation
# ─────────────────────────────────────────────────────────────────────────────

def next_permutation(arr: List[Any]) -> bool:
    """
    Transform arr into the next lexicographically greater permutation.
    Returns False if arr is already the last permutation (descending order).

    Algorithm:
        1. Find the largest index i such that arr[i] < arr[i+1].
           (If no such index exists, the permutation is the last one.)
        2. Find the largest index j > i such that arr[i] < arr[j].
        3. Swap arr[i] and arr[j].
        4. Reverse the suffix starting at arr[i+1].

    This is the algorithm behind C++'s std::next_permutation.
    Each call runs in O(n) time.
    """
    n = len(arr)

    # Step 1: find rightmost ascent
    i = n - 2
    while i >= 0 and arr[i] >= arr[i + 1]:
        i -= 1

    if i < 0:
        return False  # already the last permutation

    # Step 2: find rightmost element larger than arr[i]
    j = n - 1
    while arr[j] <= arr[i]:
        j -= 1

    # Step 3: swap
    arr[i], arr[j] = arr[j], arr[i]

    # Step 4: reverse suffix
    left, right = i + 1, n - 1
    while left < right:
        arr[left], arr[right] = arr[right], arr[left]
        left += 1
        right -= 1

    return True


def permutations_lexicographic(arr: List[Any]) -> List[List[Any]]:
    """
    Generate all permutations in lexicographic order using next_permutation.

    Time:  O(n · n!)
    Space: O(1) extra (excluding result storage)
    """
    arr = sorted(arr)  # start from the smallest permutation
    result = [arr[:]]
    while next_permutation(arr):
        result.append(arr[:])
    return result


# ═════════════════════════════════════════════════════════════════════════════
# PART 2: COMBINATIONS
# ═════════════════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────────────────────
# 2a. Recursive Backtracking — Combinations
# ─────────────────────────────────────────────────────────────────────────────

def combinations_recursive(arr: List[Any], k: int) -> List[List[Any]]:
    """
    Generate all combinations of size k from arr using backtracking.

    Strategy:
        Process elements left to right. For each element, decide to include
        it or exclude it. To avoid duplicates, we only pick elements with
        index ≥ the last picked element's index.

    State-space tree for C([1,2,3,4], 2):

                                  []
                    ┌──────┬──────┬──────┐
                  pick 1  pick 2  pick 3  pick 4
                   [1]     [2]     [3]     [4]
               ┌───┼───┐  ┌──┐    │       (cannot pick more, k=2 needs
            pick2 pick3 pick4 pick3 pick4 pick4   another element but
             [1,2] [1,3] [1,4] [2,3] [2,4] [3,4]  index would exceed n)

    Result: [1,2], [1,3], [1,4], [2,3], [2,4], [3,4]  → 6 = C(4,2) ✓

    Time:  O(k · C(n,k)) — C(n,k) combinations, O(k) to copy each
    Space: O(k) for recursion depth
    """
    result = []
    _comb_helper(arr, k, 0, [], result)
    return result


def _comb_helper(arr: List[Any], k: int, start: int,
                 current: List[Any], result: List[List[Any]]) -> None:
    """
    Recursive helper for combination generation.

    Args:
        arr:     The source elements.
        k:       How many more elements we need to pick.
        start:   The minimum index to pick from (ensures no duplicates).
        current: The combination being built.
        result:  Accumulator for complete combinations.
    """
    # ── Base case ─────────────────────────────────────────────────────────
    if k == 0:
        result.append(current[:])
        return

    # ── Pruning ───────────────────────────────────────────────────────────
    # If there aren't enough remaining elements to fill k slots, prune.
    # Remaining elements: len(arr) - start
    # Needed: k
    if len(arr) - start < k:
        return

    # ── Recursive case ────────────────────────────────────────────────────
    for i in range(start, len(arr)):
        # CHOOSE
        current.append(arr[i])

        # EXPLORE — pick the next element from index i+1 onward
        _comb_helper(arr, k - 1, i + 1, current, result)

        # UNCHOOSE (backtrack)
        current.pop()


# ─────────────────────────────────────────────────────────────────────────────
# 2b. Iterative Combinations — Binary Mask Method
# ─────────────────────────────────────────────────────────────────────────────

def combinations_bitmask(arr: List[Any], k: int) -> List[List[Any]]:
    """
    Generate all combinations using bitmask enumeration.

    Strategy:
        Iterate over all 2^n bitmasks. For each mask with exactly k bits
        set, collect the corresponding elements.

    Example for C([1,2,3,4], 2):
        mask = 0011 → [1, 2]
        mask = 0101 → [1, 3]
        mask = 0110 → [2, 3]
        mask = 1001 → [1, 4]
        mask = 1010 → [2, 4]
        mask = 1100 → [3, 4]

    Time:  O(2^n · n) — iterate all masks, check bit count
    Space: O(1) extra (excluding result storage)

    Note: Only practical for small n (n ≤ ~20) due to 2^n enumeration.
    """
    n = len(arr)
    result = []

    for mask in range(1 << n):
        # Count set bits — only process masks with exactly k bits
        if bin(mask).count("1") == k:
            combo = []
            for bit in range(n):
                if mask & (1 << bit):
                    combo.append(arr[bit])
            result.append(combo)

    return result


# ─────────────────────────────────────────────────────────────────────────────
# 2c. Iterative Combinations — Next Combination (Lexicographic)
# ─────────────────────────────────────────────────────────────────────────────

def combinations_iterative(n: int, k: int) -> List[List[int]]:
    """
    Generate all C(n, k) combinations of {1, 2, ..., n} in lexicographic
    order using an iterative "next combination" approach.

    Strategy:
        Start with [1, 2, ..., k]. To get the next combination:
        1. Find the rightmost element that can be incremented.
        2. Increment it.
        3. Reset all elements to its right to their smallest valid values.

    Example for C(5, 3):
        [1, 2, 3] → [1, 2, 4] → [1, 2, 5] → [1, 3, 4] → [1, 3, 5]
        → [1, 4, 5] → [2, 3, 4] → [2, 3, 5] → [2, 4, 5] → [3, 4, 5]

    Time:  O(k · C(n, k))
    Space: O(k)
    """
    result = []

    # Start with the first combination: [1, 2, ..., k]
    combo = list(range(1, k + 1))
    result.append(combo[:])

    while True:
        # Find the rightmost element that can be incremented.
        # combo[i] can be incremented if combo[i] < n - (k - 1 - i)
        #   i.e., there's room for the elements to its right.
        i = k - 1
        while i >= 0 and combo[i] == n - (k - 1 - i):
            i -= 1

        if i < 0:
            break  # all combinations generated

        # Increment combo[i] and reset everything to its right
        combo[i] += 1
        for j in range(i + 1, k):
            combo[j] = combo[j - 1] + 1

        result.append(combo[:])

    return result


# ═════════════════════════════════════════════════════════════════════════════
# PART 3: SUBSETS (POWER SET)
# ═════════════════════════════════════════════════════════════════════════════

def subsets_recursive(arr: List[Any]) -> List[List[Any]]:
    """
    Generate all 2^n subsets using backtracking (include/exclude pattern).

    State-space tree for [1, 2, 3]:

                            []
                     ┌──────┴──────┐
                 include 1      exclude 1
                   [1]              []
               ┌────┴────┐     ┌────┴────┐
            inc 2     exc 2  inc 2     exc 2
            [1,2]     [1]    [2]        []
           ┌──┴──┐  ┌──┴──┐ ┌──┴──┐  ┌──┴──┐
          i3  e3  i3  e3  i3  e3  i3   e3
       [1,2,3][1,2][1,3][1]{2,3} [2]  [3]   []

    Leaves (2^3 = 8): {1,2,3},{1,2},{1,3},{1},{2,3},{2},{3},{}

    Time:  O(n · 2^n)
    Space: O(n) for recursion depth
    """
    result = []
    _subsets_helper(arr, 0, [], result)
    return result


def _subsets_helper(arr: List[Any], index: int,
                    current: List[Any], result: List[List[Any]]) -> None:
    """Recursive helper for subset generation (include/exclude at each index)."""
    # ── Base case: all elements processed ─────────────────────────────────
    if index == len(arr):
        result.append(current[:])
        return

    # ── Branch 1: INCLUDE arr[index] ──────────────────────────────────────
    current.append(arr[index])
    _subsets_helper(arr, index + 1, current, result)
    current.pop()  # backtrack

    # ── Branch 2: EXCLUDE arr[index] ──────────────────────────────────────
    _subsets_helper(arr, index + 1, current, result)


def subsets_iterative(arr: List[Any]) -> List[List[Any]]:
    """
    Generate all 2^n subsets iteratively.

    Strategy:
        Start with [[]]. For each element, take every existing subset and
        create a new subset that includes the element.

    Step by step for [1, 2, 3]:
        Start:      [[]]
        Add 1:      [[], [1]]
        Add 2:      [[], [1], [2], [1,2]]
        Add 3:      [[], [1], [2], [1,2], [3], [1,3], [2,3], [1,2,3]]

    Time:  O(n · 2^n)
    Space: O(2^n) for the result
    """
    result = [[]]
    for elem in arr:
        # For each existing subset, create a new one with elem appended
        result += [subset + [elem] for subset in result]
    return result


# ═════════════════════════════════════════════════════════════════════════════
# PART 4: STATE-SPACE TREE VISUALIZATION
# ═════════════════════════════════════════════════════════════════════════════

def print_permutation_tree(arr: List[Any], max_depth: int = None) -> None:
    """
    Print the state-space tree for permutation generation.
    Useful for understanding the backtracking process on small inputs.
    """
    if max_depth is None:
        max_depth = len(arr)
    print(f"\nState-Space Tree for permutations of {arr}:")
    print(f"(showing decisions at each level)\n")
    _print_perm_tree_helper(list(arr), 0, max_depth, "")


def _print_perm_tree_helper(arr: List[Any], start: int,
                            max_depth: int, prefix: str) -> None:
    if start == len(arr) or start == max_depth:
        print(f"{prefix}→ {arr[:start]} {'✓ complete' if start == len(arr) else '...'}")
        return

    for i in range(start, len(arr)):
        connector = "├── " if i < len(arr) - 1 else "└── "
        extension = "│   " if i < len(arr) - 1 else "    "

        # Swap to show the choice
        arr[start], arr[i] = arr[i], arr[start]
        print(f"{prefix}{connector}fix position {start} = {arr[start]}  →  {arr[:start+1]}")
        _print_perm_tree_helper(arr, start + 1, max_depth, prefix + extension)
        # Swap back
        arr[start], arr[i] = arr[i], arr[start]


def print_combination_tree(arr: List[Any], k: int) -> None:
    """
    Print the state-space tree for combination generation.
    Shows the include/skip decisions and pruning.
    """
    print(f"\nState-Space Tree for C({arr}, {k}):")
    print(f"(each path from root to leaf with k picks is a combination)\n")
    _print_comb_tree_helper(arr, k, 0, [], "")


def _print_comb_tree_helper(arr: List[Any], k: int, start: int,
                            current: List[Any], prefix: str) -> None:
    if k == 0:
        print(f"{prefix}→ {current} ✓")
        return

    if len(arr) - start < k:
        print(f"{prefix}→ {current} ✗ (not enough elements left, need {k} more)")
        return

    for i in range(start, len(arr)):
        remaining = len(arr) - i - 1
        is_last = (i == len(arr) - 1) or (remaining < k - 1)
        connector = "└── " if is_last else "├── "
        extension = "    " if is_last else "│   "

        current.append(arr[i])
        print(f"{prefix}{connector}pick {arr[i]}  →  {current}")
        _print_comb_tree_helper(arr, k - 1, i + 1, current, prefix + extension)
        current.pop()

        if is_last:
            break


# ═════════════════════════════════════════════════════════════════════════════
# MAIN — Demonstrations
# ═════════════════════════════════════════════════════════════════════════════

def main():
    print("=" * 65)
    print("  Permutations & Combinations — Backtracking and Iteration")
    print("=" * 65)

    # ── PERMUTATIONS ──────────────────────────────────────────────────────

    test_perm = [1, 2, 3]
    expected_perm_count = factorial(len(test_perm))

    print("\n" + "─" * 65)
    print("  PERMUTATIONS")
    print("─" * 65)

    # Method 1: Swap-based backtracking
    print(f"\n1a. Swap-based backtracking — permutations of {test_perm}:")
    perms_swap = permutations_swap(test_perm)
    for p in perms_swap:
        print(f"    {p}")
    print(f"    Count: {len(perms_swap)} (expected {expected_perm_count})")

    # Method 2: Used-set backtracking
    print(f"\n1b. Used-set backtracking — permutations of {test_perm}:")
    perms_used = permutations_used_set(test_perm)
    for p in perms_used:
        print(f"    {p}")
    print(f"    Count: {len(perms_used)} (expected {expected_perm_count})")

    # Method 3: Heap's algorithm
    print(f"\n1c. Heap's algorithm — permutations of {test_perm}:")
    perms_heap = permutations_heap(test_perm)
    for p in perms_heap:
        print(f"    {p}")
    print(f"    Count: {len(perms_heap)} (expected {expected_perm_count})")

    # Method 4: Lexicographic (next_permutation)
    print(f"\n1d. Lexicographic order — permutations of {test_perm}:")
    perms_lex = permutations_lexicographic(test_perm)
    for p in perms_lex:
        print(f"    {p}")
    print(f"    Count: {len(perms_lex)} (expected {expected_perm_count})")

    # Verify all methods produce the same set of permutations
    sets = [
        set(map(tuple, perms_swap)),
        set(map(tuple, perms_used)),
        set(map(tuple, perms_heap)),
        set(map(tuple, perms_lex)),
    ]
    all_same = all(s == sets[0] for s in sets)
    print(f"\n    All 4 methods produce the same set: {all_same}")

    # ── State-Space Tree for Permutations ─────────────────────────────────
    print("\n" + "─" * 65)
    print("  STATE-SPACE TREE: Permutations of [1, 2, 3]")
    print("─" * 65)
    print_permutation_tree([1, 2, 3])

    # ── COMBINATIONS ──────────────────────────────────────────────────────

    print("\n" + "─" * 65)
    print("  COMBINATIONS")
    print("─" * 65)

    test_comb = [1, 2, 3, 4]
    k = 2
    expected_comb_count = comb(len(test_comb), k)

    # Method 1: Recursive backtracking
    print(f"\n2a. Recursive backtracking — C({test_comb}, {k}):")
    combs_rec = combinations_recursive(test_comb, k)
    for c in combs_rec:
        print(f"    {c}")
    print(f"    Count: {len(combs_rec)} (expected {expected_comb_count})")

    # Method 2: Bitmask
    print(f"\n2b. Bitmask enumeration — C({test_comb}, {k}):")
    combs_bit = combinations_bitmask(test_comb, k)
    for c in combs_bit:
        print(f"    {c}")
    print(f"    Count: {len(combs_bit)} (expected {expected_comb_count})")

    # Method 3: Iterative next-combination
    n_val = 5
    k_val = 3
    expected_ck = comb(n_val, k_val)
    print(f"\n2c. Iterative next-combination — C({n_val}, {k_val}):")
    combs_iter = combinations_iterative(n_val, k_val)
    for c in combs_iter:
        print(f"    {c}")
    print(f"    Count: {len(combs_iter)} (expected {expected_ck})")

    # ── State-Space Tree for Combinations ─────────────────────────────────
    print("\n" + "─" * 65)
    print("  STATE-SPACE TREE: C([1, 2, 3, 4], 2)")
    print("─" * 65)
    print_combination_tree([1, 2, 3, 4], 2)

    # ── SUBSETS ───────────────────────────────────────────────────────────

    print("\n" + "─" * 65)
    print("  SUBSETS (POWER SET)")
    print("─" * 65)

    test_sub = [1, 2, 3]
    expected_sub_count = 2 ** len(test_sub)

    # Recursive
    print(f"\n3a. Recursive (include/exclude) — subsets of {test_sub}:")
    subs_rec = subsets_recursive(test_sub)
    for s in subs_rec:
        print(f"    {s}")
    print(f"    Count: {len(subs_rec)} (expected {expected_sub_count})")

    # Iterative
    print(f"\n3b. Iterative expansion — subsets of {test_sub}:")
    subs_iter = subsets_iterative(test_sub)
    for s in subs_iter:
        print(f"    {s}")
    print(f"    Count: {len(subs_iter)} (expected {expected_sub_count})")

    # Verify same set
    same_subsets = set(tuple(sorted(s)) for s in subs_rec) == \
                   set(tuple(sorted(s)) for s in subs_iter)
    print(f"\n    Both methods produce the same set: {same_subsets}")

    # ── COMPARISON WITH PYTHON STANDARD LIBRARY ──────────────────────────

    print("\n" + "─" * 65)
    print("  VERIFICATION AGAINST itertools")
    print("─" * 65)

    # Permutations
    stdlib_perms = set(itertools.permutations(test_perm))
    our_perms = set(map(tuple, perms_swap))
    print(f"\n    Permutations of {test_perm}:")
    print(f"    Our result matches itertools: {stdlib_perms == our_perms}")

    # Combinations
    stdlib_combs = set(itertools.combinations(test_comb, k))
    our_combs = set(map(tuple, combs_rec))
    print(f"    Combinations C({test_comb}, {k}):")
    print(f"    Our result matches itertools: {stdlib_combs == our_combs}")

    # ── LARGER EXAMPLE — Counting ────────────────────────────────────────

    print("\n" + "─" * 65)
    print("  SCALING: Counts for larger inputs")
    print("─" * 65)

    print(f"\n    {'n':>4}  {'P(n) = n!':>12}  {'C(n, n//2)':>12}  {'2^n subsets':>12}")
    print(f"    {'─'*4}  {'─'*12}  {'─'*12}  {'─'*12}")
    for n in range(1, 11):
        p = factorial(n)
        c = comb(n, n // 2)
        s = 2 ** n
        print(f"    {n:>4}  {p:>12}  {c:>12}  {s:>12}")

    print("\n    Note: Permutations grow much faster than combinations!")
    print("    For n=10: 3,628,800 permutations vs 252 middle combinations vs 1,024 subsets")


if __name__ == "__main__":
    main()
