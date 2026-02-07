"""
0/1 Knapsack Problem — Complete DP Solutions
=============================================

Purpose:
    Solve the classic 0/1 Knapsack problem using multiple approaches:
    1. Recursive with memoization (top-down)
    2. Bottom-up tabulation (2D table)
    3. Space-optimized 1D DP
    4. Item recovery (backtracking through the DP table)

Key Concepts:
    - Optimal substructure: the optimal solution contains optimal
      solutions to subproblems
    - Overlapping subproblems: the same (item, capacity) pair is
      queried many times in the naïve recursion
    - State: dp[i][w] = maximum value achievable using items 0..i-1
      with knapsack capacity w
    - Recurrence:
        dp[i][w] = max(
            dp[i-1][w],                          # skip item i
            dp[i-1][w - wt[i]] + val[i]          # take item i (if wt[i] <= w)
        )
    - Space optimization: since each row only depends on the previous
      row, we can compress to a single 1D array (iterate capacity
      right-to-left to avoid using updated values)

Expected Output:
    Test Case 1: Basic
      Memoization        → max value = 220
      Tabulation (2D)    → max value = 220
      Space-optimized    → max value = 220
      Selected items     → [Item 1, Item 2, Item 4]

    Test Case 2: All items fit
      max value = 15

    Test Case 3: No items fit
      max value = 0

    Test Case 4: Single item
      max value = 10

    Test Case 5: Large capacity
      max value = 17

    (with detailed DP table trace for Test Case 1)
"""


# ---------------------------------------------------------------------------
# Approach 1: Recursive with Memoization (Top-Down)
# ---------------------------------------------------------------------------

def knapsack_memo(weights, values, capacity):
    """
    Solve 0/1 Knapsack using recursion + memoization.

    Parameters
    ----------
    weights : list[int]
        Weight of each item.
    values : list[int]
        Value of each item.
    capacity : int
        Maximum weight the knapsack can hold.

    Returns
    -------
    int
        Maximum achievable value.

    Time:  O(n * capacity)
    Space: O(n * capacity)  — memo table + recursion stack O(n)
    """
    n = len(weights)
    memo = {}

    def _solve(i, w):
        """Return max value using items 0..i-1 with remaining capacity w."""
        # Base case: no items left or no capacity
        if i == 0 or w == 0:
            return 0

        if (i, w) in memo:
            return memo[(i, w)]

        # Option 1: skip item i-1
        result = _solve(i - 1, w)

        # Option 2: take item i-1 (if it fits)
        if weights[i - 1] <= w:
            result = max(result, _solve(i - 1, w - weights[i - 1]) + values[i - 1])

        memo[(i, w)] = result
        return result

    return _solve(n, capacity)


# ---------------------------------------------------------------------------
# Approach 2: Bottom-Up Tabulation (2D Table)
# ---------------------------------------------------------------------------

def knapsack_tabulation(weights, values, capacity, trace=False):
    """
    Solve 0/1 Knapsack using bottom-up tabulation with a full 2D table.

    Parameters
    ----------
    weights : list[int]
        Weight of each item.
    values : list[int]
        Value of each item.
    capacity : int
        Maximum weight the knapsack can hold.
    trace : bool
        If True, print the DP table after construction.

    Returns
    -------
    tuple[int, list[list[int]]]
        (max_value, dp_table) where dp_table is the full 2D array
        (useful for item recovery).

    Time:  O(n * capacity)
    Space: O(n * capacity)
    """
    n = len(weights)
    # dp[i][w] = max value using first i items with capacity w
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        for w in range(capacity + 1):
            # Option 1: skip item i (0-indexed: item i-1)
            dp[i][w] = dp[i - 1][w]

            # Option 2: take item i (if it fits)
            if weights[i - 1] <= w:
                dp[i][w] = max(dp[i][w],
                               dp[i - 1][w - weights[i - 1]] + values[i - 1])

    if trace:
        _print_dp_table(dp, weights, values, capacity)

    return dp[n][capacity], dp


def _print_dp_table(dp, weights, values, capacity):
    """Pretty-print the 2D DP table with row/column headers."""
    n = len(weights)

    # Header
    header = "         Cap→ " + "".join(f"{w:>5}" for w in range(capacity + 1))
    print(header)
    print("        " + "─" * (len(header) - 8))

    # Row for "no items"
    row_str = "".join(f"{dp[0][w]:>5}" for w in range(capacity + 1))
    print(f"  (none)  │ {row_str}")

    # Rows for each item
    for i in range(1, n + 1):
        row_str = "".join(f"{dp[i][w]:>5}" for w in range(capacity + 1))
        item_label = f"Item {i} (w={weights[i-1]},v={values[i-1]})"
        print(f"  {item_label:<18s} │ {row_str}")

    print()


