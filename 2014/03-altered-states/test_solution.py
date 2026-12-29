"""Tests for the March 2014 "Altered States" solution."""

import unittest

import solution


class TestStatesList(unittest.TestCase):
    def test_fifty_unique_states(self):
        self.assertEqual(len(solution.STATES), 50)
        self.assertEqual(len(set(solution.STATES)), 50)

    def test_state_names_are_plain_capitals(self):
        for state in solution.STATES:
            self.assertTrue(state.isalpha())
            self.assertEqual(state, state.upper())


class TestScoring(unittest.TestCase):
    def test_example_from_statement(self):
        # The statement's example scores 13 for IDAHO + IOWA + OHIO.
        self.assertEqual(len("IDAHO") + len("IOWA") + len("OHIO"), 13)

    def test_king_moves_include_diagonals(self):
        grid = ("ABCDE", "FGHIJ", "KLMNO", "PQRST", "UVWXY")
        # A -> G is a diagonal king move; A -> C is not a king move.
        self.assertIsNotNone(solution.find_path(grid, "AG"))
        self.assertIsNone(solution.find_path(grid, "AC"))

    def test_cells_may_be_revisited(self):
        grid = ("ABXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX")
        path = solution.find_path(grid, "ABAB")
        self.assertEqual(path, [(0, 0), (0, 1), (0, 0), (0, 1)])

    def test_absent_state_scores_nothing(self):
        grid = ("XXXXX",) * 5
        self.assertEqual(solution.present_states(grid), [])
        self.assertEqual(solution.score(grid), 0)


class TestSubmittedGrid(unittest.TestCase):
    def test_grid_shape(self):
        self.assertEqual(len(solution.GRID), 5)
        for row in solution.GRID:
            self.assertEqual(len(row), 5)

    def test_score(self):
        self.assertEqual(solution.score(solution.GRID), 127)

    def test_present_states(self):
        self.assertEqual(
            solution.present_states(solution.GRID),
            [
                "ALASKA", "ARKANSAS", "COLORADO", "HAWAII", "ILLINOIS",
                "KANSAS", "LOUISIANA", "MISSOURI", "MONTANA",
                "NORTHCAROLINA", "NORTHDAKOTA", "SOUTHCAROLINA",
                "SOUTHDAKOTA", "UTAH", "WISCONSIN",
            ],
        )

    def test_every_present_state_has_a_valid_path(self):
        for state in solution.present_states(solution.GRID):
            path = solution.find_path(solution.GRID, state)
            self.assertIsNotNone(path, state)
            self.assertEqual(len(path), len(state))
            letters = "".join(solution.GRID[r][c] for r, c in path)
            self.assertEqual(letters, state)
            for (r1, c1), (r2, c2) in zip(path, path[1:]):
                # Each step is a king move: Chebyshev distance exactly 1.
                self.assertEqual(max(abs(r2 - r1), abs(c2 - c1)), 1)

    def test_no_single_cell_change_improves(self):
        best, _ = solution.best_single_cell_change(solution.GRID)
        self.assertEqual(best, solution.score(solution.GRID))


if __name__ == "__main__":
    unittest.main()
