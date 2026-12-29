# 2014-04: Chess Pains – White To Move

Jane Street puzzle, April 2014:
<https://www.janestreet.com/puzzles/chess-pains-white-to-move-index/>

## Answer

**headache**

## The puzzle, paraphrased

The puzzle page shows four chess diagrams — White to move in each — and
states only that the answer is an 8-letter English word. The intended
reading is: find White's best move in each diagram; the eight endpoint
squares of the four moves (four starting squares, four landing squares)
turn out to have ranks 1–8 exactly once each, so sorting the endpoints by
rank and reading off their file letters spells the word.

Each position is a tactical shot: three of the moves win material by
force, and the fourth is a mate in two. `solution.py` verifies every move
with a small self-contained chess engine (legal move generation +
alpha-beta search) rather than hard-coding them, then performs the
extraction.

## The four positions

Transcribed from the puzzle image, clockwise from the top-left. Castling
and en-passant rights are not shown in the diagrams and no relevant line
uses them, so both FEN fields are `-`. Uppercase = White, lowercase =
Black.

### Top-left

FEN: `r7/r2k4/2p5/8/4P3/2n5/R1B5/K6R w - - 0 1`

```
    a b c d e f g h
  8 r . . . . . . . 8
  7 r . . k . . . . 7
  6 . . p . . . . . 6
  5 . . . . . . . . 5
  4 . . . . P . . . 4
  3 . . n . . . . . 3
  2 R . B . . . . . 2
  1 K . . . . . . R 1
    a b c d e f g h
```

### Top-right

FEN: `kr6/ppp1prpp/2b5/8/2PNPPq1/6P1/PQ4BP/KR6 w - - 0 1`

```
    a b c d e f g h
  8 k r . . . . . . 8
  7 p p p . p r p p 7
  6 . . b . . . . . 6
  5 . . . . . . . . 5
  4 . . P N P P q . 4
  3 . . . . . . P . 3
  2 P Q . . . . B P 2
  1 K R . . . . . . 1
    a b c d e f g h
```

### Bottom-right

FEN: `2b1r2k/ppp3p1/8/4q2r/2B2p2/RPQ1P3/2P5/1K4R1 w - - 0 1`

```
    a b c d e f g h
  8 . . b . r . . k 8
  7 p p p . . . p . 7
  6 . . . . . . . . 6
  5 . . . . q . . r 5
  4 . . B . . p . . 4
  3 R P Q . P . . . 3
  2 . . P . . . . . 2
  1 . K . . . . R . 1
    a b c d e f g h
```

### Bottom-left

FEN: `3rn1k1/pppr1ppp/2q5/8/8/1P4Q1/PBP1RPPP/R5K1 w - - 0 1`

```
    a b c d e f g h
  8 . . . r n . k . 8
  7 p p p r . p p p 7
  6 . . q . . . . . 6
  5 . . . . . . . . 5
  4 . . . . . . . . 4
  3 . P . . . . Q . 3
  2 P B P . R P P P 2
  1 R . . . . . K . 1
    a b c d e f g h
```

## Why each move is best

