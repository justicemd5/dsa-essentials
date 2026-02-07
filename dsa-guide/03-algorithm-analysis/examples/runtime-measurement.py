"""
Runtime Measurement — Empirical Benchmarking of Sorting Algorithms
===================================================================

Purpose:
    Empirically measure and compare the running times of different sorting
    algorithms to verify their theoretical time complexities.

Key Concepts:
    - Timing methodology (using time.perf_counter for precision)
    - Varying input size to observe growth rates
    - Computing T(n)/f(n) ratios to confirm asymptotic behavior
    - Effects of input distribution on performance

Expected Output:
    A table showing measured times for each algorithm at various input sizes,
    along with growth rate ratios confirming the theoretical complexity.
"""

import time
import random
import math


# ── Sorting Algorithms ──

def insertion_sort(arr):
    """Insertion sort — O(n²) average and worst case."""
    a = arr.copy()
    for j in range(1, len(a)):
        key = a[j]
        i = j - 1
        while i >= 0 and a[i] > key:
            a[i + 1] = a[i]
            i -= 1
        a[i + 1] = key
    return a


def merge_sort(arr):
    """Merge sort — O(n log n) all cases."""
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def python_builtin_sort(arr):
    """Python's Timsort — O(n log n) guaranteed."""
    return sorted(arr)


# ── Benchmarking Infrastructure ──

def benchmark(sort_fn, arr, repeats=3):
    """
    Time a sorting function over multiple repetitions.
    Returns the minimum time (to reduce noise).
    """
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        sort_fn(arr)
        end = time.perf_counter()
        times.append(end - start)
    return min(times)


def generate_input(n, kind="random"):
    """Generate test arrays of various distributions."""
    if kind == "random":
        return [random.randint(0, n * 10) for _ in range(n)]
    elif kind == "sorted":
        return list(range(n))
    elif kind == "reversed":
        return list(range(n, 0, -1))
    elif kind == "nearly_sorted":
        arr = list(range(n))
        # Swap ~5% of elements
        for _ in range(max(1, n // 20)):
            i, j = random.randint(0, n - 1), random.randint(0, n - 1)
            arr[i], arr[j] = arr[j], arr[i]
        return arr
    else:
        raise ValueError(f"Unknown input kind: {kind}")


def main():
    random.seed(42)

    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Empirical Benchmarking of Sorting Algorithms            ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── Experiment 1: Growth rate comparison ──
    print("Experiment 1: Growth Rates (random input)")
    print("=" * 72)

    sizes = [500, 1000, 2000, 4000, 8000]
    algorithms = [
        ("Insertion Sort", insertion_sort, "n²"),
        ("Merge Sort",     merge_sort,     "n·log(n)"),
        ("Python Timsort", python_builtin_sort, "n·log(n)"),
    ]

    # Header
    header = f"  {'Size':>6}"
    for name, _, _ in algorithms:
        header += f" | {name:>16}"
    print(header)
    print(f"  {'─'*6}" + "─┼─".join(["─" * 16] * len(algorithms)))

    results = {name: [] for name, _, _ in algorithms}

    for n in sizes:
        arr = generate_input(n, "random")
        row = f"  {n:>6}"
        for name, fn, _ in algorithms:
            # Skip insertion sort for large n (too slow)
            if name == "Insertion Sort" and n > 16000:
                t = float('nan')
            else:
                t = benchmark(fn, arr, repeats=3)
            results[name].append((n, t))
            row += f" | {t:>13.6f} s"
        print(row)

    # ── Experiment 2: Growth rate ratios ──
    print("\n\nExperiment 2: Growth Rate Ratios")
    print("=" * 72)
    print("  If T(n) = Θ(f(n)), then T(n)/f(n) should approach a constant.\n")

    for name, _, complexity in algorithms:
        print(f"  {name} — expected {complexity}:")
        print(f"    {'n':>6} | {'T(n)':>12} | {'T(n)/f(n)':>12} | {'Ratio to prev':>14}")
        print(f"    {'─'*6}─┼─{'─'*12}─┼─{'─'*12}─┼─{'─'*14}")

        prev_time = None
        for n, t in results[name]:
            if math.isnan(t):
                continue
            if "n²" in complexity:
                f_n = n * n
            else:
                f_n = n * math.log2(n) if n > 1 else 1

            ratio = t / f_n * 1e9  # Scale for readability
            doubling = t / prev_time if prev_time and prev_time > 0 else float('nan')
            prev_time = t
            print(f"    {n:>6} | {t:>12.6f} | {ratio:>12.4f} | {doubling:>14.2f}x")
        print()

    # ── Experiment 3: Input distribution effects ──
    print("\nExperiment 3: Effect of Input Distribution (n=4000)")
    print("=" * 72)

    n = 4000
    distributions = ["random", "sorted", "reversed", "nearly_sorted"]

    header = f"  {'Algorithm':>20}"
    for dist in distributions:
        header += f" | {dist:>14}"
    print(header)
    print(f"  {'─'*20}" + "─┼─".join(["─" * 14] * len(distributions)))

    for name, fn, _ in algorithms:
        row = f"  {name:>20}"
        for dist in distributions:
            arr = generate_input(n, dist)
            t = benchmark(fn, arr, repeats=3)
            row += f" | {t:>11.6f} s"
        print(row)

    print("""
Observations:
  - Insertion sort is O(n) on sorted input (best case) but O(n²) on reversed
  - Merge sort is consistent across distributions (always O(n log n))
  - Timsort exploits existing order (very fast on sorted/nearly-sorted input)
  
Key takeaway: Theoretical complexity tells the growth rate story, but
constants, cache effects, and input distribution matter in practice.
""")


if __name__ == "__main__":
    main()
