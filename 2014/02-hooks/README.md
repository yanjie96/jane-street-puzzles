# Hooks — February 2014

**Puzzle:** [Hooks](https://www.janestreet.com/puzzles/hooks-index/)
(Jane Street monthly puzzle, February 2014)

**Answer: 158**

## Problem statement (paraphrased)

A 9×9 grid is partitioned into nine L-shaped "hooks": the outermost
hook wraps the bottom row and the rightmost column, the next hook
wraps the bottom row and rightmost column of the remaining 8×8
subgrid, and so on, down to a single cell in the top-left corner
(which already contains a 1). Place nine 9's in the outermost hook,
eight 8's in the next hook, seven 7's in the next, and so on down to
the one 1, leaving the remaining cells of each hook empty, so that
every row and column sums to the clue given along the border. The
answer to submit is the sum of the values in the shaded squares (a
checkerboard pattern anchored on the top-left cell).

The border clues, transcribed from the puzzle grid, are:

- Row sums (top to bottom): `26, 42, 11, 22, 42, 36, 29, 32, 45`
- Column sums (left to right): `31, 19, 45, 16, 5, 47, 28, 49, 45`

## Logical derivation

### 1. Encoding the grid

Number rows and columns 1–9 from the top-left. Hook *k* is exactly
the set of cells with `max(row, column) = k`: it is the last row and
last column of the top-left *k*×*k* subgrid, so it has `2k − 1`
cells. A cell in hook *k* is either empty (value 0) or contains the
digit *k* — no other value is ever possible in that cell. The whole
puzzle is therefore 81 binary choices (filled / empty) subject to
three families of constraints:

1. **Hook counts:** exactly *k* of hook *k*'s `2k − 1` cells are
   filled, for each *k* = 1…9.
2. **Row sums:** each row totals its border clue.
3. **Column sums:** each column totals its border clue.

A first consistency check on the transcribed clues: hook *k*
contributes *k* copies of *k*, so the grand total of the grid is
1² + 2² + … + 9² = 285. Both clue lists indeed sum to 285
(26+42+11+22+42+36+29+32+45 = 285 and
31+19+45+16+5+47+28+49+45 = 285), so the clues are at least
arithmetically compatible with the hook rules.

### 2. Forced deductions that sanity-check the encoding

A few cells are forced before any search, which is a good check that
the geometry above matches the printed grid:

- **The 1.** Hook 1 is the single top-left cell and must contain
  exactly one filled cell, so it contains the given 1. ✓
- **Column 5 sums to 5.** The cells in column 5 belong to hooks
  5, 5, 5, 5, 5, 6, 7, 8, 9 (top to bottom). Any filled cell in
  rows 6–9 would contribute at least 6 > 5, so those four cells are
  empty; the top five cells are each 0 or 5 and must total 5, so
  exactly one of them is filled.
- **The bottom-right corner is a 9.** The bottom row (all hook 9)
  sums to 45, so it contains exactly five 9's; likewise the
  rightmost column sums to 45 and contains exactly five 9's. Together
  they must account for all nine 9's, and since 5 + 5 − 9 = 1, the
  two sets of five overlap in exactly one cell — the only cell they
  share, the bottom-right corner, which is therefore filled, with
  exactly four more 9's elsewhere in the bottom row and four more in
  the rightmost column.

These are consequences of the constraints, not extra assumptions;
the solver below rediscovers them automatically.

### 3. Exhaustive search with only sound pruning

Rather than hand-derive all 81 cells, the solver decides cells one
at a time — largest hook first, since a 9 moves a row/column sum far
more than a 1 and exposes contradictions earliest — branching on
"filled" vs "empty". A partial assignment is abandoned only when it
is *provably* impossible to complete, via three necessary conditions
checked for the row, column, and hook touched by the latest decision:

- **Row subset-sum:** the sum still needed in that row must be
  expressible as a sum of a subset of the values of the row's
  undecided cells. (E.g. if a row still needs 5 but its undecided
  cells can only make 0, 6, 7, 13, … then no completion exists,
  whatever the other rows do.) The same test applies to the column.
- **Hook capacity:** the number of copies of the digit still to
  place in that hook must be between 0 and the number of undecided
  cells remaining in the hook.
- **No overshoot:** a cell is only filled if its digit fits within
  both the row's and the column's remaining sum and the hook still
  needs another copy.

Each condition is *necessary* for any valid completion, so pruning
never discards a real solution; and both branches (filled / empty)
are always tried when not pruned. The search is therefore exhaustive:
every valid filling is found, and the alternatives are excluded
precisely because each of them violates one of the necessary
conditions above at some point. Running it finds **exactly one**
valid filling, which proves the puzzle's solution is unique.

### 4. The completed grid

`.` denotes an empty cell; border clues are shown on the top and
left.

```
    31 19 45 16  5 47 28 49 45
 26  1  .  3  .  .  6  7  .  9
 42  2  2  3  .  5  6  7  8  9
 11  3  .  .  .  .  .  8  .
 22  4  4  4  4  .  6  .  .  .
 42  5  5  5  5  .  6  7  .  9
 36  .  .  6  .  .  6  7  8  9
 29  7  .  7  7  .  .  .  8  .
 32  .  8  8  .  .  8  .  8  .
 45  9  .  9  .  .  9  .  9  9
```

Spot-checks against §2: column 5 contains a single 5 (row 2) and is
otherwise empty; the bottom row and rightmost column each contain
five 9's including the corner. Every row and column matches its
clue, and hook *k* contains exactly *k* copies of *k* (the tests
assert all of this).

### 5. Summing the shaded squares

The shaded squares are the checkerboard cells with `row + column`
even (1-based), i.e. the cells of the same colour as the top-left
corner. Their values, row by row:

| Row | Shaded values | Row shaded sum |
|-----|---------------|----------------|
| 1 | 1, 3, 0, 7, 9 | 20 |
| 2 | 2, 0, 6, 8 | 16 |
| 3 | 3, 0, 0, 0, 0 | 3 |
| 4 | 4, 4, 6, 0 | 14 |
| 5 | 5, 5, 0, 7, 9 | 26 |
| 6 | 0, 0, 6, 8 | 14 |
| 7 | 7, 7, 0, 0, 0 | 14 |
| 8 | 8, 0, 8, 8 | 24 |
| 9 | 9, 9, 0, 0, 9 | 27 |

Total: 20 + 16 + 3 + 14 + 26 + 14 + 14 + 24 + 27 = **158**.

## How the code mirrors the logic

`solution.py` (Python 3, standard library only) implements exactly
the derivation above:

- `ROW_SUMS` / `COL_SUMS` hold the transcribed border clues;
  `hook_value(r, c) = max(r, c) + 1` encodes the hook geometry of
  §1, and `is_shaded` encodes the checkerboard.
- `find_all_solutions()` performs the exhaustive backtracking search
  of §3: cells ordered by descending hook value, remaining row /
  column sums and hook counts tracked incrementally, and
  `_subset_sum_possible()` (a bitset DP) providing the row/column
  feasibility test. It returns *all* valid fillings, so uniqueness is
  checked, not assumed.
- `solve()` asserts there is exactly one filling and returns its
  shaded sum; `main()` prints the grid and the answer.

## How to run

```sh
cd 2014/02-hooks
python3 solution.py            # prints the grid and the answer, 158
python3 -m unittest test_solution -v
```

The tests assert: the search finds a unique solution; the shaded sum
is 158; every row/column matches its clue; hook *k* contains exactly
*k* copies of *k*; every cell is empty or its hook digit; the given 1
is in place; and the clue totals equal 1² + … + 9² = 285.

## Verification

The solver was run locally: it finds exactly one valid filling
(proving uniqueness, since the pruning is sound) and prints the
answer 158. This matches the official solution page,
<https://www.janestreet.com/puzzles/hooks-solution/>, which was
consulted only to confirm the final number after deriving it
independently.
