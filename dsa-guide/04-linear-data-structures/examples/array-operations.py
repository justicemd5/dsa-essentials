"""
Array Operations — Common Operations with Complexity Analysis
==============================================================

Purpose:
    Demonstrates fundamental array operations, their implementations,
    and associated time/space complexities.

Key Concepts:
    - O(1) random access via index arithmetic
    - O(n) insertion/deletion due to element shifting
    - Two-pointer technique for O(n) algorithms
    - Array rotation, prefix sums, and sliding window

Expected Output:
    Demonstrations of each operation with before/after states and
    complexity annotations.
"""


def demonstrate_access():
    """O(1) — Direct index access."""
    arr = [10, 20, 30, 40, 50, 60, 70, 80]
    
    print("  Array:", arr)
    print(f"  arr[0] = {arr[0]}   (first element)")
    print(f"  arr[4] = {arr[4]}   (middle element)")
    print(f"  arr[-1] = {arr[-1]}  (last element, Python shorthand)")
    print(f"  Complexity: O(1) — address = base + index × element_size")


def demonstrate_insertion():
    """O(n) — Insert at position requires shifting."""
    arr = [10, 20, 30, 40, 50]
    print(f"  Before: {arr}")
    
    # Insert 25 at index 2
    pos = 2
    val = 25
    arr.insert(pos, val)
    print(f"  After insert({pos}, {val}): {arr}")
    print(f"  Complexity: O(n) — shifted {len(arr) - pos - 1} elements right")
    
    # Insert at end (append)
    arr.append(60)
    print(f"  After append(60): {arr}")
    print(f"  Complexity: O(1) amortized — no shifting needed")


def demonstrate_deletion():
    """O(n) — Delete at position requires shifting."""
    arr = [10, 20, 30, 40, 50]
    print(f"  Before: {arr}")
    
    # Delete at index 1
    removed = arr.pop(1)
    print(f"  After pop(1): {arr}  (removed {removed})")
    print(f"  Complexity: O(n) — shifted {len(arr) - 1} elements left")
    
    # Delete last element
    arr = [10, 20, 30, 40, 50]
    removed = arr.pop()
    print(f"  After pop(): {arr}  (removed {removed})")
    print(f"  Complexity: O(1) — no shifting needed")


def two_pointer_technique(arr, target):
    """
    Two-pointer technique: Find a pair that sums to target in a SORTED array.
    
    Time: O(n), Space: O(1)
    
    This is more efficient than the O(n²) brute-force nested loop.
    """
    left, right = 0, len(arr) - 1
    steps = 0
    
    while left < right:
        steps += 1
        current_sum = arr[left] + arr[right]
        
        if current_sum == target:
            return (left, right, arr[left], arr[right], steps)
        elif current_sum < target:
            left += 1      # Need a larger sum → move left pointer right
        else:
            right -= 1     # Need a smaller sum → move right pointer left
    
    return None


def prefix_sum(arr):
    """
    Build a prefix sum array for O(1) range sum queries.
    
    prefix[i] = arr[0] + arr[1] + ... + arr[i-1]
    Sum of arr[l..r] = prefix[r+1] - prefix[l]
    
    Build: O(n), Each query: O(1)
    """
    n = len(arr)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + arr[i]
    return prefix


def range_sum(prefix, left, right):
    """Sum of arr[left..right] using prefix sums. O(1)."""
    return prefix[right + 1] - prefix[left]


def rotate_array(arr, k):
    """
    Rotate array right by k positions using the reversal algorithm.
    
    Time: O(n), Space: O(1)
    
    Key insight: Reverse the whole array, then reverse the first k and last n-k.
    
    Example: [1,2,3,4,5], k=2
      Reverse all:    [5,4,3,2,1]
      Reverse [0:2]:  [4,5,3,2,1]
      Reverse [2:5]:  [4,5,1,2,3]  ✓
    """
    n = len(arr)
    k = k % n  # Handle k > n
    
    def reverse(a, start, end):
        while start < end:
            a[start], a[end] = a[end], a[start]
            start += 1
            end -= 1
    
    reverse(arr, 0, n - 1)
    reverse(arr, 0, k - 1)
    reverse(arr, k, n - 1)
    return arr


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Array Operations — With Complexity Analysis             ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── 1. Access ──
    print("1. Random Access — O(1)")
    print("─" * 50)
    demonstrate_access()

    # ── 2. Insertion ──
    print("\n2. Insertion")
    print("─" * 50)
    demonstrate_insertion()

    # ── 3. Deletion ──
    print("\n3. Deletion")
    print("─" * 50)
    demonstrate_deletion()

    # ── 4. Two-Pointer Technique ──
    print("\n4. Two-Pointer: Pair Sum — O(n)")
    print("─" * 50)
    arr = [1, 3, 5, 7, 9, 11, 15, 20]
    target = 16
    print(f"  Array: {arr}")
    print(f"  Target sum: {target}")
    result = two_pointer_technique(arr, target)
    if result:
        idx_l, idx_r, val_l, val_r, steps = result
        print(f"  Found: arr[{idx_l}]={val_l} + arr[{idx_r}]={val_r} = {target}")
        print(f"  Steps taken: {steps} (vs {len(arr)**2} for brute force)")
    else:
        print("  No pair found")

    # ── 5. Prefix Sums ──
    print("\n5. Prefix Sums — O(n) build, O(1) query")
    print("─" * 50)
    arr = [3, 1, 4, 1, 5, 9, 2, 6]
    prefix = prefix_sum(arr)
    print(f"  Array:  {arr}")
    print(f"  Prefix: {prefix}")
    
    queries = [(0, 3), (2, 5), (0, 7)]
    for l, r in queries:
        s = range_sum(prefix, l, r)
        actual = sum(arr[l:r + 1])
        print(f"  Sum arr[{l}..{r}] = {s}  (verify: {actual}) ✓")

    # ── 6. Array Rotation ──
    print("\n6. Array Rotation — O(n) time, O(1) space")
    print("─" * 50)
    arr = [1, 2, 3, 4, 5, 6, 7]
    k = 3
    print(f"  Before: {arr}")
    rotate_array(arr, k)
    print(f"  After rotate right by {k}: {arr}")
    print(f"  Algorithm: three reversals (O(n) total, O(1) extra space)")

    print("""
Summary of Array Operation Complexities:
┌─────────────────────┬──────────┬─────────────┐
│ Operation           │ Time     │ Space       │
├─────────────────────┼──────────┼─────────────┤
│ Access by index     │ O(1)     │ -           │
│ Insert at end       │ O(1)*    │ -           │
│ Insert at position  │ O(n)     │ -           │
│ Delete at end       │ O(1)     │ -           │
│ Delete at position  │ O(n)     │ -           │
│ Search (unsorted)   │ O(n)     │ -           │
│ Search (sorted)     │ O(log n) │ -           │
│ Two-pointer         │ O(n)     │ O(1)        │
│ Prefix sum build    │ O(n)     │ O(n)        │
│ Prefix sum query    │ O(1)     │ -           │
│ Rotation            │ O(n)     │ O(1)        │
└─────────────────────┴──────────┴─────────────┘
  * amortized for dynamic arrays
""")


if __name__ == "__main__":
    main()
