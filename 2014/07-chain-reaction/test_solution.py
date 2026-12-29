"""Tests for the July 2014 "Chain Reaction" solution."""

import unittest

import solution


class TestChainReaction(unittest.TestCase):
    def test_example_chain_from_statement_is_valid(self):
        example = [37, 74, 2, 8, 4, 16, 48, 6, 3, 9, 27, 81]
        self.assertTrue(solution.is_valid_chain(example))
        self.assertEqual(len(example), 12)

    def test_invalid_chains_are_rejected(self):
        self.assertFalse(solution.is_valid_chain([2, 3]))        # neither divides
        self.assertFalse(solution.is_valid_chain([2, 4, 2]))     # repetition
        self.assertFalse(solution.is_valid_chain([1, 101]))      # out of range

    def test_large_primes_only_neighbour_is_one(self):
        adjacency = solution.build_graph(range(1, 101))
        for p in (53, 59, 61, 67, 71, 73, 79, 83, 89, 97):
            self.assertEqual(adjacency[p], {1})

    def test_mid_primes_and_doubles_degrees(self):
        adjacency = solution.build_graph(range(1, 101))
        for p in (37, 41, 43, 47):
            self.assertEqual(adjacency[p], {1, 2 * p})
            self.assertEqual(adjacency[2 * p], {1, 2, p})

    def test_excluded_set_size(self):
        self.assertEqual(len(solution.EXCLUDED), 23)

    def test_cut_upper_bound(self):
        # Deleting {1, 2, 3, 4, 5} leaves 20 components; a chain meets
        # at most 6 of them, so at least the 14 smallest (ten singletons
        # and four pairs, 18 vertices) are excluded: length <= 82.
        self.assertEqual(solution.cut_upper_bound(), 82)

    def test_found_chain_has_length_77_and_is_valid(self):
        answer, chain = solution.solve()
        self.assertEqual(answer, 77)
        self.assertEqual(len(chain), 77)
        self.assertTrue(solution.is_valid_chain(chain))
        self.assertTrue(set(chain).isdisjoint(solution.EXCLUDED))
        # The chain uses every kept vertex exactly once.
        kept = {v for v in range(1, 101)} - solution.EXCLUDED
        self.assertEqual(set(chain), kept)


if __name__ == "__main__":
    unittest.main()
