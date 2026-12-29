"""Tests for the January 2014 "Sum of Squares" solver.

Run from this directory with:

    python3 -m unittest test_solution -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import solution


class TestSumOfSquares(unittest.TestCase):
    def test_answer_is_205(self):
        total, _grid = solution.solve()
        self.assertEqual(total, 205)

    def test_optimal_grid_is_legal_and_sums_to_answer(self):
        total, grid = solution.solve()
        self.assertEqual(solution.check(grid), [])
        self.assertEqual(sum(sum(row) for row in grid), total)

    def test_optimal_grid_shape_and_digits(self):
        _total, grid = solution.solve()
        self.assertEqual(len(grid), 5)
        for row in grid:
            self.assertEqual(len(row), 5)
            for digit in row:
                self.assertIn(digit, range(10))

    def test_puzzle_example_grid_is_legal(self):
        # The example grid from the official puzzle page, stated there
        # to have digit sum 100.  This pins down the divisor layout:
        # rows 1-5 top to bottom, columns 6-10 left to right.
        example = (
            (1, 6, 2, 3, 5),
            (5, 2, 4, 6, 0),
            (0, 4, 8, 9, 3),
            (2, 4, 8, 6, 8),
            (4, 7, 0, 3, 0),
        )
        self.assertEqual(solution.check(example), [])
        self.assertEqual(sum(sum(row) for row in example), 100)

    def test_checker_rejects_illegal_grid(self):
        all_nines = tuple(tuple(9 for _ in range(5)) for _ in range(5))
        self.assertNotEqual(solution.check(all_nines), [])

    def test_legal_columns_are_divisible_with_unique_signatures(self):
        for divisor in solution.COLUMN_DIVISORS:
            columns = solution.legal_columns(divisor)
            # At most one kept column per signature, and there are at
            # most 1*2*3*4*5 = 120 signatures.
            self.assertLessEqual(len(columns), 120)
            signatures = [column.signature for column in columns]
            self.assertEqual(len(signatures), len(set(signatures)))
            for column in columns:
                self.assertEqual(column.value % divisor, 0)

    def test_advance_matches_direct_row_residues(self):
        # Build a grid column by column and confirm the residue state
        # always equals the residues of the row prefixes read directly.
        columns = [
            solution.Column((9, 9, 7, 9, 8)),
            solution.Column((8, 9, 9, 9, 9)),
            solution.Column((9, 9, 8, 8, 8)),
        ]
        residues = (0, 0, 0, 0, 0)
        for column in columns:
            residues = solution.advance(residues, column)
        for r, divisor in enumerate(solution.ROW_DIVISORS):
            prefix = 0
            for column in columns:
                prefix = 10 * prefix + column.digits[r]
            self.assertEqual(residues[r], prefix % divisor)


if __name__ == "__main__":
    unittest.main()
