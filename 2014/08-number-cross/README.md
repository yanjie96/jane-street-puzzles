# Number Cross — August 2014

Jane Street monthly puzzle, August 2014:
<https://www.janestreet.com/puzzles/number-cross-index/>

## Answer

**407358** — the sum of the eight 5-digit entries in the completed grid.

## The puzzle (paraphrased)

Fill an 11×11 crossword grid with digits 1–9 (no zeroes) so that every
across and down entry satisfies its clue. No digit may repeat within any
single entry, and no entry value may be used more than once in the grid.
Submit the sum of the eight 5-digit entries.

The clues (transcribed from the puzzle image) are:

| Across | Clue | Down | Clue |
|---|---|---|---|
| 1 | a square number | 1 | a square number |
| 4 | a square number | 2 | divisible by 11 |
| 7 | a square number | 3 | the largest number in the grid |
| 10 | smaller than 23-down | 4 | digits sum to 16 |
| 11 | a square number | 5 | a multiple of 9-down |
| 12 | a square number | 6 | digits sum to 35 |
| 13 | the smallest number in the grid | 7 | a square number |
| 14 | digits sum to 42 | 8 | a square number |
| 16 | divisible by 6 | 9 | a prime number |
| 18 | 37-across + 6-down | 15 | divisible by 11 |
| 20 | read forwards or backwards, the largest 5-digit number in the grid | 17 | divisible by 9 |
| 24 | has the same digits as 5-down | 18 | a square number |
| 25 | 42-across + 7-down | 19 | a square number |
| 26 | digits sum to 26 | 21 | digits sum to 41 |
| 28 | digits ascending | 22 | a prime number |
| 29 | 4-across × 35-down | 23 | larger than 32-down |
| 31 | divisible by 3 | 27 | half of 6-down |
| 34 | divisible by 3 | 28 | divisible by 125 |
| 37 | digits ascending | 30 | digits descending |
| 38 | 39-across − 13-across | 31 | digits sum to 6 |
| 39 | twice a prime number | 32 | a multiple of 31-down |
| 40 | greater than 1-across | 33 | a multiple of 31-down |
| 41 | divisible by 25 | 35 | an even number |
| 42 | an odd number | 36 | a square number |

## Logical derivation

This is a constraint-satisfaction problem: 48 entries (24 across, 24 down)
whose cells cross each other, each entry constrained by its clue, by the
distinct-digit rule inside the entry, and by the rule that no entry value
repeats. The solver makes the human-style deductions below explicit as
candidate generation and pruning, then finishes with exhaustive
backtracking search. Because the search is exhaustive and the result is
checked against every clue independently, the grid it returns is a genuine
solution (the search does not rely on the answer being known in advance).

### Step 1: Transcribe the geometry

Each entry is recorded as its start cell and length (`ACROSS` / `DOWN` in
`solution.py`), from which its list of cells is derived. Crossings between
entries are computed from shared cells, so a digit placed by one entry
constrains every entry crossing it. The eight 5-digit entries are
18-, 20-, 26-, 28-across and 4-, 6-, 27-, 28-down.

### Step 2: Candidate values from each clue alone

For every entry, enumerate the values with distinct digits 1–9 that
satisfy the part of the clue depending only on that entry. Several clues
are extremely restrictive:

- **Squares.** Eleven entries are 3-digit squares. With distinct non-zero
  digits there are only 13 candidates:
  169, 196, 256, 289, 324, 361, 529, 576, 625, 729, 784, 841, 961.
  Eleven of these thirteen must be used, each at most once.
- **Digit sums that fix the digit set.** Since 1+…+9 = 45:
  - 14-across (7 digits summing to 42) must use exactly {3,4,5,6,7,8,9};
  - 21-down (7 digits summing to 41) must use exactly {2,4,5,6,7,8,9};
  - 6-down (5 digits summing to 35) must use exactly {5,6,7,8,9};
  - 31-down (3 digits summing to 6) must use exactly {1,2,3}.
- **Ordered digits.** Ascending entries (28-, 37-across) and the
  descending 30-down are determined by their digit set, so there are only
  C(9,5) = 126, C(9,3) = 84, and C(9,4) = 126 candidates respectively.
- **Divisibility / primality / parity** clues (divisible by 3, 6, 9, 11,
  25, 125; prime; twice a prime; odd; even; digit sums 16 and 26) are
  applied as filters over distinct-digit permutations.

### Step 3: Implied bounds from relational clues

Some relational clues also bound an entry before its partners are known.
These bounds only shrink the search space; the full relational clues are
still enforced in Step 4.

- 6-down = 2 × 27-down, so 6-down is even (last digit 6 or 8, since its
  digits are {5,6,7,8,9}), and 27-down lies between 56789/2 and 98765/2.
