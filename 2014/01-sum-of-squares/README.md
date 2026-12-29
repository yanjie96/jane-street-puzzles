# 2014-01: Sum of Squares

- **Month:** January 2014
- **Official puzzle:** https://www.janestreet.com/puzzles/sum-of-squares-index/
- **Official solution:** https://www.janestreet.com/puzzles/sum-of-squares-solution/
- **Answer:** **205**

## Problem (paraphrased)

Fill a 5×5 grid with digits 0–9, leading zeroes allowed. The five-digit
number reading across each row must be divisible by the number outside
that row, and likewise reading down each column. The row divisors,
top to bottom, are 1, 2, 3, 4, 5; the column divisors, left to right,
are 6, 7, 8, 9, 10. (The puzzle page's own example grid, with digit sum
100, confirms this layout; the test suite checks that grid against
these divisors.)

The goal is to maximise the sum of all 25 digits, and the answer to
submit is that maximum sum (together with the grid attaining it).

## Answer

The maximum digit sum is **205**, attained for example by:

```text
9 8 9 9 9
9 9 9 9 8
7 9 8 9 9
9 9 8 9 6
8 9 8 9 0
```

Row sums are 44 + 44 + 42 + 41 + 34 = 205. Every divisibility
condition holds:

| Line | Number | Divisor | Quotient |
| --- | ---: | ---: | ---: |
| Row 1 | 98999 | 1 | 98999 |
| Row 2 | 99998 | 2 | 49999 |
| Row 3 | 79899 | 3 | 26633 |
| Row 4 | 99896 | 4 | 24974 |
| Row 5 | 89890 | 5 | 17978 |
| Column 1 | 99798 | 6 | 16633 |
| Column 2 | 89999 | 7 | 12857 |
| Column 3 | 99888 | 8 | 12486 |
| Column 4 | 99999 | 9 | 11111 |
| Column 5 | 98960 | 10 | 9896 |

The rest of this write-up explains how the grid is found and, more
importantly, how we know no legal grid sums to 206 or more.

## Logical derivation

### Step 0: Why this needs a structured search

There are 10^25 grids, so blind enumeration is out. But the
constraints split nicely by direction: the five column constraints
each involve only one column, and the five row constraints are the
only coupling between columns. The plan is to enumerate columns
exactly, then combine them with dynamic programming (DP) over the
only information the row constraints care about — the rows' residues.

A first sanity bound: the best possible digit sums for individual
legal columns are 42 (÷6), 44 (÷7), 42 (÷8), 45 (÷9), and 36 (÷10,
where the last digit must be 0), totalling 209. So the answer is at
most 209 even before the row constraints are imposed; the row
constraints cost a further 4.

### Step 1: Enumerate every legal column

A column is a five-digit string (leading zeroes allowed) whose value
is divisible by that column's divisor. There are only
⌊99999/6⌋+1 = 16,667 candidates for column 1, and fewer for the
others (14,286; 12,500; 11,112; 10,000). Enumerating all of them
discharges the column constraints completely: any legal grid's
columns are in these lists, and anything built from these lists
automatically satisfies all five column conditions. What remains is
to choose one column per position so that all five row conditions
hold, maximising the total digit sum.

### Step 2: Reduce columns by dominance (signatures)

Scan the grid left to right. After placing some columns, each row is
a prefix of its final five-digit number. Appending a digit `d` to a
row with divisor `m` and current residue `x` gives the new residue
`(10x + d) mod m`. Crucially, this depends on `d` only through
`d mod m`. So a column's entire effect on the row constraints is
captured by its **signature**

```text
(d0 mod 1, d1 mod 2, d2 mod 3, d3 mod 4, d4 mod 5)
```

