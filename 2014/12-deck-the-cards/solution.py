"""Solve Jane Street's December 2014 puzzle, "Deck the Cards".

The puzzle image shows 52 playing cards in four rows of thirteen.
The cards are not a standard deck: some cards repeat and some are
missing.  Reading the cards in order, colour plus rank encodes a
letter (see ``decode``), and the resulting message asks how many
more five-card full houses than five-card straights can be formed
from this particular deck.  This module decodes the message and
counts both kinds of hands from the deck's rank frequencies.
"""

from collections import Counter
from itertools import combinations
from math import comb, prod

# The 52 cards from the puzzle image, in reading order (four rows of
# thirteen).  Each entry is rank followed by suit: H/D are red,
# C/S are black.  Note the duplicates (e.g. three 8H) -- this is the
# deck the question refers to, not a standard 52-card deck.
DECK = [
    "8H", "2C", "10S", "KD", "AD", "AS", "QS", "KH", "2S", "5C", "5D", "6D", "8S",
    "QD", "QH", "8D", "2S", "8C", "6S", "5H", "6C", "7S", "8H", "AH", "AC", "6S",
    "7C", "5C", "AD", "9D", "7D", "8D", "7S", "6S", "AH", "5S", "5D", "6D", "2C",
    "8C", "AC", "4H", "9H", "AS", "7C", "8H", "9D", "6C", "4D", "5H", "3D", "JD",
]

RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
RED_SUITS = {"H", "D"}


def rank_of(card):
    """Return the rank part of a card string such as ``"10S"``."""
    return card[:-1]


def suit_of(card):
    """Return the suit letter of a card string such as ``"10S"``."""
    return card[-1]


def decode(deck=DECK):
    """Decode the deck into its hidden message.

    There are 13 ranks and 26 letters, split by colour: a red card
    gives one of the first 13 letters (A-M) according to its rank
    (A->A, 2->B, ..., K->M), and a black card gives one of the last
    13 letters (N-Z) the same way (A->N, 2->O, ..., K->Z).
    """
    letters = []
    for card in deck:
        offset = 0 if suit_of(card) in RED_SUITS else 13
        letters.append(chr(ord("A") + offset + RANKS.index(rank_of(card))))
    return "".join(letters)


def rank_counts(deck=DECK):
    """Count how many cards of each rank the deck contains."""
    counts = Counter(rank_of(card) for card in deck)
    return {rank: counts.get(rank, 0) for rank in RANKS}


def count_full_houses(counts):
    """Count five-card full houses (three of one rank, two of another).

    For each choice of the tripled rank and the paired rank, choose
    which physical cards form the triple and which form the pair.
    Duplicate cards are distinct physical cards, so plain binomial
    coefficients on the rank frequencies are exactly right.
    """
    total = 0
    for triple_rank in RANKS:
        ways_triple = comb(counts[triple_rank], 3)
        if ways_triple == 0:
            continue
        for pair_rank in RANKS:
            if pair_rank == triple_rank:
                continue
            total += ways_triple * comb(counts[pair_rank], 2)
    return total


def straight_rank_sequences():
    """The ten five-rank sequences that make a straight.

    Aces may be low (A-2-3-4-5) or high (10-J-Q-K-A); wraparound
    sequences such as Q-K-A-2-3 do not count.
    """
    sequences = [RANKS[i : i + 5] for i in range(9)]
    sequences.append(["10", "J", "Q", "K", "A"])
    return sequences


def count_straights(counts):
    """Count five-card straights.

    A straight uses one card of each rank in one of the ten rank
    sequences, so for a given sequence the number of hands is the
    product of the five rank frequencies (suits are irrelevant, and
    a straight flush is still a straight).  Different sequences use
    different sets of ranks, so the counts simply add.
    """
    return sum(prod(counts[rank] for rank in seq) for seq in straight_rank_sequences())


def count_hands_by_brute_force(deck=DECK):
    """Independently recount both hand types by enumerating all hands.

    Used only as a cross-check in the tests: C(52, 5) = 2,598,960
    hands, which is small enough to enumerate directly.
    """
    ranks = [rank_of(card) for card in deck]
    sequences = {frozenset(seq) for seq in straight_rank_sequences()}
    full_houses = 0
    straights = 0
    for hand in combinations(ranks, 5):
        pattern = sorted(Counter(hand).values(), reverse=True)
        if pattern == [3, 2]:
            full_houses += 1
        elif pattern == [1, 1, 1, 1, 1] and frozenset(hand) in sequences:
            straights += 1
    return full_houses, straights


def solve():
    """Return (message, full_houses, straights, answer)."""
    message = decode()
    counts = rank_counts()
    full_houses = count_full_houses(counts)
    straights = count_straights(counts)
    return message, full_houses, straights, full_houses - straights


def main():
    message, full_houses, straights, answer = solve()
    print(f"Decoded message: {message}")
    print(f"Full houses: {full_houses}")
    print(f"Straights: {straights}")
    print(f"Answer: {answer}")


if __name__ == "__main__":
    main()
