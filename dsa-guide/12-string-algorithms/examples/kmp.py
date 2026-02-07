"""
KMP (Knuth-Morris-Pratt) Pattern Matching Algorithm
====================================================

Purpose:
    Implement the KMP string matching algorithm, which finds all occurrences
    of a pattern P in a text T in O(n + m) time, where n = |T| and m = |P|.
    The key innovation is the prefix function (failure function) which allows
    the search to avoid re-examining characters that have already been matched.

Key Concepts:
    1. Prefix Function (Failure Function):
       - For a pattern P[0..m-1], π[i] is the length of the longest proper
         prefix of P[0..i] that is also a suffix of P[0..i].
       - This tells us: after a mismatch at position j, the next viable
         alignment starts with P[0..π[j-1]-1] already matched.

    2. KMP Search:
       - Scan the text left to right, maintaining the number of matched
         pattern characters.
       - On a mismatch, use the prefix function to shift the pattern
         intelligently instead of restarting from scratch.
       - The text pointer never moves backward — guaranteeing O(n) search.

    3. Why It Works (Invariant):
       - At every step, q characters of the pattern have been matched
         against the text.
       - The prefix function ensures we only shift to positions where a
         match is still possible, skipping all shifts that are guaranteed
         to fail.

Expected Output:
    The program runs multiple test cases and prints:
    - The computed prefix function for each pattern.
    - All match positions found.
    - A step-by-step trace for a selected example showing how the prefix
      function avoids redundant comparisons.
"""


def compute_prefix_function(pattern: str) -> list[int]:
    """
    Compute the prefix function (failure function) for the given pattern.

    The prefix function π for a string P is defined as:
        π[i] = length of the longest proper prefix of P[0..i]
               that is also a suffix of P[0..i]

    A "proper prefix" means the prefix cannot be the entire string P[0..i].

    Algorithm walkthrough for pattern "ABABAC":
        Index:  0  1  2  3  4  5
        Char:   A  B  A  B  A  C

        i=0: π[0] = 0 (by definition — no proper prefix for a single char)
        i=1: Compare P[0]='A' with P[1]='B' → mismatch → π[1] = 0
        i=2: Compare P[0]='A' with P[2]='A' → match, k=1 → π[2] = 1
        i=3: Compare P[1]='B' with P[3]='B' → match, k=2 → π[3] = 2
        i=4: Compare P[2]='A' with P[4]='A' → match, k=3 → π[4] = 3
        i=5: Compare P[3]='B' with P[5]='C' → mismatch
             k = π[2] = 1 → Compare P[1]='B' with P[5]='C' → mismatch
             k = π[0] = 0 → Compare P[0]='A' with P[5]='C' → mismatch
             π[5] = 0

        Result: [0, 0, 1, 2, 3, 0]

    Parameters:
        pattern: The pattern string.

    Returns:
        A list of integers representing the prefix function values.

    Time Complexity:  O(m), where m = len(pattern)
    Space Complexity: O(m) for the prefix function array
    """
    m = len(pattern)
    if m == 0:
        return []

    pi = [0] * m  # π[0] = 0 by definition
    k = 0  # length of the previous longest matching prefix-suffix

    for q in range(1, m):
        # Fall back through the prefix function chain until we find a match
        # or exhaust all possibilities (k == 0)
        while k > 0 and pattern[k] != pattern[q]:
            k = pi[k - 1]

        # If the characters match, extend the current prefix-suffix
        if pattern[k] == pattern[q]:
            k += 1

        pi[q] = k

    return pi


def kmp_search(text: str, pattern: str) -> list[int]:
    """
    Find all occurrences of pattern in text using the KMP algorithm.

    Parameters:
        text:    The text to search in.
        pattern: The pattern to search for.

    Returns:
        A list of starting indices (0-based) where pattern occurs in text.

    Time Complexity:  O(n + m) total (O(m) preprocessing + O(n) search)
    Space Complexity: O(m) for the prefix function
    """
    n = len(text)
    m = len(pattern)

    if m == 0:
        return list(range(n + 1))  # empty pattern matches everywhere
    if n < m:
        return []

    pi = compute_prefix_function(pattern)
    matches = []
    q = 0  # number of characters matched so far

    for i in range(n):
        # On mismatch, use prefix function to determine next comparison
        # position — this is where redundant comparisons are avoided
        while q > 0 and pattern[q] != text[i]:
            q = pi[q - 1]

        # If characters match, advance in the pattern
        if pattern[q] == text[i]:
            q += 1

        # Full match found
        if q == m:
            matches.append(i - m + 1)
            # Continue searching for overlapping matches
            q = pi[q - 1]

    return matches


