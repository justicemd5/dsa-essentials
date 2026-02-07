"""
Queue Implementation — Linear Queue and Circular Queue
========================================================

Purpose:
    Implement FIFO queues using both a linked list and a circular array,
    highlighting the trade-offs and the elegance of modular arithmetic.

Key Concepts:
    - FIFO (First-In, First-Out) principle
    - Circular buffer to avoid wasted space in array-based queues
    - Modular arithmetic for index wrapping

Expected Output:
    Operations traced on both implementations, showing state at each step.
"""


class LinkedQueue:
    """
    Queue implemented using a singly linked list.
    
    All operations O(1) — we maintain both head and tail pointers.
    """
    
    class _Node:
        __slots__ = ['data', 'next']
        def __init__(self, data, next_node=None):
            self.data = data
            self.next = next_node
    
    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0
    
    def enqueue(self, item):
        """O(1) — Add to the tail."""
        new_node = self._Node(item)
        if self.is_empty():
            self._head = new_node
        else:
            self._tail.next = new_node
        self._tail = new_node
        self._size += 1
    
    def dequeue(self):
        """O(1) — Remove from the head."""
        if self.is_empty():
            raise IndexError("Dequeue from empty queue")
        data = self._head.data
        self._head = self._head.next
        self._size -= 1
        if self.is_empty():
            self._tail = None
        return data
    
    def front(self):
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._head.data
    
    def is_empty(self):
        return self._size == 0
    
    def __len__(self):
        return self._size
    
    def __repr__(self):
        items = []
        current = self._head
        while current:
            items.append(str(current.data))
            current = current.next
        return "front → " + " → ".join(items) + " ← rear" if items else "[empty]"


class CircularArrayQueue:
    """
    Queue implemented using a circular array (ring buffer).
    
    Key idea: Use modular arithmetic to wrap indices around the array,
    avoiding the need to shift elements.
    
    Invariants:
    - front: index of the first element
    - rear: index of the next empty slot
    - size: number of elements currently stored
    - Empty when size == 0
    - Full when size == capacity
    
    All operations O(1) (amortized with resizing).
    """
    
    DEFAULT_CAPACITY = 4
    
    def __init__(self, capacity=None):
        self._capacity = capacity or self.DEFAULT_CAPACITY
        self._data = [None] * self._capacity
        self._front = 0
        self._size = 0
    
    def _rear(self):
        """Index where the next element would be inserted."""
        return (self._front + self._size) % self._capacity
    
    def enqueue(self, item):
        """O(1) amortized — Add to the rear. Resize if full."""
        if self._size == self._capacity:
            self._resize(2 * self._capacity)
        
        self._data[self._rear()] = item
        self._size += 1
    
    def dequeue(self):
        """O(1) — Remove from the front."""
        if self.is_empty():
            raise IndexError("Dequeue from empty queue")
        
        data = self._data[self._front]
        self._data[self._front] = None  # Help GC
        self._front = (self._front + 1) % self._capacity
        self._size -= 1
        return data
    
    def front(self):
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._data[self._front]
    
    def is_empty(self):
        return self._size == 0
    
    def _resize(self, new_capacity):
        """Resize the circular buffer, unwinding the wrap-around."""
        old_data = self._data
        self._data = [None] * new_capacity
        for i in range(self._size):
            self._data[i] = old_data[(self._front + i) % self._capacity]
        self._front = 0
        self._capacity = new_capacity
    
    def __len__(self):
        return self._size
    
    def _visualize(self):
        """Show the internal circular buffer state."""
        slots = []
        for i in range(self._capacity):
            val = self._data[i]
            s = str(val) if val is not None else "_"
            markers = ""
            if i == self._front and self._size > 0:
                markers += "F"
            if i == self._rear():
                markers += "R"
            if markers:
                s = f"{s}({markers})"
            slots.append(f"{s:>6}")
        return "[" + "|".join(slots) + "]"
    
    def __repr__(self):
        if self.is_empty():
            return "[empty]"
        items = []
        for i in range(self._size):
            items.append(str(self._data[(self._front + i) % self._capacity]))
        return "front → " + " → ".join(items) + " ← rear"


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Queue Implementations                                   ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── Linked Queue ──
    print("═══ LINKED LIST QUEUE ═══\n")
    q = LinkedQueue()
    
    for val in ["A", "B", "C", "D"]:
        q.enqueue(val)
        print(f"  enqueue('{val}'): {q}")
    
    print(f"\n  front(): '{q.front()}'")
    print(f"  len: {len(q)}")
    
    for _ in range(2):
        val = q.dequeue()
        print(f"  dequeue() → '{val}': {q}")
    
    q.enqueue("E")
    print(f"  enqueue('E'): {q}")

    # ── Circular Array Queue ──
    print(f"\n\n═══ CIRCULAR ARRAY QUEUE ═══\n")
    print("  Capacity = 4, showing internal buffer state:\n")
    
    cq = CircularArrayQueue(capacity=4)
    print(f"  Initial buffer: {cq._visualize()}")
    
    operations = [
        ("enqueue(10)", lambda: cq.enqueue(10)),
        ("enqueue(20)", lambda: cq.enqueue(20)),
        ("enqueue(30)", lambda: cq.enqueue(30)),
        ("dequeue()",   lambda: cq.dequeue()),
        ("dequeue()",   lambda: cq.dequeue()),
        ("enqueue(40)", lambda: cq.enqueue(40)),
        ("enqueue(50)", lambda: cq.enqueue(50)),
        ("enqueue(60)", lambda: cq.enqueue(60)),  # Wraps around!
    ]
    
    for desc, op in operations:
        result = op()
        result_str = f" → {result}" if "dequeue" in desc else ""
        print(f"  {desc:20s}{result_str}")
        print(f"    Buffer: {cq._visualize()}")
        print(f"    Logical: {cq}")
        print()
    
    # Show wrap-around
    print("  Notice how indices wrap around using modular arithmetic:")
    print(f"    front = {cq._front}")
    print(f"    rear  = {cq._rear()}")
    print(f"    next index after {cq._capacity - 1} = "
          f"({cq._capacity - 1} + 1) % {cq._capacity} = 0  (wraps!)")

    # ── Resize demonstration ──
    print(f"\n\n═══ RESIZE BEHAVIOR ═══\n")
    cq2 = CircularArrayQueue(capacity=2)
    print(f"  Starting with capacity 2:")
    
    for val in range(1, 6):
        cq2.enqueue(val)
        print(f"  enqueue({val}): capacity={cq2._capacity}, size={len(cq2)}")
        print(f"    Buffer: {cq2._visualize()}")
    
    print("""
  Key Points:
  ───────────────────────────────────────────────────
  • Circular buffer avoids O(n) shifts on dequeue
  • Modular arithmetic: next_index = (i + 1) % capacity
  • When full, resize + unwrap the circular buffer
  • Amortized O(1) for all operations
  • Used in OS schedulers, BFS, print queues, etc.
  ───────────────────────────────────────────────────
""")


if __name__ == "__main__":
    main()
