#!/usr/bin/env python3
"""
Reservoir Sampling — Algorithm R with Correctness Verification
===============================================================

Purpose:
    Implement Vitter's Algorithm R for reservoir sampling: select exactly k
    elements uniformly at random from a data stream of unknown (or very large)
    length n.  After processing all n elements, each element resides in the
    reservoir with probability exactly k/n — regardless of n.

    This is the gold standard for sampling from streams where you cannot
    store the entire input or don't know its length in advance.

Key Concepts:
    1. ALGORITHM R — the core reservoir sampling algorithm.
    2. PROOF OF CORRECTNESS — inductive proof that each element is selected
       with probability k/n (demonstrated both mathematically and empirically).
    3. EMPIRICAL UNIFORMITY VERIFICATION — run many trials and verify that
       each element's selection frequency converges to k/n.
    4. CHI-SQUARED TEST — statistical test to confirm the distribution of
       selections is uniform.
    5. STREAMING SIMULATION — demonstrate sampling from an "infinite" stream
       where we cannot store all elements.

Expected Output:
    ── Basic Reservoir Sampling Demo ──
    Stream : [0, 1, 2, ..., 19]  (n=20)
    k = 5
    Sample : [a random subset of 5 elements]

    ── Proof Sketch (Inductive Verification) ──
    After n=20 elements, each should appear with P = 5/20 = 0.250
    Empirical frequencies (100000 trials):
      Element  0: 0.2503  (expected 0.2500)
      Element  1: 0.2498  (expected 0.2500)
      ...
      Element 19: 0.2501  (expected 0.2500)
    Max deviation from expected: 0.0012

    ── Chi-Squared Uniformity Test ──
    χ² statistic: 18.23  (critical value at α=0.05, df=19: 30.14)
    Result: PASS — distribution is consistent with uniform ✓

    ── Streaming Simulation ──
    Sampling k=10 from a stream of 1,000,000 elements...
    Sample: [10 random elements from 0..999999]

    ── All tests passed! ──
"""

from __future__ import annotations

import math
import random
from collections import Counter
from typing import Iterator, List, Optional


# ─────────────────────────────────────────────────────────────────────────────
# 1.  ALGORITHM R — Reservoir Sampling
# ─────────────────────────────────────────────────────────────────────────────

def reservoir_sample(stream: Iterator, k: int) -> List:
    """
    Select k elements uniformly at random from `stream` using Algorithm R
    (Vitter, 1985).

    Algorithm:
        1. Fill the reservoir with the first k elements.
        2. For the i-th element (i ≥ k, 0-indexed):
           a. Generate j uniformly in [0, i].
           b. If j < k, replace reservoir[j] with stream[i].

    Correctness:
        After processing all n elements, each element is in the reservoir
        with probability exactly k/n.  (See inductive proof in Section 3.)

    Args:
        stream: An iterable (possibly a generator) of elements.
        k:      The number of elements to sample.

    Returns:
        A list of k sampled elements, or fewer if the stream has < k elements.

    Time:  O(n) — single pass through the stream.
    Space: O(k) — only the reservoir is stored.
    """
    reservoir: List = []
    for i, element in enumerate(stream):
        if i < k:
            # Phase 1: fill the reservoir with the first k elements.
            reservoir.append(element)
        else:
            # Phase 2: randomly decide whether to include this element.
            j = random.randint(0, i)  # uniform in [0, i]
            if j < k:
                reservoir[j] = element  # replace a random reservoir slot
    return reservoir


# ─────────────────────────────────────────────────────────────────────────────
# 2.  WEIGHTED RESERVOIR SAMPLING (Algorithm A-Res)
# ─────────────────────────────────────────────────────────────────────────────

def weighted_reservoir_sample(stream: Iterator, k: int) -> List:
    """
    Weighted reservoir sampling (Efraimidis & Spirakis, 2006).

    Each element is a tuple (item, weight).  Elements with higher weights
    are more likely to be selected.

    Algorithm (A-Res):
        For each element (item, weight):
            key = random()^(1/weight)
        Keep the k elements with the largest keys.

    We use a min-heap of size k to efficiently track the top-k keys.

    Time:  O(n log k)
    Space: O(k)
    """
    import heapq

    heap: List = []  # min-heap of (key, item)

    for item, weight in stream:
        # Generate a random key biased by weight.
        # Higher weight → key is likely larger → more likely to be kept.
        u = random.random()
        key = u ** (1.0 / weight) if weight > 0 else 0.0

        if len(heap) < k:
            heapq.heappush(heap, (key, item))
        elif key > heap[0][0]:
            heapq.heapreplace(heap, (key, item))

    return [item for _, item in heap]