- 18-across = 37-across + 6-down ≥ 123 + 56789 = 56912.
- 25-across = 42-across + 7-down ≤ 987 + 961 = 1948, so it starts with 1.
- 29-across = 4-across × 35-down is a 6-digit product of one of the 13
  square candidates with an even 3-digit number; candidates are generated
  directly in that form.
- 5-down is a 4-digit multiple of the 3-digit prime 9-down, so it has a
  3-digit prime factor with quotient at least 2; likewise 32- and 33-down
  are multiples (quotient ≥ 2, since values cannot repeat) of 31-down,
  whose only possible values are the permutations of {1,2,3}.
- 20-across read backwards is the largest 5-digit entry, in particular
  larger than 20-across read forwards, so its last digit exceeds its first.

### Step 4: Backtracking search with forward checking

The remaining clues relate entries to each other:

- inequalities: 10A < 23D, 40A > 1A, 23D > 32D;
- multiples/halving: 27D × 2 = 6D, 5D multiple of 9D, 32D and 33D
  multiples of 31D;
- same digits: 24A is a rearrangement of 5D;
- equations: 18A = 37A + 6D, 25A = 42A + 7D, 38A = 39A − 13A,
  29A = 4A × 35D;
- global extrema: 13A is the smallest entry, 3D the largest, and 20A
  (forwards and backwards) the largest 5-digit entry. Since entry values
  are distinct and a longer entry is automatically a larger number, these
  reduce to pairwise strict inequalities against same-length entries.

The search repeatedly picks the unassigned entry with the fewest remaining
candidates (minimum-remaining-values), tries each candidate, and prunes
the candidate lists of every affected entry: entries crossing it must
agree on shared digits, entries linked by a relational clue must remain
compatible with the assigned value, an equation with two known members
forces the third, and the assigned value is removed everywhere else (no
repeated entries). If any entry runs out of candidates, the search
backtracks. This is exhaustive: every grid satisfying the clues would be
found, and any grid returned satisfies all of them by construction.

### Step 5: The completed grid and the answer

The search returns ( `#` = black cell):

```
3 2 4 # 2 5 6 # 5 2 9
6 5 9 # 1 6 9 # 7 8 4
1 3 2 # 4 8 5 3 6 9 7
# # 1 3 6 2 7 8 # # #
6 9 7 1 3 # 8 7 2 1 9
2 6 5 8 # # # 1 4 3 7
5 1 8 9 3 # 3 4 5 7 8
# # # 2 4 9 8 5 6 # #
2 6 8 4 7 5 1 # 7 9 8
1 3 5 # 8 4 2 # 9 7 4
3 9 2 # 9 2 5 # 8 6 1
```

Spot checks: the eleven squares are 324, 256, 529, 169, 784 (across) and
361, 576, 289, 625, 961, 841 (down); 13-across = 132 is the smallest
entry and 3-down = 4921758 the largest; 18A = 69713 = 135 + 69578 =
37A + 6D; 29A = 249856 = 256 × 976 = 4A × 35D; 27D = 34789 is half of
6D = 69578.

The eight 5-digit entries are

- across: 18A = 69713, 20A = 87219, 26A = 51893, 28A = 34578
- down: 4D = 21463, 6D = 69578, 27D = 34789, 28D = 38125

and their sum is

69713 + 87219 + 51893 + 34578 + 21463 + 69578 + 34789 + 38125 = **407358**.

## How the code maps to the derivation

- `ACROSS` / `DOWN` / `ENTRIES` — Step 1, grid geometry.
- `intrinsic_predicate()` — Step 2 filters and Step 3 implied bounds.
- `_direct_candidates()` — direct generation for digit-set, square, prime,
  ordered-digit, and product-form entries (Steps 2–3).
- `PAIR_CLUES` / `EQUATION_CLUES` — the relational clues of Step 4,
  including the global extrema expanded into pairwise inequalities.
- `_search()` / `_prune()` — minimum-remaining-values backtracking with
  forward checking (Step 4).
- `verify()` — an independent check of every rule and clue against a
  proposed assignment, used by the tests and by `main()`.
- `answer()` — sums the eight 5-digit entries (Step 5).

## Running

```sh
python3 solution.py        # prints the completed grid, then 407358
python3 -m unittest -v     # runs the tests in test_solution.py
```

Python 3, standard library only. The solver takes a few seconds.

## Verification note

The grid above was derived by the solver from the transcribed clues, then
checked by `verify()` against every clue (distinct digits, no repeated
entry values, crossings, intrinsic/relational/equation clues). The
resulting answer, 407358, matches Jane Street's published answer for
August 2014.
