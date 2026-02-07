"""
Deque Demo — Double-Ended Queue Operations and Sliding Window
==============================================================

Purpose:
    Demonstrate deque (double-ended queue) operations and its classic
    application: the sliding window maximum problem.

Key Concepts:
    - O(1) insertion and deletion at both ends
    - Python's collections.deque implementation
    - Sliding window maximum using a monotonic deque: O(n)

Expected Output:
    Deque operations traced, then the sliding window maximum computed.
"""

from collections import deque


def deque_basic_operations():
    """Demonstrate fundamental deque operations."""
    d = deque()
    
    operations = []
    
    # Push operations
    for val in [10, 20, 30]:
        d.append(val)
        operations.append(("append(%d)" % val, list(d)))
    
    d.appendleft(5)
    operations.append(("appendleft(5)", list(d)))
    
    d.appendleft(1)
    operations.append(("appendleft(1)", list(d)))
    
    # Pop operations
    val = d.pop()
    operations.append((f"pop() → {val}", list(d)))
    
    val = d.popleft()
    operations.append((f"popleft() → {val}", list(d)))
    
    return operations


def sliding_window_maximum(arr, k):
    """
    Find the maximum element in every contiguous window of size k.
    
    Brute force: O(n·k) — scan each window
    Monotonic deque: O(n) — maintain a deque of useful indices
    
    Invariant: The deque stores indices in decreasing order of arr values.
    The front of the deque is always the maximum for the current window.
    
    Algorithm:
    1. For each element arr[i]:
       a. Remove indices from back that are ≤ arr[i] (they can never be max)
       b. Add i to the back
       c. Remove front if it's outside the window (i - k)
       d. If i >= k-1, front of deque is the window maximum
    
    Time:  O(n) — each index added and removed at most once
    Space: O(k) — deque stores at most k indices
    """
    n = len(arr)
    if n == 0 or k == 0:
        return []
    
    dq = deque()  # Stores indices, not values
    result = []
    steps = []
    
    for i in range(n):
        # Remove elements outside the window
        while dq and dq[0] <= i - k:
            removed = dq.popleft()
            steps.append(f"    Remove expired index {removed} from front")
        
        # Remove elements smaller than arr[i] from the back
        while dq and arr[dq[-1]] <= arr[i]:
            removed = dq.pop()
            steps.append(f"    Remove index {removed} (arr[{removed}]={arr[removed]} ≤ arr[{i}]={arr[i]})")
        
        dq.append(i)
        steps.append(f"    Add index {i} (arr[{i}]={arr[i]}), deque indices: {list(dq)}")
        
        # Window is fully formed when i >= k - 1
        if i >= k - 1:
            max_val = arr[dq[0]]
            window = arr[i - k + 1: i + 1]
            result.append(max_val)
            steps.append(f"    → Window {window}, max = {max_val} (at index {dq[0]})")
        
        steps.append("")
    
    return result, steps


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Deque — Operations and Sliding Window Maximum           ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── Basic Operations ──
    print("═══ DEQUE BASIC OPERATIONS ═══\n")
    print("  Python's collections.deque: O(1) at both ends\n")
    
    operations = deque_basic_operations()
    for desc, state in operations:
        print(f"  {desc:25s} → deque: {state}")
    
    print("""
  Visualization:
  
       appendleft             append
           │                    │
           ▼                    ▼
    ┌───┬───┬───┬───┬───┐
    │ 1 │ 5 │ 10│ 20│ 30│
    └───┴───┴───┴───┴───┘
           ▲                    ▲
           │                    │
        popleft               pop
    """)

    # ── Sliding Window Maximum ──
    print("\n═══ SLIDING WINDOW MAXIMUM ═══\n")
    
    arr = [1, 3, -1, -3, 5, 3, 6, 7]
    k = 3
    
    print(f"  Array: {arr}")
    print(f"  Window size k = {k}")
    print(f"  {'─'*55}")
    
    result, steps = sliding_window_maximum(arr, k)
    
    print(f"\n  Step-by-step trace:")
    for step in steps:
        print(f"  {step}")
    
    print(f"\n  Window maximums: {result}")
    
    # Verify against brute force
    brute_force = [max(arr[i:i+k]) for i in range(len(arr) - k + 1)]
    assert result == brute_force, f"Mismatch: {result} vs {brute_force}"
    print(f"  Brute force:     {brute_force}")
    print(f"  ✓ Results match!")
    
    print(f"""
  Complexity Comparison:
  ┌──────────────────┬──────────┬─────────┐
  │ Approach         │ Time     │ Space   │
  ├──────────────────┼──────────┼─────────┤
  │ Brute force      │ O(n·k)   │ O(1)    │
  │ Monotonic deque  │ O(n)     │ O(k)    │
  │ Segment tree     │ O(n·logn)│ O(n)    │
  └──────────────────┴──────────┴─────────┘
  
  The monotonic deque approach is optimal for this problem.
  
  Key insight: Each element enters and leaves the deque exactly once,
  so total work across all iterations is O(n), not O(n·k).
""")

    # ── Second example ──
    print("\n  Second example:")
    arr2 = [8, 5, 10, 7, 9, 4, 15, 12, 90, 13]
    k2 = 4
    result2, _ = sliding_window_maximum(arr2, k2)
    print(f"  Array: {arr2}")
    print(f"  k = {k2}")
    print(f"  Window maximums: {result2}")
    brute2 = [max(arr2[i:i+k2]) for i in range(len(arr2) - k2 + 1)]
    assert result2 == brute2
    print(f"  ✓ Verified against brute force")


if __name__ == "__main__":
    main()
