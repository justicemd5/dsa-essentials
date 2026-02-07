"""
Hash Table Implementation — Chaining & Open Addressing (Linear Probing)
=======================================================================

Purpose:
    Provide a complete, from-scratch implementation of two hash table variants:
    1. ChainingHashTable  — separate chaining with linked-list buckets.
    2. OpenAddressingHashTable — linear probing with tombstone deletion.

    Both support insert, search, delete, and automatic resizing when the load
    factor crosses configurable thresholds.

Key Concepts:
    - Hash function design (polynomial rolling hash for strings, modular hash
      for integers, with universal-hashing-style perturbation).
    - Collision resolution: separate chaining vs. linear probing.
    - Load factor (α = n / m) tracking and dynamic table resizing.
    - Tombstone-based deletion for open addressing.
    - Amortized O(1) operations via table doubling.

Expected Output:
    The main() function runs a comprehensive demonstration that prints:
    • Step-by-step insertions, lookups, and deletions for both table types.
    • Internal table state after key operations (visualised in ASCII).
    • Load factor before and after automatic resizes.
    • A stress test inserting 10 000 elements, verifying correctness, and
      reporting final table statistics (size, load factor, collision counts).
"""

from __future__ import annotations

import random
import time
from typing import Any, Generator, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Helper: universal-style hash combiner
# ---------------------------------------------------------------------------

def _hash_key(key: Any, table_size: int) -> int:
    """
    Compute a non-negative hash index for *key* in a table of *table_size*
    slots.  Works for int, float, str, and any other hashable type by
    falling back to Python's built-in hash().
    """
    if isinstance(key, int):
        # Knuth multiplicative hash (good distribution for integers).
        h = (key * 2654435769) & 0xFFFFFFFF
    elif isinstance(key, str):
        # Polynomial rolling hash (base 37).
        h = 0
        for ch in key:
            h = (h * 37 + ord(ch)) & 0xFFFFFFFF
    else:
        h = hash(key) & 0xFFFFFFFF
    return h % table_size


# =========================================================================
# 1.  SEPARATE CHAINING HASH TABLE
# =========================================================================

class _ChainNode:
    """A singly-linked-list node used by ChainingHashTable."""

    __slots__ = ("key", "value", "next")

    def __init__(self, key: Any, value: Any, nxt: Optional["_ChainNode"] = None):
        self.key = key
        self.value = value
        self.next = nxt

    def __repr__(self) -> str:
        return f"({self.key!r}: {self.value!r})"


