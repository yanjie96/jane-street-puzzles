# Minesweeping

**Month:** October 2014
**Puzzle:** https://www.janestreet.com/puzzles/minesweeping-index/
**Answer:** $P(S) = \dfrac{38}{39}$, achieved by the board below, and no
$4 \times 4$ board does better.

## The puzzle (paraphrased)

In Minesweeper, some squares hide mines; a revealed square shows the number
of mines bordering it, counting diagonally adjacent squares. Consider a
partially revealed board: some squares show numbers, the rest are still
unrevealed. For a chosen unrevealed square $S$, let $P(S)$ be the probability
that $S$ contains a mine, assuming every mine placement consistent with the
revealed numbers is equally likely. Design a partially revealed
$4 \times 4$ board, and choose $S$, so as to maximize $P(S)$ subject to
$P(S) < 1$.

Two conventions are implicit in the definition and are used throughout:

- A revealed square contains no mine, and its number counts mines on
  bordering *unrevealed* squares.
- The board must have at least one consistent placement (otherwise $P(S)$
  is undefined), and $P(S) < 1$ means at least one consistent placement has
  $S$ empty. Inconsistent choices of numbers are therefore not candidate
  boards at all.

Write $A$ for the number of consistent placements with a mine on $S$ and
$B$ for the number with $S$ empty, so $P(S) = A/(A+B)$ and the condition
$P(S) < 1$ is exactly $B \ge 1$. Maximizing $P(S)$ is the same as maximizing
the ratio $A/B$.

## A board achieving 38/39

Take $S$ to be the second square of the top row (row 0, column 1, counting
from 0), marked `S` below; `-` is an unrevealed square:

```
- S 4 -
4 - - -
- - 4 -
- - - -
```

Only three squares are revealed, each showing a 4. Name the three
constraints by the position of the revealed square:

- **Top** (0, 2): its 5 unrevealed neighbours
  $\{(0,1)=S, (0,3), (1,1), (1,2), (1,3)\}$ contain exactly 4 mines, i.e.
  exactly one of them is empty.
- **Left** (1, 0): its 5 unrevealed neighbours
  $\{(0,0), (0,1)=S, (1,1), (2,0), (2,1)\}$ contain exactly 4 mines, i.e.
  exactly one of them is empty.
- **Centre** (2, 2): its 8 unrevealed neighbours
  $\{(1,1), (1,2), (1,3), (2,1), (2,3), (3,1), (3,2), (3,3)\}$ contain
  exactly 4 mines.

The remaining unrevealed square $(3,0)$ borders no revealed square, so it
is unconstrained: whatever the rest of the placement, $(3,0)$ may or may not
hold a mine. It therefore multiplies both $A$ and $B$ by 2 and does not
affect $P(S)$; the counts below include this factor at the end.

### Placements with $S$ empty: $B = 2$

If $S$ is empty, then $S$ is the unique empty square for both the Top and
Left constraints, so every other square in those constraints is a mine:
$(0,3), (1,1), (1,2), (1,3)$ and $(0,0), (2,0), (2,1)$ are all mines. In
particular $(1,1), (1,2), (1,3), (2,1)$ are mines, which already accounts
for all 4 mines required by the Centre constraint, forcing
$(2,3), (3,1), (3,2), (3,3)$ to be empty. Every square except the free
$(3,0)$ is forced, so $B = 2$.

This is the design idea: the two 4's next to $S$ are each "one empty among
five", so $S$ being empty forces a ring of mines around it, and the third
4 is calibrated so that this forced ring exactly saturates it, leaving no
freedom anywhere else.

### Placements with a mine on $S$: $A = 76$

Now the unique empty square of the Top constraint lies in
$\{(0,3), (1,1), (1,2), (1,3)\}$ and that of the Left constraint in
$\{(0,0), (1,1), (2,0), (2,1)\}$. Split on the shared square $(1,1)$.

*Case 1: $(1,1)$ is empty.* Then it is the unique empty square for both
constraints, so $(0,3), (1,2), (1,3), (0,0), (2,0), (2,1)$ are mines. The
Centre constraint already sees 3 mines, at $(1,2), (1,3), (2,1)$, and needs
exactly one more among $\{(2,3), (3,1), (3,2), (3,3)\}$: 4 choices.

*Case 2: $(1,1)$ is a mine.* The Top empty square is one of
$(0,3), (1,2), (1,3)$ and the Left empty square is one of
$(0,0), (2,0), (2,1)$, independently: 9 combinations. What matters for the
Centre constraint is $z$, the number of mines among
$\{(1,1), (1,2), (1,3), (2,1)\}$; the remaining 4 Centre squares
$\{(2,3), (3,1), (3,2), (3,3)\}$ must then contain $4 - z$ mines, giving
$\binom{4}{4-z}$ completions.

| Top empty | Left empty | combinations | $z$ | completions each | total |
|---|---|---|---|---|---|
| $(0,3)$ | $(2,1)$ | 1 | 3 | $\binom41 = 4$ | 4 |
| $(0,3)$ | $(0,0)$ or $(2,0)$ | 2 | 4 | $\binom40 = 1$ | 2 |
| $(1,2)$ or $(1,3)$ | $(2,1)$ | 2 | 2 | $\binom42 = 6$ | 12 |
| $(1,2)$ or $(1,3)$ | $(0,0)$ or $(2,0)$ | 4 | 3 | $\binom41 = 4$ | 16 |

