"""
LRU Cache — O(1) Get and Put with Eviction Tracking
====================================================

Purpose:
    Implement a Least Recently Used (LRU) cache that supports O(1) time
    complexity for both `get` and `put` operations, using a hash map and a
    doubly linked list.  Track eviction events and compute hit/miss ratios
    to illustrate real-world cache performance characteristics.

Key Concepts:
    - Doubly linked list maintains access-recency order (most recent at head).
    - Hash map (dict) provides O(1) lookup from key to the corresponding
      linked-list node.
    - On a cache hit, the accessed node is moved to the head of the list.
    - On a cache miss with a full cache, the tail node (least recently used)
      is evicted.
    - Hit ratio = hits / total accesses.  A higher hit ratio means better
      cache utilisation.

Data Structure Layout:
    HEAD <-> [MRU node] <-> ... <-> [LRU node] <-> TAIL
    Both HEAD and TAIL are sentinel nodes (they hold no real data) and
    simplify edge-case handling for insertions and deletions.

Expected Output:
    The program demonstrates a sequence of put/get operations on a small
    cache (capacity 3), printing each operation's result, eviction events,
    the current cache state, and a final statistics summary including hit
    count, miss count, hit ratio, and the full eviction log.
"""

from __future__ import annotations


# ---------------------------------------------------------------------------
# Node for the doubly linked list
# ---------------------------------------------------------------------------

class DLLNode:
    """A node in a doubly linked list storing a key-value pair."""

    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: int = 0, value: int = 0) -> None:
        self.key = key
        self.value = value
        self.prev: DLLNode | None = None
        self.next: DLLNode | None = None

    def __repr__(self) -> str:
        return f"Node(key={self.key}, val={self.value})"


# ---------------------------------------------------------------------------
# LRU Cache
# ---------------------------------------------------------------------------