where `d0…d4` are its digits top to bottom. (The first component is
always 0: row 1's divisor is 1, so it imposes no constraint at all.)

Now suppose two candidate columns for the same position have the same
signature. They move every row residue identically, so they are
interchangeable as far as row legality is concerned, and both satisfy
the column condition by construction. Therefore only the one with
the larger digit sum can appear in an optimal grid: swapping the
smaller-sum column for the larger-sum one keeps the whole grid legal
and does not decrease the total. Keeping just the best column per
signature leaves at most 1·2·3·4·5 = 120 columns per position (in
fact 120, 120, 60, 120, and 24 for the five positions — divisibility
by 8 and by 10 restricts which signatures occur).

This is the key step that makes the search exact rather than
heuristic: nothing is thrown away except columns that are provably
never better than a kept column.

### Step 3: Dynamic programming over row residues

The state after placing some columns is the tuple of the five rows'
residues modulo 1, 2, 3, 4, 5 — at most 120 states. For each state
we store the largest digit sum achievable by the columns placed so
far, plus the columns that achieved it. Initially (no columns
placed) the state is `(0, 0, 0, 0, 0)` with sum 0. For each column
position, every stored state is extended by every kept candidate
column for that position, updating residues via
`(10x + d) mod m` per row.

Why is it safe to keep only the best sum per state? Two partial grids
in the same state have identical row residues, so exactly the same
completions (choices for the remaining columns) keep each of them
legal, and any completion adds the same digit sum to both. Hence the
partial grid with the smaller sum can never lead to a strictly better
complete grid than the larger one, and discarding it loses nothing.
This gives the DP invariant: after processing `k` column positions,
the value stored for each state is the maximum digit sum over all
choices of the first `k` columns (from the reduced lists of Step 2)
that produce those residues.

### Step 4: Read off the optimum

After all five positions, a complete grid satisfies the row
conditions exactly when every row residue is 0, i.e. the state is
`(0, 0, 0, 0, 0)`; the column conditions hold by Step 1. So the value
stored for the all-zero state is the maximum digit sum over all legal
grids, and the stored columns reconstruct a grid attaining it.

Putting the pieces together, the optimality argument is a chain of
"nothing better was discarded":

1. Every legal grid's columns appear in the Step 1 lists.
2. Replacing each column by the kept column with the same signature
   (Step 2) keeps the grid legal and does not decrease its sum, so
   some optimal grid uses only kept columns.
3. The DP (Step 3) considers all combinations of kept columns,
   discarding only partial grids dominated within their state, which
   cannot be part of a strictly better completion.
4. Therefore the DP's all-zero-state value, 205, is the true maximum:
   no legal grid sums to 206 or more, and the grid above shows 205
   is attainable.

As intuition for where the 20 points below the all-9s sum of 225 go:
the ÷10 column forces the bottom-right cell to 0 (−9); the ÷8 column
and ÷4 row force the 8, 8, 8 / 6 pattern in the lower right; the ÷6
column and ÷3 row interact in the bottom-left (the 7 and 8 there);
and the ÷7 column costs a single point (the 8 in the top row). The
DP certifies that these losses cannot be traded away against each
other to do better overall.

## How the code mirrors the logic

`solution.py` (Python 3, standard library only) follows the steps
above one-to-one:

- `legal_columns(divisor)` enumerates every multiple of `divisor`
  below 100,000 as a zero-padded five-digit column, then keeps the
  highest-digit-sum column per signature (Steps 1–2). The `Column`
  dataclass exposes `digits`, `digit_sum`, `value`, and `signature`.
- `advance(residues, column)` applies the `(10x + d) mod m` residue
  update for all five rows.
- `solve()` runs the DP of Step 3, storing for each residue state the
  best `(digit sum, columns chosen)`, then reads off the all-zero
  state and transposes the chosen columns back into a grid (Step 4).
- `check(grid)` is an independent verifier: it recomputes each row
  and column number from the digits and tests divisibility directly,
  sharing no logic with the search. `main()` prints the grid, runs
  this check, and prints the answer.

## How to run and test

From this directory:

```bash
python3 solution.py
python3 -m unittest test_solution -v
```

`solution.py` prints the optimal grid, confirms all 10 divisibility
conditions, and prints `Answer (maximum sum of the 25 digits): 205`.
The tests assert that the computed answer is 205, that the returned
grid is legal and sums to the answer, that the puzzle page's example
grid (sum 100) is legal under the divisor layout used here, that the
checker rejects an illegal grid, that kept columns are divisible with
unique signatures, and that the residue update matches directly
computed row-prefix residues.

## Verification

The computed maximum, 205, and the attaining grid above match the
official solution for January 2014 ("Sum of Squares") linked at the
top of this file. The derivation here was produced independently;
the official page was consulted only to confirm the final answer.