Scores below are the engine's, in pawns from White's point of view
(material + piece-square tables, depth-5 alpha-beta search with a
capture-only quiescence search). In every position the named move is the
*unique* best move at depth 5 — the solver proves this by re-searching
every alternative with a null window (see "What the search does and does
not prove"). Depth-4 margins over the second-best move are quoted to show
how clear-cut each choice is.

### Top-left: **Rh1–h7+** (`h1h7`, +5.45; second best Ra2xa7, +0.65)

Material is level (two rooks, bishop and pawn against two rooks, knight
and pawn), and the a7-rook is already attacked by Ra2 but defended by
Ra8, so grabbing it at once just trades rooks. The check changes the
arithmetic: Rh7+ attacks a7 a second time *with check*, and Black has
only king moves — Kc8, Kd8, Ke8, Kd6 or Ke6 (the a7-rook cannot capture
on h7 because its own king on d7 blocks the rank, and Kc7/Ke7 walk along
the rook's rank). Now a7 is attacked twice and defended once, so White
collects both rooks for one: e.g. 1. Rh7+ Kc8 2. Rxa7 Rxa7 3. Rxa7,
leaving rook, bishop and pawn against knight and pawn — a clean rook up.

### Top-right: **Nd4xc6** (`d4c6`, +3.55; second best Bg2–h3, −0.75)

White is down the exchange (queen, rook, bishop, knight and six pawns
against queen, two rooks, bishop and six pawns), so a quiet move loses.
Nxc6 wins the bishop and creates three threats at once: the knight
attacks the a7-pawn, the b8-rook and the e7-pawn, and vacating d4 opens
the b2-queen's diagonal toward g7. The obvious recapture loses on the
spot: 1...bxc6 opens the b-file for **2. Qxb8#** (the queen is defended
by Rb1 and the a8-king has no flight). Moving the b8-rook also fails,
e.g. 1...Rc8 2. Qxb7#. Black's best defence is 1...b6, keeping the
b-file closed, but then 2. Nxb8 Kxb8 leaves White up bishop and rook for
knight — the exchange deficit is reversed with interest. Counterplay
such as 1...Qxg3 2. hxg3 only loses the b8-rook next.

### Bottom-right: **Ra3–a5** (`a3a5`, +0.15 at depth 5, +1.70 at depth 6; second best Qc3xe5, −0.95)

White is two pawns down, and the c3-queen's diagonal to g7 — the mating
square, defended by Rg1 — is blocked by the black queen on e5. Ra5
attacks that queen along the fifth rank, and every answer hurts:

- 1...Qxa5 vacates e5, so **2. Qxg7#** mates (the queen is defended by
  the g1-rook; the h8-king has no flight). The h5-rook cannot capture on
  a5 at all: its own queen on e5 blocks the rank.
- Queen moves that abandon e5 without covering g7 (e.g. 1...Qd6) allow
  the same Qxg7#. Queen moves that do cover g7 (e.g. 1...Qf6) allow
  2. Rxh5, winning the rook with check.
- 1...fxe3 2. Rxe5 Rxe5 3. Bxf7 leaves White a pawn up with the bishop
  raking the h5-rook; 1...Bf5 and 1...g6 similarly allow Rxe5.
