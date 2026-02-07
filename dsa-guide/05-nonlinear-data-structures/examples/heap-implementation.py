"""
Binary Min-Heap — Complete Array-Based Implementation
======================================================

Purpose:
    Implement a binary min-heap using a Python list (array). Includes insert
    (with sift-up), extract-min (with sift-down), build-heap (heapify), peek,
    and a standalone heap sort function.

Key Concepts:
    - A min-heap is a complete binary tree where every parent ≤ its children.
    - The minimum element is always at the root (index 0).
    - Array mapping (0-indexed):
        Parent of i     → (i - 1) // 2
        Left child of i → 2*i + 1
        Right child of i→ 2*i + 2
    - Insert: append to end, sift up to restore heap property.
    - Extract-min: swap root with last, remove last, sift down to restore.
    - Build heap (heapify): sift down from the last internal node to the root.
      Runs in O(n), NOT O(n log n), due to the geometric sum of work.
    - Heap sort: build a max-heap, repeatedly extract-max. O(n log n), in-place.

Expected Output:
    === MIN-HEAP DEMONSTRATION ===

    Inserting elements one by one: [35, 20, 40, 10, 30, 15, 25]

    After insert 35: [35]
      Heap state:   35

    After insert 20: [20, 35]
      Heap state:   20
                    /
                   35

    After insert 40: [20, 35, 40]
    After insert 10: [10, 20, 40, 35]
    After insert 30: [10, 20, 40, 35, 30]
    After insert 15: [10, 20, 15, 35, 30, 40]
    After insert 25: [10, 20, 15, 35, 30, 40, 25]

    Peek (minimum): 10

    --- Extract-Min Operations ---
    Extracted 10 → heap: [15, 20, 25, 35, 30, 40]
    Extracted 15 → heap: [20, 30, 25, 35, 40]
    Extracted 20 → heap: [25, 30, 40, 35]

    === BUILD HEAP (HEAPIFY) ===
    Input array: [45, 20, 35, 5, 15, 30, 10, 25, 40, 50]
    After heapify: [5, 15, 10, 20, 50, 30, 35, 25, 40, 45]

    === HEAP SORT ===
    Input: [38, 27, 43, 3, 9, 82, 10]
    Sorted: [3, 9, 10, 27, 38, 43, 82]
"""