class LRUCache:
    """
    Least Recently Used (LRU) Cache with O(1) get/put.

    Parameters
    ----------
    capacity : int
        Maximum number of key-value pairs the cache can hold.
        Must be >= 1.

    Attributes
    ----------
    hits : int
        Number of successful `get` calls (key was present).
    misses : int
        Number of unsuccessful `get` calls (key was absent).
    evictions : list[tuple[int, int]]
        Log of (key, value) pairs evicted from the cache, in order.
    """

    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("Capacity must be at least 1")

        self.capacity = capacity
        self.size = 0
        self.map: dict[int, DLLNode] = {}  # key -> DLLNode

        # Sentinel head and tail simplify insert/remove logic.
        self.head = DLLNode()  # dummy head — MRU side
        self.tail = DLLNode()  # dummy tail — LRU side
        self.head.next = self.tail
        self.tail.prev = self.head

        # Statistics
        self.hits = 0
        self.misses = 0
        self.evictions: list[tuple[int, int]] = []

    # ---- internal linked-list helpers ------------------------------------

    def _add_after_head(self, node: DLLNode) -> None:
        """Insert *node* right after the HEAD sentinel (MRU position)."""
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _remove_node(self, node: DLLNode) -> None:
        """Unlink *node* from its current position in the list."""
        node.prev.next = node.next
        node.next.prev = node.prev

    def _move_to_head(self, node: DLLNode) -> None:
        """Move an existing node to the MRU position (right after HEAD)."""
        self._remove_node(node)
        self._add_after_head(node)

    def _pop_tail(self) -> DLLNode:
        """Remove and return the node just before the TAIL sentinel (LRU)."""
        lru_node = self.tail.prev
        self._remove_node(lru_node)
        return lru_node

    # ---- public API ------------------------------------------------------

    def get(self, key: int) -> int:
        """
        Retrieve the value for *key*.

        Returns the value if *key* exists (cache hit), or -1 if it does not
        (cache miss).  A hit moves the accessed node to the MRU position.
        """
        if key in self.map:
            node = self.map[key]
            self._move_to_head(node)
            self.hits += 1
            return node.value

        self.misses += 1
        return -1

    def put(self, key: int, value: int) -> None:
        """
        Insert or update the *key*-*value* pair.

        * If *key* already exists, update its value and move it to MRU.
        * If the cache is at capacity, evict the LRU item first.
        """
        if key in self.map:
            node = self.map[key]
            node.value = value
            self._move_to_head(node)
            return

        # New entry
        new_node = DLLNode(key, value)
        self.map[key] = new_node
        self._add_after_head(new_node)
        self.size += 1

        if self.size > self.capacity:
            evicted = self._pop_tail()
            del self.map[evicted.key]
            self.size -= 1
            self.evictions.append((evicted.key, evicted.value))

    # ---- convenience -----------------------------------------------------

    def contents(self) -> list[tuple[int, int]]:
        """Return cache contents in order from MRU to LRU."""
        result = []
        current = self.head.next
        while current is not self.tail:
            result.append((current.key, current.value))
            current = current.next
        return result

    @property
    def hit_ratio(self) -> float:
        """Return the hit ratio (0.0–1.0).  Returns 0.0 if no gets yet."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0

    def stats_summary(self) -> str:
        """Return a human-readable statistics summary."""
        total = self.hits + self.misses
        lines = [
            "╔══════════════════════════════════════╗",
            "║        LRU Cache Statistics          ║",
            "╠══════════════════════════════════════╣",
            f"║  Capacity        : {self.capacity:<17d} ║",
            f"║  Current size    : {self.size:<17d} ║",
            f"║  Total gets      : {total:<17d} ║",
            f"║  Hits            : {self.hits:<17d} ║",
            f"║  Misses          : {self.misses:<17d} ║",
            f"║  Hit ratio       : {self.hit_ratio:<17.2%} ║",
            f"║  Total evictions : {len(self.evictions):<17d} ║",
            "╚══════════════════════════════════════╝",
        ]
        return "\n".join(lines)

    def __repr__(self) -> str:
        items = ", ".join(f"{k}:{v}" for k, v in self.contents())
        return f"LRUCache(cap={self.capacity}, [{items}])"


# ---------------------------------------------------------------------------
# Demonstration
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 62)
    print("  LRU Cache — O(1) Get / Put with Eviction Tracking")
    print("=" * 62)

    cache = LRUCache(capacity=3)
    print(f"\nCreated cache with capacity = {cache.capacity}\n")

    # Helper to show an operation and the resulting cache state.
    def show(op: str, result: str = "") -> None:
        res = f" → {result}" if result else ""
        eviction_note = ""
        if cache.evictions:
            last = cache.evictions[-1]
            # Only mention eviction if it just happened (track via counter)
            eviction_note = ""  # handled below
        state = cache.contents()
        state_str = " → ".join(f"[{k}:{v}]" for k, v in state) or "(empty)"
        print(f"  {op:<28s}{res}")
        print(f"    Cache (MRU→LRU): {state_str}")
        print()

    eviction_count_before = 0

    def show_op(op: str, result: str = "") -> None:
        nonlocal eviction_count_before
        res = f" → {result}" if result else ""
        new_evictions = cache.evictions[eviction_count_before:]
        eviction_count_before = len(cache.evictions)
        state = cache.contents()
        state_str = " → ".join(f"[{k}:{v}]" for k, v in state) or "(empty)"
        print(f"  {op:<28s}{res}")
        for ek, ev in new_evictions:
            print(f"    ⚠ Evicted key={ek} (value={ev})")
        print(f"    Cache (MRU→LRU): {state_str}")
        print()

    # --- Sequence of operations -------------------------------------------

    print("─" * 62)
    print("  Step-by-step operations")
    print("─" * 62)
    print()

    # 1. Insert three items — fills the cache.
    cache.put(1, 10)
    show_op("put(1, 10)")

    cache.put(2, 20)
    show_op("put(2, 20)")

    cache.put(3, 30)
    show_op("put(3, 30)")

    # 2. Access key 1 — moves it to MRU.
    val = cache.get(1)
    show_op("get(1)", f"value={val}  [HIT]")

    # 3. Insert key 4 — cache is full, key 2 (LRU) is evicted.
    cache.put(4, 40)
    show_op("put(4, 40)")

    # 4. Try to access evicted key 2 — miss.
    val = cache.get(2)
    show_op("get(2)", f"value={val}  [MISS]")

    # 5. Access key 3 — hit, moves to MRU.
    val = cache.get(3)
    show_op("get(3)", f"value={val}  [HIT]")

    # 6. Update existing key 4 — value changes, moves to MRU.
    cache.put(4, 44)
    show_op("put(4, 44)  [update]")

    # 7. Insert key 5 — evicts LRU (key 1).
    cache.put(5, 50)
    show_op("put(5, 50)")

    # 8. Insert key 6 — evicts LRU (key 4).
    cache.put(6, 60)
    show_op("put(6, 60)")

    # 9. Burst of gets to show hit/miss tracking.
    for k in [3, 5, 6, 1, 2, 3]:
        val = cache.get(k)
        tag = "[HIT]" if val != -1 else "[MISS]"
        show_op(f"get({k})", f"value={val}  {tag}")

    # --- Statistics -------------------------------------------------------

    print("─" * 62)
    print()
    print(cache.stats_summary())
    print()

    # --- Eviction log -----------------------------------------------------

    print("  Eviction log (in order):")
    for i, (ek, ev) in enumerate(cache.evictions, 1):
        print(f"    {i}. key={ek}, value={ev}")
    print()

    # --- Final state ------------------------------------------------------

    print(f"  Final cache state: {cache}")
    print()
    print("=" * 62)
    print("  Complexity Reminder")
    print("=" * 62)
    print("""
    ┌───────────┬───────────┬─────────────────────────────────────┐
    │ Operation │ Time      │ Notes                               │
    ├───────────┼───────────┼─────────────────────────────────────┤
    │ get(key)  │ O(1)      │ Hash map lookup + DLL move-to-head  │
    │ put(k, v) │ O(1)      │ Hash map insert + DLL add/evict     │
    │ evict     │ O(1)      │ Remove DLL tail + hash map delete   │
    │ Space     │ O(cap)    │ cap nodes + cap hash map entries    │
    └───────────┴───────────┴─────────────────────────────────────┘
    """)


if __name__ == "__main__":
    main()