class ChainingHashTable:
    """
    Hash table using separate chaining for collision resolution.

    Each bucket is a singly-linked list of (key, value) nodes.  The table
    automatically doubles when the load factor exceeds *max_load* and halves
    when it drops below *min_load* (to a minimum capacity of
    *initial_capacity*).
    """

    DEFAULT_CAPACITY = 8
    MAX_LOAD = 0.75
    MIN_LOAD = 0.25

    def __init__(
        self,
        initial_capacity: int = DEFAULT_CAPACITY,
        max_load: float = MAX_LOAD,
        min_load: float = MIN_LOAD,
    ):
        self._capacity: int = max(initial_capacity, 1)
        self._size: int = 0
        self._max_load: float = max_load
        self._min_load: float = min_load
        self._buckets: List[Optional[_ChainNode]] = [None] * self._capacity
        self._collision_count: int = 0  # total collisions observed

    # -- public properties --------------------------------------------------

    @property
    def size(self) -> int:
        """Number of key-value pairs stored."""
        return self._size

    @property
    def capacity(self) -> int:
        """Current number of buckets."""
        return self._capacity

    @property
    def load_factor(self) -> float:
        return self._size / self._capacity if self._capacity else 0.0

    @property
    def collision_count(self) -> int:
        return self._collision_count

    # -- core operations ----------------------------------------------------

    def insert(self, key: Any, value: Any) -> None:
        """Insert or update *key* with *value*."""
        idx = _hash_key(key, self._capacity)
        node = self._buckets[idx]

        # Walk the chain — update if key already exists.
        while node is not None:
            if node.key == key:
                node.value = value
                return
            node = node.next

        # Key not found — prepend a new node.
        if self._buckets[idx] is not None:
            self._collision_count += 1
        self._buckets[idx] = _ChainNode(key, value, self._buckets[idx])
        self._size += 1

        # Resize up if load factor exceeded.
        if self.load_factor > self._max_load:
            self._resize(self._capacity * 2)

    def search(self, key: Any) -> Any:
        """Return the value associated with *key*, or raise KeyError."""
        idx = _hash_key(key, self._capacity)
        node = self._buckets[idx]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        raise KeyError(key)

    def delete(self, key: Any) -> Any:
        """Remove *key* and return its value, or raise KeyError."""
        idx = _hash_key(key, self._capacity)
        prev: Optional[_ChainNode] = None
        node = self._buckets[idx]

        while node is not None:
            if node.key == key:
                if prev is None:
                    self._buckets[idx] = node.next
                else:
                    prev.next = node.next
                self._size -= 1

                # Resize down if load factor is too low.
                new_cap = self._capacity // 2
                if (
                    self.load_factor < self._min_load
                    and new_cap >= self.DEFAULT_CAPACITY
                ):
                    self._resize(new_cap)

                return node.value
            prev = node
            node = node.next

        raise KeyError(key)

    def __contains__(self, key: Any) -> bool:
        try:
            self.search(key)
            return True
        except KeyError:
            return False

    def __getitem__(self, key: Any) -> Any:
        return self.search(key)

    def __setitem__(self, key: Any, value: Any) -> None:
        self.insert(key, value)

    def __delitem__(self, key: Any) -> None:
        self.delete(key)

    def __len__(self) -> int:
        return self._size

    def __repr__(self) -> str:
        pairs = ", ".join(f"{k!r}: {v!r}" for k, v in self.items())
        return f"ChainingHashTable({{{pairs}}})"

    # -- iteration ----------------------------------------------------------

    def keys(self) -> Generator[Any, None, None]:
        for bucket in self._buckets:
            node = bucket
            while node is not None:
                yield node.key
                node = node.next

    def values(self) -> Generator[Any, None, None]:
        for bucket in self._buckets:
            node = bucket
            while node is not None:
                yield node.value
                node = node.next

    def items(self) -> Generator[Tuple[Any, Any], None, None]:
        for bucket in self._buckets:
            node = bucket
            while node is not None:
                yield (node.key, node.value)
                node = node.next

    # -- internal -----------------------------------------------------------

    def _resize(self, new_capacity: int) -> None:
        """Rehash all entries into a new table of *new_capacity* buckets."""
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [None] * new_capacity
        self._size = 0
        self._collision_count = 0  # reset on rehash

        for bucket in old_buckets:
            node = bucket
            while node is not None:
                self.insert(node.key, node.value)
                node = node.next

    # -- visualisation ------------------------------------------------------

    def display(self, max_buckets: int = 20) -> str:
        """Return an ASCII representation of the table's internal state."""
        lines = [
            f"ChainingHashTable  size={self._size}  capacity={self._capacity}"
            f"  α={self.load_factor:.3f}  collisions={self._collision_count}",
            "─" * 60,
        ]
        shown = min(self._capacity, max_buckets)
        for i in range(shown):
            chain_parts: list[str] = []
            node = self._buckets[i]
            while node is not None:
                chain_parts.append(f"[{node.key!r}:{node.value!r}]")
                node = node.next
            chain_str = " → ".join(chain_parts) if chain_parts else "∅"
            lines.append(f"  [{i:>3}] → {chain_str}")
        if shown < self._capacity:
            lines.append(f"  ... ({self._capacity - shown} more buckets)")
        lines.append("─" * 60)
        return "\n".join(lines)


