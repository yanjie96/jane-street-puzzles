# Wrong Division

- **Month:** November 2014
- **Official puzzle:** https://www.janestreet.com/puzzles/wrong-division-index/
- **Answer:** **58975605**

## Problem statement (paraphrased)

The puzzle presents a long-division tableau. Some digit positions are
blank, and some show a digit. Every digit shown is off by one from the
true digit in that position (one too large or one too small). The
division comes out even, with no remainder. Determine the 8-digit
dividend.

## Reading the tableau

Aligning the rows by their columns in the image gives the following
structure. Here `.` is a blank position and a digit is a shown digit:

| Row | Pattern | Width / alignment |
| --- | --- | --- |
| Divisor | `....` | 4 digits, left of the bracket |
| Quotient | `.....` | 5 digits, above dividend columns 4–8 |
| Dividend | `........` | 8 digits |
| Product 1 | `.5.5` | 4 digits, under dividend columns 1–4 |
| Partial 2 | `1.2.5` | 5 digits, under columns 2–6 |
| Product 2 | `2.8..` | 5 digits, ending at column 6 |
| Partial 3 | `5.81` | 4 digits, under columns 4–7 |
| Product 3 | `37..` | 4 digits, ending at column 7 |
| Partial 4 | `2..2.` | 5 digits, under columns 4–8 |
| Product 4 | `.....` | 5 digits, ending at column 8 |

A "partial" row is what remains after a subtraction, with the next
dividend digit (or digits) brought down. A "product" row is the
divisor times one quotient digit, subtracted from the partial above
it.

## Logical derivation

### Step 1: The second quotient digit is 0

Product 1 ends at dividend column 4, so the first quotient digit sits
above column 4. The next product, Product 2, ends at column 6, so it
belongs to the quotient digit above column 6 — the *third* quotient
digit. The quotient digit above column 5 therefore produced no
product row, which happens in long division exactly when bringing
down one digit still leaves a partial smaller than the divisor. Hence
the quotient has the form `q1 0 q3 q4 q5`.

The other four quotient digits are nonzero: each of their products
has the full width shown in the tableau (4, 5, 4 and 5 digits
respectively), and a zero digit would produce no such row. The
divisor is a 4-digit number, and the dividend is the 8-digit product
of divisor and quotient.

### Step 2: Translate "off by one" into row constraints

For every shown digit, the true digit is the shown digit plus or
minus one. Blank positions are unconstrained. So, for example,
Product 1 (`.5.5`) is a 4-digit multiple of the divisor whose second
digit is 4 or 6 and whose fourth digit is 4 or 6; Product 2 (`2.8..`)
is a 5-digit multiple whose first digit is 1 or 3 and whose third
digit is 7 or 9; Product 3 (`37..`) is a 4-digit multiple whose first
digit is 2 or 4 and whose second digit is 6 or 8. The partial rows
impose the same kind of constraint on the intermediate values.

### Step 3: Exhaustive search over divisors and quotient digits

There are only 9,000 possible 4-digit divisors. For a fixed divisor,
each nonzero quotient digit has only 9 possibilities, and most are
eliminated immediately because their product has the wrong width or
violates a shown-digit pattern. For each surviving combination
`(q1, q3, q4, q5)` the code:

1. forms the quotient `q1 0 q3 q4 q5` and the dividend
   `divisor × quotient`, requiring it to be 8 digits;
2. simulates the long division step by step, checking that each
   remainder is at least 0 and smaller than the divisor (this is what
   makes each quotient digit the correct one, rather than merely a
   digit whose product fits);
3. checks that after the first subtraction, bringing down the fifth
   dividend digit still gives a value smaller than the divisor
   (confirming the second quotient digit really is 0);
4. checks every partial row against its shown-digit pattern; and
5. checks that the final partial equals the final product exactly,
   which is the "no remainder" condition.

Because the search tries every divisor and every quotient digit that
is not already ruled out by a product row, and then verifies *all*
remaining constraints, it cannot miss a valid tableau. It finds
exactly one, which proves the answer is uniquely determined.

### Step 4: The unique solution

The sole survivor is:

- Divisor: **2847**
- Quotient: **20715**
- Dividend: **2847 × 20715 = 58975605**

The corrected tableau is:

```text
          2 0 7 1 5
        -----------
2847 )  5 8 9 7 5 6 0 5
        5 6 9 4            <- 2 x 2847   (shown: .5.5)
        -------
          2 0 3 5 6        <- remainder 203, bring down 5, then 6
          1 9 9 2 9        <- 7 x 2847   (shown: 2.8..)
          ---------
              4 2 7 0      <- remainder 427, bring down 0
              2 8 4 7      <- 1 x 2847   (shown: 37..)
              -------
              1 4 2 3 5    <- remainder 1423, bring down 5
              1 4 2 3 5    <- 5 x 2847
              ---------
                    0
```

Checking the shown digits against the true digits, each differs by
exactly one:

- Product 1: shown `.5.5`, true `5694` (6 vs 5, 4 vs 5).
- Partial 2: shown `1.2.5`, true `20356` (2 vs 1, 3 vs 2, 6 vs 5).
- Product 2: shown `2.8..`, true `19929` (1 vs 2, 9 vs 8).
- Partial 3: shown `5.81`, true `4270` (4 vs 5, 7 vs 8, 0 vs 1).
- Product 3: shown `37..`, true `2847` (2 vs 3, 8 vs 7).
- Partial 4: shown `2..2.`, true `14235` (1 vs 2, 3 vs 2).

Also note the zero quotient digit is genuine: after the first
subtraction the remainder is 203, and bringing down the next dividend
digit gives 2035, which is smaller than the divisor 2847, so a 0 goes
in the quotient and the following digit (6) is brought down to make
20356 before the next subtraction.

## How the code maps to the derivation

- The row patterns from the tableau are the `*_PATTERN` constants at
  the top of `solution.py`.
- `matches_shown_digits(value, pattern)` implements Step 2: blanks
  accept anything, shown digits must be off by exactly one, and the
  width must match.
- `quotient_digit_candidates(...)` implements the product-row
  filtering in Step 3.
- `check_candidate(...)` simulates the long division and enforces the
  remainder rules, the zero-digit condition, the partial-row patterns,
  and the exact finish.
- `solve()` runs the exhaustive search over all 4-digit divisors;
  `main()` asserts there is exactly one solution and prints its
  dividend.

## Running

```sh
python3 solution.py
# 58975605

python3 -m unittest test_solution.py
```

## Verification

The search was derived from the tableau alone and returns a unique
solution. Afterwards, the final answer was checked against Jane
Street's official solution page
(https://www.janestreet.com/puzzles/wrong-division-solution), which
gives the same dividend, 58975605.