Case 2 contributes $4 + 2 + 12 + 16 = 34$ placements.

Together the two cases give $4 + 34 = 38$ placements of the constrained
squares, and the free square $(3,0)$ doubles this to $A = 76$. Hence

$$P(S) = \frac{A}{A+B} = \frac{76}{76+2} = \frac{38}{39} \approx 0.974.$$

## Why no board does better (exhaustive search)

The puzzle as posed is open-ended — "trying to maximize" — so a construction
alone does not prove optimality. The accompanying code settles it by
exhaustive search over *all* boards. The search is organized so that every
board is examined exactly through its defining data, with no sampling and no
heuristic pruning:

1. **Symmetry.** The dihedral symmetries of the square act transitively on
   corners, on non-corner edge squares, and on interior squares, and they
   preserve $P(S)$. So it suffices to fix $S$ at one representative of each
   class: $(0,0)$, $(0,1)$ and $(1,1)$.

2. **Fix the unrevealed set.** A board is determined by the set $U$ of
   unrevealed squares (which contains $S$) together with the revealed
   numbers. The search iterates over all $2^{15}$ choices of $U$ containing
   $S$.

3. **Group placements by signature.** Fix $U$. For a placement of mines on
   $U \setminus \{S\}$, its *signature* is the vector, over all revealed
   squares, of how many bordering mines the placement puts next to each.
   Suppose the board's revealed numbers form the vector $n$, and let $c$ be
   the vector recording which revealed squares border $S$ (the contribution
   $S$ itself makes when it holds a mine). Then:
   - placements with $S$ empty are consistent iff their signature is $n$,
     so $B = \#\{\text{signature } n\}$;
   - placements with a mine on $S$ are consistent iff their signature is
     $n - c$, so $A = \#\{\text{signature } n - c\}$.

   Turning this around, every signature $\sigma$ defines a board (numbers
   $n = \sigma + c$) with $A = \#\{\sigma\}$ and
   $B = \#\{\sigma + c\}$. Every board with $B \ge 1$ arises this way
   (take $\sigma = n - c$), and boards with $B = 0$ are exactly the
   excluded $P(S) = 1$ boards. So scanning all signatures for all $U$
   scans all candidate boards.

4. **Counting signatures by DP.** The signature counts are a subset-sum
   over the squares of $U \setminus \{S\}$: each square either is empty
   (signature unchanged) or holds a mine (signature increased by that
   square's contribution — one unit in the coordinate of each revealed
   neighbour). Signatures are packed into a single integer with a 4-bit
   field per square; coordinates are counts of at most 8, so adding
   contributions never carries between fields. Unrevealed squares bordering
   no revealed square contribute nothing to any signature; each doubles
   both $A$ and $B$, so the code folds them into one multiplicative factor
   instead of running them through the DP. (If $S$ itself borders no
   revealed square then $P(S) = 1/2$ exactly, which the search records
   unless a better board is already known.)

The search finds:

| Position of $S$ | Best $P(S) < 1$ | $A$ | $B$ |
|---|---|---|---|
| corner $(0,0)$ | $30/31$ | 30 | 1 |
| edge $(0,1)$ | $38/39$ | 76 | 2 |
| interior $(1,1)$ | $33/34$ | 66 | 2 |

Since these exhaust all positions of $S$ up to symmetry and all boards for
each position, $38/39$ is the maximum possible value of $P(S)$ subject to
$P(S) < 1$, and the board above attains it. This is a computational proof:
the case analysis is done by the program, but the enumeration is complete
and deterministic, and the reduction in steps 1–3 is what guarantees that
no board is missed.

## How the code maps to the argument

- `BOARD` and `SQUARE` in `solution.py` are the construction above.
- `count_solutions(board, square)` enumerates all $2^{13}$ placements on
  the unrevealed squares and counts the consistent ones, split by whether
  $S$ holds a mine — an independent check of the hand count $A = 76$,
  $B = 2$.
- `best_for_square(square)` is the exhaustive search of steps 2–4 for one
  fixed position of $S$; it also decodes the best board it finds.
- `main()` verifies the construction, runs the search for the three
  symmetry representatives, and prints the answer.
- `test_solution.py` checks the construction's counts and cross-checks the
  signature DP against a direct brute-force enumeration of all boards on
  $3 \times 3$ (where brute force is feasible), for each symmetry class of
  $S$.

## Running

```sh
python3 solution.py            # verifies the board, proves optimality, prints P(S) = 38/39
python3 -m unittest            # run the tests
```

The exhaustive search takes well under a minute; everything else is instant.
Only the Python 3 standard library is used.

## Verification note

The construction and its counts were derived and checked as above; the
exhaustive search independently confirms that $38/39$ is optimal. This
matches the official solution, which reports $P = 38/39$ as the best
submission received: https://www.janestreet.com/puzzles/minesweeping-solution/
