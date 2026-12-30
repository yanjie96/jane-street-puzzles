# Superflip

**Month:** September 2014
**Official puzzle:** https://www.janestreet.com/puzzles/superflip-index/
**Answer:** **24,794,911,296**

## The puzzle, paraphrased

The puzzle page is a single image: six 3×3 blocks of letters stacked
vertically, one block per colour — white, red, blue, orange, green,
yellow. There is no other text. The blocks read:

| White | Red | Blue | Orange | Green | Yellow |
|---|---|---|---|---|---|
| W I A | N T M | T H C | A S U | B H C | E T S |
| U I R | R E U | K E B | E I K | R B B | F U C |
| T E E | O Q S | S E N | S A U | D N H | R O D |

The title and the six colours are the instructions: this is a Rubik's
Cube, one letter per sticker, and we are to turn it into the
**superflip** position and read what the faces then say.

## Logical derivation

### Step 1: Recognise the cube and the superflip

Six colours, nine stickers each, in the standard Rubik's Cube palette:
each block is one face of the cube, in its solved state, with a letter
written on every sticker. The *superflip* (also called the 12-flip) is
the famous position in which:

- every corner piece is in its correct place and correctly oriented,
- every centre is (as always) in place,
- every one of the 12 edge pieces is in its correct slot but flipped,
  so its two stickers have swapped faces.

So the transformation to apply is purely a permutation of stickers:
**corner and centre letters stay put; the two letters of each edge piece
swap faces.** No move sequence is needed — only the resulting position
matters, and it is completely described by that swap rule.

### Step 2: The corner/centre skeleton already hints at English

Because corners and centres do not move, those letters are already in
their final reading positions. Writing `_` for the four edge slots of
each face and reading the faces in the printed order gives:

```
W _ A   N _ M   T _ C   A _ U   B _ C   E _ S
_ I _   _ E _   _ E _   _ I _   _ B _   _ U _
T _ E   O _ S   S _ N   S _ U   D _ H   R _ D
```

Flattened: `W?A?I?T?E N?M?E?O?S T?C?E?S?N A?U?I?S?U B?C?B?D?H
E?S?U?R?D`. This is visibly the skeleton of a sentence — for example
the first block can only really be `WHAT IS THE`, the second continues
`NUMBER OF S…`, and so on. That confirms both the reading order (faces
in printed order, row by row) and that the missing edge letters are
exactly what the superflip will supply.

### Step 3: Pin down how the faces sit on the cube

To know which edge stickers swap, we need each block's position and
rotation on the cube. The constraints are:

- Opposite colour pairs face each other: white↔yellow, red↔orange,
  blue↔green.
- Each side face (red, blue, orange, green) is printed with its top
  edge towards the white face — the natural way to draw a face, and
  forced by Step 2: e.g. the white block's left edge slot must receive
  a `T` to make `WHAT`, and the only side face whose top edge is `T`
  is red, so red sits on the white face's left; likewise the white
  block's right slot needs an `S`, the top edge of orange, so orange
  sits on the right, leaving blue and green for the top and bottom.

That leaves only a handful of possibilities (the mirror-image colour
scheme, and rotations of the white and yellow blocks). Exactly one
arrangement makes every face read as English after the swap, namely
(using compass directions for the side faces, white on top):

| Face | Points | Printed right points | Printed up points |
|---|---|---|---|
| White | up | east | north (towards blue) |
| Red | west | south | up (towards white) |
| Blue | north | west | up |
| Orange | east | north | up |
| Green | south | east | up |
| Yellow | down | east | south (towards green) |

In words: looking at the white face, blue is at the top, red on the
left, orange on the right, green at the bottom; looking at the yellow
face, green is at the top, red on the left, orange on the right, blue
at the bottom. The readable result in Step 5 is the verification that
this is the intended arrangement — any other choice scrambles the edge
letters into non-words while leaving the Step 2 skeleton untouched.

### Step 4: Swap the edge stickers

Each of the 12 edge pieces joins two faces; its two letters swap. For
example, the white–blue edge carries white's top letter `I` and blue's
top letter `H`; after the flip, white's top slot shows `H` (giving
`WHA…`) and blue's top slot shows `I` (giving `TIC…`, continuing
`…STICKERS`). The twelve swaps are:

| Edge | Letters swapped | Edge | Letters swapped |
|---|---|---|---|
| white–blue | I ↔ H | red–green | U ↔ R |
| white–red | U ↔ T | red–yellow | Q ↔ F |
| white–orange | R ↔ S | blue–orange | K ↔ K |
| white–green | E ↔ H | blue–yellow | E ↔ O |
| red–blue | R ↔ B | orange–green | E ↔ B |
| orange–yellow | A ↔ C | green–yellow | N ↔ T |

(The blue–orange edge swapping `K` with `K` is a nice consistency
check: that slot reads `K` before and after, as `STICKERS` and
`RUBIKS` both require.)

### Step 5: Read the question

After the swap, the faces read:

| White | Red | Blue | Orange | Green | Yellow |
|---|---|---|---|---|---|
| W H A | N U M | T I C | A R U | B E C | E N S |
| T I S | B E R | K E R | B I K | U B E | Q U A |
| T H E | O F S | S O N | S C U | D T H | R E D |

Flattened and re-spaced:

> **WHAT IS THE NUMBER OF STICKERS ON A RUBIKS CUBE CUBED THEN SQUARED**

### Step 6: Compute the answer

A Rubik's Cube has 6 faces × 9 stickers = **54** stickers. Cubed, then
squared:

- 54³ = 157,464
- 157,464² = **24,794,911,296**

(Equivalently 54⁶; squaring then cubing would give the same value,
since (54²)³ = (54³)².)

## How the code maps to the derivation

`solution.py` (Python 3, standard library only) implements the steps
above directly, rather than printing a hardcoded answer:

- `FACES` is the puzzle input from Step 1, with each face's geometry
  from Step 3 encoded as three vectors: the direction the face points
  (`normal`), and the directions its printed rightward and upward steps
  point (`right`, `up`).
- `edge_slot_pairs()` finds the 12 edge pieces of Step 4 geometrically:
  an edge slot is identified by the unordered pair {its face's normal,
  the neighbouring face's direction}, and the two slots producing the
  same pair are the two stickers of one physical edge piece. It asserts
  there are exactly 12 such pairs.
- `superflip()` performs the swap of Step 4, leaving corners and
  centres untouched by construction.
- `decode()` reads the flipped cube in printed order (Step 5) and
  `solve()` checks the decoded question, counts the stickers in the
  model (54), and applies the operations the question names — cubed,
  then squared — in the order named (Step 6).

## Running and testing

```sh
python3 solution.py          # prints 24794911296
python3 -m unittest -v       # runs the test suite
```

`test_solution.py` verifies the mechanics as well as the answer: there
are 12 edge pieces covering 24 distinct edge slots; corners and centres
do not move; every edge sticker changes face and no letter is created
or destroyed; applying the superflip twice restores the printed cube
(it is its own inverse); the decoded text is the expected question; and
the computed answer equals (54³)² = 24,794,911,296.

## Verification note

The derivation above was carried out from the puzzle image and the
definition of the superflip. Afterwards, the final answer was checked
against Jane Street's official solution page for September 2014, which
gives the same value, 24,794,911,296. (The official page's prose
transposes the two operations as "squared then cubed"; its solution
image shows the same decoded text derived here, and the value is
identical either way, as noted in Step 6.)
