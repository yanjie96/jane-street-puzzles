"""Tests for the November 2014 "Wrong Division" solution."""

import unittest

from solution import (
    PARTIAL_2_PATTERN,
    PARTIAL_3_PATTERN,
    PARTIAL_4_PATTERN,
    PRODUCT_1_PATTERN,
    PRODUCT_2_PATTERN,
    PRODUCT_3_PATTERN,
    check_candidate,
    matches_shown_digits,
    solve,
)


class TestWrongDivision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solutions = solve()

    def test_exactly_one_solution(self):
        self.assertEqual(len(self.solutions), 1)

    def test_answer(self):
        solution = self.solutions[0]
        self.assertEqual(solution.dividend, 58975605)
        self.assertEqual(solution.divisor, 2847)
        self.assertEqual(solution.quotient, 20715)

    def test_division_is_exact(self):
        solution = self.solutions[0]
        self.assertEqual(solution.divisor * solution.quotient, solution.dividend)
        self.assertEqual(solution.dividend % solution.divisor, 0)

    def test_second_quotient_digit_is_zero(self):
        quotient = str(self.solutions[0].quotient)
        self.assertEqual(len(quotient), 5)
        self.assertEqual(quotient[1], "0")

    def test_every_shown_digit_is_off_by_one(self):
        solution = self.solutions[0]
        rows = [
            (solution.products[0], PRODUCT_1_PATTERN),
            (solution.partials[1], PARTIAL_2_PATTERN),
            (solution.products[1], PRODUCT_2_PATTERN),
            (solution.partials[2], PARTIAL_3_PATTERN),
            (solution.products[2], PRODUCT_3_PATTERN),
            (solution.partials[3], PARTIAL_4_PATTERN),
        ]
        for value, pattern in rows:
            with self.subTest(value=value, pattern=pattern):
                self.assertTrue(matches_shown_digits(value, pattern))

    def test_corrected_tableau_rows(self):
        solution = self.solutions[0]
        self.assertEqual(solution.products, (5694, 19929, 2847, 14235))
        self.assertEqual(solution.partials, (5897, 20356, 4270, 14235))

    def test_near_miss_is_rejected(self):
        # Changing the final quotient digit breaks the exact finish.
        self.assertIsNone(check_candidate(2847, (2, 7, 1, 6)))

    def test_pattern_matching(self):
        self.assertTrue(matches_shown_digits(5694, ".5.5"))
        self.assertFalse(matches_shown_digits(5594, ".5.5"))  # 5 is not off by one from 5
        self.assertFalse(matches_shown_digits(569, ".5.5"))  # wrong width


if __name__ == "__main__":
    unittest.main()
