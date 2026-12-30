"""Tests for the December 2014 "Deck the Cards" solution."""

import unittest

import solution


class TestDeckTheCards(unittest.TestCase):
    def test_deck_has_52_cards(self):
        self.assertEqual(len(solution.DECK), 52)

    def test_decoded_message(self):
        self.assertEqual(
            solution.decode(),
            "HOWMANYMOREFULLHOUSESTHANSTRAIGHTSAREFOUNDINTHISDECK",
        )

    def test_rank_counts(self):
        self.assertEqual(
            solution.rank_counts(),
            {
                "A": 8, "2": 4, "3": 1, "4": 2, "5": 7, "6": 7, "7": 5,
                "8": 8, "9": 3, "10": 1, "J": 1, "Q": 3, "K": 2,
            },
        )

    def test_hand_counts(self):
        counts = solution.rank_counts()
        self.assertEqual(solution.count_full_houses(counts), 19420)
        self.assertEqual(solution.count_straights(counts), 12228)

    def test_formula_matches_brute_force(self):
        counts = solution.rank_counts()
        self.assertEqual(
            (solution.count_full_houses(counts), solution.count_straights(counts)),
            solution.count_hands_by_brute_force(),
        )

    def test_answer(self):
        self.assertEqual(solution.solve()[3], 7192)


if __name__ == "__main__":
    unittest.main()
