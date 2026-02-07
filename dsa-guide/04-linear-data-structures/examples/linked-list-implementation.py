"""
Linked List Implementation — Singly and Doubly Linked Lists from Scratch
=========================================================================

Purpose:
    Implement singly and doubly linked lists with all major operations,
    demonstrating pointer manipulation, traversal, and the trade-offs
    vs. arrays.

Key Concepts:
    - Node-based storage with explicit pointers
    - O(1) insert/delete at head (and tail for doubly linked)
    - O(n) access by index (no random access)
    - Memory overhead of pointers per node

Expected Output:
    Operations traced with visual representation of list state.
"""


# ══════════════════════════════════════════════════════════════
# SINGLY LINKED LIST
# ══════════════════════════════════════════════════════════════

class SinglyNode:
    """A node in a singly linked list."""
    __slots__ = ['data', 'next']
    
    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node


class SinglyLinkedList:
    """
    Singly Linked List with head pointer.
    
    Memory layout:
        head → [data|next] → [data|next] → [data|next] → None
    
    Complexities:
        Insert at head:  O(1)
        Insert at tail:  O(n) — must traverse to find tail
        Delete at head:  O(1)
        Search:          O(n)
        Access by index: O(n)
    """
    
    def __init__(self):
        self.head = None
        self._size = 0
    
    def __len__(self):
        return self._size
    
    def is_empty(self):
        return self.head is None
    
    def insert_at_head(self, data):
        """O(1) — Create new node, point it to old head, update head."""
        self.head = SinglyNode(data, self.head)
        self._size += 1
    
    def insert_at_tail(self, data):
        """O(n) — Must traverse to the last node."""
        new_node = SinglyNode(data)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        self._size += 1
    
    def insert_at_position(self, data, position):
        """O(n) — Traverse to position, then insert."""
        if position <= 0:
            self.insert_at_head(data)
            return
        if position >= self._size:
            self.insert_at_tail(data)
            return
        
        current = self.head
        for _ in range(position - 1):
            current = current.next
        new_node = SinglyNode(data, current.next)
        current.next = new_node
        self._size += 1
    
    def delete_at_head(self):
        """O(1) — Update head to head.next."""
        if self.head is None:
            raise IndexError("Delete from empty list")
        data = self.head.data
        self.head = self.head.next
        self._size -= 1
        return data
    
    def delete_value(self, value):
        """O(n) — Find and remove the first occurrence of value."""
        if self.head is None:
            return False
        
        if self.head.data == value:
            self.head = self.head.next
            self._size -= 1
            return True
        
        current = self.head
        while current.next is not None:
            if current.next.data == value:
                current.next = current.next.next
                self._size -= 1
                return True
            current = current.next
        return False
    
    def search(self, value):
        """O(n) — Linear scan."""
        current = self.head
        index = 0
        while current is not None:
            if current.data == value:
                return index
            current = current.next
            index += 1
        return -1
    
    def get(self, index):
        """O(n) — Traverse to index."""
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of range")
        current = self.head
        for _ in range(index):
            current = current.next
        return current.data
    
    def reverse(self):
        """O(n) time, O(1) space — Iterative reversal using three pointers."""
        prev = None
        current = self.head
        while current is not None:
            next_node = current.next  # Save next
            current.next = prev       # Reverse pointer
            prev = current            # Advance prev
            current = next_node       # Advance current
        self.head = prev
    
    def to_list(self):
        """Convert to Python list for display."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result
    
    def __repr__(self):
        elements = self.to_list()
        chain = " → ".join(str(x) for x in elements)
        return f"head → {chain} → None"


# ══════════════════════════════════════════════════════════════
# DOUBLY LINKED LIST
# ══════════════════════════════════════════════════════════════

class DoublyNode:
    """A node in a doubly linked list."""
    __slots__ = ['data', 'prev', 'next']
    
    def __init__(self, data, prev_node=None, next_node=None):
        self.data = data
        self.prev = prev_node
        self.next = next_node


class DoublyLinkedList:
    """
    Doubly Linked List with sentinel head and tail nodes.
    
    Using sentinels simplifies edge cases — we never deal with None
    head/tail pointers.
    
    Memory layout:
        sentinel_head ⇄ [data] ⇄ [data] ⇄ [data] ⇄ sentinel_tail
    
    Complexities:
        Insert at head/tail: O(1)
        Delete at head/tail:  O(1)
        Delete given node:    O(1)
        Search:               O(n)
    """
    
    def __init__(self):
        # Sentinel nodes — never removed, simplify boundary conditions
        self._header = DoublyNode(None)
        self._trailer = DoublyNode(None)
        self._header.next = self._trailer
        self._trailer.prev = self._header
        self._size = 0
    
    def __len__(self):
        return self._size
    
    def is_empty(self):
        return self._size == 0
    
    def _insert_between(self, data, predecessor, successor):
        """O(1) — Insert a new node between two existing nodes."""
        new_node = DoublyNode(data, predecessor, successor)
        predecessor.next = new_node
        successor.prev = new_node
        self._size += 1
        return new_node
    
    def _delete_node(self, node):
        """O(1) — Remove a node by updating its neighbors' pointers."""
        predecessor = node.prev
        successor = node.next
        predecessor.next = successor
        successor.prev = predecessor
        self._size -= 1
        data = node.data
        node.prev = node.next = node.data = None  # Help garbage collection
        return data
    
    def insert_at_head(self, data):
        """O(1)"""
        self._insert_between(data, self._header, self._header.next)
    
    def insert_at_tail(self, data):
        """O(1)"""
        self._insert_between(data, self._trailer.prev, self._trailer)
    
    def delete_at_head(self):
        """O(1)"""
        if self.is_empty():
            raise IndexError("Delete from empty list")
        return self._delete_node(self._header.next)
    
    def delete_at_tail(self):
        """O(1)"""
        if self.is_empty():
            raise IndexError("Delete from empty list")
        return self._delete_node(self._trailer.prev)
    
    def to_list(self):
        result = []
        current = self._header.next
        while current is not self._trailer:
            result.append(current.data)
            current = current.next
        return result
    
    def __repr__(self):
        elements = self.to_list()
        chain = " ⇄ ".join(str(x) for x in elements)
        return f"HEAD ⇄ {chain} ⇄ TAIL"


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Linked List Implementations                             ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── Singly Linked List ──
    print("═══ SINGLY LINKED LIST ═══\n")
    sll = SinglyLinkedList()
    
    operations = [
        ("insert_at_head(30)", lambda: sll.insert_at_head(30)),
        ("insert_at_head(20)", lambda: sll.insert_at_head(20)),
        ("insert_at_head(10)", lambda: sll.insert_at_head(10)),
        ("insert_at_tail(40)", lambda: sll.insert_at_tail(40)),
        ("insert_at_position(25, 2)", lambda: sll.insert_at_position(25, 2)),
    ]
    
    for desc, op in operations:
        op()
        print(f"  {desc:30s} → {sll}")
    
    print(f"\n  Search for 25: index = {sll.search(25)}")
    print(f"  Search for 99: index = {sll.search(99)}")
    print(f"  Get index 2: {sll.get(2)}")
    print(f"  Length: {len(sll)}")
    
    print(f"\n  Reversing list:")
    print(f"    Before: {sll}")
    sll.reverse()
    print(f"    After:  {sll}")
    
    print(f"\n  Deleting:")
    print(f"    delete_at_head() → {sll.delete_at_head()}, list: {sll}")
    print(f"    delete_value(25) → {sll.delete_value(25)}, list: {sll}")

    # ── Doubly Linked List ──
    print(f"\n\n═══ DOUBLY LINKED LIST ═══\n")
    dll = DoublyLinkedList()
    
    for val in [10, 20, 30]:
        dll.insert_at_tail(val)
        print(f"  insert_at_tail({val}):  {dll}")
    
    dll.insert_at_head(5)
    print(f"  insert_at_head(5):   {dll}")
    
    print(f"\n  delete_at_head() → {dll.delete_at_head()}: {dll}")
    print(f"  delete_at_tail() → {dll.delete_at_tail()}: {dll}")
    
    print(f"\n  Length: {len(dll)}")
    print(f"  Contents: {dll.to_list()}")

    print("""
  Key Differences from Arrays:
  ┌──────────────────┬───────────────┬────────────────────┐
  │ Feature          │ Array         │ Linked List        │
  ├──────────────────┼───────────────┼────────────────────┤
  │ Memory layout    │ Contiguous    │ Scattered (heap)   │
  │ Cache locality   │ Excellent     │ Poor               │
  │ Random access    │ O(1)          │ O(n)               │
  │ Insert at front  │ O(n)          │ O(1)               │
  │ Extra memory     │ None          │ 1-2 pointers/node  │
  │ Resizing         │ Copy (amort.) │ Not needed         │
  └──────────────────┴───────────────┴────────────────────┘
""")


if __name__ == "__main__":
    main()
