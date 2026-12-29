"""Tests for the June 2014 "Question Mark" solution."""

import unittest
from collections import Counter

import solution


class TestCode(unittest.TestCase):
    def test_letter_prime_mapping(self):
        primes = solution.first_primes(26)
        self.assertEqual(primes[0], 2)    # a
        self.assertEqual(primes[25], 101)  # z, the 26th prime
        self.assertEqual(len(set(primes)), 26)
        self.assertEqual(solution.LETTER_TO_PRIME["a"], 2)
        self.assertEqual(solution.LETTER_TO_PRIME["z"], 101)

    def test_prime_factors(self):
        self.assertEqual(solution.prime_factors(223934), [2, 19, 71, 83])
        self.assertEqual(
            solution.prime_factors(26769769), [13, 13, 23, 71, 97]
        )

    def test_every_puzzle_number_is_a_coded_word(self):
        # Every prime factor of every given number is among the first 26
        # primes, and re-encoding the decoded word reproduces the number.
        for number in solution.PUZZLE_NUMBERS:
            for factor in solution.prime_factors(number):
                self.assertIn(factor, solution.PRIME_TO_LETTER)
            word = solution.decode_number(number)
            self.assertEqual(solution.encode_word(word), number)
            self.assertEqual(
                Counter(word), Counter(solution.letters_of_number(number))
            )

    def test_repeated_numbers_decode_to_repeated_words(self):
        words = solution.decode_puzzle()
        # 137149 occurs three times, 27539479 and 467797 twice each.
        self.assertEqual(words.count("six"), 3)
        self.assertEqual(words.count("seven"), 2)
        self.assertEqual(words.count("nine"), 2)


class TestDecodedQuestion(unittest.TestCase):
    def test_question_text(self):
        self.assertEqual(
            " ".join(solution.decode_puzzle()),
            "what is the number that yields two six seven six nine "
            "seven six nine when written in this code",
        )

    def test_target_number(self):
        words = solution.decode_puzzle()
        self.assertEqual(solution.target_from_question(words), 26769769)

    def test_target_letters_anagram_to_fifty(self):
        letters = solution.letters_of_number(26769769)
        self.assertEqual(Counter(letters), Counter("fifty"))


class TestAnswer(unittest.TestCase):
    def test_solve(self):
        answer_value, answer_name, _words, target = solution.solve()
        self.assertEqual(answer_name, "fifty")
        self.assertEqual(answer_value, 50)
        self.assertEqual(target, 26769769)

    def test_fifty_encodes_to_target(self):
        # f=13, i=23, f=13, t=71, y=97.
        self.assertEqual(13 * 23 * 13 * 71 * 97, 26769769)
        self.assertEqual(solution.encode_word("fifty"), 26769769)

    def test_unique_among_one_word_number_names(self):
        matches = [
            name
            for name in solution.one_word_number_names()
            if solution.encode_word(name) == 26769769
        ]
        self.assertEqual(matches, ["fifty"])


if __name__ == "__main__":
    unittest.main()