# =========================================================================
# 2.  OPEN ADDRESSING HASH TABLE  (Linear Probing)
# =========================================================================

# Sentinel object for tombstones (deleted slots).
_TOMBSTONE = object()


class OpenAddressingHashTable:
    """
    Hash table using open addressing with linear probing.

    Deleted entries are replaced by a tombstone sentinel so that probe
    chains are not broken.  The table resizes (doubles) when the load
    factor exceeds *max_load* and shrinks (halves) when it drops below
    *min_load*.  Resizing also purges all tombstones.
    """

    DEFAULT_CAPACITY = 8
    MAX_LOAD = 0.60   # keep lower than chaining for performance
    MIN_LOAD = 0.15

    def __init__(
        self,
        initial_capacity: int = DEFAULT_CAPACITY,
        max_load: float = MAX_LOAD,
        min_load: float = MIN_LOAD,
    ):
        self._capacity: int = max(initial_capacity, 1)
        self._size: int = 0          # live entries only
        self._tombstones: int = 0
        self._max_load: float = max_load
        self._min_load: float = min_load
        self._keys: List[Any] = [None] * self._capacity
        self._values: List[Any] = [None] * self._capacity
        self._collision_count: int = 0
        self._total_probes: int = 0  # cumulative probes across all ops

    # -- public properties --------------------------------------------------

    @property
    def size(self) -> int:
        return self._size

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def load_factor(self) -> float:
        """Effective load factor (live entries only)."""
        return self._size / self._capacity if self._capacity else 0.0

    @property
    def _occupied_factor(self) -> float:
        """Fraction of slots that are either live or tombstoned."""
        return (self._size + self._tombstones) / self._capacity

    @property
    def collision_count(self) -> int:
        return self._collision_count

    @property
    def total_probes(self) -> int:
        return self._total_probes

    # -- core operations ----------------------------------------------------

    def insert(self, key: Any, value: Any) -> None:
        """Insert or update *key* with *value*."""
        # Resize if too full (counting tombstones as occupied).
        if self._occupied_factor > self._max_load:
            self._resize(self._capacity * 2)

        idx = _hash_key(key, self._capacity)
        first_tombstone: int = -1
        probes = 0

        while True:
            slot_key = self._keys[idx]

            if slot_key is None:
                # Empty slot — insert here (or at earlier tombstone).
                target = first_tombstone if first_tombstone != -1 else idx
                self._keys[target] = key
                self._values[target] = value
                self._size += 1
                if first_tombstone != -1:
                    self._tombstones -= 1
                self._total_probes += probes
                if probes > 0:
                    self._collision_count += 1
                return

            if slot_key is _TOMBSTONE:
                if first_tombstone == -1:
                    first_tombstone = idx
            elif slot_key == key:
                # Key exists — update value.
                self._values[idx] = value
                self._total_probes += probes
                return

            probes += 1
            idx = (idx + 1) % self._capacity

    def search(self, key: Any) -> Any:
        """Return the value for *key*, or raise KeyError."""
        idx = _hash_key(key, self._capacity)
        probes = 0

        while True:
            slot_key = self._keys[idx]
            if slot_key is None:
                self._total_probes += probes
                raise KeyError(key)
            if slot_key is not _TOMBSTONE and slot_key == key:
                self._total_probes += probes
                return self._values[idx]
            probes += 1
            idx = (idx + 1) % self._capacity

    def delete(self, key: Any) -> Any:
        """Remove *key* and return its value, or raise KeyError."""
        idx = _hash_key(key, self._capacity)

        while True:
            slot_key = self._keys[idx]
            if slot_key is None:
                raise KeyError(key)
            if slot_key is not _TOMBSTONE and slot_key == key:
                value = self._values[idx]
                self._keys[idx] = _TOMBSTONE
                self._values[idx] = None
                self._size -= 1
                self._tombstones += 1

                # Resize down if load factor is very low.
                new_cap = self._capacity // 2
                if (
                    self.load_factor < self._min_load
                    and new_cap >= self.DEFAULT_CAPACITY
                ):
                    self._resize(new_cap)

                return value
            idx = (idx + 1) % self._capacity

    def __contains__(self, key: Any) -> bool:
        try:
            self.search(key)
            return True
        except KeyError:
            return False

    def __getitem__(self, key: Any) -> Any:
        return self.search(key)

    def __setitem__(self, key: Any, value: Any) -> None:
        self.insert(key, value)

    def __delitem__(self, key: Any) -> None:
        self.delete(key)

    def __len__(self) -> int:
        return self._size

    def __repr__(self) -> str:
        pairs = ", ".join(
            f"{k!r}: {v!r}"
            for k, v in self.items()
        )
        return f"OpenAddressingHashTable({{{pairs}}})"

    # -- iteration ----------------------------------------------------------

    def keys(self) -> Generator[Any, None, None]:
        for k in self._keys:
            if k is not None and k is not _TOMBSTONE:
                yield k

    def values(self) -> Generator[Any, None, None]:
        for i, k in enumerate(self._keys):
            if k is not None and k is not _TOMBSTONE:
                yield self._values[i]

    def items(self) -> Generator[Tuple[Any, Any], None, None]:
        for i, k in enumerate(self._keys):
            if k is not None and k is not _TOMBSTONE:
                yield (k, self._values[i])

    # -- internal -----------------------------------------------------------

    def _resize(self, new_capacity: int) -> None:
        """Rehash all live entries into a fresh table of *new_capacity*."""
        old_keys = self._keys
        old_values = self._values
        self._capacity = new_capacity
        self._keys = [None] * new_capacity
        self._values = [None] * new_capacity
        self._size = 0
        self._tombstones = 0
        self._collision_count = 0

        for i, k in enumerate(old_keys):
            if k is not None and k is not _TOMBSTONE:
                self.insert(k, old_values[i])

    # -- visualisation ------------------------------------------------------

    def display(self, max_slots: int = 20) -> str:
        """Return an ASCII representation of the table's internal state."""
        lines = [
            f"OpenAddressingHashTable  size={self._size}  "
            f"capacity={self._capacity}  α={self.load_factor:.3f}  "
            f"tombstones={self._tombstones}  collisions={self._collision_count}",
            "─" * 64,
        ]
        shown = min(self._capacity, max_slots)
        for i in range(shown):
            k = self._keys[i]
            if k is None:
                status = "—  (empty)"
            elif k is _TOMBSTONE:
                status = "⊘  (tombstone)"
            else:
                status = f"{k!r} : {self._values[i]!r}"
            lines.append(f"  [{i:>3}]  {status}")
        if shown < self._capacity:
            lines.append(f"  ... ({self._capacity - shown} more slots)")
        lines.append("─" * 64)
        return "\n".join(lines)


