"""
Coin Change — Complete DP Solutions
====================================

Purpose:
    Solve two variants of the Coin Change problem:
      (A) Minimum number of coins to make a given amount
      (B) Total number of distinct ways (combinations) to make a given amount

    Each variant is implemented using both memoization (top-down) and
    tabulation (bottom-up), with detailed DP table traces.

Key Concepts:
    - Unbounded knapsack pattern: each coin can be used unlimited times
    - Variant A (min coins):
        State:  dp[a] = minimum number of coins to make amount a
        Recurrence:  dp[a] = min(dp[a - c] + 1) for each coin c <= a
        Base case:   dp[0] = 0
    - Variant B (count ways — combinations, not permutations):
        State:  dp[a] = number of ways to make amount a
        Recurrence:  dp[a] += dp[a - c]
        Base case:   dp[0] = 1
        Key:  iterate coins in the OUTER loop to avoid counting
              different orderings of the same multiset as distinct

Expected Output:
    Variant A — Minimum Coins:
      coins=[1,3,4], amount=6  → 2  (3+3)
      coins=[1,5,10,25], amount=30  → 2  (5+25)
      coins=[2], amount=3  → -1  (impossible)

    Variant B — Number of Ways:
      coins=[1,2,5], amount=5  → 4  ({5},{2+2+1},{2+1+1+1},{1+1+1+1+1})
      coins=[2], amount=3  → 0  (impossible)
      coins=[1,2,3], amount=4  → 4

    (with step-by-step DP table construction for each)
"""

import math

# ═══════════════════════════════════════════════════════════════════════
# VARIANT A: Minimum Number of Coins
# ═══════════════════════════════════════════════════════════════════════


def min_coins_memo(coins, amount):
    """
    Minimum coins to make `amount` — memoized recursion (top-down).

    Parameters
    ----------
    coins : list[int]
        Available coin denominations.
    amount : int
        Target amount.

    Returns
    -------
    int
        Minimum number of coins needed, or -1 if impossible.

    Time:  O(amount * len(coins))
    Space: O(amount)  — memo dict + recursion stack
    """
    memo = {}

    def _solve(remaining):
        if remaining == 0:
            return 0
        if remaining < 0:
            return math.inf

        if remaining in memo:
            return memo[remaining]

        best = math.inf
        for c in coins:
            sub = _solve(remaining - c)
            if sub + 1 < best:
                best = sub + 1

        memo[remaining] = best
        return best

    result = _solve(amount)
    return result if result != math.inf else -1


def min_coins_tab(coins, amount, trace=False):
    """
    Minimum coins to make `amount` — bottom-up tabulation.

    Parameters
    ----------
    coins : list[int]
        Available coin denominations.
    amount : int
        Target amount.
    trace : bool
        If True, print the DP table construction step by step.

    Returns
    -------
    tuple[int, list]
        (min_coins, dp_array)
        min_coins is -1 if impossible.

    Time:  O(amount * len(coins))
    Space: O(amount)
    """
    INF = amount + 1  # serves as "infinity" (can't need more than `amount` coins)
    dp = [INF] * (amount + 1)
    dp[0] = 0
    # For coin recovery
    coin_used = [-1] * (amount + 1)

    if trace:
        print(f"    Initial dp: {_fmt_dp(dp, INF)}")
        print()

    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
                coin_used[a] = c

        if trace:
            tag = f"dp[{a}]={dp[a]}" if dp[a] < INF else f"dp[{a}]=∞"
            if dp[a] < INF:
                print(f"    a={a:>3}: {tag:>10}  "
                      f"(used coin {coin_used[a]}, from dp[{a - coin_used[a]}]={dp[a - coin_used[a]]})")
            else:
                print(f"    a={a:>3}: {tag:>10}  (no coin fits or all paths ∞)")

    if trace:
        print()
        print(f"    Final dp: {_fmt_dp(dp, INF)}")
        # Recover coins used
        if dp[amount] < INF:
            coins_list = _recover_coins(coin_used, amount)
            print(f"    Coins used: {coins_list}")
        print()

    result = dp[amount] if dp[amount] < INF else -1
    return result, dp


def _recover_coins(coin_used, amount):
    """Backtrack through coin_used to find which coins were selected."""
    result = []
    a = amount
    while a > 0:
        c = coin_used[a]
        result.append(c)
        a -= c
    return result


def _fmt_dp(dp, inf_val):
    """Format a DP array for printing, showing ∞ for impossible values."""
    parts = []
    for i, v in enumerate(dp):
        if v >= inf_val:
            parts.append("∞")
        else:
            parts.append(str(v))
    return "[" + ", ".join(parts) + "]"


# ═══════════════════════════════════════════════════════════════════════
# VARIANT B: Number of Ways (Combinations)
# ═══════════════════════════════════════════════════════════════════════


