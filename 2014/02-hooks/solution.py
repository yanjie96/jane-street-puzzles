"""Solver for Jane Street's February 2014 puzzle, "Hooks".

Puzzle: https://www.janestreet.com/puzzles/hooks-index/

The 9x9 grid is partitioned into nine L-shaped "hooks".  With rows and
columns numbered 1..9 from the top-left, hook ``k`` is the set of cells
with ``max(row, column) == k``: hook 1 is the single top-left cell,
hook 2 is the rest of the top-left 2x2 block, and hook 9 is the bottom
row plus the rightmost column.  Hook ``k`` has ``2k - 1`` cells, of
which exactly ``k`` must contain the digit ``k``; the rest stay empty
(0).  Every row and column must sum to the clue on the border, and the
answer is the sum of the shaded squares -- the checkerboard cells
``(row + column)`` even (1-based), which include the given 1.

Method
------
Each cell is a binary choice: filled with its hook's digit, or empty.
We decide cells from the largest hook down to the smallest (the big
digits constrain the row/column sums most, so contradictions surface
early) and prune a partial assignment only when it is *provably*
impossible to complete:

* Row/column feasibility: the sum still needed in the affected row
  (resp. column) must be expressible as a subset sum of the values of
  that row's (resp. column's) undecided cells.  If no subset of the
  remaining cells can make the remaining total, no completion exists.
* Hook feasibility: the number of copies of the digit still to place
  in the affected hook must lie between 0 and the number of undecided
  cells left in that hook.

Because pruning only discards branches that cannot be completed, the
search is exhaustive: running it to completion enumerates *every*
valid filling, which proves the solution is unique.

Only the Python standard library is used.
"""

from __future__ import annotations

N = 9

# Border clues, transcribed from the puzzle grid (top to bottom /
# left to right).
ROW_SUMS = [26, 42, 11, 22, 42, 36, 29, 32, 45]
COL_SUMS = [31, 19, 45, 16, 5, 47, 28, 49, 45]


def hook_value(row: int, col: int) -> int:
    """Digit a filled cell at 0-based (row, col) must contain.

    The cell belongs to hook ``max(row, col) + 1`` (1-based), and a
    filled cell always shows its hook number.
    """
    return max(row, col) + 1


def is_shaded(row: int, col: int) -> bool:
    """True if the 0-based cell is one of the shaded squares.

    The shading is a checkerboard anchored on the top-left cell (the
    given 1 is shaded), i.e. ``row + col`` even in 0-based indices.
    """
    return (row + col) % 2 == 0


def _subset_sum_possible(values: list[int], target: int) -> bool:
    """Can some subset of ``values`` sum to exactly ``target``?

    Classic bitset DP: bit ``s`` of ``reachable`` is set iff some
    subset of the values processed so far sums to ``s``.
    """
    if target < 0:
        return False
    reachable = 1  # only the empty subset, summing to 0
    for v in values:
        reachable |= reachable << v
    return (reachable >> target) & 1 == 1


def find_all_solutions() -> list[list[list[int]]]:
    """Return every grid satisfying the hook, row, and column rules.

    Exhaustive backtracking with the pruning described in the module
    docstring; empty cells are represented by 0.
    """
    # Decide the largest hooks first: a 9 moves a row/column sum far
    # more than a 1, so wrong choices are detected sooner.
    cells = sorted(
        ((r, c) for r in range(N) for c in range(N)),
        key=lambda rc: (-hook_value(*rc), rc),
    )

    grid = [[0] * N for _ in range(N)]
    decided = [[False] * N for _ in range(N)]
    row_remaining = list(ROW_SUMS)   # sum still to reach in each row
    col_remaining = list(COL_SUMS)   # sum still to reach in each column
    hook_remaining = list(range(1, N + 1))  # copies of k+1 still to place

    solutions: list[list[list[int]]] = []

    def still_feasible(row: int, col: int, value: int) -> bool:
        """Necessary conditions for completing the partial grid.

        Only the row, column, and hook touched by the latest decision
        can have become infeasible, so only those are checked.
        """
        row_values = [
            hook_value(row, c) for c in range(N) if not decided[row][c]
        ]
        if not _subset_sum_possible(row_values, row_remaining[row]):
            return False
        col_values = [
            hook_value(r, col) for r in range(N) if not decided[r][col]
        ]
        if not _subset_sum_possible(col_values, col_remaining[col]):
            return False
        hook_cells_left = sum(
            1
            for r in range(N)
            for c in range(N)
            if hook_value(r, c) == value and not decided[r][c]
        )
        return 0 <= hook_remaining[value - 1] <= hook_cells_left

    def search(index: int) -> None:
        if index == len(cells):
            # All cells decided; the feasibility checks along the way
            # already forced every remaining sum/count to be reachable
            # from an empty set of cells, i.e. exactly 0.  Verify
            # explicitly anyway before recording the solution.
            if (
                all(x == 0 for x in row_remaining)
                and all(x == 0 for x in col_remaining)
                and all(x == 0 for x in hook_remaining)
            ):
                solutions.append([row[:] for row in grid])
            return

        row, col = cells[index]
        value = hook_value(row, col)
        decided[row][col] = True
        try:
            # Branch 1: fill the cell with its hook digit, if that
            # does not immediately overshoot the row/column clue or
            # the number of copies the hook is allowed.
            if (
                value <= row_remaining[row]
                and value <= col_remaining[col]
                and hook_remaining[value - 1] > 0
            ):
                grid[row][col] = value
                row_remaining[row] -= value
                col_remaining[col] -= value
                hook_remaining[value - 1] -= 1
                if still_feasible(row, col, value):
                    search(index + 1)
                grid[row][col] = 0
                row_remaining[row] += value
                col_remaining[col] += value
                hook_remaining[value - 1] += 1

            # Branch 2: leave the cell empty.
            if still_feasible(row, col, value):
                search(index + 1)
        finally:
            decided[row][col] = False

    search(0)
    return solutions


def shaded_sum(grid: list[list[int]]) -> int:
    """Sum of the values in the shaded (checkerboard) squares."""
    return sum(
        grid[r][c] for r in range(N) for c in range(N) if is_shaded(r, c)
    )


def format_grid(grid: list[list[int]]) -> str:
    """Render the grid with '.' for empty cells, plus border clues."""
    lines = ["    " + " ".join(f"{c:2d}" for c in COL_SUMS)]
    for r in range(N):
        cells = " ".join(
            f"{grid[r][c]:2d}" if grid[r][c] else " ."
            for c in range(N)
        )
        lines.append(f"{ROW_SUMS[r]:3d} {cells}")
    return "\n".join(lines)


def solve() -> int:
    """Find the (unique) completed grid and return the shaded sum."""
    solutions = find_all_solutions()
    if len(solutions) != 1:
        raise RuntimeError(
            f"expected a unique solution, found {len(solutions)}"
        )
    return shaded_sum(solutions[0])


def main() -> None:
    solutions = find_all_solutions()
    print(f"Valid fillings found: {len(solutions)} (search is exhaustive)")
    grid = solutions[0]
    print(format_grid(grid))
    print(f"Answer (sum of shaded squares): {shaded_sum(grid)}")


if __name__ == "__main__":
    main()