# =========================================================================
# 3.  DEMONSTRATION
# =========================================================================

def _section(title: str) -> None:
    """Print a section header."""
    width = 70
    print()
    print("=" * width)
    print(f"  {title}")
    print("=" * width)


def _subsection(title: str) -> None:
    print(f"\n--- {title} ---")


def demo_chaining() -> None:
    """Demonstrate the ChainingHashTable with step-by-step operations."""

    _section("CHAINING HASH TABLE DEMO")

    ht = ChainingHashTable(initial_capacity=4)

    # -- Insertions ---------------------------------------------------------
    _subsection("Inserting fruit prices")
    fruits = [
        ("apple", 1.20),
        ("banana", 0.50),
        ("cherry", 2.75),
        ("date", 3.00),
        ("elderberry", 5.50),
        ("fig", 1.80),
        ("grape", 2.10),
        ("honeydew", 4.00),
    ]
    for name, price in fruits:
        ht.insert(name, price)
        print(f"  Inserted {name!r:>14} → ${price:.2f}   "
              f"(size={ht.size}, cap={ht.capacity}, α={ht.load_factor:.3f})")

    print(f"\n  Table after all insertions:")
    print(ht.display())

    # -- Lookups ------------------------------------------------------------
    _subsection("Lookups")
    for key in ["cherry", "grape", "mango"]:
        try:
            val = ht.search(key)
            print(f"  search({key!r:>12}) = ${val:.2f}")
        except KeyError:
            print(f"  search({key!r:>12}) → KeyError (not found)")

    # -- Update existing key ------------------------------------------------
    _subsection("Update existing key")
    print(f"  Before: apple → ${ht.search('apple'):.2f}")
    ht.insert("apple", 1.50)
    print(f"  After:  apple → ${ht.search('apple'):.2f}")

    # -- Deletions ----------------------------------------------------------
    _subsection("Deletions")
    for key in ["banana", "fig", "elderberry"]:
        val = ht.delete(key)
        print(f"  Deleted {key!r:>14} (was ${val:.2f})   "
              f"(size={ht.size}, cap={ht.capacity}, α={ht.load_factor:.3f})")

    print(f"\n  Table after deletions:")
    print(ht.display())

    # -- Iteration ----------------------------------------------------------
    _subsection("Iterating over remaining items")
    for k, v in ht.items():
        print(f"    {k!r} → {v!r}")

    # -- Operator overloads -------------------------------------------------
    _subsection("Operator overloads")
    ht["kiwi"] = 2.30
    print(f"  ht['kiwi']  = {ht['kiwi']}")
    print(f"  'kiwi' in ht = {'kiwi' in ht}")
    print(f"  'mango' in ht = {'mango' in ht}")
    del ht["kiwi"]
    print(f"  After del ht['kiwi']: 'kiwi' in ht = {'kiwi' in ht}")


