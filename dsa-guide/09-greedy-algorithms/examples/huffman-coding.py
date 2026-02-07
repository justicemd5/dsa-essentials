"""
Huffman Coding — Complete Implementation
=========================================

Purpose:
    Implement Huffman coding from scratch: build a frequency table, construct
    the Huffman tree using a min-heap (priority queue), generate prefix-free
    binary codes, encode a string into bits, and decode bits back to the
    original string.  Display the tree structure and compute the compression
    ratio vs. fixed-width encoding.

Key Concepts:
    - Greedy algorithm: always merge the two lowest-frequency nodes
    - Prefix-free codes: no code is a prefix of another → unambiguous decoding
    - Priority queue (min-heap) for efficient minimum extraction
    - Optimal among all prefix-free codes (Shannon–Fano is not always optimal;
      Huffman is)
    - Compression ratio = encoded bits / fixed-width bits

Expected Output:
    Character Frequencies:
      'a' : 5
      'b' : 9
      'c' : 12
      'd' : 13
      'e' : 16
      'f' : 45

    Huffman Tree:
    └── [100]
        ├── f:45
        └── [55]
            ├── [25]
            │   ├── c:12
            │   └── d:13
            └── [30]
                ├── [14]
                │   ├── a:5
                │   └── b:9
                └── e:16

    Huffman Codes:
      'f' : 0          (1 bit)
      'c' : 100        (3 bits)
      'd' : 101        (3 bits)
      'a' : 1100       (4 bits)
      'b' : 1101       (4 bits)
      'e' : 111        (3 bits)

    --- Encoding Demo ---
    Original : abcdef
    Encoded  : 1100 1101 100 101 111 0
    Bit count: 18 bits

    --- Decoding Demo ---
    Decoded  : abcdef
    Match    : ✓

    --- Compression Analysis ---
    Fixed-width encoding : 3 bits/char × 6 chars = 18 bits
    Huffman encoding     : 18 bits
    Weighted Huffman     : 224 bits (for text with given frequencies)
    Weighted fixed-width : 300 bits (for text with given frequencies)
    Compression ratio    : 74.7%
    Space saved          : 25.3%
"""

from __future__ import annotations

import heapq
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# 1.  Huffman Tree Node
# ---------------------------------------------------------------------------

@dataclass(order=True)
class HuffmanNode:
    """A node in the Huffman tree.

    Ordering is by frequency so that the node can be placed directly into
    Python's heapq (a min-heap).  The 'tie_breaker' field ensures a
    deterministic ordering when two nodes share the same frequency — without
    it, Python would attempt to compare HuffmanNode objects directly when
    frequencies are equal, raising a TypeError.
    """
    freq: int
    tie_breaker: int = field(compare=True, repr=False)
    char: Optional[str] = field(default=None, compare=False)
    left: Optional["HuffmanNode"] = field(default=None, compare=False, repr=False)
    right: Optional["HuffmanNode"] = field(default=None, compare=False, repr=False)

    @property
    def is_leaf(self) -> bool:
        return self.left is None and self.right is None


# ---------------------------------------------------------------------------
# 2.  Build Frequency Table
# ---------------------------------------------------------------------------

def build_frequency_table(text: str) -> dict[str, int]:
    """Return a character → frequency mapping for the given text.

    >>> build_frequency_table("aab")
    {'a': 2, 'b': 1}
    """
    return dict(Counter(text))


# ---------------------------------------------------------------------------
# 3.  Build Huffman Tree
# ---------------------------------------------------------------------------

_counter = 0  # module-level counter for deterministic tie-breaking


def _next_tie_breaker() -> int:
    """Return a monotonically increasing integer for tie-breaking in the heap."""
    global _counter
    _counter += 1
    return _counter


def build_huffman_tree(freq_table: dict[str, int]) -> HuffmanNode:
    """Construct a Huffman tree from a frequency table and return the root.

    Algorithm (greedy):
        1. Create a leaf node for every character and push it into a min-heap.
        2. While the heap has more than one node:
           a. Extract the two nodes with the lowest frequency.
           b. Create a new internal node with these two as children and
              frequency = sum of their frequencies.
           c. Push the new node back into the heap.
        3. The last remaining node is the root of the Huffman tree.

    Time complexity:  O(n log n)  where n = number of distinct characters.
    Space complexity: O(n)  for the heap and tree nodes.
    """
    if not freq_table:
        raise ValueError("Frequency table is empty — nothing to encode.")

    # Edge case: single unique character
    if len(freq_table) == 1:
        char, freq = next(iter(freq_table.items()))
        leaf = HuffmanNode(freq=freq, tie_breaker=_next_tie_breaker(), char=char)
        # Wrap in a parent so that the leaf gets code "0"
        root = HuffmanNode(
            freq=freq,
            tie_breaker=_next_tie_breaker(),
            left=leaf,
            right=None,
        )
        return root

    # Build initial heap of leaf nodes
    heap: list[HuffmanNode] = []
    for char, freq in freq_table.items():
        node = HuffmanNode(freq=freq, tie_breaker=_next_tie_breaker(), char=char)
        heapq.heappush(heap, node)

    # Repeatedly merge the two smallest nodes
    while len(heap) > 1:
        left = heapq.heappop(heap)   # smallest frequency
        right = heapq.heappop(heap)  # second smallest frequency

        merged = HuffmanNode(
            freq=left.freq + right.freq,
            tie_breaker=_next_tie_breaker(),
            left=left,
            right=right,
        )
        heapq.heappush(heap, merged)

    return heap[0]  # root of the Huffman tree


