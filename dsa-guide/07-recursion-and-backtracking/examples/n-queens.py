"""
N-Queens Solver — Backtracking with Pruning
============================================

Purpose:
    Solve the N-Queens problem: place N queens on an N×N chessboard such that
    no two queens threaten each other (no shared row, column, or diagonal).
    This file implements a complete backtracking solver that finds and prints
    ALL solutions, and demonstrates the core backtracking template with
    efficient pruning.

Key Concepts:
    - Backtracking template: choose → explore → unchoose
    - Pruning with three sets: columns, main diagonals (row-col),
      anti-diagonals (row+col)
    - State-space tree exploration — one queen per row
    - Counting vs. enumerating solutions
    - Board configuration printing

Expected Output (partial):
    === N-Queens Solver ===

    --- Solving for N = 4 ---
    Solution 1:
    . Q . .
    . . . Q
    Q . . .
    . . Q .

    Solution 2:
    . . Q .
    Q . . .
    . . . Q
    . Q . .

    Total solutions for N=4: 2

    --- Solving for N = 8 ---
    (first 3 of 92 solutions shown)
    ...
    Total solutions for N=8: 92
"""

from typing import List, Optional


# ─────────────────────────────────────────────────────────────────────────────
# Core Solver
# ─────────────────────────────────────────────────────────────────────────────

class NQueensSolver:
    """
    Solve the N-Queens problem using backtracking with efficient O(1) pruning.

    Strategy Overview:
        We place exactly one queen per row (rows 0 through n-1). For each row,
        we try every column. Before placing, we check three constraints:

        1. Column conflict    — Is another queen already in this column?
        2. Main diagonal      — Is another queen on the same '\' diagonal?
           (characterized by the constant value  row - col)
        3. Anti-diagonal      — Is another queen on the same '/' diagonal?
           (characterized by the constant value  row + col)

        We maintain three sets to track occupied columns and diagonals, giving
        us O(1) conflict checking.

    State-Space Tree (N=4 sketch):
        Row 0:   try col 0        col 1        col 2        col 3
                      |              |            |            |
        Row 1:   cols 0-3        cols 0-3     cols 0-3     cols 0-3
                 (prune conflicts)
                      ...
        Leaves = complete placements (all n queens placed without conflict)
    """

    def __init__(self, n: int):
        self.n = n
        # queens[r] = column where the queen in row r is placed
        self.queens: List[int] = [-1] * n

        # ── Pruning sets ──────────────────────────────────────────────────
        # These allow O(1) conflict detection instead of scanning all
        # previously placed queens (which would be O(n) per check).
        self.occupied_cols: set = set()       # columns with a queen
        self.occupied_diag1: set = set()      # main diagonals (row - col)
        self.occupied_diag2: set = set()      # anti-diagonals (row + col)

        # ── Results ───────────────────────────────────────────────────────
        self.solutions: List[List[int]] = []

    # ─────────────────────────────────────────────────────────────────────
    # Backtracking Engine
    # ─────────────────────────────────────────────────────────────────────

    def solve(self) -> List[List[int]]:
        """
        Find all valid N-Queens configurations.

        Returns:
            A list of solutions; each solution is a list of length n where
            solution[r] = column of the queen in row r.
        """
        self.solutions = []
        self._backtrack(row=0)
        return self.solutions

    def _backtrack(self, row: int) -> None:
        """
        Recursive backtracking — try to place a queen in the given row.

        This follows the classic backtracking template:

            1. Base case:  all rows filled → record solution.
            2. For each column in the current row:
               a. Check if placing a queen here is valid  (PRUNE)
               b. Place the queen                         (CHOOSE)
               c. Recurse to the next row                 (EXPLORE)
               d. Remove the queen                        (UNCHOOSE / BACKTRACK)

        Args:
            row: The current row index (0-based) where we are placing a queen.
        """
        # ── Base case ─────────────────────────────────────────────────────
        # All n queens have been successfully placed.
        if row == self.n:
            # Store a copy of the current placement
            self.solutions.append(self.queens[:])
            return

        # ── Recursive case ────────────────────────────────────────────────
        for col in range(self.n):
            # ── Pruning ───────────────────────────────────────────────────
            # Check the three conflict conditions in O(1) using our sets.
            #
            #   Column check:        col ∈ occupied_cols?
            #   Main diagonal '\\':  (row - col) ∈ occupied_diag1?
            #   Anti-diagonal '/':   (row + col) ∈ occupied_diag2?
            #
            # If ANY of these is true, this placement is invalid — skip it.
            if col in self.occupied_cols:
                continue
            if (row - col) in self.occupied_diag1:
                continue
            if (row + col) in self.occupied_diag2:
                continue

            # ── Choose ────────────────────────────────────────────────────
            # Place the queen at (row, col) and mark the column and diagonals.
            self.queens[row] = col
            self.occupied_cols.add(col)
            self.occupied_diag1.add(row - col)
            self.occupied_diag2.add(row + col)

            # ── Explore ───────────────────────────────────────────────────
            # Move to the next row.
            self._backtrack(row + 1)

            # ── Unchoose (Backtrack) ──────────────────────────────────────
            # Remove the queen and unmark so we can try the next column.
            self.queens[row] = -1
            self.occupied_cols.remove(col)
            self.occupied_diag1.remove(row - col)
            self.occupied_diag2.remove(row + col)

    # ─────────────────────────────────────────────────────────────────────
    # Solution Counting (optimized — doesn't store boards)
    # ─────────────────────────────────────────────────────────────────────

    def count_solutions(self) -> int:
        """
        Count the number of valid configurations without storing them.
        More memory-efficient for large n.
        """
        self._count = 0
        self._count_backtrack(row=0)
        return self._count

    def _count_backtrack(self, row: int) -> None:
        """Counting-only variant of the backtracking engine."""
        if row == self.n:
            self._count += 1
            return

        for col in range(self.n):
            if col in self.occupied_cols:
                continue
            if (row - col) in self.occupied_diag1:
                continue
            if (row + col) in self.occupied_diag2:
                continue

            self.occupied_cols.add(col)
            self.occupied_diag1.add(row - col)
            self.occupied_diag2.add(row + col)

            self._count_backtrack(row + 1)

            self.occupied_cols.remove(col)
            self.occupied_diag1.remove(row - col)
            self.occupied_diag2.remove(row + col)


