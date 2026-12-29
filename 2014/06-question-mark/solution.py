"""Solve Jane Street's June 2014 puzzle, "Question Mark".

The puzzle gives a list of integers followed by a question mark, with no
further instructions.  The code discovered here is:

* write a word by replacing each letter with a prime -- the 1st prime (2)
  for ``a``, the 2nd prime (3) for ``b``, ..., the 26th prime (101) for
  ``z`` -- and multiplying those primes together.

Multiplication is commutative, so decoding a number recovers only the
*multiset* of letters of the original word: factor the number, turn each
prime factor back into a letter, and anagram the letters into a word.

Decoding the nineteen given numbers that way produces a question, and
applying the same code once more to the number named in that question
gives the answer.  This module performs every step computationally:
factorisation, anagram matching against a small English lexicon, parsing
the digit words in the decoded question, and searching the one-word
English number names for the one whose code is the target number.
"""

from collections import Counter
from math import prod

# The integers printed in the puzzle, in order (followed by "?").
PUZZLE_NUMBERS = [
    223934,
    1541,
    14839,
    259071087,
    191558,
    425859973,
    276971,
    137149,
    27539479,
    137149,
    467797,
    27539479,
    137149,
    467797,
    745921,
    277660180457,
    989,
    2078809,
    18095,
]

# A modest lexicon of common English words.  Decoding searches this list
# for the word whose letters are exactly the letters recovered from a
# number's prime factors.  The list deliberately contains plausible decoys
# (other question words, verbs, prepositions, and digit words); each given
# number matches exactly one entry, which the tests verify.
LEXICON = [
    "a", "an", "and", "are", "be", "by", "can", "code", "coded", "do",
    "does", "eight", "five", "for", "four", "from", "give", "gives",
    "how", "in", "is", "it", "many", "much", "nine", "number", "numbers",
    "of", "on", "one", "or", "seven", "six", "that", "the", "then",
    "there", "this", "three", "to", "two", "value", "was", "what",
    "when", "where", "which", "who", "why", "will", "with", "written",
    "writing", "yield", "yields", "zero",
]

DIGIT_WORDS = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
}


def first_primes(count):
    """Return the first ``count`` prime numbers, by trial division."""
    primes = []
    candidate = 2
    while len(primes) < count:
        if all(candidate % p != 0 for p in primes if p * p <= candidate):
            primes.append(candidate)
        candidate += 1
    return primes


# a -> 2, b -> 3, c -> 5, ..., z -> 101 (the 26th prime).
LETTER_TO_PRIME = {
    chr(ord("a") + i): prime for i, prime in enumerate(first_primes(26))
}
PRIME_TO_LETTER = {prime: letter for letter, prime in LETTER_TO_PRIME.items()}


def prime_factors(number):
    """Return the prime factorisation of ``number`` as a list, with
    multiplicity, in nondecreasing order (trial division)."""
    if number < 2:
        raise ValueError("only integers >= 2 have a prime factorisation here")
    factors = []
    remaining = number
    divisor = 2
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors.append(divisor)
            remaining //= divisor
        divisor += 1 if divisor == 2 else 2
    if remaining > 1:
        factors.append(remaining)
    return factors


def encode_word(word):
    """Encode a lowercase word as the product of its letters' primes."""
    return prod(LETTER_TO_PRIME[letter] for letter in word)


def letters_of_number(number):
    """Recover the (unordered) letters encoded by ``number``.

    Raises ``ValueError`` if some prime factor is not one of the first 26
    primes, i.e. if the number cannot be a word written in this code.
    """
    letters = []
    for factor in prime_factors(number):
        if factor not in PRIME_TO_LETTER:
            raise ValueError(
                f"{number} has prime factor {factor}, outside the first "
                "26 primes, so it is not a coded word"
            )
        letters.append(PRIME_TO_LETTER[factor])
    return "".join(letters)


def decode_number(number, lexicon=LEXICON):
    """Decode one coded number to the unique lexicon word anagramming its
    recovered letters."""
    signature = Counter(letters_of_number(number))
    matches = [word for word in lexicon if Counter(word) == signature]
    if len(matches) != 1:
        raise ValueError(
            f"{number} anagram-matches {matches!r} in the lexicon, "
            "expected exactly one word"
        )
    return matches[0]


def decode_puzzle(numbers=PUZZLE_NUMBERS):
    """Decode every given number, returning the list of words."""
    return [decode_number(number) for number in numbers]


def target_from_question(words):
    """Extract the target integer spelled out by the digit words in the
    decoded question, e.g. "two six seven ..." -> 267..."""
    digits = [str(DIGIT_WORDS[word]) for word in words if word in DIGIT_WORDS]
    if not digits:
        raise ValueError("the decoded question contains no digit words")
    return int("".join(digits))


def one_word_number_names():
    """Map every one-word English number name to its value.

    A number whose name has several words (e.g. "one hundred fifteen")
    would be written in the code as several numbers, one per word, so a
    number that yields a *single* coded number must have a one-word name.
    Those are 0-19, the round tens, and the scale words.  Scale words are
    included with their standalone values (``hundred`` = 100, etc.) even
    though they are normally preceded by another word; including them only
    makes the search more thorough.
    """
    names = {
        "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
        "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
        "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
        "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
        "ninety": 90, "hundred": 100, "thousand": 1_000,
        "million": 1_000_000, "billion": 1_000_000_000,
        "trillion": 1_000_000_000_000, "quadrillion": 1_000_000_000_000_000,
        "quintillion": 1_000_000_000_000_000_000,
        "sextillion": 10**21, "septillion": 10**24, "octillion": 10**27,
        "nonillion": 10**30, "decillion": 10**33,
    }
    return names


def find_number_yielding(target):
    """Find the (value, name) of the one-word-named number whose code is
    ``target``.  Raises unless exactly one such number exists."""
    matches = [
        (value, name)
        for name, value in one_word_number_names().items()
        if encode_word(name) == target
    ]
    if len(matches) != 1:
        raise ValueError(
            f"expected exactly one one-word number name coding to "
            f"{target}, found {matches!r}"
        )
    return matches[0]


def solve():
    """Run the full solution.

    Returns ``(answer_value, answer_name, decoded_words, target)`` where
    ``decoded_words`` is the decoded question and ``target`` is the integer
    spelled out in it.
    """
    words = decode_puzzle()
    # Re-encoding each decoded word must reproduce the given number exactly;
    # this is the check that the anagram choices are consistent with the
    # factorisations (any anagram of the same letters encodes identically,
    # so this also certifies the letter multisets).
    for number, word in zip(PUZZLE_NUMBERS, words):
        assert encode_word(word) == number
    target = target_from_question(words)
    answer_value, answer_name = find_number_yielding(target)
    assert encode_word(answer_name) == target
    return answer_value, answer_name, words, target


def main():
    answer_value, answer_name, words, target = solve()
    print(f"Decoded question: {' '.join(words)}?")
    print(f"Target number spelled in the question: {target}")
    print(f"Answer: {answer_name} ({answer_value})")


if __name__ == "__main__":
    main()