def count_ways_memo(coins, amount):
    """
    Count the number of distinct combinations to make `amount` — memoized.

    Important: To count combinations (not permutations), we track which
    coin index we start from, ensuring we never use a coin with a smaller
    index than the current one.

    Parameters
    ----------
    coins : list[int]
        Available coin denominations (order doesn't matter).
    amount : int
        Target amount.

    Returns
    -------
    int
        Number of distinct ways to make the amount.

    Time:  O(amount * len(coins))
    Space: O(amount * len(coins))
    """
    memo = {}

    def _solve(remaining, coin_idx):
        """
        Count ways to make `remaining` using coins[coin_idx:].
        By restricting to coin_idx onwards, we avoid counting
        permutations of the same combination.
        """
        if remaining == 0:
            return 1
        if remaining < 0 or coin_idx == len(coins):
            return 0

        if (remaining, coin_idx) in memo:
            return memo[(remaining, coin_idx)]

        # Option 1: use coins[coin_idx] at least once
        include = _solve(remaining - coins[coin_idx], coin_idx)
        # Option 2: skip this denomination entirely
        exclude = _solve(remaining, coin_idx + 1)

        memo[(remaining, coin_idx)] = include + exclude
        return include + exclude

    return _solve(amount, 0)


def count_ways_tab(coins, amount, trace=False):
    """
    Count the number of distinct combinations to make `amount` — tabulation.

    Key: coins in OUTER loop to count combinations (not permutations).
    If coins were in the inner loop and amounts in the outer loop,
    we'd count different orderings as distinct (permutations).

    Parameters
    ----------
    coins : list[int]
        Available coin denominations.
    amount : int
        Target amount.
    trace : bool
        If True, print the DP table construction.

    Returns
    -------
    tuple[int, list]
        (num_ways, dp_array)

    Time:  O(amount * len(coins))
    Space: O(amount)
    """
    dp = [0] * (amount + 1)
    dp[0] = 1  # one way to make amount 0: use no coins

    if trace:
        print(f"    Initial dp: {dp}")
        print()

    for c in coins:
        if trace:
            print(f"    ── Processing coin = {c} ──")
        for a in range(c, amount + 1):
            old = dp[a]
            dp[a] += dp[a - c]
            if trace and dp[a] != old:
                print(f"      dp[{a}] += dp[{a - c}] = {dp[a - c]}  "
                      f"→  dp[{a}] = {old} + {dp[a - c]} = {dp[a]}")

        if trace:
            print(f"      dp after coin {c}: {dp}")
            print()

    return dp[amount], dp


# ═══════════════════════════════════════════════════════════════════════
# BONUS: Count Ways (Permutations)
# ═══════════════════════════════════════════════════════════════════════


def count_permutations_tab(coins, amount):
    """
    Count the number of ordered ways (permutations) to make `amount`.

    Unlike combinations, here [1,2] and [2,1] count as different.
    Achieved by putting AMOUNT in the outer loop and COINS in the inner loop.

    Parameters
    ----------
    coins : list[int]
        Available coin denominations.
    amount : int
        Target amount.

    Returns
    -------
    int
        Number of ordered ways.

    Time:  O(amount * len(coins))
    Space: O(amount)
    """
    dp = [0] * (amount + 1)
    dp[0] = 1

    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] += dp[a - c]

    return dp[amount]


# ═══════════════════════════════════════════════════════════════════════
# Demonstrations
# ═══════════════════════════════════════════════════════════════════════


def demo_min_coins():
    """Demonstrate Variant A: Minimum Number of Coins."""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║        VARIANT A:  MINIMUM  NUMBER  OF  COINS              ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()

    test_cases = [
        ([1, 3, 4], 6,  True),
        ([1, 5, 10, 25], 30, True),
        ([1, 5, 10, 25], 11, True),
        ([2], 3, False),
        ([1], 0, False),
        ([3, 7], 14, True),
        ([2, 5, 10, 1], 27, False),
    ]

    for coins, amount, verbose in test_cases:
        print(f"  coins = {coins}, amount = {amount}")
        print(f"  {'─' * 50}")

        # Memoization
        result_memo = min_coins_memo(coins, amount)
        print(f"  [Memoization]  min coins = {result_memo}")

        # Tabulation (with optional trace)
        if verbose:
            print(f"  [Tabulation — step by step]:")
        result_tab, dp = min_coins_tab(coins, amount, trace=verbose)
        if not verbose:
            print(f"  [Tabulation]   min coins = {result_tab}")

        print(f"  Answer: {result_tab}")

        assert result_memo == result_tab, (
            f"MISMATCH: memo={result_memo}, tab={result_tab}"
        )
        print(f"  ✓ Both approaches agree.\n")