# ─────────────────────────────────────────────────────────────────────────────
# Board Display Utilities
# ─────────────────────────────────────────────────────────────────────────────

def format_board(solution: List[int]) -> str:
    """
    Convert a solution (list of queen column positions) into a printable
    chessboard string.

    Args:
        solution: A list where solution[r] is the column of the queen in row r.

    Returns:
        A multi-line string representing the board. 'Q' marks a queen,
        '.' marks an empty cell.

    Example for solution = [1, 3, 0, 2]:
        . Q . .
        . . . Q
        Q . . .
        . . Q .
    """
    n = len(solution)
    lines = []
    for row in range(n):
        cells = []
        for col in range(n):
            if solution[row] == col:
                cells.append("Q")
            else:
                cells.append(".")
        lines.append(" ".join(cells))
    return "\n".join(lines)


def print_solution(solution: List[int], label: str = "") -> None:
    """Print a single board configuration with an optional label."""
    if label:
        print(label)
    print(format_board(solution))
    print()


def print_all_solutions(solutions: List[List[int]], max_display: Optional[int] = None) -> None:
    """
    Print solutions, optionally limiting how many are displayed.

    Args:
        solutions: List of solution configurations.
        max_display: If set, only display this many solutions.
    """
    display_count = len(solutions) if max_display is None else min(max_display, len(solutions))

    if max_display is not None and max_display < len(solutions):
        print(f"(showing first {max_display} of {len(solutions)} solutions)\n")

    for i in range(display_count):
        print_solution(solutions[i], label=f"Solution {i + 1}:")


# ─────────────────────────────────────────────────────────────────────────────
# Validation Utility
# ─────────────────────────────────────────────────────────────────────────────

def is_valid_solution(solution: List[int]) -> bool:
    """
    Independently verify that a solution is valid (no two queens attack
    each other). Useful for testing.

    Args:
        solution: A list where solution[r] is the column of the queen in row r.

    Returns:
        True if no two queens share a column or diagonal.
    """
    n = len(solution)
    for i in range(n):
        for j in range(i + 1, n):
            # Same column
            if solution[i] == solution[j]:
                return False
            # Same diagonal (|row_diff| == |col_diff|)
            if abs(i - j) == abs(solution[i] - solution[j]):
                return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# Analysis — Visualize the state-space exploration for small N
# ─────────────────────────────────────────────────────────────────────────────

