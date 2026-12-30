# Deck the Cards

- **Month:** December 2014
- **Official puzzle:** https://www.janestreet.com/puzzles/deck-the-cards-index/
- **Answer:** **7192**

## The puzzle, paraphrased

The puzzle page shows an image of 52 playing cards arranged in four rows of
thirteen, with no written question. The cards are not a standard deck: some
cards appear more than once (there are three copies of the 8♥, for example)
and others are missing entirely. The task is to work out what question the
cards are asking, and then answer it for this specific deck.

## Step 1: The cards are a cryptogram

52 cards suggests the alphabet twice over, and the natural split is by
colour: 26 letters, 13 ranks, two colours. So let colour choose which half
of the alphabet a card comes from, and rank choose the letter within that
half:

- **Red cards** (hearts/diamonds) give letters **A–M** by rank:
  A→A, 2→B, 3→C, …, 10→J, J→K, Q→L, K→M.
- **Black cards** (clubs/spades) give letters **N–Z** by rank:
  A→N, 2→O, 3→P, …, 10→W, J→X, Q→Y, K→Z.

This is the right guess because it is essentially forced by the data: the
most frequent cards are red 8s, red aces, red 5s, black 6s and black 7s,
which under this scheme are H, A, E, S and T — exactly the letters one
expects to be frequent in English. (Ordering ranks with the ace high
instead of low produces gibberish, as does ignoring colour.)

Reading the 52 cards in order gives:

```
HOWMANYMOREFULLHOUSESTHANSTRAIGHTSAREFOUNDINTHISDECK
```

i.e. **"How many more full houses than straights are found in this deck?"**

So we must count five-card hands from *this* deck (duplicates included,
each physical card distinct) that form a full house, count those that form
a straight, and subtract.

## Step 2: Rank frequencies of this deck

Only ranks matter for both hand types. Counting the 52 cards by rank:

| Rank | A | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | J | Q | K |
|------|---|---|---|---|---|---|---|---|---|----|---|---|---|
| Count | 8 | 4 | 1 | 2 | 7 | 7 | 5 | 8 | 3 | 1 | 1 | 3 | 2 |

(The counts sum to 52, as they must. A standard deck would have 4 of every
rank; the skew here — eight aces and eight 8s, but a single 3, 10 and J —
is what makes the answer differ from the standard-deck count.)

## Step 3: Counting full houses

A full house is three cards of one rank plus two of another. For a chosen
tripled rank with frequency *f* and paired rank with frequency *g*, the
number of hands is C(*f*, 3) · C(*g*, 2): choose which three physical cards
form the triple and which two form the pair. Summing over all ordered
choices of two distinct ranks (the tripled rank and the paired rank play
different roles, so order matters):

$$\sum_{r \ne s} \binom{f_r}{3}\binom{f_s}{2} = 19{,}420.$$

Every full house is counted exactly once, because a full house has a unique
tripled rank and a unique paired rank.

## Step 4: Counting straights

A straight is five cards of distinct ranks forming one of the ten rank
sequences A-2-3-4-5, 2-3-4-5-6, …, 9-10-J-Q-K, 10-J-Q-K-A (aces low or
high; no wraparound such as Q-K-A-2-3). For a given sequence, a hand is
determined by choosing one physical card of each of the five ranks, so the
count for that sequence is the product of the five rank frequencies.
Suits are irrelevant — a straight flush is still a straight — and
different sequences involve different rank sets, so the counts add:

| Sequence | Product of frequencies | Hands |
|----------|------------------------|-------|
| A-2-3-4-5 | 8·4·1·2·7 | 448 |
| 2-3-4-5-6 | 4·1·2·7·7 | 392 |
| 3-4-5-6-7 | 1·2·7·7·5 | 490 |
| 4-5-6-7-8 | 2·7·7·5·8 | 3,920 |
| 5-6-7-8-9 | 7·7·5·8·3 | 5,880 |
| 6-7-8-9-10 | 7·5·8·3·1 | 840 |
| 7-8-9-10-J | 5·8·3·1·1 | 120 |
| 8-9-10-J-Q | 8·3·1·1·3 | 72 |
| 9-10-J-Q-K | 3·1·1·3·2 | 18 |
| 10-J-Q-K-A | 1·1·3·2·8 | 48 |
| **Total** | | **12,228** |

Note how the single 3, 10 and J strangle every sequence that passes
through them, while the fat middle ranks (5, 6, 7, 8) make 5-6-7-8-9 the
most common straight by far.

## Step 5: The answer

$$19{,}420 - 12{,}228 = \boxed{7{,}192}$$

## How the code maps to the argument

`solution.py` (Python 3, standard library only) contains:

- `DECK` — the 52 cards transcribed from the puzzle image, in reading
  order. This is the puzzle's input data; everything else is computed.
- `decode()` — Step 1: colour selects the alphabet half, rank the letter.
- `rank_counts()` — Step 2's frequency table.
- `count_full_houses()` — Step 3's double sum of binomial products.
- `count_straights()` — Step 4's sum of frequency products over the ten
  rank sequences from `straight_rank_sequences()`.
- `count_hands_by_brute_force()` — an independent cross-check that
  enumerates all C(52, 5) = 2,598,960 five-card hands and classifies each
  one directly. The tests assert it agrees with the formula counts.

## Running

```sh
python3 solution.py        # prints the decoded message, both counts, and 7192
python3 -m unittest -v     # runs the tests (the brute-force check takes ~30s)
```

## Verification

The decoded message is grammatical English and self-referential ("in this
deck"), which confirms the encoding. The two hand counts were computed both
by the closed-form sums above and by brute-force enumeration of every
five-card hand, with identical results (19,420 full houses, 12,228
straights). The final answer, 7,192, matches the official solution page:
https://www.janestreet.com/puzzles/deck-the-cards-solution