- The best defence is the interposition **1...b5**, blocking the rook's
  attack on the queen and hitting the c4-bishop. White simply takes it:
  2. Rxb5, recovering a pawn while keeping the mating threats alive
  (the engine's line continues 2...c5 3. Qxe5). This is the one position
  where the payoff is slow — the depth-5 score is only +0.15, rising to
  +1.70 when the search is extended to depth 6 — but every alternative
  first move leaves White clearly worse (Qxe5, the runner-up, scores
  −0.95), so Ra5 is the only move that turns the position around.

### Bottom-left: **Re2xe8+** (`e2e8`, mate in 2; second best Qg3–e3, +0.20)

The g7-pawn is the target: Qxg7 would be mate if it could not be
captured — the queen would be defended by the b2-bishop along the long
diagonal, and the d7-rook cannot recapture because its own f7-pawn
blocks the seventh rank. The one defender is the e8-knight, so White
removes it with check: 1. Rxe8+. Black has exactly one legal reply,
1...Rxe8 (the d8-rook captures; the king cannot move), and now
**2. Qxg7#** is indeed mate. The tempting immediate 1. Qxg7+ fails to
1...Nxg7, losing queen and bishop for knight and pawn. There is no mate
in one, so mate in two is the best possible result — this one the search
proves outright, with no evaluation function involved.

## Extraction

The four best moves, clockwise from the top-left, are:

| Diagram | Move | Endpoints |
|---|---|---|
| Top-left | h1–h7 | h1, h7 |
| Top-right | d4–c6 | d4, c6 |
| Bottom-right | a3–a5 | a3, a5 |
| Bottom-left | e2–e8 | e2, e8 |

The eight endpoint ranks are 1, 7, 4, 6, 3, 5, 2, 8 — each rank 1–8
exactly once, which is the puzzle's confirmation that the right moves
have been found. Sorting the endpoints by rank and reading the file
letters:

| Rank | Square | Letter |
|---|---|---|
| 1 | h1 | **h** |
| 2 | e2 | **e** |
| 3 | a3 | **a** |
| 4 | d4 | **d** |
| 5 | a5 | **a** |
| 6 | c6 | **c** |
| 7 | h7 | **h** |
| 8 | e8 | **e** |

That spells **headache** — fittingly, for a puzzle titled "Chess Pains".

## What the search does and does not prove

`solution.py` contains a small chess engine written for this puzzle:
full legal move generation (pawn double steps and promotions included;
no castling or en passant, which the diagrams do not specify and no
relevant line needs), negamax alpha-beta search to depth 5 with a
capture-only quiescence search (all evasions are searched when in
check), and a material + piece-square-table evaluation.

For each position it reports the best move and then *verifies uniqueness
at that depth*: every other legal move is re-searched with a null window
that would expose any move scoring within a centipawn of the best. All
four moves pass at depth 5, and a depth-6 rerun of the search and
uniqueness check during development (about three minutes) confirmed the same four
unique best moves, with scores +5.25, +3.65, +1.70 and mate in 2.

That is a strong computational check, not a mathematical proof of
optimality: outside the bottom-left mate in two (which is exact), "best"
means "unique best at the searched depth under this evaluation". The
tactical analysis above is the human-readable reason the moves win; the
search's job is to confirm that no alternative move does as well. The
transcription is also sanity-checked by the results themselves: every
named move is legal in its position, each is the unique engine choice by
a wide margin, and the endpoint ranks come out as exactly 1–8 — none of
which would survive a mis-transcribed piece.

## Code mapping

- `POSITIONS` — the four FENs, clockwise from the top-left.
- `Board` — FEN parsing, attack detection, pseudo-legal move generation,
  make/unmake with an incrementally maintained evaluation score.
- `search` / `quiescence` — negamax alpha-beta with capture ordering
  (most valuable victim first) and quiescence resolution of captures.
- `best_move` — root search with a narrowing window; exact score for the
  best move.
- `is_unique_best` — null-window proof that no other root move ties or
  beats the best move at the searched depth.
- `principal_variation` — the line both sides choose at decreasing depth,
  printed for each position.
- `extract` — checks the endpoint ranks are 1–8 and reads off the word.
- `analyse` / `solve` / `main` — run the four positions and print the
  moves, scores, uniqueness, lines and answer.

## Running

```sh
python3 solution.py
```

prints (in about ten seconds):

```
    top-left: best move h1h7 (+5.45 pawns), unique best at depth 5: True, line: h1h7 d7c8 a2a7 a8a7 h7a7
   top-right: best move d4c6 (+3.55 pawns), unique best at depth 5: True, line: d4c6 b7b6 c6b8 a8b8 c4c5
bottom-right: best move a3a5 (+0.15 pawns), unique best at depth 5: True, line: a3a5 b7b5 a5b5 c7c5 c3e5
 bottom-left: best move e2e8 (mate in 2), unique best at depth 5: True, line: e2e8 d8e8 g3g7
endpoint squares: h1 h7 d4 c6 a3 a5 e2 e8
sorted by rank:  h1 e2 a3 d4 a5 c6 h7 e8
Answer: headache
```

## Tests

```sh
python3 -m unittest test_solution -v
```

11 tests, all passing (about four seconds). They check that the four
positions parse sanely (one king each, White to move, Black not in check,
expected legal-move counts), that the expected moves are legal, that the
extraction spells `headache` and rejects endpoint ranks that are not
1–8, that a depth-4 search already picks the same four moves uniquely
with the expected score ranges, and the key tactical facts directly:
the top-left rook win, the top-right knight's threats, the bottom-right
Qxg7 mate after Qxa5, and the bottom-left mate in two (including that
no mate in one exists and Black's reply to Rxe8+ is forced).

## Verification against the official answer

The extracted word, **headache**, matches the official solution's
answer, and the four best moves found by search (h1h7, d4c6, a3a5, e2e8,
clockwise from the top-left) match the moves given there. The moves were
derived by the engine from the transcribed positions, not copied from
the solution; the agreement is the check.
