"""Solver for Jane Street's May 2014 puzzle, "Tile and Trouble".

Puzzle (paraphrased): place non-overlapping square tiles on a 12x12 grid.
Every cell of an n-by-n tile is worth n points, and the point total of each
row and column must equal the clue outside that row/column.  Cells need not
be covered.  The answer is the product of the areas of the contiguous
(orthogonally connected) empty regions in the completed grid.

Method: exhaustive backtracking with two sound pruning rules, so the search
both finds the tiling and proves it is the only one.

1.  An n-by-n tile contributes n points to each of the n cells it occupies
    in a row it crosses, i.e. n**2 points to that row (and likewise to each
    column it crosses).  So a tile of size n can only span rows and columns
    whose clues are all at least n**2.  For these clues that caps n at 5:
    a 6-by-6 tile would need six consecutive rows each totalling at least
    36, and no such run exists (larger tiles exceed the largest clue, 45).

2.  Minimum-width pruning.  The tiles crossing any one row contribute
    squares 1, 4, 9, 16, 25 to that row and occupy, in total, as many cells
    of the row as the sum of their side lengths.  For a remaining row total
    s, a small DP gives the minimum possible total width of tiles whose
    squares sum to s.  If that minimum exceeds the number of undecided
    cells left in the row, the branch is impossible.  The same holds for
    columns.  (This is the rule that makes the search fast: e.g. the row
    clue 44 needs tiles of total width at least 12, i.e. every cell.)

The branching itself is complete: look at the first undecided cell in
reading order.  Either it is empty, or it is covered by a tile; that tile's
top-left corner cannot be any earlier cell (an earlier corner would already
have marked this cell as covered), so the tile's top-left corner is this
cell, and we branch over its possible sizes.  Rows/columns whose remaining
total hits zero have all their remaining cells forced empty.

Run with:  python3 solution.py     (prints the answer, 20160)
"""

from math import prod

# Clues from the puzzle image, top to bottom / left to right.
ROW_TOTALS = (12, 17, 43, 44, 34, 42, 43, 21, 36, 29, 30, 26)
COL_TOTALS = (30, 35, 45, 43, 41, 28, 25, 29, 25, 38, 18, 20)
SIZE = len(ROW_TOTALS)

# A tile is a tuple (top_row, left_col, side), 0-based.


def max_tile_size(row_totals, col_totals):
    """Largest n for which an n-by-n tile is not ruled out by the clues.

    A tile of size n adds n**2 points to each of the n consecutive rows and
    n consecutive columns it spans, so each of those clues must be >= n**2.
    """
    size = len(row_totals)
    best = 0
    for n in range(1, size + 1):
        need = n * n
        rows_ok = any(
            all(row_totals[r] >= need for r in range(top, top + n))
            for top in range(size - n + 1)
        )
        cols_ok = any(
            all(col_totals[c] >= need for c in range(left, left + n))
            for left in range(size - n + 1)
        )
        if rows_ok and cols_ok:
            best = n
    return best


def min_width_table(max_total, max_n):
    """table[s] = minimum total width of tiles (sides <= max_n) whose
    squared sides sum to s, or infinity if s cannot be formed at all."""
    inf = float("inf")
    table = [inf] * (max_total + 1)
    table[0] = 0
    for s in range(1, max_total + 1):
        for n in range(1, max_n + 1):
            if n * n <= s:
                table[s] = min(table[s], table[s - n * n] + n)
    return table


