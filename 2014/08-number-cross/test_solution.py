"""Tests for the August 2014 "Number Cross" solver."""

import unittest

import solution


class TestNumberCross(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = solution.solve()

    def test_grid_geometry(self):
        # 24 across + 24 down entries; exactly eight of them are 5-digit.
        self.assertEqual(len(solution.ENTRIES), 48)
        five_digit = [n for n, cells in solution.ENTRIES.items()
                      if len(cells) == 5]
        self.assertEqual(len(five_digit), 8)

    def test_solution_satisfies_every_clue(self):
        self.assertTrue(solution.verify(self.values))

    def test_digits_distinct_and_nonzero(self):
        for name, value in self.values.items():
            text = str(value)
            self.assertNotIn("0", text, name)
            self.assertEqual(len(set(text)), len(text), name)
            self.assertEqual(len(text), len(solution.ENTRIES[name]), name)

    def test_entry_values_not_repeated(self):
        self.assertEqual(len(set(self.values.values())), len(self.values))

    def test_answer(self):
        self.assertEqual(solution.answer(self.values), 407358)

    def test_spot_check_relational_clues(self):
        v = self.values
        self.assertEqual(v["18A"], v["37A"] + v["6D"])
        self.assertEqual(v["25A"], v["42A"] + v["7D"])
        self.assertEqual(v["38A"], v["39A"] - v["13A"])
        self.assertEqual(v["29A"], v["4A"] * v["35D"])
        self.assertEqual(2 * v["27D"], v["6D"])
        self.assertEqual(v["13A"], min(v.values()))
        self.assertEqual(v["3D"], max(v.values()))


if __name__ == "__main__":
    unittest.main()
