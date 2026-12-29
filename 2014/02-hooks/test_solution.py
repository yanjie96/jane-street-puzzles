"""Tests for the February 2014 "Hooks" solver.

Run from this directory with either:
    python3 -m unittest test_solution -v
    python3 test_solution.py
"""

import unittest

from solution import (
    COL_SUMS,
    N,
    ROW_SUMS,
    find_all_solutions,
    hook_value,
    is_shaded,
    shaded_sum,
    solve,
)


class TestHooks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The exhaustive search runs once and is shared by all tests.
        cls.solutions = find_all_solutions()

    def test_unique_solution(self):
        self.assertEqual(len(self.solutions), 1)

    def test_answer(self):
        self.assertEqual(shaded_sum(self.solutions[0]), 158)
        self.assertEqual(solve(), 158)

    def test_row_and_column_sums(self):
        grid = self.solutions[0]
        self.assertEqual([sum(row) for row in grid], ROW_SUMS)
        self.assertEqual(
            [sum(grid[r][c] for r in range(N)) for c in range(N)],
            COL_SUMS,
        )

    def test_hook_counts_and_values(self):
        grid = self.solutions[0]
        for k in range(1, N + 1):
            filled = [
                grid[r][c]
                for r in range(N)
                for c in range(N)
                if hook_value(r, c) == k and grid[r][c] != 0
            ]
            # Exactly k copies, each showing the digit k.
            self.assertEqual(filled, [k] * k)

    def test_cells_are_empty_or_hook_digit(self):
        grid = self.solutions[0]
        for r in range(N):
            for c in range(N):
                self.assertIn(grid[r][c], (0, hook_value(r, c)))

    def test_given_one_and_shading(self):
        # The pre-entered 1 sits in the shaded top-left corner.
        self.assertEqual(self.solutions[0][0][0], 1)
        self.assertTrue(is_shaded(0, 0))

    def test_clue_totals_match_hook_totals(self):
        # Sanity check on the transcribed clues: each hook k
        # contributes k copies of k, so the grand total is
        # 1^2 + 2^2 + ... + 9^2 = 285, which both clue lists must match.
        self.assertEqual(sum(ROW_SUMS), 285)
        self.assertEqual(sum(COL_SUMS), 285)
        self.assertEqual(sum(k * k for k in range(1, N + 1)), 285)


if __name__ == "__main__":
    unittest.main()
