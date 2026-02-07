"""
MapReduce Word Count — Single-Machine Simulation
=================================================

Purpose:
    Simulate the MapReduce programming model on a single machine.
    The code is structured to clearly separate the three canonical phases
    (Map, Shuffle, Reduce) so the data flow is easy to follow.

Key Concepts:
    - Map phase:     Each "mapper" receives a text chunk (split) and emits
                     (key, value) pairs — here (word, 1) for each word.
    - Shuffle phase: The framework groups all emitted pairs by key, producing
                     (key, [v1, v2, ...]) for each unique key.
    - Reduce phase:  Each "reducer" receives one key and its value list, then
                     combines the values — here by summation.

    This mirrors exactly what systems like Hadoop, Spark (RDD), and Google's
    original MapReduce paper (Dean & Ghemawat, 2004) do, except communication
    happens via in-memory data structures instead of a network.

Expected Output:
    === INPUT SPLITS ===
    Split 0: "the quick brown fox jumps over the lazy dog"
    Split 1: "the dog jumped over the fox and the cat"
    Split 2: "a quick movement of the enemy will jeopardize six gun boats"

    === MAP PHASE ===
    Mapper 0 emitted 9 pairs
    Mapper 1 emitted 9 pairs
    Mapper 2 emitted 11 pairs
      Sample from Mapper 0: [('the', 1), ('quick', 1), ('brown', 1), ...]

    === SHUFFLE PHASE ===
    After shuffle: 20 unique keys
      'the'   -> [1, 1, 1, 1, 1]
      'quick' -> [1, 1]
      'dog'   -> [1, 1]
      ...

    === REDUCE PHASE ===
    Reducer output:
      a          : 1
      and        : 1
      boats      : 1
      brown      : 1
      cat        : 1
      dog        : 2
      ...
      the        : 5
      ...

    === VERIFICATION ===
    Total words in input : 29
    Total count in output: 29  ✓
"""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Callable


# ---------------------------------------------------------------------------
# Type aliases for clarity
# ---------------------------------------------------------------------------
KeyValue = tuple[str, int]         # (word, count)
GroupedKV = dict[str, list[int]]   # {word: [1, 1, ...]}


# ---------------------------------------------------------------------------
# MAP PHASE
# ---------------------------------------------------------------------------

def default_map_function(split: str) -> list[KeyValue]:
    """
    The mapper function.

    Takes a single input split (a chunk of text) and emits a list of
    (word, 1) pairs — one for every word occurrence.

    Processing steps:
        1. Convert to lowercase for case-insensitive counting.
        2. Extract words using a regex (letters and apostrophes).
        3. Emit (word, 1) for each word.

    Args:
        split: A string representing one input split.

    Returns:
        A list of (word, 1) key-value pairs.
    """
    words = re.findall(r"[a-z']+", split.lower())
    return [(word, 1) for word in words]


def map_phase(
    splits: list[str],
    map_fn: Callable[[str], list[KeyValue]] = default_map_function,
) -> list[list[KeyValue]]:
    """
    Execute the Map phase across all input splits.

    In a real distributed system each split would be processed on a
    different machine.  Here we process them sequentially but keep
    the outputs separate to show the per-mapper results.

    Args:
        splits: List of text chunks (one per mapper).
        map_fn: The user-defined map function.

    Returns:
        A list of lists — one inner list of (key, value) pairs per mapper.
    """
    mapper_outputs: list[list[KeyValue]] = []
    for split in splits:
        emitted = map_fn(split)
        mapper_outputs.append(emitted)
    return mapper_outputs


# ---------------------------------------------------------------------------
# SHUFFLE PHASE
# ---------------------------------------------------------------------------

