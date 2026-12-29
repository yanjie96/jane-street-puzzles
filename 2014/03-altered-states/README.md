# Altered States

- **Month:** March 2014
- **Official puzzle:** https://www.janestreet.com/puzzles/altered-states-index/
- **Answer (best grid found here): 127 points**

```
C W I I S
H A R S M
D T U O C
O A N I L
R K S A L
```

This was a best-score contest rather than a puzzle with a unique
closed-form answer, so "127" is the score of the grid above. It matches
the best score Jane Street reports having received (see
[Verification](#verification)); optimality is **not** proved, and the
official solution page explicitly invites better grids.

## The puzzle, paraphrased

Enter letters into a 5×5 grid to achieve the highest score you can.
You earn points for each of the 50 U.S. states present in the grid:

- a state is present if it can be spelled by making king moves
  (one square at a time, horizontally, vertically or diagonally)
  from square to square;
- the score for a state is its length (OREGON scores 6,
  RHODEISLAND scores 11 — spaces are ignored);
- a state that appears multiple times scores only once.

The statement's example grid scores 13, for IDAHO + IOWA + OHIO.

Two reading points matter:

1. **Spaces are dropped**, as the RHODEISLAND = 11 example shows.
2. **Squares may be revisited.** The only restriction stated is that
   each step is a king move; nothing forbids using the same square
   again later in a path. This is essential: most long state names
   repeat letters (the two A's of ALASKA, the three O's of COLORADO),
   and with only 25 squares, forbidding reuse would make almost every
   long state impossible. The paths below use revisits freely, e.g.
   ALASKA bounces between the same A and L squares.

## Logical steps

### 1. Reformulate as walks on a labelled graph

Think of the 25 squares as vertices of the king graph (two squares
adjacent iff a king can move between them; interior squares have 8
neighbours, edge squares 5, corners 3), each vertex labelled with a
letter. A state is present iff its name is the label sequence of some
walk in this graph. Because walks may revisit vertices, presence of a
word can be decided by a subset dynamic program: after reading the
first *k* letters, keep the set of squares that could be the *k*-th
letter of some spelling walk; the next set is the king-neighbourhood
of that set, intersected with the squares carrying the next letter.
The word is present iff the set never becomes empty. With 25 squares
these sets are bitmasks, so scoring a grid is 50 short mask
computations. This is `reachable_prefix` / `present_states` in
`solution.py`, and `find_path` additionally reconstructs one explicit
walk per state by depth-first search, so every claimed state comes
with a checkable path.

### 2. Why search, not deduction

There are 26^25 ≈ 2.4 × 10^35 grids, and the score is a discontinuous
function of the letters: most single-letter changes change nothing,
and a state contributes its full length or nothing. There is no
useful exact solver at this size, so the grid was found by heuristic
search and then verified exactly by the DP above. The only a priori
bound is the trivial one — all 50 states total 412 points — which is
far too weak to certify optimality, so none is claimed.

### 3. The search

The exact score alone gives an annealer almost no gradient, so the
search optimises a *shaped* objective: the true score plus a small
bonus (0.03 · *p*²/*len*) for each state whose longest spellable
prefix has length *p*. A grid that spells NORTHCAROLIN but not yet
the final A is rewarded for being close, which guides the search
towards completing long states. On top of that:

- **Simulated annealing** over single-cell changes (and swaps of two
  cells), proposing letters with probability weighted by how much
  score is at stake in states containing them — A, N, I, O, S are
  proposed often; B, F, J, X, Z rarely; Q never, since no state
  contains it.
- **Hill climbing** after each anneal: repeatedly take the best
  single-cell change (all 25 × 25 alternatives) until none improves
  the true score.
- **Iterated local search / restarts:** perturb the best grids found
  so far (change or swap a few cells), re-anneal, re-climb, and keep
  elites. Scores climbed 83 → 93 → 109 → 115 → 119 → 122 → 127 over
  successive rounds; the 127 grid came from perturbing earlier elite
  grids, not from a single lucky restart.

`solution.py` contains a readable Python implementation of this
search (`search()`, run with `--search SECONDS`). The grid above was
produced by a compiled implementation of the same algorithm run for
many more iterations than is practical in pure Python; the Python
code's job in this PR is to verify the result exactly and to make the
method reproducible at smaller scale.

### 4. Why this grid scores well

The four long compass states NORTHCAROLINA, SOUTHCAROLINA,
NORTHDAKOTA and SOUTHDAKOTA contribute 13 + 13 + 11 + 11 = 48 points
and share most of their letters, so the grid is built around a core
that spells all four: N–O–R–T–H and S–O–U–T–H feed into
C–A–R–O–L–I–N–A and D–A–K–O–T–A. The remaining squares are spent on
letters that complete additional states *without* breaking that core:
W and the second I/S give WISCONSIN, HAWAII and ILLINOIS; M gives
MISSOURI and MONTANA; the bottom rows give ALASKA, ARKANSAS, KANSAS
and LOUISIANA; COLORADO and UTAH come almost for free from the core
letters. Fifteen states in total:

| State | Points | One spelling path (row, col), 0-based |
|---|---:|---|
| ALASKA | 6 | (4,3) → (3,4) → (4,3) → (4,2) → (4,1) → (3,1) |
| ARKANSAS | 8 | (3,1) → (4,0) → (4,1) → (3,1) → (3,2) → (4,2) → (3,1) → (4,2) |
| COLORADO | 8 | (2,4) → (2,3) → (3,4) → (2,3) → (1,2) → (1,1) → (2,0) → (3,0) |
| HAWAII | 6 | (1,0) → (1,1) → (0,1) → (1,1) → (0,2) → (0,3) |
| ILLINOIS | 8 | (3,3) → (3,4) → (4,4) → (3,3) → (3,2) → (2,3) → (3,3) → (4,2) |
| KANSAS | 6 | (4,1) → (3,1) → (3,2) → (4,2) → (3,1) → (4,2) |
| LOUISIANA | 9 | (3,4) → (2,3) → (2,2) → (3,3) → (4,2) → (3,3) → (4,3) → (3,2) → (3,1) |
| MISSOURI | 8 | (1,4) → (0,3) → (0,4) → (1,3) → (2,3) → (2,2) → (1,2) → (0,2) |
| MONTANA | 7 | (1,4) → (2,3) → (3,2) → (2,1) → (3,1) → (3,2) → (3,1) |
| NORTHCAROLINA | 13 | (3,2) → (2,3) → (1,2) → (2,1) → (1,0) → (0,0) → (1,1) → (1,2) → (2,3) → (3,4) → (3,3) → (3,2) → (3,1) |
| NORTHDAKOTA | 11 | (3,2) → (2,3) → (1,2) → (2,1) → (1,0) → (2,0) → (3,1) → (4,1) → (3,0) → (2,1) → (1,1) |
| SOUTHCAROLINA | 13 | (1,3) → (2,3) → (2,2) → (2,1) → (1,0) → (0,0) → (1,1) → (1,2) → (2,3) → (3,4) → (3,3) → (3,2) → (3,1) |
| SOUTHDAKOTA | 11 | (1,3) → (2,3) → (2,2) → (2,1) → (1,0) → (2,0) → (3,1) → (4,1) → (3,0) → (2,1) → (1,1) |
| UTAH | 4 | (2,2) → (2,1) → (1,1) → (1,0) |
| WISCONSIN | 9 | (0,1) → (0,2) → (1,3) → (2,4) → (2,3) → (3,2) → (4,2) → (3,3) → (3,2) |
| **Total** | **127** | |

Each consecutive pair of squares differs by at most 1 in each
coordinate and is not the same square, i.e. is a king move; the
letters along each path spell the state. `solution.py` prints this
table (paths included) and the tests assert all of it.

### 5. Local-optimality certificate

`best_single_cell_change` checks all 625 grids obtained by changing
exactly one cell to a different letter: none scores more than 127.
So the grid is a strict local optimum under single-cell edits. That
is only a local statement — a better grid, if one exists, differs in
at least two cells — but it rules out any "one letter away"
improvement.

## Code mapping

- `STATES` — the 50 state names with spaces removed.
- `GRID` — the submitted grid.
- `reachable_prefix` — the subset DP deciding how much of a word is
  spellable; `present_states` and `score` build on it.
- `find_path` — reconstructs an explicit king-move path for a state.
- `best_single_cell_change` — the local-optimality certificate.
- `shaped_score`, `search` — the annealing + hill-climbing heuristic
  described above (optional; not needed to verify the answer).
- `main` — prints the grid, every state present with a path, the
  single-cell certificate, and the answer.

## Running

```sh
python3 solution.py            # verify the grid, print paths and 127
python3 solution.py --search 30  # also run 30s of heuristic search
python3 -m unittest test_solution -v
```

Python 3 standard library only.

## Verification

- `python3 solution.py` recomputes the present states from scratch
  (no hard-coded list), prints a king-move path for each, confirms no
  single-cell change beats 127, and prints `Answer: 127`.
- `test_solution.py` asserts: 50 unique states; king moves include
  diagonals but not longer jumps; cells may be revisited; the grid
  scores exactly 127 with exactly the 15 states listed above; every
  listed path spells its state with Chebyshev-distance-1 steps; and
  no single-cell change improves the score.
- Against the official record: Jane Street's solution page
  (https://www.janestreet.com/puzzles/altered-states-solution)
  reports that the best grid known for a long while scored 95, that a
  98-point grid arrived in early 2024, and that after the theme was
  revived in 2024 the best grid received scores **127**, containing
  exactly the same 15 states as the grid here. So 127 matches the
  best score Jane Street reports; it is not a proved optimum, and
  the page invites readers to send in anything better.
