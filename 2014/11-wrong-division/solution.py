"""Solve Jane Street's November 2014 puzzle, "Wrong Division".

The puzzle shows a long-division tableau in which some digits are blank
(unknown) and every digit that is shown is off by exactly one from the
true digit.  There is no remainder.  We must determine the 8-digit
dividend.

Reading the tableau by columns gives:

* a 4-digit divisor and an 8-digit dividend;
* a 5-digit quotient whose digits sit above dividend columns 4-8;
* four subtraction products, of widths 4, 5, 4 and 5 digits.

The second product ends two columns to the right of the first, so one
"bring down" was not enough to reach the divisor: the second quotient
digit is 0.  The other quotient digits are nonzero because their
products have the full widths shown.

This module encodes each row of the tableau as a pattern string in
which "." is a blank and any other character is a shown digit.  It then
searches every 4-digit divisor and every compatible choice of quotient
digits, simulates the long division, and keeps only the candidates
that satisfy every row pattern and every long-division remainder rule.
Exactly one candidate survives.
"""

from dataclasses import dataclass

# Row patterns transcribed from the puzzle image, left to right.
# "." = blank (any digit); a digit character = shown digit, which must
# differ from the true digit by exactly one.
PRODUCT_1_PATTERN = ".5.5"    # 4 digits, under dividend columns 1-4
PARTIAL_2_PATTERN = "1.2.5"   # remainder + two brought-down digits
PRODUCT_2_PATTERN = "2.8.."   # 5 digits, ending at dividend column 6
PARTIAL_3_PATTERN = "5.81"    # remainder + one brought-down digit
PRODUCT_3_PATTERN = "37.."    # 4 digits, ending at dividend column 7
PARTIAL_4_PATTERN = "2..2."   # remainder + final brought-down digit
# The fourth product is entirely blank, so it imposes no digit pattern;
# it only has to be 5 digits wide and equal to the fourth partial.


@dataclass(frozen=True)
class Solution:
    """One complete, consistent long division."""

    divisor: int
    quotient: int
    dividend: int
    products: tuple[int, int, int, int]
    partials: tuple[int, int, int, int]  # the four partial dividends


def matches_shown_digits(value: int, pattern: str) -> bool:
    """Return True if `value`, zero-padded to the pattern width, fits.

    Blank positions (".") accept any digit.  A shown digit accepts only
    a true digit exactly one larger or one smaller.
    """
    text = f"{value:0{len(pattern)}d}"
    if len(text) != len(pattern):
        return False
    return all(
        shown == "." or abs(int(true_digit) - int(shown)) == 1
        for true_digit, shown in zip(text, pattern)
    )


def quotient_digit_candidates(
    divisor: int, pattern: str | None, width: int
) -> list[int]:
    """Quotient digits whose product with `divisor` fits a row.

    The product must have exactly `width` digits (this is what the
    tableau's alignment shows) and, when the row has shown digits, must
    match that row's pattern.
    """
    candidates = []
    for digit in range(1, 10):  # nonzero: see module docstring
        product = digit * divisor
        if len(str(product)) != width:
            continue
        if pattern is not None and not matches_shown_digits(product, pattern):
            continue
        candidates.append(digit)
    return candidates


def check_candidate(divisor: int, quotient_digits: tuple[int, ...]) -> Solution | None:
    """Simulate the long division and validate every tableau row.

    `quotient_digits` holds the four nonzero quotient digits
    (q1, q3, q4, q5); the second quotient digit is known to be 0.
    Returns a Solution if everything is consistent, else None.
    """
    q1, q3, q4, q5 = quotient_digits
    quotient = q1 * 10_000 + 0 * 1_000 + q3 * 100 + q4 * 10 + q5
    dividend = divisor * quotient
    if not 10_000_000 <= dividend <= 99_999_999:
        return None
    dividend_digits = [int(ch) for ch in str(dividend)]

    products = (q1 * divisor, q3 * divisor, q4 * divisor, q5 * divisor)

    # Step 1: divide the first four dividend digits by the divisor.
    first_partial = dividend // 10_000
    remainder_1 = first_partial - products[0]
    if not 0 <= remainder_1 < divisor:
        return None

    # Bringing down the fifth digit still does not reach the divisor,
    # which is exactly why the second quotient digit is 0.
    if 10 * remainder_1 + dividend_digits[4] >= divisor:
        return None

    # Step 2: bring down the sixth digit as well, then subtract.
    partial_2 = remainder_1 * 100 + dividend_digits[4] * 10 + dividend_digits[5]
    if not matches_shown_digits(partial_2, PARTIAL_2_PATTERN):
        return None
    remainder_2 = partial_2 - products[1]
    if not 0 <= remainder_2 < divisor:
        return None

    # Step 3: bring down the seventh digit, then subtract.
    partial_3 = remainder_2 * 10 + dividend_digits[6]
    if not matches_shown_digits(partial_3, PARTIAL_3_PATTERN):
        return None
    remainder_3 = partial_3 - products[2]
    if not 0 <= remainder_3 < divisor:
        return None

    # Step 4: bring down the eighth digit.  The final product must
    # consume it exactly, because the puzzle states there is no
    # remainder.
    partial_4 = remainder_3 * 10 + dividend_digits[7]
    if not matches_shown_digits(partial_4, PARTIAL_4_PATTERN):
        return None
    if partial_4 != products[3]:
        return None

    return Solution(
        divisor=divisor,
        quotient=quotient,
        dividend=dividend,
        products=products,
        partials=(first_partial, partial_2, partial_3, partial_4),
    )


def solve() -> list[Solution]:
    """Find every long division consistent with the tableau.

    The search is exhaustive: every 4-digit divisor is tried, and for
    each divisor every quotient digit that could produce a product row
    of the shown width and pattern is tried.  Filtering by product
    pattern only discards candidates that already violate the tableau,
    so no genuine solution can be lost.
    """
    solutions = []
    for divisor in range(1_000, 10_000):
        first_digits = quotient_digit_candidates(divisor, PRODUCT_1_PATTERN, 4)
        if not first_digits:
            continue
        third_digits = quotient_digit_candidates(divisor, PRODUCT_2_PATTERN, 5)
        if not third_digits:
            continue
        fourth_digits = quotient_digit_candidates(divisor, PRODUCT_3_PATTERN, 4)
        if not fourth_digits:
            continue
        fifth_digits = quotient_digit_candidates(divisor, None, 5)

        for q1 in first_digits:
            for q3 in third_digits:
                for q4 in fourth_digits:
                    for q5 in fifth_digits:
                        solution = check_candidate(divisor, (q1, q3, q4, q5))
                        if solution is not None:
                            solutions.append(solution)
    return solutions


def main() -> None:
    solutions = solve()
    if len(solutions) != 1:
        raise SystemExit(f"expected exactly one solution, found {len(solutions)}")
    print(solutions[0].dividend)


if __name__ == "__main__":
    main()