def demo_open_addressing() -> None:
    """Demonstrate the OpenAddressingHashTable with step-by-step operations."""

    _section("OPEN ADDRESSING (LINEAR PROBING) HASH TABLE DEMO")

    ht = OpenAddressingHashTable(initial_capacity=8)

    # -- Insertions ---------------------------------------------------------
    _subsection("Inserting city populations (millions)")
    cities = [
        ("Tokyo", 37.4),
        ("Delhi", 32.9),
        ("Shanghai", 29.2),
        ("São Paulo", 22.4),
        ("Mexico City", 21.9),
        ("Cairo", 21.3),
        ("Mumbai", 20.7),
        ("Beijing", 20.5),
        ("Dhaka", 23.2),
        ("Osaka", 19.1),
        ("New York", 18.8),
        ("Karachi", 16.8),
    ]
    for city, pop in cities:
        ht.insert(city, pop)
        print(f"  Inserted {city!r:>16} → {pop:>5.1f}M   "
              f"(size={ht.size}, cap={ht.capacity}, α={ht.load_factor:.3f})")

    print(f"\n  Table after all insertions:")
    print(ht.display())

    # -- Lookups ------------------------------------------------------------
    _subsection("Lookups")
    for key in ["Cairo", "Osaka", "London"]:
        try:
            val = ht.search(key)
            print(f"  search({key!r:>14}) = {val:.1f}M")
        except KeyError:
            print(f"  search({key!r:>14}) → KeyError (not found)")

    # -- Deletions and tombstones -------------------------------------------
    _subsection("Deletions (observe tombstones)")
    for key in ["Delhi", "Mumbai", "São Paulo"]:
        val = ht.delete(key)
        print(f"  Deleted {key!r:>16} (was {val:.1f}M)   "
              f"(size={ht.size}, cap={ht.capacity}, α={ht.load_factor:.3f})")

    print(f"\n  Table after deletions (note tombstone markers ⊘):")
    print(ht.display())

    # -- Re-insert into tombstone slots -------------------------------------
    _subsection("Re-insert into tombstone slots")
    ht.insert("Lagos", 15.4)
    ht.insert("Istanbul", 15.6)
    print(f"  Inserted Lagos and Istanbul — tombstones may be reused.")
    print(ht.display())