class MinHeap:
    """A binary min-heap implemented with a dynamic array.

    The heap property guarantees: for every node i (except the root),
    heap[parent(i)] <= heap[i].

    Visual example — heap [10, 20, 15, 35, 30, 40, 25]:

                10
              /    \\
            20      15
           /  \\   /  \\
          35  30  40  25

    Array index:  0   1   2   3   4   5   6
    Value:       10  20  15  35  30  40  25
    """

    def __init__(self) -> None:
        """Initialize an empty min-heap."""
        self._data: list[int] = []

    # ------------------------------------------------------------------
    # PRIVATE HELPERS — Index calculations
    # ------------------------------------------------------------------

    @staticmethod
    def _parent(i: int) -> int:
        """Return the index of the parent of node at index i.

        For 0-indexed array:  parent = (i - 1) // 2.
        """
        return (i - 1) // 2

    @staticmethod
    def _left_child(i: int) -> int:
        """Return the index of the left child of node at index i.

        For 0-indexed array: left_child = 2*i + 1.
        """
        return 2 * i + 1

    @staticmethod
    def _right_child(i: int) -> int:
        """Return the index of the right child of node at index i.

        For 0-indexed array: right_child = 2*i + 2.
        """
        return 2 * i + 2

    def _swap(self, i: int, j: int) -> None:
        """Swap elements at indices i and j."""
        self._data[i], self._data[j] = self._data[j], self._data[i]

    # ------------------------------------------------------------------
    # SIFT-UP (Bubble-Up)
    # ------------------------------------------------------------------

    def _sift_up(self, i: int) -> None:
        """Restore the heap property by moving a node UP.

        Called after insertion. The newly inserted element at index i
        may be smaller than its parent, violating the min-heap property.

        Algorithm:
            While i is not the root AND heap[i] < heap[parent(i)]:
                Swap heap[i] with heap[parent(i)]
                Move i up to parent(i)

        Time:  O(log n) — at most the height of the tree.
        Space: O(1).

        Visual example — sift up value 5 from index 4:

          Before:                After sifting 5 up:
               10                      5
              /  \\                   /  \\
            20    15      →        10    15
           /  \\                  /  \\
          35   5                35   20
               ↑ sift up
        """
        parent = self._parent(i)
        while i > 0 and self._data[i] < self._data[parent]:
            self._swap(i, parent)
            i = parent
            parent = self._parent(i)

    # ------------------------------------------------------------------
    # SIFT-DOWN (Bubble-Down)
    # ------------------------------------------------------------------

    def _sift_down(self, i: int) -> None:
        """Restore the heap property by moving a node DOWN.

        Called after extract-min or during heapify. The element at index i
        may be larger than one or both of its children.

        Algorithm:
            While i has at least a left child:
                Find the smallest among i, left child, and right child.
                If i is already the smallest, stop.
                Otherwise, swap i with the smallest child and continue.

        Time:  O(log n) — at most the height of the tree.
        Space: O(1).

        Visual example — sift down value 40 from root:

          Before:                After sifting 40 down:
               40                     15
              /  \\                  /  \\
            20    15     →        20    25
           /  \\  /  \\           /  \\  /  \\
          35  30 25  ...       35  30 40  ...
        """
        size = len(self._data)

        while True:
            smallest = i
            left = self._left_child(i)
            right = self._right_child(i)

            # Check if left child exists and is smaller than current smallest
            if left < size and self._data[left] < self._data[smallest]:
                smallest = left

            # Check if right child exists and is smaller than current smallest
            if right < size and self._data[right] < self._data[smallest]:
                smallest = right

            # If i is already the smallest, heap property is satisfied
            if smallest == i:
                break

            # Swap and continue sifting down
            self._swap(i, smallest)
            i = smallest

    # ------------------------------------------------------------------
    # PUBLIC OPERATIONS
    # ------------------------------------------------------------------

    def insert(self, value: int) -> None:
        """Insert a value into the heap.

        Algorithm:
            1. Append the new value at the end of the array (maintains
               the complete-tree shape).
            2. Sift it up to restore the min-heap property.

        Time:  O(log n).
        Space: O(1) amortized (array may resize).
        """
        self._data.append(value)
        self._sift_up(len(self._data) - 1)

    def extract_min(self) -> int:
        """Remove and return the minimum element (root).

        Algorithm:
            1. Save the root (minimum) value.
            2. Move the LAST element to the root position.
            3. Remove the last position.
            4. Sift down from the root to restore heap property.

        Why swap with last?
            Removing from the middle of an array is O(n). By swapping
            with the last element first, we can pop from the end in O(1),
            then only need to fix the heap property from the root.

        Time:  O(log n).
        Space: O(1).

        Raises:
            IndexError: If the heap is empty.
        """
        if not self._data:
            raise IndexError("extract_min from empty heap")

        # Save the minimum
        minimum = self._data[0]

        # Move last element to root
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)

        return minimum

    def peek(self) -> int:
        """Return the minimum element without removing it.

        Time:  O(1).
        Space: O(1).

        Raises:
            IndexError: If the heap is empty.
        """
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0]

    def size(self) -> int:
        """Return the number of elements in the heap."""
        return len(self._data)

    def is_empty(self) -> bool:
        """Return True if the heap has no elements."""
        return len(self._data) == 0

    def to_list(self) -> list[int]:
        """Return a copy of the underlying array (for display purposes)."""
        return list(self._data)

    # ------------------------------------------------------------------
    # BUILD HEAP (HEAPIFY)
    # ------------------------------------------------------------------

    @classmethod
    def heapify(cls, array: list[int]) -> "MinHeap":
        """Build a min-heap from an arbitrary array IN-PLACE.

        Algorithm (Floyd's heap construction):
            Start from the LAST INTERNAL NODE (parent of the last element)
            and sift down each node, working backwards to the root.

            The last internal node is at index (n // 2 - 1).

            Why bottom-up?
            - Leaves (roughly n/2 of them) are already trivial heaps.
            - We only sift down internal nodes.
            - Nodes near the bottom have short sift-down distances.

        Time complexity — O(n), NOT O(n log n):
            The total work is:
                Σ (number of nodes at height h) × h
              = Σ (n / 2^(h+1)) × h    for h = 0, 1, ..., log n
              = n × Σ h / 2^(h+1)
              = n × (constant ≤ 2)
              = O(n)

        Space: O(1) extra (modifies array in place, heap wraps it).

        Visual example — heapify [4, 10, 3, 5, 1]:

          Initial (as tree):        After heapify:
                4                        1
               / \\                     / \\
             10    3        →         4    3
            / \\                     / \\
           5   1                   5   10
        """
        heap = cls()
        heap._data = list(array)  # Copy to avoid mutating the input
        n = len(heap._data)

        # Start from the last internal node and sift down to the root
        # Last internal node = parent of last element = (n // 2 - 1)
        for i in range(n // 2 - 1, -1, -1):
            heap._sift_down(i)

        return heap

    # ------------------------------------------------------------------
    # VALIDATION
    # ------------------------------------------------------------------

    def is_valid_heap(self) -> bool:
        """Verify the min-heap property holds for every node.

        For every index i, check:
            heap[i] <= heap[left_child(i)]   (if left child exists)
            heap[i] <= heap[right_child(i)]  (if right child exists)

        Time: O(n).
        """
        n = len(self._data)
        for i in range(n):
            left = self._left_child(i)
            right = self._right_child(i)
            if left < n and self._data[i] > self._data[left]:
                return False
            if right < n and self._data[i] > self._data[right]:
                return False
        return True

    # ------------------------------------------------------------------
    # DISPLAY
    # ------------------------------------------------------------------

    def display_tree(self) -> str:
        """Return a simple level-by-level string representation.

        Example for [10, 20, 15, 35, 30]:

        Level 0:                10
        Level 1:          20        15
        Level 2:       35    30
        """
        if not self._data:
            return "(empty heap)"

        lines: list[str] = []
        level = 0
        i = 0
        n = len(self._data)

        while i < n:
            # Number of nodes at this level: 2^level
            count = 2 ** level
            level_nodes = self._data[i : i + count]
            indent = "  " * (2 ** max(0, 3 - level))
            spacing = "  " * (2 ** max(0, 4 - level))
            line = indent + spacing.join(str(x) for x in level_nodes)
            lines.append(f"Level {level}: {line}")
            i += count
            level += 1

        return "\n".join(lines)


# ======================================================================
# HEAP SORT
# ======================================================================

def heap_sort(array: list[int]) -> list[int]:
    """Sort an array in ascending order using heap sort.

    Algorithm:
        1. Build a MAX-heap from the array — O(n).
        2. Repeatedly swap the root (maximum) with the last unsorted
           element, reduce the heap size by 1, and sift down the new
           root — O(n log n).

    We use a max-heap (not min-heap) so that the largest element goes
    to the end, resulting in ascending order.

    Time:  O(n log n) — guaranteed, regardless of input.
    Space: O(1) — in-place (we modify the input array).
    Stability: NOT stable (relative order of equal elements may change).

    Visual example — sorting [4, 10, 3, 5, 1]:

      Step 1: Build max-heap → [10, 5, 3, 4, 1]

                10
               / \\
              5    3
             / \\
            4   1

      Step 2: Swap root(10) with last(1), reduce heap size:
              [1, 5, 3, 4, | 10]  → sift down → [5, 4, 3, 1, | 10]

      Step 3: Swap root(5) with last(1), reduce heap size:
              [1, 4, 3, | 5, 10]  → sift down → [4, 1, 3, | 5, 10]

      Step 4: Swap root(4) with last(3):
              [3, 1, | 4, 5, 10]  → sift down → [3, 1, | 4, 5, 10]

      Step 5: Swap root(3) with last(1):
              [1, | 3, 4, 5, 10]  → done!

      Result: [1, 3, 4, 5, 10]  ✓
    """
    arr = list(array)  # Work on a copy
    n = len(arr)

    if n <= 1:
        return arr

    # --- Helper: sift down for a MAX-heap within bounds [0, end) ---
    def _max_sift_down(data: list[int], i: int, end: int) -> None:
        """Sift down node at index i in a max-heap of size 'end'."""
        while True:
            largest = i
            left = 2 * i + 1
            right = 2 * i + 2

            if left < end and data[left] > data[largest]:
                largest = left
            if right < end and data[right] > data[largest]:
                largest = right

            if largest == i:
                break

            data[i], data[largest] = data[largest], data[i]
            i = largest

    # --- Step 1: Build a MAX-heap in O(n) ---
    for i in range(n // 2 - 1, -1, -1):
        _max_sift_down(arr, i, n)

    # --- Step 2: Extract max repeatedly ---
    for end in range(n - 1, 0, -1):
        # Swap the root (maximum) with the last element in the heap portion
        arr[0], arr[end] = arr[end], arr[0]
        # Shrink the heap by one and restore the max-heap property
        _max_sift_down(arr, 0, end)

    return arr


# ======================================================================
# DEMONSTRATION
# ======================================================================

def demonstrate_insertions() -> None:
    """Show heap state after each insertion."""
    print("=" * 60)
    print("MIN-HEAP DEMONSTRATION")
    print("=" * 60)

    heap = MinHeap()
    values = [35, 20, 40, 10, 30, 15, 25]

    print(f"\nInserting elements one by one: {values}\n")

    for v in values:
        heap.insert(v)
        print(f"  After insert {v:>2}: {heap.to_list()}")
        assert heap.is_valid_heap(), f"Heap property violated after inserting {v}!"

    print(f"\n  Peek (minimum): {heap.peek()}")
    print(f"  Heap size:      {heap.size()}")
    print(f"  Valid heap?     {heap.is_valid_heap()}")
    print(f"\n  Tree view:\n{heap.display_tree()}")


def demonstrate_extractions() -> None:
    """Show heap state after each extract-min."""
    print("\n" + "-" * 60)
    print("EXTRACT-MIN OPERATIONS")
    print("-" * 60)

    # Build a heap from scratch
    heap = MinHeap()
    for v in [35, 20, 40, 10, 30, 15, 25]:
        heap.insert(v)

    print(f"\n  Initial heap: {heap.to_list()}")
    print(f"  Extracting all elements in order:\n")

    extracted = []
    while not heap.is_empty():
        val = heap.extract_min()
        extracted.append(val)
        print(f"    Extracted {val:>2} → remaining heap: {heap.to_list()}")
        assert heap.is_valid_heap(), "Heap property violated after extraction!"

    print(f"\n  Extracted in order: {extracted}")
    print(f"  Is sorted?         {extracted == sorted(extracted)}")


def demonstrate_heapify() -> None:
    """Show building a heap from an unsorted array."""
    print("\n" + "-" * 60)
    print("BUILD HEAP (HEAPIFY) — O(n)")
    print("-" * 60)

    data = [45, 20, 35, 5, 15, 30, 10, 25, 40, 50]
    print(f"\n  Input array:  {data}")

    heap = MinHeap.heapify(data)
    print(f"  After heapify: {heap.to_list()}")
    print(f"  Valid heap?    {heap.is_valid_heap()}")
    print(f"  Minimum:       {heap.peek()}")
    print(f"\n  Tree view:\n{heap.display_tree()}")

    # Verify by extracting all — should come out sorted
    extracted = []
    while not heap.is_empty():
        extracted.append(heap.extract_min())
    print(f"\n  Extracted all: {extracted}")
    print(f"  Is sorted?     {extracted == sorted(extracted)}")


def demonstrate_heap_sort() -> None:
    """Show heap sort on sample arrays."""
    print("\n" + "-" * 60)
    print("HEAP SORT — O(n log n)")
    print("-" * 60)

    test_cases = [
        [38, 27, 43, 3, 9, 82, 10],
        [5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5],
        [42],
        [],
        [7, 7, 7, 7],
        [100, -5, 42, 0, -10, 33, 1],
    ]

    for arr in test_cases:
        sorted_arr = heap_sort(arr)
        status = "✓" if sorted_arr == sorted(arr) else "✗"
        print(f"  {status} Input: {str(arr):<30} → Sorted: {sorted_arr}")


def demonstrate_step_by_step_sift() -> None:
    """Walk through a sift-up and sift-down in detail."""
    print("\n" + "-" * 60)
    print("STEP-BY-STEP: SIFT-UP AND SIFT-DOWN")
    print("-" * 60)

    # --- Sift-Up Example ---
    print("\n  --- Sift-Up (inserting 2 into an existing heap) ---\n")

    heap = MinHeap.heapify([5, 10, 15, 20, 25, 30])
    print(f"  Heap before insert: {heap.to_list()}")
    print(f"  Inserting 2...")

    # Manually show the steps
    data = heap.to_list()
    data.append(2)  # Step 1: append at end
    print(f"  After append:       {data}  (2 added at index {len(data)-1})")

    i = len(data) - 1
    step = 1
    while i > 0:
        parent = (i - 1) // 2
        if data[i] < data[parent]:
            print(f"    Step {step}: data[{i}]={data[i]} < data[{parent}]={data[parent]}"
                  f" → swap → {data[:i]}...", end="")
            data[i], data[parent] = data[parent], data[i]
            print(f" → {data}")
            i = parent
            step += 1
        else:
            print(f"    Step {step}: data[{i}]={data[i]} >= data[{parent}]={data[parent]}"
                  f" → STOP")
            break
    if i == 0:
        print(f"    Reached root → STOP")
    print(f"  Final heap:         {data}")

    # --- Sift-Down Example ---
    print("\n  --- Sift-Down (after extracting min from heap) ---\n")

    heap = MinHeap.heapify([3, 10, 5, 20, 15, 8, 7])
    print(f"  Heap before extract: {heap.to_list()}")

    data = heap.to_list()
    removed = data[0]
    data[0] = data[-1]
    data.pop()
    print(f"  Extracted {removed}, moved last to root: {data}")

    i = 0
    n = len(data)
    step = 1
    while True:
        smallest = i
        left = 2 * i + 1
        right = 2 * i + 2

        if left < n and data[left] < data[smallest]:
            smallest = left
        if right < n and data[right] < data[smallest]:
            smallest = right

        if smallest == i:
            print(f"    Step {step}: data[{i}]={data[i]} is smaller than"
                  f" both children → STOP")
            break

        print(f"    Step {step}: data[{i}]={data[i]} > data[{smallest}]"
              f"={data[smallest]} → swap → ", end="")
        data[i], data[smallest] = data[smallest], data[i]
        print(data)
        i = smallest
        step += 1

    print(f"  Final heap:          {data}")


def main() -> None:
    demonstrate_insertions()
    demonstrate_extractions()
    demonstrate_heapify()
    demonstrate_heap_sort()
    demonstrate_step_by_step_sift()

    print("\n" + "=" * 60)
    print("All demonstrations complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