def demo_count_ways():
    """Demonstrate Variant B: Number of Ways (Combinations)."""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║        VARIANT B:  NUMBER  OF  WAYS  (COMBINATIONS)        ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()

    test_cases = [
        ([1, 2, 5], 5, True),
        ([2], 3, False),
        ([1, 2, 3], 4, True),
        ([1, 5, 10], 10, True),
        ([1, 2, 5], 0, False),
    ]

    for coins, amount, verbose in test_cases:
        print(f"  coins = {coins}, amount = {amount}")
        print(f"  {'─' * 50}")

        # Memoization
        result_memo = count_ways_memo(coins, amount)
        print(f"  [Memoization]  ways = {result_memo}")

        # Tabulation (with optional trace)
        if verbose:
            print(f"  [Tabulation — step by step]:")
        result_tab, dp = count_ways_tab(coins, amount, trace=verbose)
        if not verbose:
            print(f"  [Tabulation]   ways = {result_tab}")

        print(f"  Answer: {result_tab}")

        assert result_memo == result_tab, (
            f"MISMATCH: memo={result_memo}, tab={result_tab}"
        )
        print(f"  ✓ Both approaches agree.\n")


def demo_combinations_vs_permutations():
    """Show the difference between combinations and permutations."""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║     BONUS: COMBINATIONS  vs  PERMUTATIONS                  ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    print("  coins = [1, 2, 3], amount = 4")
    print()

    combos = count_ways_tab([1, 2, 3], 4)[0]
    perms = count_permutations_tab([1, 2, 3], 4)

    print(f"  Combinations (unordered): {combos}")
    print("    {1+1+1+1}, {1+1+2}, {2+2}, {1+3}")
    print()
    print(f"  Permutations (ordered):   {perms}")
    print("    {1+1+1+1}")
    print("    {1+1+2}, {1+2+1}, {2+1+1}")
    print("    {2+2}")
    print("    {1+3}, {3+1}")
    print()
    print("  Key difference:")
    print("    Combinations — coins in OUTER loop  (each coin processed once)")
    print("    Permutations — amount in OUTER loop  (all coins tried at each step)")
    print()


def demo_dp_table_visual():
    """
    Show a detailed 2D visualization of the DP table for counting ways,
    where rows = coins and columns = amounts.
    """
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║     2D TABLE VIEW:  COUNTING WAYS                         ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    coins = [1, 2, 5]
    amount = 7
    print(f"  coins = {coins}, amount = {amount}")
    print()

    # Build the 2D table for visualization:
    # dp2d[i][a] = ways to make amount `a` using coins[0..i-1]
    n = len(coins)
    dp2d = [[0] * (amount + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp2d[i][0] = 1  # one way to make 0: use nothing

    for i in range(1, n + 1):
        c = coins[i - 1]
        for a in range(amount + 1):
            dp2d[i][a] = dp2d[i - 1][a]  # don't use coin c
            if a >= c:
                dp2d[i][a] += dp2d[i][a - c]  # use coin c at least once

    # Print the table
    header = "          Amt→ " + "".join(f"{a:>4}" for a in range(amount + 1))
    print(header)
    print("         " + "─" * ((amount + 1) * 4 + 1))

    label = "(none)"
    row_str = "".join(f"{dp2d[0][a]:>4}" for a in range(amount + 1))
    print(f"    {label:<14s} │{row_str}")

    for i in range(1, n + 1):
        label = f"coins[:{i}]={coins[:i]}"
        row_str = "".join(f"{dp2d[i][a]:>4}" for a in range(amount + 1))
        print(f"    {label:<14s} │{row_str}")

    print()
    print(f"  Answer: dp[{n}][{amount}] = {dp2d[n][amount]}")
    print()

    # Enumerate the actual combinations for verification
    print("  All combinations:")
    _enumerate_combinations(coins, amount)
    print()


def _enumerate_combinations(coins, amount, current=None, start=0, results=None):
    """Enumerate and print all coin combinations (for small amounts)."""
    if current is None:
        current = []
        results = []
    if amount == 0:
        results.append(list(current))
        return results
    if amount < 0:
        return results

    for i in range(start, len(coins)):
        current.append(coins[i])
        _enumerate_combinations(coins, amount - coins[i], current, i, results)
        current.pop()

    if start == 0 and not current:
        for idx, combo in enumerate(results, 1):
            print(f"    {idx}. {' + '.join(map(str, combo))} = {sum(combo)}")

    return results


# ═══════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════


def main():
    """Run all coin change demonstrations."""
    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║            C O I N   C H A N G E   P R O B L E M           ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()

    demo_min_coins()
    demo_count_ways()
    demo_combinations_vs_permutations()
    demo_dp_table_visual()

    print("=" * 60)
    print("  All demonstrations complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