# ---------------------------------------------------------------------------
# 4.  Generate Huffman Codes
# ---------------------------------------------------------------------------

def generate_codes(root: HuffmanNode) -> dict[str, str]:
    """Traverse the Huffman tree and return a character → binary code mapping.

    Convention: left edge = '0', right edge = '1'.

    The codes are prefix-free by construction — no code is a prefix of any
    other code because characters only appear at leaf nodes.
    """
    codes: dict[str, str] = {}

    def _traverse(node: Optional[HuffmanNode], current_code: str) -> None:
        if node is None:
            return
        if node.is_leaf and node.char is not None:
            # Assign the accumulated code (or "0" if this is the only character)
            codes[node.char] = current_code if current_code else "0"
            return
        _traverse(node.left, current_code + "0")
        _traverse(node.right, current_code + "1")

    _traverse(root, "")
    return codes


# ---------------------------------------------------------------------------
# 5.  Encode
# ---------------------------------------------------------------------------

def encode(text: str, codes: dict[str, str]) -> str:
    """Encode a string into a Huffman-coded binary string.

    >>> codes = {'a': '0', 'b': '10', 'c': '11'}
    >>> encode('abc', codes)
    '01011'
    """
    return "".join(codes[ch] for ch in text)


# ---------------------------------------------------------------------------
# 6.  Decode
# ---------------------------------------------------------------------------

def decode(bits: str, root: HuffmanNode) -> str:
    """Decode a Huffman-coded binary string back to the original text.

    Walk the tree from root to leaf for each bit:
        '0' → go left
        '1' → go right
    When a leaf is reached, emit its character and restart from the root.
    """
    if root.is_leaf:
        # Special case: single unique character
        return root.char * len(bits)  # type: ignore[operator]

    result: list[str] = []
    node = root

    for bit in bits:
        node = node.left if bit == "0" else node.right  # type: ignore[assignment]
        if node is None:
            raise ValueError("Invalid encoded bitstring — fell off the tree.")
        if node.is_leaf:
            result.append(node.char)  # type: ignore[arg-type]
            node = root  # restart from root for next character

    return "".join(result)


# ---------------------------------------------------------------------------
# 7.  Pretty-Print the Huffman Tree
# ---------------------------------------------------------------------------

def print_tree(node: Optional[HuffmanNode], prefix: str = "", is_left: bool = True,
               is_root: bool = True) -> None:
    """Print the Huffman tree in a directory-tree style.

    Internal nodes show their combined frequency in brackets [freq].
    Leaf nodes show char:freq.
    """
    if node is None:
        return

    if is_root:
        label = f"[{node.freq}]" if not node.is_leaf else f"{node.char}:{node.freq}"
        print(f"└── {label}")
        child_prefix = "    "
    else:
        connector = "├── " if is_left else "└── "
        label = f"[{node.freq}]" if not node.is_leaf else f"{node.char}:{node.freq}"
        print(f"{prefix}{connector}{label}")
        child_prefix = prefix + ("│   " if is_left else "    ")

    # Determine which children exist for correct connector drawing
    children = []
    if node.left is not None:
        children.append((node.left, True))
    if node.right is not None:
        children.append((node.right, False))

    for i, (child, _) in enumerate(children):
        is_left_child = i < len(children) - 1  # last child gets └──
        print_tree(child, child_prefix, is_left=is_left_child, is_root=False)


# ---------------------------------------------------------------------------
# 8.  Compression Analysis
# ---------------------------------------------------------------------------

def compression_analysis(text: str, freq_table: dict[str, int],
                         codes: dict[str, str]) -> None:
    """Print compression statistics comparing Huffman to fixed-width encoding."""

    n_chars = len(freq_table)
    total_chars = sum(freq_table.values())

    # Fixed-width: each character needs ceil(log2(n_chars)) bits
    if n_chars <= 1:
        fixed_bits_per_char = 1
    else:
        fixed_bits_per_char = (n_chars - 1).bit_length()  # ceil(log2(n_chars))

    # Weighted total bits for fixed-width
    fixed_total = fixed_bits_per_char * total_chars

    # Weighted total bits for Huffman
    huffman_total = sum(freq_table[ch] * len(codes[ch]) for ch in freq_table)

    ratio = huffman_total / fixed_total if fixed_total > 0 else 0
    savings = 1 - ratio

    print("--- Compression Analysis ---")
    print(f"Fixed-width encoding : {fixed_bits_per_char} bits/char "
          f"× {total_chars} chars = {fixed_total} bits")
    print(f"Huffman encoding     : {huffman_total} bits "
          f"(for text with given frequencies)")
    print(f"Weighted fixed-width : {fixed_total} bits "
          f"(for text with given frequencies)")
    print(f"Compression ratio    : {ratio:.1%}")
    print(f"Space saved          : {savings:.1%}")