def shuffle_phase(mapper_outputs: list[list[KeyValue]]) -> GroupedKV:
    """
    The Shuffle (group-by-key) phase.

    Collects ALL (key, value) pairs from every mapper and groups values
    by key.  In a real system this involves:
        1. Partitioning keys across reducers (e.g., hash(key) mod R).
        2. Sorting / grouping within each partition.
        3. Transferring data over the network.

    Here we simply use a defaultdict to accumulate values.

    Data flow illustration:

        Mapper 0 output:  [(the,1), (cat,1)]
        Mapper 1 output:  [(the,1), (dog,1)]
                              │
                              ▼
        Grouped:  { "the": [1, 1],
                    "cat": [1],
                    "dog": [1] }

    Args:
        mapper_outputs: Per-mapper lists of (key, value) pairs.

    Returns:
        A dictionary mapping each unique key to its list of values.
    """
    grouped: GroupedKV = defaultdict(list)
    for mapper_kvs in mapper_outputs:
        for key, value in mapper_kvs:
            grouped[key].append(value)
    return dict(grouped)


# ---------------------------------------------------------------------------
# REDUCE PHASE
# ---------------------------------------------------------------------------

def default_reduce_function(key: str, values: list[int]) -> KeyValue:
    """
    The reducer function.

    Receives a single key and all associated values, then combines
    them into one output value.  For word count, this is simply the sum.

    Args:
        key:    The word.
        values: List of counts (all 1s in basic word count).

    Returns:
        A single (key, aggregated_value) pair.
    """
    return (key, sum(values))


def reduce_phase(
    grouped: GroupedKV,
    reduce_fn: Callable[[str, list[int]], KeyValue] = default_reduce_function,
) -> list[KeyValue]:
    """
    Execute the Reduce phase.

    In a real system each reducer handles a subset of keys (determined
    by the partitioner).  Here we iterate over all keys.

    Args:
        grouped:   The shuffled data — {key: [values]}.
        reduce_fn: The user-defined reduce function.

    Returns:
        A list of (key, final_value) pairs — the final output.
    """
    results: list[KeyValue] = []
    for key in grouped:
        result = reduce_fn(key, grouped[key])
        results.append(result)
    return results


# ---------------------------------------------------------------------------
# FULL MAPREDUCE PIPELINE
# ---------------------------------------------------------------------------

def mapreduce(
    splits: list[str],
    map_fn: Callable[[str], list[KeyValue]] = default_map_function,
    reduce_fn: Callable[[str, list[int]], KeyValue] = default_reduce_function,
    verbose: bool = True,
) -> list[KeyValue]:
    """
    Run the complete MapReduce pipeline: Map → Shuffle → Reduce.

    This orchestrator mirrors the role of the MapReduce framework (e.g.,
    the JobTracker in Hadoop 1.x or the ApplicationMaster in YARN).

    Args:
        splits:     Input text chunks.
        map_fn:     Mapper function.
        reduce_fn:  Reducer function.
        verbose:    If True, print intermediate state for educational purposes.

    Returns:
        The final list of (key, value) result pairs.
    """

    # ── INPUT ──────────────────────────────────────────────────────────
    if verbose:
        print("=" * 60)
        print("=== INPUT SPLITS ===")
        print("=" * 60)
        for i, split in enumerate(splits):
            print(f'  Split {i}: "{split}"')
        print()

    # ── MAP ────────────────────────────────────────────────────────────
    mapper_outputs = map_phase(splits, map_fn)

    if verbose:
        print("=" * 60)
        print("=== MAP PHASE ===")
        print("=" * 60)
        for i, output in enumerate(mapper_outputs):
            print(f"  Mapper {i} emitted {len(output)} pairs")
        # Show sample
        if mapper_outputs:
            sample = mapper_outputs[0][:5]
            remaining = len(mapper_outputs[0]) - 5
            print(f"    Sample from Mapper 0: {sample}"
                  + (f" ... (+{remaining} more)" if remaining > 0 else ""))
        print()

    # ── SHUFFLE ────────────────────────────────────────────────────────
    grouped = shuffle_phase(mapper_outputs)

    if verbose:
        print("=" * 60)
        print("=== SHUFFLE PHASE ===")
        print("=" * 60)
        print(f"  After shuffle: {len(grouped)} unique keys")
        # Show a few grouped entries
        shown = 0
        for key in sorted(grouped):
            if shown < 6 or key in ("the", "dog", "quick"):
                print(f"    {key:15s} -> {grouped[key]}")
                shown += 1
        if len(grouped) > shown:
            print(f"    ... ({len(grouped) - shown} more keys)")
        print()

    # ── REDUCE ─────────────────────────────────────────────────────────
    results = reduce_phase(grouped, reduce_fn)
    results.sort(key=lambda kv: kv[0])  # Sort by key for readability

    if verbose:
        print("=" * 60)
        print("=== REDUCE PHASE ===")
        print("=" * 60)
        print("  Reducer output:")
        for key, count in results:
            print(f"    {key:15s}: {count}")
        print()

    return results


