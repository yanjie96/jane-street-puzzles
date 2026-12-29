# Tile and Trouble — May 2014

- **Puzzle:** [Tile and Trouble](https://www.janestreet.com/puzzles/tile-and-trouble-index/) (Jane Street, May 2014)
- **Answer: 20160**

## The puzzle (paraphrased)

Place square tiles on a 12×12 grid. A tile may have any side length
(1×1, 2×2, 3×3, …), tiles may not overlap, and not every cell needs to be
covered. Every cell inside an *n*×*n* tile is worth *n* points. The total
points in each row and each column must match the clue given outside that
row/column. The answer to submit is the product of the areas of the
contiguous empty spaces in the completed grid (contiguous = orthogonally
connected).

The clues are:

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Column clue** | 30 | 35 | 45 | 43 | 41 | 28 | 25 | 29 | 25 | 38 | 18 | 20 |

Row clues, top to bottom: 12, 17, 43, 44, 34, 42, 43, 21, 36, 29, 30, 26.
Both sets sum to 377, as they must (each is the total points on the board).

## Logical derivation

The solution is found — and proved unique — by exhaustive backtracking.
The steps below are the reasoning that makes that search both correct and
fast; each one is implemented in `solution.py`.

### 1. What a tile contributes to a line

An *n*×*n* tile occupies *n* cells of each row it crosses, each worth *n*
points, so it contributes exactly *n*² points to each of the *n*
consecutive rows it spans, and likewise *n*² to each of the *n*
consecutive columns it spans. (Its total contribution to the board is
*n*³, and the tiles' cubes must sum to 377.)

### 2. No tile is larger than 5×5

By step 1, a tile of size *n* can only span rows whose clues are all at
least *n*², and columns whose clues are all at least *n*². For *n* = 6
that means six consecutive rows each totalling at least 36 — but the rows
reaching 36 are rows 3, 4, 6, 7, 9 (clues 43, 44, 42, 43, 36), which form
no run longer than two. For *n* ≥ 7, *n*² ≥ 49 already exceeds the largest
clue (45). So every tile has side at most 5, and the only possible
contributions to a line are 1, 4, 9, 16, 25.

A useful corollary: a 5×5 tile needs five consecutive rows each totalling
at least 25, and the only such window is rows 3–7, so any 5×5 tile has its
top edge on row 3. Step 3 shows row 3 is crossed by exactly one 5×5 tile,
so the completed grid contains exactly one 5×5 tile.

### 3. Minimum-width pruning

Consider one row. The tiles crossing it contribute squares from
{1, 4, 9, 16, 25} summing to the row's remaining clue, and they occupy, in
total, as many cells of the row as the sum of their side lengths (their
"width"). A tiny dynamic program computes, for every possible remaining
total *s*, the minimum width of a set of tiles whose squares sum to *s*.
If that minimum exceeds the number of undecided cells left in the row, the
current partial placement can never be completed and is pruned. The same
test applies to every column.

This is a strong constraint because the big clues are tight against the
12-cell width. For example, the only ways to write the largest clues as
sums of squares {1, 4, 9, 16, 25} with total width at most 12 are:

- 45 (column 3): 25 + 16 + 4 — a 5, a 4, and a 2, width 11, one empty cell;
- 44 (row 4): 25 + 9 + 9 + 1 or 25 + 16 + 1 + 1 + 1 — width 12 either way,
  so row 4 is completely covered, and a 5×5 tile crosses it;
- 43 (rows 3 and 7, column 4): 25 + 9 + 9 or 25 + 16 + 1 + 1 — width 11,
  and a 5×5 tile crosses each of these lines (confirming the corollary in
  step 2, and forcing the single 5×5 tile to cover columns 3 and 4).

### 4. Complete branching on the first undecided cell

Scan the grid in reading order and look at the first cell that is not yet
decided (neither covered by a placed tile nor declared empty). Exactly one
of the following holds:

- the cell is empty, or
- the cell is covered by a tile whose **top-left corner is this cell**.
  The corner cannot be any earlier cell: placing a tile marks all of its
  cells decided, so a tile with an earlier corner covering this cell would
  already have decided it — contradiction.

So branching over "empty" plus every tile size 1–5 with its corner here
(that fits on the grid, covers no decided cell, and whose *n*² points fit
within the remaining clue of every row and column it spans) enumerates
*every* legal tiling, with no duplication. Two further sound rules cut the
tree down: a row or column whose remaining total reaches zero has all its
remaining cells forced empty, and the minimum-width test of step 3 is
applied to every row and column at every node.

### 5. The unique tiling

Running this exhaustive search (64,728 nodes) finds **exactly one**
tiling, which proves uniqueness — every alternative is either branched on
or excluded by the sound rules above. The tiles, as (top row, left column,
side) with 1-based coordinates, are:

(1,1,1), (1,2,2), (1,4,1), (1,6,1), (1,9,2), (1,12,1), (2,6,3), (3,1,5),
(3,10,3), (4,9,1), (6,6,1), (6,7,4), (7,6,1), (7,12,1), (8,1,2), (8,4,1),
(9,3,4), (10,8,2), (10,10,3), (11,2,1), (12,2,1)

— eleven 1×1, four 2×2, three 3×3, two 4×4, and the single 5×5 tile
(cubes: 11·1 + 4·8 + 3·27 + 2·64 + 125 = 377 ✓). Writing each cell's point
value (0 = empty), the completed grid is:

```
 1  2  2  1  0  1  0  0  2  2  0  1 | 12
 0  2  2  0  0  3  3  3  2  2  0  0 | 17
 5  5  5  5  5  3  3  3  0  3  3  3 | 43
 5  5  5  5  5  3  3  3  1  3  3  3 | 44
 5  5  5  5  5  0  0  0  0  3  3  3 | 34
 5  5  5  5  5  1  4  4  4  4  0  0 | 42
 5  5  5  5  5  1  4  4  4  4  0  1 | 43
 2  2  0  1  0  0  4  4  4  4  0  0 | 21
 2  2  4  4  4  4  4  4  4  4  0  0 | 36
 0  0  4  4  4  4  0  2  2  3  3  3 | 29
 0  1  4  4  4  4  0  2  2  3  3  3 | 30
 0  1  4  4  4  4  0  0  0  3  3  3 | 26
------------------------------------
30 35 45 43 41 28 25 29 25 38 18 20
```

### 6. Empty regions and the answer

Flood-filling the 0 cells (orthogonally) gives eleven empty regions with
areas

7, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1

(33 empty cells; 111 covered cells, matching the tile areas
11·1 + 4·4 + 3·9 + 2·16 + 25 = 111). Their product is

7 × 5 × 4 × 4 × 3 × 3 × 2 × 2 × 1 × 1 × 1 = **20160**.

## How the code maps to the derivation

- `ROW_TOTALS` / `COL_TOTALS` — the clues.
- `max_tile_size()` — step 2: largest *n* not ruled out by the clues (5).
- `min_width_table()` — step 3: the DP for minimum tile width per total.
- `Solver._search()` — step 4: forced empties, minimum-width pruning, and
  branching on the first undecided cell. Decided cells are tracked as a
  144-bit integer mask, so overlap tests and "first undecided cell" are
  single integer operations. `Solver.solve()` returns *all* tilings, so
  uniqueness (step 5) is checked, not assumed.
- `validate()` — independently re-checks a tiling: in bounds, no overlaps,
  every row/column clue met.
- `empty_region_areas()` — step 6: orthogonal flood fill of the empty
  cells; `solve_puzzle()` multiplies the areas.

Only the Python 3 standard library is used.

## Running

```sh
python3 solution.py                  # prints 20160
python3 -m unittest test_solution -v # 11 tests
```

The exhaustive search takes a few seconds. The tests check the clue
arithmetic (both sums 377, max tile size 5, minimum-width values), the
solver on small grids, empty-region connectivity (diagonals do not
connect), and the full puzzle: legality, all 24 clues, the empty-region
areas, and the answer.

## Verification

The tiling was derived by the search above; the resulting answer, 20160,
was then checked against Jane Street's official
[solution page](https://www.janestreet.com/puzzles/tile-and-trouble-solution/),
which gives the same product of empty-region areas.