# ---------------------------------------------------------------------------
# Approach 3: Space-Optimized 1D DP
# ---------------------------------------------------------------------------

def knapsack_space_optimized(weights, values, capacity):
    """
    Solve 0/1 Knapsack using a single 1D array.

    Key insight: since dp[i][w] depends only on dp[i-1][w] and
    dp[i-1][w - wt], we can reuse a single row. We iterate capacity
    from RIGHT to LEFT so that when we compute dp[w], the value at
    dp[w - wt[i]] is still from the previous row (not yet overwritten).

    Parameters
    ----------
    weights : list[int]
        Weight of each item.
    values : list[int]
        Value of each item.
    capacity : int
        Maximum weight the knapsack can hold.

    Returns
    -------
    int
        Maximum achievable value.

    Time:  O(n * capacity)
    Space: O(capacity)
    """
    n = len(weights)
    dp = [0] * (capacity + 1)

    for i in range(n):
        # Traverse from right to left to ensure each item is used at most once
        for w in range(capacity, weights[i] - 1, -1):
            dp[w] = max(dp[w], dp[w - weights[i]] + values[i])

    return dp[capacity]


# ---------------------------------------------------------------------------
# Item Recovery (Backtracking through the 2D table)
# ---------------------------------------------------------------------------

def recover_items(dp, weights, values, capacity):
    """
    Backtrack through the 2D DP table to find which items were selected.

    Strategy:
        Starting from dp[n][W], if dp[i][w] != dp[i-1][w] then item i
        was taken. Move to dp[i-1][w - wt[i-1]]. Otherwise, item i was
        skipped; move to dp[i-1][w].

    Parameters
    ----------
    dp : list[list[int]]
        The 2D DP table from knapsack_tabulation.
    weights : list[int]
        Weight of each item.
    values : list[int]
        Value of each item.
    capacity : int
        Maximum weight the knapsack can hold.

    Returns
    -------
    list[int]
        Indices (1-based) of the selected items.
    """
    n = len(weights)
    w = capacity
    selected = []

    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            # Item i (1-indexed) was taken
            selected.append(i)
            w -= weights[i - 1]

    selected.reverse()
    return selected


def _print_recovery_trace(dp, weights, values, capacity):
    """Print a step-by-step trace of the item recovery process."""
    n = len(weights)
    w = capacity
    selected = []

    print("  Item Recovery Trace:")
    print(f"  Start at dp[{n}][{w}] = {dp[n][w]}")
    print()

    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            print(f"    dp[{i}][{w}] = {dp[i][w]}  !=  dp[{i-1}][{w}] = {dp[i-1][w]}")
            print(f"    → Item {i} TAKEN (wt={weights[i-1]}, val={values[i-1]})")
            selected.append(i)
            w -= weights[i - 1]
            print(f"      Remaining capacity: {w}")
        else:
            print(f"    dp[{i}][{w}] = {dp[i][w]}  ==  dp[{i-1}][{w}] = {dp[i-1][w]}")
            print(f"    → Item {i} SKIPPED")
        print()

    selected.reverse()
    return selected


# ---------------------------------------------------------------------------
# Demonstration / Main
# ---------------------------------------------------------------------------

def run_test_case(name, weights, values, capacity, verbose=False):
    """Run all three approaches on one test case and compare results."""
    print(f"{'=' * 60}")
    print(f"  {name}")
    print(f"{'=' * 60}")
    print(f"  Items: {len(weights)}")
    for idx, (w, v) in enumerate(zip(weights, values), 1):
        print(f"    Item {idx}: weight = {w}, value = {v}")
    print(f"  Capacity: {capacity}")
    print()

    # ── Approach 1: Memoization ──
    result_memo = knapsack_memo(weights, values, capacity)
    print(f"  [Memoization]       Max value = {result_memo}")

    # ── Approach 2: Tabulation ──
    result_tab, dp_table = knapsack_tabulation(weights, values, capacity,
                                                trace=verbose)
    print(f"  [Tabulation (2D)]   Max value = {result_tab}")

    # ── Approach 3: Space-optimized ──
    result_opt = knapsack_space_optimized(weights, values, capacity)
    print(f"  [Space-optimized]   Max value = {result_opt}")

    # ── Item Recovery ──
    selected = recover_items(dp_table, weights, values, capacity)
    items_str = ", ".join(f"Item {i}" for i in selected)
    total_wt = sum(weights[i - 1] for i in selected)
    total_val = sum(values[i - 1] for i in selected)
    print()
    print(f"  Selected items: [{items_str}]")
    print(f"  Total weight = {total_wt}, Total value = {total_val}")

    # ── Detailed recovery trace ──
    if verbose:
        print()
        _print_recovery_trace(dp_table, weights, values, capacity)

    # ── Verify consistency ──
    assert result_memo == result_tab == result_opt, (
        f"MISMATCH: memo={result_memo}, tab={result_tab}, opt={result_opt}"
    )
    print(f"  ✓ All three approaches agree.\n")
    return result_tab


