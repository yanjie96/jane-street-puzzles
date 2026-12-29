"""Tests for the May 2014 "Tile and Trouble" solver.

Run from this directory with:  python3 -m unittest test_solution -v
"""

import unittest

import solution


class TestClueArithmetic(unittest.TestCase):
    def test_row_and_column_clues_agree(self):
        # Both must equal the total points on the board, sum of n**3.
        self.assertEqual(sum(solution.ROW_TOTALS), 377)
        self.assertEqual(sum(solution.COL_TOTALS), 377)

    def test_no_tile_larger_than_five(self):
        # A 6-by-6 tile would need six consecutive rows (and columns) each
        # totalling at least 36; the clues contain no such run.
        self.assertEqual(
            solution.max_tile_size(solution.ROW_TOTALS, solution.COL_TOTALS), 5
        )

    def test_min_width_table(self):
        table = solution.min_width_table(45, 5)
        self.assertEqual(table[0], 0)
        self.assertEqual(table[1], 1)    # one 1-by-1 tile
        self.assertEqual(table[25], 5)   # one 5-by-5 tile
        self.assertEqual(table[44], 12)  # 25 + 9 + 9 + 1, width 5+3+3+1
        self.assertEqual(table[43], 11)  # 25 + 9 + 9 or 25 + 16 + 1 + 1


class TestSolverOnSmallGrids(unittest.TestCase):
    def test_single_cell(self):
        solver = solution.Solver((1,), (1,))
        self.assertEqual(solver.solve(), [[(0, 0, 1)]])

    def test_two_by_two_all_ones(self):
        # Row/column totals of 2 force four 1-by-1 tiles (a 2-by-2 tile
        # would contribute 4 to each row).
        solver = solution.Solver((2, 2), (2, 2))
        solutions = solver.solve()
        self.assertEqual(len(solutions), 1)
        grid = solution.validate(solutions[0], (2, 2), (2, 2))
        self.assertEqual(grid, [[1, 1], [1, 1]])
        self.assertEqual(solution.empty_region_areas(grid), [])


class TestEmptyRegions(unittest.TestCase):
    def test_diagonal_cells_are_separate_regions(self):
        grid = [
            [0, 1],
            [1, 0],
        ]
        self.assertEqual(sorted(solution.empty_region_areas(grid)), [1, 1])

    def test_connected_region(self):
        grid = [
            [0, 0, 1],
            [0, 1, 1],
            [1, 1, 0],
        ]
        self.assertEqual(sorted(solution.empty_region_areas(grid)), [1, 3])


class TestPuzzle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tiles, cls.grid, cls.areas, cls.answer = solution.solve_puzzle()

    def test_tiling_is_legal(self):
        # validate() re-checks bounds, non-overlap, and every clue.
        solution.validate(self.tiles)

    def test_row_and_column_totals(self):
        for r, row in enumerate(self.grid):
            self.assertEqual(sum(row), solution.ROW_TOTALS[r])
        for c in range(solution.SIZE):
            self.assertEqual(
                sum(self.grid[r][c] for r in range(solution.SIZE)),
                solution.COL_TOTALS[c],
            )

    def test_empty_region_areas(self):
        self.assertEqual(
            sorted(self.areas, reverse=True), [7, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1]
        )

    def test_answer(self):
        self.assertEqual(self.answer, 20160)


if __name__ == "__main__":
    unittest.main()