class Solver:
    """Exhaustive backtracking search over tilings of a square grid."""

    def __init__(self, row_totals, col_totals):
        assert len(row_totals) == len(col_totals)
        assert sum(row_totals) == sum(col_totals)
        self.size = len(row_totals)
        self.row_totals = list(row_totals)
        self.col_totals = list(col_totals)
        self.max_n = max_tile_size(row_totals, col_totals)
        self.min_width = min_width_table(
            max(max(row_totals), max(col_totals)), self.max_n
        )
        self.nodes = 0
        self.solutions = []
        self._precompute_masks()

    def _precompute_masks(self):
        """Bitmasks over the size*size cells (bit r*size+c = cell (r, c)).

        decided-mask arithmetic makes overlap tests and "first undecided
        cell" lookups single integer operations.
        """
        size = self.size
        self.full_mask = (1 << (size * size)) - 1
        self.row_masks = [
            ((1 << size) - 1) << (r * size) for r in range(size)
        ]
        self.col_masks = [
            sum(1 << (r * size + c) for r in range(size)) for c in range(size)
        ]
        # tile_masks[r][c] = [(n, mask), ...] for tiles with corner (r, c).
        self.tile_masks = [[[] for _ in range(size)] for _ in range(size)]
        for r in range(size):
            for c in range(size):
                for n in range(1, min(self.max_n, size - r, size - c) + 1):
                    mask = 0
                    for i in range(r, r + n):
                        mask |= ((1 << n) - 1) << (i * size + c)
                    self.tile_masks[r][c].append((n, mask))

    def solve(self):
        """Return the list of all tilings (each a list of tiles)."""
        self.solutions = []
        self.nodes = 0
        self._search(0, list(self.row_totals), list(self.col_totals), [])
        return self.solutions

    def _search(self, decided, row_rem, col_rem, tiles):
        self.nodes += 1
        size = self.size

        # Forced empties: a row/column with nothing left to reach can
        # contain no further covered cells.
        while True:
            forced = 0
            for r in range(size):
                if row_rem[r] == 0:
                    forced |= self.row_masks[r] & ~decided
                elif row_rem[r] < 0:
                    return
            for c in range(size):
                if col_rem[c] == 0:
                    forced |= self.col_masks[c] & ~decided
                elif col_rem[c] < 0:
                    return
            if not forced:
                break
            decided |= forced

        if decided == self.full_mask:
            if not any(row_rem) and not any(col_rem):
                self.solutions.append(list(tiles))
            return

        undecided = self.full_mask & ~decided

        # Minimum-width pruning, per row and per column.
        min_width = self.min_width
        for r in range(size):
            if row_rem[r]:
                cells_left = (undecided & self.row_masks[r]).bit_count()
                if min_width[row_rem[r]] > cells_left:
                    return
        for c in range(size):
            if col_rem[c]:
                cells_left = (undecided & self.col_masks[c]).bit_count()
                if min_width[col_rem[c]] > cells_left:
                    return

        # First undecided cell in reading order.
        first = (undecided & -undecided).bit_length() - 1
        r, c = divmod(first, size)

        # Branch 1..k: a tile with its top-left corner here.  Larger tiles
        # first (the high clues make them likely, so a solution is found
        # early; exhaustiveness does not depend on the order).  A tile is
        # only possible if it covers no decided cell and its n**2 points
        # fit in every row and column it spans.
        options = [
            (n, mask)
            for n, mask in self.tile_masks[r][c]
            if not mask & decided
            and n * n <= min(row_rem[r : r + n])
            and n * n <= min(col_rem[c : c + n])
        ]
        for n, mask in reversed(options):
            new_row_rem = list(row_rem)
            new_col_rem = list(col_rem)
            for i in range(r, r + n):
                new_row_rem[i] -= n * n
            for j in range(c, c + n):
                new_col_rem[j] -= n * n
            tiles.append((r, c, n))
            self._search(decided | mask, new_row_rem, new_col_rem, tiles)
            tiles.pop()

        # Final branch: this cell is empty.
        self._search(decided | (1 << first), row_rem, col_rem, tiles)


def grid_from_tiles(tiles, size=SIZE):
    """Point value of every cell (0 = empty) for a list of tiles."""
    grid = [[0] * size for _ in range(size)]
    for r, c, n in tiles:
        for i in range(r, r + n):
            for j in range(c, c + n):
                grid[i][j] = n
    return grid


def validate(tiles, row_totals=ROW_TOTALS, col_totals=COL_TOTALS):
    """Raise AssertionError unless `tiles` is a legal completed tiling."""
    size = len(row_totals)
    covered = [[0] * size for _ in range(size)]
    for r, c, n in tiles:
        assert n >= 1 and 0 <= r and 0 <= c, f"bad tile {(r, c, n)}"
        assert r + n <= size and c + n <= size, f"tile {(r, c, n)} off grid"
        for i in range(r, r + n):
            for j in range(c, c + n):
                covered[i][j] += 1
                assert covered[i][j] == 1, f"overlap at {(i, j)}"
    grid = grid_from_tiles(tiles, size)
    for r in range(size):
        assert sum(grid[r]) == row_totals[r], f"row {r} total"
    for c in range(size):
        assert sum(grid[r][c] for r in range(size)) == col_totals[c], (
            f"column {c} total"
        )
    return grid


def empty_region_areas(grid):
    """Areas of the orthogonally connected regions of empty (0) cells."""
    size = len(grid)
    seen = [[False] * size for _ in range(size)]
    areas = []
    for r in range(size):
        for c in range(size):
            if grid[r][c] != 0 or seen[r][c]:
                continue
            area = 0
            stack = [(r, c)]
            seen[r][c] = True
            while stack:
                x, y = stack.pop()
                area += 1
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if (
                        0 <= nx < size
                        and 0 <= ny < size
                        and grid[nx][ny] == 0
                        and not seen[nx][ny]
                    ):
                        seen[nx][ny] = True
                        stack.append((nx, ny))
            areas.append(area)
    return areas


def solve_puzzle():
    """Return (tiles, grid, areas, answer) for the unique tiling."""
    solver = Solver(ROW_TOTALS, COL_TOTALS)
    solutions = solver.solve()
    assert len(solutions) == 1, f"expected a unique tiling, got {len(solutions)}"
    tiles = solutions[0]
    grid = validate(tiles)
    areas = empty_region_areas(grid)
    return tiles, grid, areas, prod(areas)


def main():
    _, _, _, answer = solve_puzzle()
    print(answer)


if __name__ == "__main__":
    main()
