"""
Probability Simulation — Monte Carlo Verification of Probability Identities
=============================================================================

Purpose:
    Use Monte Carlo simulation to empirically verify probability identities
    and demonstrate concepts used in probabilistic algorithm analysis.

Key Concepts:
    - Law of large numbers: empirical frequency → true probability
    - Linearity of expectation (even for dependent variables)
    - Birthday paradox
    - Coupon collector problem (expected time for hashing to fill all slots)
    - Geometric distribution (expected trials until first success)

Expected Output:
    Simulated probabilities compared to theoretical values, converging
    as the number of trials increases.
"""

import random
import math


def birthday_paradox_simulation(num_people, num_trials=100_000):
    """
    Simulate the birthday paradox: what is the probability that at least
    two people in a group of `num_people` share a birthday?
    
    Theoretical: P = 1 - (365/365)(364/365)...(365-n+1)/365)
    """
    collisions = 0
    for _ in range(num_trials):
        birthdays = set()
        found_collision = False
        for _ in range(num_people):
            b = random.randint(1, 365)
            if b in birthdays:
                found_collision = True
                break
            birthdays.add(b)
        if found_collision:
            collisions += 1

    return collisions / num_trials


def birthday_paradox_exact(n):
    """Exact probability of at least one collision among n people."""
    if n > 365:
        return 1.0
    p_no_collision = 1.0
    for i in range(n):
        p_no_collision *= (365 - i) / 365
    return 1 - p_no_collision


def coupon_collector_simulation(n, num_trials=10_000):
    """
    Coupon collector problem: Expected draws to collect all n distinct coupons.
    Theoretical: E[T] = n * H_n = n * (1 + 1/2 + 1/3 + ... + 1/n)
    
    This models: expected inserts into a hash table before all n slots
    are hit at least once.
    """
    total_draws = 0
    for _ in range(num_trials):
        collected = set()
        draws = 0
        while len(collected) < n:
            collected.add(random.randint(1, n))
            draws += 1
        total_draws += draws
    return total_draws / num_trials


def linearity_of_expectation_demo(num_trials=100_000):
    """
    Demonstrate linearity of expectation with DEPENDENT random variables.
    
    Experiment: Roll two dice. Let X = sum, Y = max.
    Even though X and Y are dependent, E[X + Y] = E[X] + E[Y].
    
    Theoretical:
    - E[X] = 7 (sum of two dice)
    - E[Y] = 161/36 ≈ 4.4722 (max of two dice)
    - E[X + Y] = E[X] + E[Y] = 7 + 161/36 ≈ 11.4722
    """
    sum_x, sum_y, sum_xy = 0, 0, 0

    for _ in range(num_trials):
        d1, d2 = random.randint(1, 6), random.randint(1, 6)
        x = d1 + d2
        y = max(d1, d2)
        sum_x += x
        sum_y += y
        sum_xy += (x + y)

    return sum_x / num_trials, sum_y / num_trials, sum_xy / num_trials


def geometric_distribution_simulation(p, num_trials=100_000):
    """
    Expected number of trials until first success with probability p.
    Theoretical: E[X] = 1/p
    
    This models: expected probes in linear probing until finding an empty slot
    when load factor is (1-p).
    """
    total_trials = 0
    for _ in range(num_trials):
        count = 0
        while True:
            count += 1
            if random.random() < p:
                break
        total_trials += count
    return total_trials / num_trials


def main():
    random.seed(42)

    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Monte Carlo Verification of Probability Identities      ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── 1. Birthday Paradox ──
    print("1. Birthday Paradox")
    print("─" * 55)
    print(f"  {'People':>7} | {'Simulated P':>12} | {'Exact P':>12} | {'Δ':>8}")
    print(f"  {'─'*7}─┼─{'─'*12}─┼─{'─'*12}─┼─{'─'*8}")
    for n in [5, 10, 15, 20, 23, 30, 40, 50, 60]:
        sim = birthday_paradox_simulation(n)
        exact = birthday_paradox_exact(n)
        delta = abs(sim - exact)
        marker = " ← 50%!" if abs(exact - 0.5) < 0.02 else ""
        print(f"  {n:7d} | {sim:12.4f} | {exact:12.4f} | {delta:8.4f}{marker}")
    print(f"\n  💡 Only 23 people needed for >50% collision probability!")
    print(f"     This is why hash collisions are more common than expected.\n")

    # ── 2. Coupon Collector ──
    print("2. Coupon Collector Problem")
    print("─" * 55)
    print(f"  {'n':>5} | {'Simulated E[T]':>14} | {'n·H_n':>14} | {'Δ':>8}")
    print(f"  {'─'*5}─┼─{'─'*14}─┼─{'─'*14}─┼─{'─'*8}")
    for n in [5, 10, 20, 50, 100]:
        sim = coupon_collector_simulation(n, num_trials=5000)
        h_n = sum(1.0 / i for i in range(1, n + 1))
        theoretical = n * h_n
        delta = abs(sim - theoretical)
        print(f"  {n:5d} | {sim:14.2f} | {theoretical:14.2f} | {delta:8.2f}")
    print(f"\n  This tells us: to fill n hash slots, expect ~n·ln(n) inserts.\n")

    # ── 3. Linearity of Expectation ──
    print("3. Linearity of Expectation (even for dependent variables)")
    print("─" * 55)
    e_x, e_y, e_xy = linearity_of_expectation_demo()
    print(f"  E[X] (sum of 2 dice):  simulated = {e_x:.4f},  theoretical = 7.0000")
    print(f"  E[Y] (max of 2 dice):  simulated = {e_y:.4f},  theoretical = {161/36:.4f}")
    print(f"  E[X+Y]:               simulated = {e_xy:.4f},  theoretical = {7 + 161/36:.4f}")
    print(f"  E[X] + E[Y]:          computed   = {e_x + e_y:.4f}")
    print(f"  |E[X+Y] - (E[X]+E[Y])| = {abs(e_xy - (e_x + e_y)):.4f} (should be ~0)")
    print(f"\n  💡 Linearity holds even though X and Y are dependent!\n")

    # ── 4. Geometric Distribution ──
    print("4. Geometric Distribution")
    print("─" * 55)
    print(f"  {'p':>6} | {'Simulated E[X]':>14} | {'1/p':>14} | {'Δ':>8}")
    print(f"  {'─'*6}─┼─{'─'*14}─┼─{'─'*14}─┼─{'─'*8}")
    for p in [0.5, 0.25, 0.1, 0.05, 0.01]:
        sim = geometric_distribution_simulation(p, num_trials=50000)
        theoretical = 1.0 / p
        delta = abs(sim - theoretical)
        print(f"  {p:6.3f} | {sim:14.2f} | {theoretical:14.2f} | {delta:8.2f}")
    print(f"\n  This models expected probes in hashing. When load factor α")
    print(f"  is high (p = 1-α is small), expected probes = 1/(1-α) grows fast.\n")


if __name__ == "__main__":
    main()