def kmp_search_with_trace(text: str, pattern: str) -> list[int]:
    """
    KMP search with detailed step-by-step trace output.

    This function prints every comparison made during the search, showing
    exactly how the prefix function avoids redundant work.

    Parameters:
        text:    The text to search in.
        pattern: The pattern to search for.

    Returns:
        A list of starting indices where pattern occurs in text.
    """
    n = len(text)
    m = len(pattern)

    if m == 0:
        return list(range(n + 1))
    if n < m:
        return []

    pi = compute_prefix_function(pattern)
    matches = []
    q = 0  # number of characters matched

    print(f"\n{'=' * 70}")
    print(f"STEP-BY-STEP KMP TRACE")
    print(f"{'=' * 70}")
    print(f"Text:    \"{text}\"")
    print(f"Pattern: \"{pattern}\"")
    print(f"Prefix function π: {pi}")
    print(f"{'─' * 70}")

    total_comparisons = 0
    brute_force_comparisons = 0  # for comparison

    for i in range(n):
        # Track fallbacks
        while q > 0 and pattern[q] != text[i]:
            old_q = q
            q = pi[q - 1]
            print(f"  i={i:2d}: Mismatch T[{i}]='{text[i]}' vs P[{old_q}]='{pattern[old_q]}'"
                  f"  →  fallback q: {old_q} → {q} (using π[{old_q - 1}]={pi[old_q - 1]})")
            total_comparisons += 1

        total_comparisons += 1
        if pattern[q] == text[i]:
            q += 1
            print(f"  i={i:2d}: Match    T[{i}]='{text[i]}' == P[{q - 1}]='{pattern[q - 1]}'"
                  f"  →  q={q}", end="")
            if q == m:
                match_pos = i - m + 1
                matches.append(match_pos)
                print(f"  *** FULL MATCH at position {match_pos} ***", end="")
                q = pi[q - 1]
                print(f"  (continue with q={q})")
            else:
                print()
        else:
            print(f"  i={i:2d}: Mismatch T[{i}]='{text[i]}' vs P[{q}]='{pattern[q]}'"
                  f"  →  q stays at {q}")

    # Compute what brute force would have done
    for s in range(n - m + 1):
        for j in range(m):
            brute_force_comparisons += 1
            if text[s + j] != pattern[j]:
                break

    print(f"{'─' * 70}")
    print(f"KMP comparisons:         {total_comparisons}")
    print(f"Brute-force comparisons: {brute_force_comparisons}")
    print(f"Comparisons saved:       {brute_force_comparisons - total_comparisons}")
    print(f"Matches found at:        {matches}")
    print(f"{'=' * 70}\n")

    return matches


def visualize_prefix_function(pattern: str) -> None:
    """
    Print a detailed visualization of the prefix function computation.

    For each position, shows the longest proper prefix that is also a suffix.
    """
    pi = compute_prefix_function(pattern)
    m = len(pattern)

    print(f"\n{'=' * 60}")
    print(f"PREFIX FUNCTION VISUALIZATION")
    print(f"{'=' * 60}")
    print(f"Pattern: \"{pattern}\"")
    print()

    # Header
    print(f"  Index:  ", end="")
    for i in range(m):
        print(f"{i:>3}", end="")
    print()

    print(f"  Char:   ", end="")
    for c in pattern:
        print(f"  {c}", end="")
    print()

    print(f"  π:      ", end="")
    for v in pi:
        print(f"{v:>3}", end="")
    print()
    print()

    # Show the prefix-suffix overlap for each position
    for i in range(m):
        if pi[i] > 0:
            prefix = pattern[:pi[i]]
            suffix = pattern[i - pi[i] + 1:i + 1]
            print(f"  π[{i}] = {pi[i]}:  prefix \"{prefix}\" == suffix \"{suffix}\"")

            # Visual alignment
            full = pattern[:i + 1]
            print(f"          {full}")
            print(f"          {'─' * pi[i]}{' ' * (i + 1 - 2 * pi[i])}{'─' * pi[i]}")
            print(f"          {'↑ prefix':<{i + 1 - pi[i] + 8}}{'↑ suffix'}")
            print()
        else:
            print(f"  π[{i}] = 0:  no proper prefix equals suffix")

    print(f"{'=' * 60}\n")