# ---------------------------------------------------------------------------
# 9.  Main — Full Demonstration
# ---------------------------------------------------------------------------

def main() -> None:
    # ── Example 1: Classic textbook frequencies ──────────────────────────

    print("=" * 65)
    print("  HUFFMAN CODING — FULL DEMONSTRATION")
    print("=" * 65)

    # Frequency table from CLRS / standard textbook example
    freq_table: dict[str, int] = {
        "a": 5,
        "b": 9,
        "c": 12,
        "d": 13,
        "e": 16,
        "f": 45,
    }

    # Step 1: Display frequencies
    print("\nCharacter Frequencies:")
    for ch, freq in sorted(freq_table.items()):
        print(f"  '{ch}' : {freq}")

    # Step 2: Build Huffman tree
    root = build_huffman_tree(freq_table)

    # Step 3: Print tree structure
    print("\nHuffman Tree:")
    print_tree(root)

    # Step 4: Generate codes
    codes = generate_codes(root)

    print("\nHuffman Codes:")
    for ch in sorted(codes, key=lambda c: (len(codes[c]), c)):
        code = codes[ch]
        print(f"  '{ch}' : {code:<12s} ({len(code)} bit{'s' if len(code) > 1 else ''})")

    # Step 5: Encode a sample string
    sample = "abcdef"
    encoded = encode(sample, codes)

    print(f"\n--- Encoding Demo ---")
    print(f"Original : {sample}")
    print(f"Encoded  : {' '.join(codes[ch] for ch in sample)}")
    print(f"Bit count: {len(encoded)} bits")

    # Step 6: Decode back
    decoded = decode(encoded, root)

    print(f"\n--- Decoding Demo ---")
    print(f"Decoded  : {decoded}")
    print(f"Match    : {'✓' if decoded == sample else '✗'}")

    # Step 7: Compression analysis
    print()
    compression_analysis(sample, freq_table, codes)

    # ── Example 2: Encode a real sentence ────────────────────────────────

    print("\n" + "=" * 65)
    print("  ENCODING A REAL SENTENCE")
    print("=" * 65)

    sentence = "greedy algorithms are elegant and efficient"

    # Build everything from scratch for this sentence
    freq2 = build_frequency_table(sentence)
    root2 = build_huffman_tree(freq2)
    codes2 = generate_codes(root2)
    encoded2 = encode(sentence, codes2)
    decoded2 = decode(encoded2, root2)

    print(f"\nOriginal : \"{sentence}\"")
    print(f"Length   : {len(sentence)} characters")
    print(f"\nCharacter Frequencies (sorted):")
    for ch, freq in sorted(freq2.items(), key=lambda x: -x[1]):
        display_ch = "' '" if ch == " " else f"'{ch}'"
        print(f"  {display_ch:5s} : {freq}")

    print(f"\nHuffman Codes:")
    for ch in sorted(codes2, key=lambda c: (len(codes2[c]), c)):
        code = codes2[ch]
        display_ch = "' '" if ch == " " else f"'{ch}'"
        print(f"  {display_ch:5s} : {code:<12s} ({len(code)} bits)")

    print(f"\nEncoded bits : {len(encoded2)} bits")
    print(f"Fixed-width  : {len(sentence) * 8} bits (ASCII, 8 bits/char)")
    print(f"Compression  : {len(encoded2) / (len(sentence) * 8):.1%} of original")
    print(f"Decoded OK   : {'✓' if decoded2 == sentence else '✗'}")

    # ── Example 3: Edge case — single character ─────────────────────────

    print("\n" + "=" * 65)
    print("  EDGE CASE: SINGLE UNIQUE CHARACTER")
    print("=" * 65)

    single = "aaaaaaa"
    freq3 = build_frequency_table(single)
    root3 = build_huffman_tree(freq3)
    codes3 = generate_codes(root3)
    encoded3 = encode(single, codes3)
    decoded3 = decode(encoded3, root3)

    print(f"\nOriginal : \"{single}\"")
    print(f"Code     : 'a' → {codes3['a']}")
    print(f"Encoded  : {encoded3}")
    print(f"Decoded  : {decoded3}")
    print(f"Match    : {'✓' if decoded3 == single else '✗'}")

    print("\n" + "=" * 65)
    print("  Huffman coding demonstration complete.")
    print("=" * 65)


if __name__ == "__main__":
    main()