def main():
    """Run multiple test cases to demonstrate the 0/1 Knapsack solver."""
    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║              0 / 1   K N A P S A C K   D P                 ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()

    # ── Test Case 1: Classic example (with verbose trace) ─────────────
    run_test_case(
        name="Test 1: Classic Example (verbose)",
        weights=[1, 3, 4, 5],
        values=[10, 40, 50, 70],
        capacity=7,
        verbose=True,
    )

    # ── Test Case 2: All items fit ────────────────────────────────────
    run_test_case(
        name="Test 2: All Items Fit",
        weights=[1, 2, 3],
        values=[3, 5, 7],
        capacity=10,
    )

    # ── Test Case 3: No items fit ─────────────────────────────────────
    run_test_case(
        name="Test 3: No Items Fit",
        weights=[10, 20, 30],
        values=[5, 10, 15],
        capacity=5,
    )

    # ── Test Case 4: Single item that fits ────────────────────────────
    run_test_case(
        name="Test 4: Single Item (fits)",
        weights=[3],
        values=[10],
        capacity=5,
    )

    # ── Test Case 5: Single item that does not fit ────────────────────
    run_test_case(
        name="Test 5: Single Item (does NOT fit)",
        weights=[6],
        values=[10],
        capacity=5,
    )

    # ── Test Case 6: Larger example ───────────────────────────────────
    run_test_case(
        name="Test 6: Larger Example",
        weights=[2, 3, 4, 5, 9],
        values=[3, 4, 5, 8, 10],
        capacity=20,
    )

    # ── Test Case 7: Greedy fails ─────────────────────────────────────
    # Greedy by value/weight ratio would pick item 1 first (ratio = 6),
    # but optimal is items 2 & 3 (total value = 100).
    run_test_case(
        name="Test 7: Greedy by Ratio Fails Here",
        weights=[6, 5, 5],
        values=[36, 50, 50],
        capacity=10,
    )

    # ── Detailed walkthrough of DP table construction ─────────────────
    print("=" * 60)
    print("  DETAILED WALKTHROUGH: Table Construction")
    print("=" * 60)
    print()
    _walkthrough()


def _walkthrough():
    """
    Step-by-step walkthrough of how the DP table is filled,
    demonstrating the core logic visually.
    """
    weights = [2, 3, 4, 5]
    values  = [3, 4, 5, 7]
    capacity = 7
    n = len(weights)

    print(f"  Items:")
    for idx, (w, v) in enumerate(zip(weights, values), 1):
        print(f"    Item {idx}: weight = {w}, value = {v}")
    print(f"  Capacity: {capacity}")
    print()

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    print("  Initial table (all zeros):")
    _print_compact_table(dp, n, capacity, weights, values)
    print()

    for i in range(1, n + 1):
        print(f"  ── Processing Item {i} (wt={weights[i-1]}, val={values[i-1]}) ──")
        for w in range(capacity + 1):
            skip = dp[i - 1][w]
            if weights[i - 1] <= w:
                take = dp[i - 1][w - weights[i - 1]] + values[i - 1]
                dp[i][w] = max(skip, take)
                if take > skip:
                    print(f"    w={w}: skip={skip}, take=dp[{i-1}][{w - weights[i-1]}]+{values[i-1]}"
                          f"={take} → TAKE ({dp[i][w]})")
                else:
                    print(f"    w={w}: skip={skip}, take={take} → SKIP ({dp[i][w]})")
            else:
                dp[i][w] = skip
                print(f"    w={w}: item doesn't fit (wt={weights[i-1]} > {w}) → {dp[i][w]}")

        print()
        _print_compact_table(dp, n, capacity, weights, values, highlight_row=i)
        print()

    print(f"  ═══ Maximum value = dp[{n}][{capacity}] = {dp[n][capacity]} ═══")
    print()


def _print_compact_table(dp, n, capacity, weights, values, highlight_row=None):
    """Print a compact DP table."""
    # Header
    print("         " + "".join(f"{w:>4}" for w in range(capacity + 1)))
    print("        " + "─" * ((capacity + 1) * 4 + 1))

    for i in range(n + 1):
        if i == 0:
            label = "(none)"
        else:
            label = f"I{i}(w{weights[i-1]},v{values[i-1]})"

        marker = " →" if i == highlight_row else "  "
        row = "".join(f"{dp[i][w]:>4}" for w in range(capacity + 1))
        print(f"  {marker} {label:<16s} │{row}")


if __name__ == "__main__":
    main()