class NQueensTracer(NQueensSolver):
    """
    Extended solver that prints the state-space exploration tree,
    showing where pruning happens. Intended for small N (≤ 5).
    """

    def __init__(self, n: int):
        super().__init__(n)
        self.nodes_explored = 0
        self.nodes_pruned = 0

    def _backtrack(self, row: int) -> None:
        indent = "  " * row

        if row == self.n:
            self.solutions.append(self.queens[:])
            placed = ", ".join(f"({r},{self.queens[r]})" for r in range(self.n))
            print(f"{indent}✓ SOLUTION FOUND: [{placed}]")
            return

        for col in range(self.n):
            self.nodes_explored += 1

            # Check pruning conditions and report
            if col in self.occupied_cols:
                self.nodes_pruned += 1
                print(f"{indent}Row {row}, Col {col}: ✗ column {col} occupied")
                continue
            if (row - col) in self.occupied_diag1:
                self.nodes_pruned += 1
                print(f"{indent}Row {row}, Col {col}: ✗ main diagonal (row-col={row - col}) occupied")
                continue
            if (row + col) in self.occupied_diag2:
                self.nodes_pruned += 1
                print(f"{indent}Row {row}, Col {col}: ✗ anti-diagonal (row+col={row + col}) occupied")
                continue

            print(f"{indent}Row {row}, Col {col}: ✔ placing queen")

            # Choose
            self.queens[row] = col
            self.occupied_cols.add(col)
            self.occupied_diag1.add(row - col)
            self.occupied_diag2.add(row + col)

            # Explore
            self._backtrack(row + 1)

            # Unchoose
            self.queens[row] = -1
            self.occupied_cols.remove(col)
            self.occupied_diag1.remove(row - col)
            self.occupied_diag2.remove(row + col)

    def print_statistics(self) -> None:
        """Print exploration statistics."""
        print(f"\nExploration Statistics:")
        print(f"  Nodes explored : {self.nodes_explored}")
        print(f"  Nodes pruned   : {self.nodes_pruned}")
        print(f"  Solutions found: {len(self.solutions)}")
        total_without_pruning = sum(self.n ** i for i in range(1, self.n + 1))
        print(f"  Total without pruning (upper bound): {total_without_pruning}")
        if total_without_pruning > 0:
            pct = (1 - self.nodes_explored / total_without_pruning) * 100
            print(f"  Search space reduction: {pct:.1f}%")


# ─────────────────────────────────────────────────────────────────────────────
# Main — Demonstrations
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  N-Queens Solver — Backtracking with Pruning")
    print("=" * 60)

    # ── N = 4: Show all solutions ─────────────────────────────────────────
    print("\n" + "─" * 60)
    print("  Part 1: All solutions for N = 4")
    print("─" * 60 + "\n")

    solver4 = NQueensSolver(n=4)
    solutions4 = solver4.solve()
    print_all_solutions(solutions4)
    print(f"Total solutions for N=4: {len(solutions4)}")

    # Validate all solutions
    all_valid = all(is_valid_solution(s) for s in solutions4)
    print(f"All solutions valid: {all_valid}")

    # ── N = 4: Trace the state-space exploration ──────────────────────────
    print("\n" + "─" * 60)
    print("  Part 2: State-space exploration trace for N = 4")
    print("─" * 60 + "\n")

    tracer = NQueensTracer(n=4)
    tracer.solve()
    tracer.print_statistics()

    # ── N = 8: Solve and show summary ─────────────────────────────────────
    print("\n" + "─" * 60)
    print("  Part 3: Solving N = 8")
    print("─" * 60 + "\n")

    solver8 = NQueensSolver(n=8)
    solutions8 = solver8.solve()
    print_all_solutions(solutions8, max_display=3)
    print(f"Total solutions for N=8: {len(solutions8)}")

    # Validate a sample
    all_valid_8 = all(is_valid_solution(s) for s in solutions8)
    print(f"All {len(solutions8)} solutions valid: {all_valid_8}")

    # ── Count solutions for larger boards ─────────────────────────────────
    print("\n" + "─" * 60)
    print("  Part 4: Solution counts for N = 1 through 12")
    print("─" * 60 + "\n")

    # Known sequence: https://oeis.org/A000170
    known_counts = {
        1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40,
        8: 92, 9: 352, 10: 724, 11: 2680, 12: 14200,
    }

    print(f"{'N':>4}  {'Solutions':>10}  {'Verified':>10}")
    print(f"{'─'*4}  {'─'*10}  {'─'*10}")

    for n in range(1, 13):
        solver = NQueensSolver(n)
        count = solver.count_solutions()
        status = "✓" if count == known_counts.get(n) else "✗"
        print(f"{n:>4}  {count:>10}  {status:>10}")

    # ── Show the pruning power ────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("  Part 5: Pruning effectiveness")
    print("─" * 60 + "\n")

    for n in [4, 6, 8]:
        tracer = NQueensTracer(n)
        # Suppress the line-by-line trace for this part
        import io, sys
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        tracer.solve()
        sys.stdout = old_stdout
        # Now print just the statistics
        print(f"N = {n}:")
        print(f"  Nodes explored : {tracer.nodes_explored}")
        print(f"  Nodes pruned   : {tracer.nodes_pruned}")
        brute = sum(n ** i for i in range(1, n + 1))
        pct = (1 - tracer.nodes_explored / brute) * 100
        print(f"  Brute-force nodes (no pruning): {brute}")
        print(f"  Search space reduction: {pct:.1f}%")
        print()


if __name__ == "__main__":
    main()