def run_test_cases() -> None:
    """Run comprehensive test cases for the KMP algorithm."""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║              KMP PATTERN MATCHING — TEST SUITE             ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    test_cases = [
        # (text, pattern, expected_matches, description)
        (
            "ABABDABACDABABCABAB",
            "ABABCABAB",
            [10],
            "Standard case — single match"
        ),
        (
            "AAAAAAAAA",
            "AAA",
            [0, 1, 2, 3, 4, 5, 6],
            "Overlapping matches — all A's"
        ),
        (
            "ABCABCABCABC",
            "ABCABC",
            [0, 3, 6],
            "Overlapping periodic pattern"
        ),
        (
            "HELLO WORLD",
            "WORLD",
            [6],
            "Match at end of text"
        ),
        (
            "AABAACAADAABAABA",
            "AABA",
            [0, 9, 12],
            "Multiple non-overlapping and overlapping matches"
        ),
        (
            "ABCDEFGH",
            "XYZ",
            [],
            "No match — pattern not in text"
        ),
        (
            "A",
            "A",
            [0],
            "Single character — exact match"
        ),
        (
            "A",
            "AB",
            [],
            "Pattern longer than text"
        ),
        (
            "",
            "A",
            [],
            "Empty text"
        ),
        (
            "ABCABC",
            "",
            [0, 1, 2, 3, 4, 5, 6],
            "Empty pattern — matches everywhere"
        ),
        (
            "AAACAAAA",
            "AAAA",
            [4],
            "Near-match followed by real match"
        ),
        (
            "ISSISSIPPI",
            "ISSI",
            [0, 3],
            "Overlapping in 'MISSISSIPPI'-like string"
        ),
        (
            "ABABABABABAB",
            "ABAB",
            [0, 2, 4, 6, 8],
            "Highly periodic — many overlapping matches"
        ),
        (
            "THE CAT SAT ON THE MAT",
            "THE",
            [0, 15],
            "Word-level matches in a sentence"
        ),
        (
            "GCATCGCAGAGAGTATACAGTACG",
            "GCAGAGAG",
            [5],
            "Bioinformatics-style DNA pattern matching"
        ),
    ]

    passed = 0
    failed = 0

    for i, (text, pattern, expected, description) in enumerate(test_cases, 1):
        result = kmp_search(text, pattern)
        status = "PASS ✓" if result == expected else "FAIL ✗"

        if result == expected:
            passed += 1
        else:
            failed += 1

        print(f"\nTest {i:2d}: {status} — {description}")
        print(f"  Text:     \"{text}\"")
        print(f"  Pattern:  \"{pattern}\"")

        if pattern:
            pi = compute_prefix_function(pattern)
            print(f"  π:        {pi}")

        print(f"  Found:    {result}")
        if result != expected:
            print(f"  Expected: {expected}")

    print(f"\n{'─' * 62}")
    print(f"Results: {passed} passed, {failed} failed, {passed + failed} total")
    print(f"{'─' * 62}")


def main() -> None:
    """Main entry point — run tests, visualizations, and traces."""
    # ── Part 1: Run all test cases ──────────────────────────────────
    run_test_cases()

    # ── Part 2: Visualize prefix function for interesting patterns ──
    print("\n\n" + "═" * 62)
    print(" PREFIX FUNCTION DEEP DIVES")
    print("═" * 62)

    patterns_to_visualize = [
        "ABABAC",
        "AABAAAB",
        "ABCABCABD",
        "AAAAAAA",
    ]

    for pat in patterns_to_visualize:
        visualize_prefix_function(pat)

    # ── Part 3: Detailed trace showing how KMP saves work ───────────
    #
    # This trace demonstrates the key advantage: when a mismatch occurs
    # after a partial match, KMP uses the prefix function to "fast
    # forward" rather than restarting.
    #
    # Example: Searching for "ABABAC" in "ABABABABAC"
    #
    #   Text:      A B A B A B A B A C
    #   Pattern:   A B A B A C
    #   π:        [0,0,1,2,3,0]
    #
    #   - At i=5, we have matched "ABABA" (q=5) and T[5]='B' ≠ P[5]='C'
    #   - Brute force: go back to i=1 and restart.
    #   - KMP: π[4]=3, so we know "ABA" is both a prefix and suffix of
    #     the matched portion. Set q=3 and continue from i=5.
    #   - This avoids re-comparing T[2], T[3], T[4] which we already
    #     know match P[0], P[1], P[2].

    kmp_search_with_trace("ABABABABAC", "ABABAC")

    # Another trace with a longer example
    kmp_search_with_trace("AABAAABAAAC", "AABAAAC")


if __name__ == "__main__":
    main()
