"""Solve Jane Street's January 2014 puzzle, "Sum of Squares".

Problem (paraphrased)
---------------------
Fill a 5x5 grid with digits 0-9 (leading zeroes allowed) so that the
five-digit number in row ``r`` is divisible by ``r`` for r = 1..5
(top to bottom) and the five-digit number in column ``c`` is divisible
by ``c + 5`` for c = 1..5 (left to right, i.e. divisors 6..10).
Maximise the sum of all 25 digits; that maximum sum is the answer.

Method
------
The solver is an exact dynamic program over columns, left to right.

1.  Enumerate every legal column.  A column is just a five-digit
    string (leading zeroes allowed) whose value is divisible by that
    column's divisor, so there are only ~10,000-16,667 candidates per
    column.  Enumerating them all discharges the column constraints
    completely: no grid using a column outside this list can be legal.

2.  Reduce each column list by dominance.  While scanning left to
    right, the only thing the future needs to know about a column is
    how it moves each row's running residue.  Appending digit ``d``
    to a row whose divisor is ``m`` sends residue ``x`` to
    ``(10*x + d) % m``, which depends on ``d`` only through ``d % m``.
    So a column's entire effect on the row constraints is captured by
    the signature ``(d0 % 1, d1 % 2, d2 % 3, d3 % 4, d4 % 5)`` of its
    five digits.  Two columns in the same position with the same
    signature are interchangeable as far as every row constraint is
    concerned, so of the two only the one with the larger digit sum
    can appear in an optimal grid: swapping the smaller-sum column
    for the larger-sum one keeps every row and column legal and does
    not decrease the total.  Keeping just the best column per
    signature leaves at most ``1*2*3*4*5 = 120`` columns per position.

3.  Dynamic programming over row residues.  The state after placing
    some columns is the tuple of the five rows' residues modulo
    1, 2, 3, 4, 5 respectively -- at most 120 states.  For each state
    we keep the largest digit sum achievable for the columns placed
    so far, together with the columns that achieved it.  A partial
    grid that reaches a state with a smaller sum than another partial
    grid in the same state is dominated: every completion legal for
    one is legal for the other (legality of a completion depends only
    on the residues) and scores the same extra amount, so discarding
    the smaller one cannot lose the optimum.

4.  After all five columns, a grid is legal exactly when every row
    residue is 0.  The value stored for the all-zero state is
    therefore the maximum digit sum over *all* legal grids, and the
    stored columns reconstruct one grid attaining it.  This is an
    exhaustive argument, not a heuristic: every legal grid is either
    represented in the DP or dominated at some step by a grid that is
    at least as good.

Running this file prints an optimal grid, checks all ten
divisibility conditions, and prints the answer.
"""

from dataclasses import dataclass

ROW_DIVISORS = (1, 2, 3, 4, 5)
COLUMN_DIVISORS = (6, 7, 8, 9, 10)
SIZE = 5


@dataclass(frozen=True)
class Column:
    """One legal column: its five digits, top to bottom."""

    digits: tuple[int, ...]

    @property
    def digit_sum(self) -> int:
        return sum(self.digits)

    @property
    def value(self) -> int:
        """The five-digit number the column spells, top to bottom."""
        value = 0
        for digit in self.digits:
            value = 10 * value + digit
        return value

    @property
    def signature(self) -> tuple[int, ...]:
        """How this column moves each row residue (see module docstring).

        Appending digit ``d`` to row ``r`` changes that row's residue
        from ``x`` to ``(10*x + d) % ROW_DIVISORS[r]``, so only
        ``d % ROW_DIVISORS[r]`` matters for the row constraints.
        """
        return tuple(
            digit % divisor for digit, divisor in zip(self.digits, ROW_DIVISORS)
        )


def legal_columns(divisor: int) -> list[Column]:
    """Every five-digit column (leading zeroes allowed) divisible by
    ``divisor``, reduced to the highest-digit-sum column per signature.

    The reduction is safe by the dominance argument in the module
    docstring: same signature means identical effect on all row
    constraints, so a lower-sum column can always be swapped for the
    kept one without breaking legality or lowering the total.
    """
    best_by_signature: dict[tuple[int, ...], Column] = {}
    for value in range(0, 100_000, divisor):
        digits = tuple(int(ch) for ch in f"{value:05d}")
        column = Column(digits)
        current = best_by_signature.get(column.signature)
        if current is None or column.digit_sum > current.digit_sum:
            best_by_signature[column.signature] = column
    # Sort for determinism (dict order would already be deterministic,
    # but an explicit order makes tie-breaking easy to reason about).
    return sorted(best_by_signature.values(), key=lambda c: c.digits)


def advance(residues: tuple[int, ...], column: Column) -> tuple[int, ...]:
    """Row residues after appending ``column`` to the right of a grid
    whose rows currently have the given residues."""
    return tuple(
        (10 * residue + digit) % divisor
        for residue, digit, divisor in zip(
            residues, column.digits, ROW_DIVISORS
        )
    )


def solve() -> tuple[int, tuple[tuple[int, ...], ...]]:
    """Return ``(maximum digit sum, one optimal grid as rows of digits)``.

    Dynamic program over columns; the state is the tuple of row
    residues.  ``best[state] = (digit sum so far, columns chosen)``.
    """
    # Before any column is placed every row is the empty prefix, whose
    # residue modulo anything is 0.
    best: dict[tuple[int, ...], tuple[int, tuple[Column, ...]]] = {
        (0, 0, 0, 0, 0): (0, ())
    }
    for divisor in COLUMN_DIVISORS:
        candidates = legal_columns(divisor)
        next_best: dict[tuple[int, ...], tuple[int, tuple[Column, ...]]] = {}
        for residues, (total, chosen) in best.items():
            for column in candidates:
                new_residues = advance(residues, column)
                new_total = total + column.digit_sum
                current = next_best.get(new_residues)
                if current is None or new_total > current[0]:
                    next_best[new_residues] = (new_total, chosen + (column,))
        best = next_best

    # Legal grids are exactly those ending in the all-zero state.
    total, columns = best[(0, 0, 0, 0, 0)]
    grid = tuple(
        tuple(columns[c].digits[r] for c in range(SIZE)) for r in range(SIZE)
    )
    return total, grid


def check(grid: tuple[tuple[int, ...], ...]) -> list[str]:
    """Return a list of rule violations; empty means the grid is legal.

    This is an independent checker: it recomputes each row and column
    number from the digits and tests divisibility directly, sharing
    no logic with the search above.
    """
    problems: list[str] = []
    for r, divisor in enumerate(ROW_DIVISORS):
        value = 0
        for digit in grid[r]:
            value = 10 * value + digit
        if value % divisor != 0:
            problems.append(f"row {r + 1} = {value:05d} not divisible by {divisor}")
    for c, divisor in enumerate(COLUMN_DIVISORS):
        value = 0
        for r in range(SIZE):
            value = 10 * value + grid[r][c]
        if value % divisor != 0:
            problems.append(
                f"column {c + 1} = {value:05d} not divisible by {divisor}"
            )
    return problems


def main() -> None:
    total, grid = solve()
    print("Optimal grid (row divisors 1-5, column divisors 6-10):")
    for row in grid:
        print(" ".join(str(digit) for digit in row))
    problems = check(grid)
    if problems:
        raise SystemExit(f"internal error: grid is illegal: {problems}")
    print("All 10 divisibility conditions verified.")
    print(f"Answer (maximum sum of the 25 digits): {total}")


if __name__ == "__main__":
    main()