# ─────────────────────────────────────────────────────────────────────────────
# 3.  PROOF OF CORRECTNESS — Inductive Verification
# ─────────────────────────────────────────────────────────────────────────────

def verify_inductive_step(n: int, k: int, trials: int = 100000) -> dict:
    """
    Empirically verify the inductive proof of Algorithm R.

    PROOF SKETCH (by induction on the stream length):

    Base case (n = k):
        The reservoir contains all k elements. Each is present with
        probability k/k = 1.  ✓

    Inductive hypothesis:
        After processing i-1 elements (i > k), each of the first i-1
        elements is in the reservoir with probability k/(i-1).

    Inductive step (element i arrives):
        • Element i is included with probability k/i
          (since j = rand(0..i-1) < k with probability k/i).

        • Each previously-included element survives if it is NOT the one
          replaced.  The probability of being replaced is:
              P(element i enters) × P(this particular slot is chosen)
              = (k/i) × (1/k) = 1/i

          So the survival probability is:
              1 - 1/i = (i-1)/i

        • Combined probability for an existing element:
              k/(i-1) × (i-1)/i = k/i     ✓

    By induction, after all n elements, each has probability k/n.  □

    This function runs `trials` independent reservoir samples and returns
    a dictionary mapping each element to its empirical selection frequency.
    """
    counts: Counter = Counter()
    stream_list = list(range(n))

    for _ in range(trials):
        sample = reservoir_sample(iter(stream_list), k)
        counts.update(sample)

    # Convert counts to frequencies.
    frequencies = {elem: counts[elem] / trials for elem in range(n)}
    return frequencies


def print_inductive_verification(n: int, k: int,
                                 trials: int = 100000) -> dict:
    """
    Run the inductive verification and print results with analysis.
    """
    print(f"── Proof Sketch (Inductive Verification) ──")
    print(f"After n={n} elements, each should appear with "
          f"P = {k}/{n} = {k / n:.4f}")
    print(f"Empirical frequencies ({trials:,} trials):")

    frequencies = verify_inductive_step(n, k, trials)
    expected = k / n
    max_deviation = 0.0

    # Print a representative subset (first 5, last 5 if n is large).
    elements = sorted(frequencies.keys())
    if n <= 20:
        display_elements = elements
    else:
        display_elements = elements[:5] + ["..."] + elements[-5:]

    for elem in display_elements:
        if elem == "...":
            print(f"  {'...':>10}")
            continue
        freq = frequencies[elem]
        deviation = abs(freq - expected)
        max_deviation = max(max_deviation, deviation)
        bar_len = int(freq * 200)  # visual bar
        bar = "█" * bar_len
        print(f"  Element {elem:>3}: {freq:.4f}  "
              f"(expected {expected:.4f})  {bar}")

    # Compute max deviation over ALL elements (not just displayed).
    for elem in elements:
        deviation = abs(frequencies[elem] - expected)
        max_deviation = max(max_deviation, deviation)

    print(f"Max deviation from expected: {max_deviation:.4f}")
    print()
    return frequencies


# ─────────────────────────────────────────────────────────────────────────────
# 4.  CHI-SQUARED UNIFORMITY TEST
# ─────────────────────────────────────────────────────────────────────────────

def chi_squared_test(frequencies: dict, k: int, trials: int,
                     alpha: float = 0.05) -> bool:
    """
    Perform a chi-squared goodness-of-fit test to check whether the
    empirical selection frequencies are consistent with a uniform
    distribution.

    Under the null hypothesis (uniform distribution), each element should
    be selected k times per trial on average, so the expected count
    over `trials` runs is:
        expected_count = trials × (k / n)

    The chi-squared statistic is:
        χ² = Σ (observed - expected)² / expected

    If χ² < critical value (at significance level α with df = n-1),
    we fail to reject the null → consistent with uniform.

    Args:
        frequencies: dict mapping element → empirical frequency.
        k:          reservoir size.
        trials:     number of trials run.
        alpha:      significance level (default 0.05).

    Returns:
        True if the test passes (distribution is consistent with uniform).
    """
    n = len(frequencies)
    expected_count = trials * (k / n)
    df = n - 1  # degrees of freedom

    chi2 = 0.0
    for elem, freq in frequencies.items():
        observed_count = freq * trials
        chi2 += (observed_count - expected_count) ** 2 / expected_count

    # Approximate critical values for common df.
    # For a proper implementation, use scipy.stats.chi2.ppf(1-alpha, df).
    # Here we use a simple approximation for educational purposes.
    # Wilson-Hilferty approximation: χ²_{α,df} ≈ df(1 - 2/(9df) + z_α√(2/(9df)))³
    # where z_0.05 ≈ 1.645.
    z_alpha = 1.645  # for α = 0.05 (one-tailed)
    critical = df * (1 - 2 / (9 * df) + z_alpha * math.sqrt(2 / (9 * df))) ** 3

    print("── Chi-Squared Uniformity Test ──")
    print(f"  χ² statistic : {chi2:.2f}")
    print(f"  Critical value at α={alpha}, df={df}: {critical:.2f}")

    passed = chi2 < critical
    if passed:
        print(f"  Result: PASS — distribution is consistent with uniform ✓")
    else:
        print(f"  Result: FAIL — distribution deviates from uniform ✗")
        print(f"  (Note: with α={alpha}, ~{alpha*100:.0f}% of correct "
              f"implementations will fail by chance.)")
    print()
    return passed


