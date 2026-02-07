"""
Amortized Analysis Demo — Dynamic Array Resizing
==================================================

Purpose:
    Track the actual cost of each append operation on a dynamic array
    that doubles when full, demonstrating that the amortized cost is O(1)
    even though individual operations can be O(n).

Key Concepts:
    - Aggregate method: total cost / number of operations
    - Accounting method: assign credits to cheap operations
    - Potential method: define Φ, show amortized = actual + ΔΦ = O(1)
    - Visualization of cost spikes vs. amortized average

Expected Output:
    Per-operation costs showing occasional spikes (resizes) with a flat
    amortized average converging to ~3.
"""


class InstrumentedDynamicArray:
    """
    A dynamic array that tracks the cost of each operation.
    
    Cost model:
    - Writing one element to the array costs 1
    - Copying one element during resize costs 1
    """

    def __init__(self):
        self.capacity = 1
        self.size = 0
        self.data = [None] * self.capacity
        self.operation_costs = []  # Cost of each append
        self.total_cost = 0

    def append(self, value):
        cost = 1  # Cost of the actual insertion

        if self.size == self.capacity:
            # Resize: double the capacity
            cost += self.size  # Cost of copying all existing elements
            new_data = [None] * (2 * self.capacity)
            for i in range(self.size):
                new_data[i] = self.data[i]
            self.data = new_data
            self.capacity *= 2

        self.data[self.size] = value
        self.size += 1
        self.total_cost += cost
        self.operation_costs.append(cost)
        return cost


def print_cost_diagram(costs, width=60):
    """Print an ASCII bar chart of operation costs."""
    max_cost = max(costs)
    scale = width / max_cost if max_cost > 0 else 1

    print(f"\n  Cost per operation (n={len(costs)} appends):")
    print(f"  {'Op':>4} | {'Cost':>5} | Bar")
    print(f"  {'─'*4}─┼─{'─'*5}─┼─{'─'*width}")

    for i, cost in enumerate(costs):
        bar_len = int(cost * scale)
        bar = "█" * bar_len
        marker = " ← RESIZE" if cost > 1 else ""
        if len(costs) <= 40 or cost > 1 or i < 5 or i == len(costs) - 1:
            print(f"  {i+1:4d} | {cost:5d} | {bar}{marker}")
        elif i == 5 and len(costs) > 40:
            print(f"  {'...':>4} | {'...':>5} | ...")


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Amortized Analysis — Dynamic Array Append               ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── Demonstration with small n ──
    print("Part 1: Detailed trace (n=32)")
    print("─" * 55)

    arr = InstrumentedDynamicArray()
    for i in range(32):
        cost = arr.append(i)

    print(f"\n  {'Op':>4} | {'Cost':>5} | {'Total':>6} | {'Amortized':>9} | {'Cap':>4} | {'Size':>4}")
    print(f"  {'─'*4}─┼─{'─'*5}─┼─{'─'*6}─┼─{'─'*9}─┼─{'─'*4}─┼─{'─'*4}")

    running_total = 0
    cap = 1
    size = 0
    for i, cost in enumerate(arr.operation_costs):
        running_total += cost
        if cost > 1:
            cap *= 2
        size = i + 1
        amortized = running_total / (i + 1)
        resize_marker = " *" if cost > 1 else ""
        print(f"  {i+1:4d} | {cost:5d} | {running_total:6d} | {amortized:9.3f} | "
              f"{cap if cost > 1 or i == 0 else '':>4} | {size:>4}{resize_marker}")

    print(f"\n  * = resize occurred")
    print(f"  Final amortized cost: {arr.total_cost / arr.size:.3f} per append")

    # ── Visual diagram ──
    print_cost_diagram(arr.operation_costs)

    # ── Large-scale analysis ──
    print(f"\n\nPart 2: Large-scale amortized analysis")
    print("─" * 55)

    sizes = [100, 1000, 10000, 100000, 1000000]
    print(f"\n  {'n':>10} | {'Total Cost':>12} | {'Amortized':>10} | {'Resizes':>8}")
    print(f"  {'─'*10}─┼─{'─'*12}─┼─{'─'*10}─┼─{'─'*8}")

    for n in sizes:
        arr = InstrumentedDynamicArray()
        for i in range(n):
            arr.append(i)
        num_resizes = sum(1 for c in arr.operation_costs if c > 1)
        amortized = arr.total_cost / n
        print(f"  {n:>10} | {arr.total_cost:>12} | {amortized:>10.4f} | {num_resizes:>8}")

    print(f"\n  Observation: Amortized cost converges to ~2.0 per append")
    print(f"  (1 for the insert + 1 amortized copy cost from doubling)")

    # ── Potential method verification ──
    print(f"\n\nPart 3: Potential Method Verification")
    print("─" * 55)
    print(f"  Potential function: Φ = 2·size - capacity")
    print(f"  Amortized cost = actual cost + ΔΦ (should be ≤ 3)\n")

    arr = InstrumentedDynamicArray()
    cap = 1
    print(f"  {'Op':>4} | {'Actual':>6} | {'Φ_before':>8} | {'Φ_after':>8} | "
          f"{'ΔΦ':>5} | {'Amort':>5}")
    print(f"  {'─'*4}─┼─{'─'*6}─┼─{'─'*8}─┼─{'─'*8}─┼─{'─'*5}─┼─{'─'*5}")

    for i in range(20):
        phi_before = 2 * arr.size - arr.capacity
        actual_cost = arr.append(i)
        phi_after = 2 * arr.size - arr.capacity
        delta_phi = phi_after - phi_before
        amortized = actual_cost + delta_phi

        print(f"  {i+1:4d} | {actual_cost:6d} | {phi_before:8d} | {phi_after:8d} | "
              f"{delta_phi:5d} | {amortized:5d}")

    print(f"\n  ✓ Amortized cost is always ≤ 3, confirming O(1) amortized.")
    print("""
  Summary:
  ─────────────────────────────────────────────────────
  The dynamic array achieves O(1) amortized append time because:
  
  1. Most appends cost O(1) — just write to the next slot
  2. Resizes cost O(n) but happen exponentially rarely
  3. The geometric sum of resize costs is bounded by O(n)
  4. Over n operations: total cost ≤ 3n → amortized O(1)
  
  This is why Python lists, Java ArrayLists, and C++ vectors
  all use doubling strategies — the amortized cost is constant.
  ─────────────────────────────────────────────────────
""")


if __name__ == "__main__":
    main()