def demo_resize_tracking() -> None:
    """Show how the table grows and shrinks automatically."""

    _section("DYNAMIC RESIZING DEMO")

    ht = OpenAddressingHashTable(initial_capacity=4)
    print(f"  Initial capacity: {ht.capacity}")
    print()

    # Insert enough to trigger multiple resizes.
    for i in range(20):
        old_cap = ht.capacity
        ht.insert(f"key-{i}", i * 10)
        if ht.capacity != old_cap:
            print(f"  ↑ RESIZE at insert #{i}: "
                  f"capacity {old_cap} → {ht.capacity}  "
                  f"(size={ht.size}, α={ht.load_factor:.3f})")

    print(f"\n  After 20 inserts: size={ht.size}, capacity={ht.capacity}, "
          f"α={ht.load_factor:.3f}")

    # Delete most keys to trigger shrinks.
    print()
    for i in range(16):
        old_cap = ht.capacity
        ht.delete(f"key-{i}")
        if ht.capacity != old_cap:
            print(f"  ↓ SHRINK at delete #{i}: "
                  f"capacity {old_cap} → {ht.capacity}  "
                  f"(size={ht.size}, α={ht.load_factor:.3f})")

    print(f"\n  After 16 deletes: size={ht.size}, capacity={ht.capacity}, "
          f"α={ht.load_factor:.3f}")


def demo_stress_test() -> None:
    """Insert, verify, and delete 10 000 random elements in both tables."""

    _section("STRESS TEST  (10,000 elements)")

    n = 10_000
    keys = [f"item-{i}" for i in range(n)]
    values = list(range(n))
    combined = list(zip(keys, values))
    random.shuffle(combined)

    for label, TableClass in [
        ("ChainingHashTable", ChainingHashTable),
        ("OpenAddressingHashTable", OpenAddressingHashTable),
    ]:
        _subsection(f"{label}")
        ht = TableClass()

        # -- Insert ---------------------------------------------------------
        t0 = time.perf_counter()
        for k, v in combined:
            ht.insert(k, v)
        t_insert = time.perf_counter() - t0

        print(f"  Inserted {n:,} items in {t_insert*1000:.2f} ms")
        print(f"  size={ht.size}  capacity={ht.capacity}  "
              f"α={ht.load_factor:.3f}  collisions={ht.collision_count}")

        # -- Verify ---------------------------------------------------------
        t0 = time.perf_counter()
        errors = 0
        for k, v in combined:
            try:
                if ht.search(k) != v:
                    errors += 1
            except KeyError:
                errors += 1
        t_search = time.perf_counter() - t0
        print(f"  Verified {n:,} lookups in {t_search*1000:.2f} ms  "
              f"(errors: {errors})")

        # -- Delete half ----------------------------------------------------
        random.shuffle(combined)
        half = combined[: n // 2]
        t0 = time.perf_counter()
        for k, _ in half:
            ht.delete(k)
        t_delete = time.perf_counter() - t0
        print(f"  Deleted {len(half):,} items in {t_delete*1000:.2f} ms")
        print(f"  size={ht.size}  capacity={ht.capacity}  "
              f"α={ht.load_factor:.3f}")

        # -- Verify remaining -----------------------------------------------
        remaining = set(k for k, _ in combined[n // 2:])
        ok = all(k in ht for k in remaining)
        gone = all(k not in ht for k, _ in half)
        print(f"  Remaining keys present: {ok}  |  Deleted keys absent: {gone}")


# =========================================================================
# 4.  ENTRY POINT
# =========================================================================

def main() -> None:
    """Run all demonstrations."""
    demo_chaining()
    demo_open_addressing()
    demo_resize_tracking()
    demo_stress_test()


if __name__ == "__main__":
    main()