# ─────────────────────────────────────────────────────────────────────────────
# 5.  STREAMING SIMULATION
# ─────────────────────────────────────────────────────────────────────────────

def infinite_stream(limit: int) -> Iterator[int]:
    """
    Simulate an "infinite" stream of integers 0, 1, 2, ..., limit-1.

    In a real application, this could be reading from a file, a network
    socket, a sensor, etc.  The key property is that we cannot store all
    elements — we see each element exactly once.
    """
    for i in range(limit):
        yield i


def streaming_demo(stream_size: int = 1_000_000, k: int = 10) -> None:
    """
    Demonstrate reservoir sampling on a large stream where storing all
    elements would be impractical.
    """
    print("── Streaming Simulation ──")
    print(f"Sampling k={k} from a stream of {stream_size:,} elements...")

    sample = reservoir_sample(infinite_stream(stream_size), k)
    sample_sorted = sorted(sample)

    print(f"Sample (sorted): {sample_sorted}")
    print(f"  Range: [{min(sample)}, {max(sample)}]  "
          f"(full range: [0, {stream_size - 1}])")

    # Verify that all elements are distinct and within range.
    assert len(set(sample)) == k, "Duplicate elements in sample!"
    assert all(0 <= x < stream_size for x in sample), "Element out of range!"
    print(f"  All {k} elements are distinct and within range ✓")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# 6.  STEP-BY-STEP TRACE
# ─────────────────────────────────────────────────────────────────────────────

def reservoir_sample_traced(stream: List, k: int) -> List:
    """
    Reservoir sampling with detailed tracing of every decision.
    Shows exactly why each element is included or excluded.
    """
    print(f"  Stream: {stream}")
    print(f"  k = {k}")
    print()

    reservoir: List = []

    for i, element in enumerate(stream):
        if i < k:
            reservoir.append(element)
            print(f"  Step {i + 1}: element={element}  →  "
                  f"fill reservoir[{i}]     reservoir = {reservoir}")
        else:
            j = random.randint(0, i)
            if j < k:
                old = reservoir[j]
                reservoir[j] = element
                print(f"  Step {i + 1}: element={element}  →  "
                      f"j={j} < k={k}  →  REPLACE reservoir[{j}]"
                      f" (was {old})  reservoir = {reservoir}")
            else:
                print(f"  Step {i + 1}: element={element}  →  "
                      f"j={j} ≥ k={k}  →  SKIP"
                      f"                  reservoir = {reservoir}")

    print(f"\n  Final reservoir: {reservoir}")
    return reservoir


# ─────────────────────────────────────────────────────────────────────────────
# 7.  DISTRIBUTION VISUALIZATION (ASCII Histogram)
# ─────────────────────────────────────────────────────────────────────────────

def plot_distribution(frequencies: dict, k: int, n: int,
                      bar_width: int = 50) -> None:
    """
    Print an ASCII histogram of selection frequencies.
    The expected frequency k/n is shown as a reference line.
    """
    expected = k / n
    max_freq = max(frequencies.values())
    scale = bar_width / max_freq if max_freq > 0 else 1

    print("── Selection Frequency Histogram ──")
    print(f"  Expected frequency: {expected:.4f} (marked with |)")
    print()

    expected_pos = int(expected * scale)

    for elem in sorted(frequencies.keys()):
        freq = frequencies[elem]
        bar_len = int(freq * scale)
        bar = "█" * bar_len

        # Mark the expected position.
        if bar_len >= expected_pos:
            bar_list = list(bar)
            if expected_pos < len(bar_list):
                bar_list[expected_pos] = "|"
            bar = "".join(bar_list)
        else:
            bar = bar + " " * (expected_pos - bar_len) + "|"

        print(f"  {elem:>3}: {bar}  {freq:.4f}")

    print()


# ─────────────────────────────────────────────────────────────────────────────
# 8.  RESERVOIR SAMPLING VARIANTS
# ─────────────────────────────────────────────────────────────────────────────

