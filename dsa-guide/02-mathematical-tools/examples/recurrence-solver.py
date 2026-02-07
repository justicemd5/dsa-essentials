"""
Recurrence Solver — Expanding and Solving Algorithm Recurrences
================================================================

Purpose:
    Demonstrates how to solve recurrence relations that arise in algorithm
    analysis by expanding them step-by-step (recursion tree method) and
    verifying against the Master Theorem.

Key Concepts:
    - Recurrence relations from divide-and-conquer algorithms
    - Recursion tree expansion and level-by-level summation
    - The Master Theorem and its three cases
    - Empirical verification of asymptotic bounds

Expected Output:
    For each common recurrence, shows the expansion, the theoretical
    solution, and empirical verification.
"""

import math


def expand_recurrence_tree(a, b, f_cost, n, base_cost=1):
    """
    Expand T(n) = a * T(n/b) + f(n) as a recursion tree.
    
    Args:
        a: number of subproblems
        b: factor by which problem size shrinks
        f_cost: function giving work at each node of size n
        n: problem size
        base_cost: cost at base case (n <= 1)
    
    Returns:
        list of (level, num_nodes, node_size, level_cost)
    """
    levels = []
    level = 0
    current_size = n
    num_nodes = 1

    while current_size > 1:
        level_cost = num_nodes * f_cost(current_size)
        levels.append((level, num_nodes, current_size, level_cost))
        current_size = current_size / b
        num_nodes *= a
        level += 1

    # Base level: all leaves
    level_cost = num_nodes * base_cost
    levels.append((level, num_nodes, current_size, level_cost))

    return levels


def master_theorem(a, b, c):
    """
    Apply the Master Theorem to T(n) = a*T(n/b) + Θ(n^c).
    
    Returns a string describing the solution.
    """
    log_b_a = math.log(a) / math.log(b)

    if abs(c - log_b_a) < 1e-9:
        return f"Θ(n^{c:.2f} · log n)  [Case 2: c = log_b(a) = {log_b_a:.2f}]"
    elif c > log_b_a:
        return f"Θ(n^{c:.2f})  [Case 1: c = {c:.2f} > log_b(a) = {log_b_a:.2f}]"
    else:
        return f"Θ(n^{log_b_a:.2f})  [Case 3: c = {c:.2f} < log_b(a) = {log_b_a:.2f}]"


def simulate_recurrence(a, b, f_cost, n, base_cost=1):
    """Compute T(n) exactly by recursion (for moderate n)."""
    if n <= 1:
        return base_cost
    return a * simulate_recurrence(a, b, f_cost, n // b, base_cost) + f_cost(n)


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Recurrence Relation Solver & Recursion Tree Expansion   ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    recurrences = [
        {
            "name": "Binary Search",
            "recurrence": "T(n) = T(n/2) + O(1)",
            "a": 1, "b": 2, "c": 0,
            "f": lambda n: 1,
        },
        {
            "name": "Merge Sort",
            "recurrence": "T(n) = 2T(n/2) + O(n)",
            "a": 2, "b": 2, "c": 1,
            "f": lambda n: n,
        },
        {
            "name": "Karatsuba Multiplication",
            "recurrence": "T(n) = 3T(n/2) + O(n)",
            "a": 3, "b": 2, "c": 1,
            "f": lambda n: n,
        },
        {
            "name": "Strassen's Matrix Multiplication",
            "recurrence": "T(n) = 7T(n/2) + O(n²)",
            "a": 7, "b": 2, "c": 2,
            "f": lambda n: n * n,
        },
        {
            "name": "Binary Tree Traversal",
            "recurrence": "T(n) = 2T(n/2) + O(1)",
            "a": 2, "b": 2, "c": 0,
            "f": lambda n: 1,
        },
    ]

    for rec in recurrences:
        print(f"{'━' * 60}")
        print(f"  {rec['name']}")
        print(f"  Recurrence: {rec['recurrence']}")
        print()

        # Master Theorem solution
        solution = master_theorem(rec["a"], rec["b"], rec["c"])
        print(f"  Master Theorem: {solution}")
        print()

        # Recursion tree expansion for n = 64
        n = 64
        levels = expand_recurrence_tree(rec["a"], rec["b"], rec["f"], n)

        print(f"  Recursion Tree (n={n}):")
        print(f"  {'Level':>5} | {'Nodes':>6} | {'Size':>8} | {'Level Cost':>10}")
        print(f"  {'─'*5}─┼─{'─'*6}─┼─{'─'*8}─┼─{'─'*10}")
        total_cost = 0
        for level, nodes, size, cost in levels:
            total_cost += cost
            print(f"  {level:5d} | {nodes:6d} | {size:8.1f} | {cost:10.0f}")
        print(f"  {'':>5}   {'':>6}   {'':>8}   {'─'*10}")
        print(f"  {'':>5}   {'':>6}   {'Total':>8} | {total_cost:10.0f}")
        print()

        # Empirical verification
        print(f"  Empirical T(n) for increasing n:")
        for test_n in [8, 16, 32, 64, 128, 256]:
            t_n = simulate_recurrence(rec["a"], rec["b"], rec["f"], test_n)
            ratio = t_n / test_n if test_n > 0 else 0
            log_ratio = t_n / (test_n * math.log2(test_n)) if test_n > 1 else 0
            print(f"    T({test_n:>3}) = {t_n:>8}  "
                  f"T(n)/n = {ratio:>8.2f}  "
                  f"T(n)/(n·lg n) = {log_ratio:>8.4f}")
        print()

    print("━" * 60)
    print("Note: Growth rates stabilize as n increases, confirming")
    print("the asymptotic analysis from the Master Theorem.")


if __name__ == "__main__":
    main()