# ---------------------------------------------------------------------------
# DEMONSTRATION
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the MapReduce word count demonstration."""

    # Input data — in a real system these would be HDFS blocks or similar
    input_splits = [
        "the quick brown fox jumps over the lazy dog",
        "the dog jumped over the fox and the cat",
        "a quick movement of the enemy will jeopardize six gun boats",
    ]

    # Execute the full pipeline
    results = mapreduce(input_splits, verbose=True)

    # ── VERIFICATION ───────────────────────────────────────────────────
    total_words_input = sum(len(s.split()) for s in input_splits)
    total_count_output = sum(count for _, count in results)

    print("=" * 60)
    print("=== VERIFICATION ===")
    print("=" * 60)
    print(f"  Total words in input : {total_words_input}")
    print(f"  Total count in output: {total_count_output}  ", end="")
    if total_words_input == total_count_output:
        print("✓ PASS")
    else:
        print("✗ MISMATCH")
    print()

    # ── DATA FLOW DIAGRAM ─────────────────────────────────────────────
    print("=" * 60)
    print("=== DATA FLOW (CONCEPTUAL) ===")
    print("=" * 60)
    print("""
    ┌────────────┐     ┌────────────┐     ┌────────────┐
    │  Split 0   │     │  Split 1   │     │  Split 2   │
    │ "the quick │     │ "the dog   │     │ "a quick   │
    │  brown..." │     │  jumped.." │     │  movement" │
    └─────┬──────┘     └─────┬──────┘     └─────┬──────┘
          │                  │                  │
          ▼                  ▼                  ▼
    ┌────────────┐     ┌────────────┐     ┌────────────┐
    │  Mapper 0  │     │  Mapper 1  │     │  Mapper 2  │
    │ (the,1)    │     │ (the,1)    │     │ (a,1)      │
    │ (quick,1)  │     │ (dog,1)    │     │ (quick,1)  │
    │ (brown,1)  │     │ (jumped,1) │     │ (movement, │
    │  ...       │     │  ...       │     │  1) ...    │
    └─────┬──────┘     └─────┬──────┘     └─────┬──────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
                             ▼
                   ┌──────────────────┐
                   │   SHUFFLE PHASE  │
                   │                  │
                   │ Group by key:    │
                   │ the  → [1,1,1,  │
                   │         1,1]    │
                   │ quick→ [1,1]    │
                   │ dog  → [1,1]    │
                   │ fox  → [1,1]    │
                   │ ...             │
                   └────────┬─────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ Reducer  │  │ Reducer  │  │ Reducer  │
        │ a:1      │  │ dog:2    │  │ the:5    │
        │ and:1    │  │ enemy:1  │  │ quick:2  │
        │ boats:1  │  │ fox:2    │  │ ...      │
        │ ...      │  │ ...      │  │          │
        └──────────┘  └──────────┘  └──────────┘
    """)

    # ── ADDITIONAL EXAMPLE: Custom map/reduce ─────────────────────────
    print("=" * 60)
    print("=== BONUS: Character Count (Custom Map/Reduce) ===")
    print("=" * 60)
    print()

    def char_map(split: str) -> list[KeyValue]:
        """Emit (character, 1) for each alphabetic character."""
        return [(ch, 1) for ch in split.lower() if ch.isalpha()]

    char_results = mapreduce(input_splits, map_fn=char_map, verbose=False)

    print("  Character frequencies (top 10):")
    char_results.sort(key=lambda kv: -kv[1])
    for char, count in char_results[:10]:
        bar = "█" * count
        print(f"    '{char}' : {count:3d}  {bar}")
    print()


if __name__ == "__main__":
    main()