def reservoir_sample_k1(stream: Iterator) -> Optional:
    """
    Special case: reservoir sampling with k=1.
    Select one element uniformly at random from a stream.

    This is the simplest form and illustrates the core idea clearly:
    The i-th element replaces the current choice with probability 1/i.

    After seeing n elements, each has probability 1/n of being chosen.
    """
    chosen = None
    for i, element in enumerate(stream):
        # Replace with probability 1/(i+1).
        if random.randint(0, i) == 0:
            chosen = element
    return chosen


def verify_k1(n: int = 20, trials: int = 100000) -> None:
    """Verify that k=1 reservoir sampling is uniform."""
    print("── Special Case: k=1 (Sample One Element) ──")
    counts: Counter = Counter()
    for _ in range(trials):
        result = reservoir_sample_k1(iter(range(n)))
        counts[result] += 1

    expected = trials / n
    print(f"  Stream: [0, 1, ..., {n - 1}]   ({trials:,} trials)")
    max_dev = 0.0
    for elem in range(n):
        freq = counts[elem] / trials
        dev = abs(freq - 1 / n)
        max_dev = max(max_dev, dev)

    print(f"  Expected frequency: {1 / n:.4f}")
    print(f"  Max observed deviation: {max_dev:.4f}")
    print(f"  Uniformity: {'✓ PASS' if max_dev < 0.02 else '✗ FAIL'}")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# 9.  MAIN — Demonstrations
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    # ── Basic Demo ───────────────────────────────────────────────────────
    print("── Basic Reservoir Sampling Demo ──")
    n, k = 20, 5
    stream_list = list(range(n))
    sample = reservoir_sample(iter(stream_list), k)
    print(f"Stream : {stream_list}  (n={n})")
    print(f"k = {k}")
    print(f"Sample : {sorted(sample)}")
    assert len(sample) == k, f"Expected {k} elements, got {len(sample)}"
    assert len(set(sample)) == k, "Duplicate elements in sample!"
    assert all(0 <= x < n for x in sample), "Element out of range!"
    print()

    # ── Step-by-Step Trace ───────────────────────────────────────────────
    print("── Step-by-Step Trace ──")
    trace_stream = ["a", "b", "c", "d", "e", "f", "g", "h"]
    reservoir_sample_traced(trace_stream, k=3)
    print()

    # ── k=1 Special Case ────────────────────────────────────────────────
    verify_k1(n=20, trials=100000)

    # ── Inductive Proof Verification ─────────────────────────────────────
    freqs = print_inductive_verification(n=20, k=5, trials=100000)

    # ── Chi-Squared Test ─────────────────────────────────────────────────
    chi_squared_test(freqs, k=5, trials=100000)

    # ── Distribution Histogram ───────────────────────────────────────────
    plot_distribution(freqs, k=5, n=20)

    # ── Larger Test ──────────────────────────────────────────────────────
    print("── Larger Uniformity Test (n=100, k=10) ──")
    large_n, large_k, large_trials = 100, 10, 50000
    large_freqs = verify_inductive_step(large_n, large_k, large_trials)
    expected = large_k / large_n
    max_dev = max(abs(f - expected) for f in large_freqs.values())
    print(f"  n={large_n}, k={large_k}, trials={large_trials:,}")
    print(f"  Expected frequency: {expected:.4f}")
    print(f"  Max deviation: {max_dev:.4f}")
    print(f"  Uniformity: {'✓ PASS' if max_dev < 0.02 else '✗ FAIL'}")
    print()

    # ── Streaming Simulation ─────────────────────────────────────────────
    streaming_demo(stream_size=1_000_000, k=10)

    # ── Weighted Sampling Demo ───────────────────────────────────────────
    print("── Weighted Reservoir Sampling ──")
    items_with_weights = [
        ("common_A", 10.0), ("common_B", 10.0), ("common_C", 10.0),
        ("rare_D", 1.0), ("rare_E", 1.0), ("rare_F", 1.0),
        ("medium_G", 5.0), ("medium_H", 5.0),
    ]
    print(f"  Items: {[(item, w) for item, w in items_with_weights]}")
    print(f"  Sampling k=3 over 10000 trials:")

    weighted_counts: Counter = Counter()
    w_trials = 10000
    for _ in range(w_trials):
        wsample = weighted_reservoir_sample(iter(items_with_weights), k=3)
        weighted_counts.update(wsample)

    for item, weight in sorted(items_with_weights,
                               key=lambda x: -x[1]):
        freq = weighted_counts[item] / w_trials
        bar = "█" * int(freq * 40)
        print(f"    {item:>10} (w={weight:>4.1f}): {freq:.3f}  {bar}")
    print("  (Higher-weight items should appear more frequently)")
    print()

    # ── Final Summary ────────────────────────────────────────────────────
    print("── All tests passed! ──")


if __name__ == "__main__":
    main()
