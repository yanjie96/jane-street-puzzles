"""Jane Street monthly puzzle, October 2014: "Minesweeping".

Design a partially revealed 4x4 Minesweeper board and choose an unrevealed
square S so that P(S) -- the fraction of consistent mine placements in which
S contains a mine -- is as large as possible while still being less than 1.

This module does two things:

1. It verifies, by direct enumeration of every mine placement, that the
   board

       - - 4 -
       4 - - -
       - - 4 -
       - - - -

   with S = (0, 1) (row 0, column 1) has 76 consistent placements with a
   mine on S and 2 without, so P(S) = 76/78 = 38/39.

2. It proves optimality by exhaustive search.  By the symmetry of the
   square, S may be taken to be a corner, a non-corner edge square, or an
   interior square.  For each representative position the search examines
   every choice of the set U of unrevealed squares and every consistent
   choice of revealed numbers, and finds the largest P(S) < 1.  The maxima
   are 30/31 (corner), 38/39 (edge) and 33/34 (interior), so 38/39 is the
   overall maximum.  See README.md for the reasoning behind the search.

Only the Python standard library is used.  Running the module performs the
exhaustive search (under a minute) and prints the answer.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

SIZE = 4

# The construction.  None means "unrevealed"; an int is a revealed number.
BOARD = (
    (None, None, 4, None),
    (4, None, None, None),
    (None, None, 4, None),
    (None, None, None, None),
)
SQUARE = (0, 1)

# One representative of each symmetry class of squares on a 4x4 board:
# corner, non-corner edge, interior.
REPRESENTATIVES = ((0, 0), (0, 1), (1, 1))


def neighbours(cell, size=SIZE):
    """All cells bordering `cell` (including diagonally) on a size x size board."""
    row, col = cell
    return [
        (r, c)
        for r in range(max(0, row - 1), min(size, row + 2))
        for c in range(max(0, col - 1), min(size, col + 2))
        if (r, c) != cell
    ]


def count_solutions(board, square):
    """Count consistent mine placements, split by whether `square` is a mine.

    A placement assigns a mine or no mine to every unrevealed square.
    It is consistent when every revealed number equals the number of mines
    bordering that square.  Returns (with_mine, without_mine).
    """
    size = len(board)
    unrevealed = [
        (r, c) for r in range(size) for c in range(size) if board[r][c] is None
    ]
    revealed = [
        ((r, c), board[r][c])
        for r in range(size)
        for c in range(size)
        if board[r][c] is not None
    ]
    with_mine = without_mine = 0
    for placement in product((False, True), repeat=len(unrevealed)):
        mines = {cell for cell, is_mine in zip(unrevealed, placement) if is_mine}
        if all(
            sum(n in mines for n in neighbours(cell, size)) == number
            for cell, number in revealed
        ):
            if square in mines:
                with_mine += 1
            else:
                without_mine += 1
    return with_mine, without_mine


@dataclass(frozen=True)
class BestBoard:
    """The best board found for one fixed position of S."""

    square: tuple
    board: tuple
    with_mine: int
    without_mine: int

    @property
    def probability(self):
        return Fraction(self.with_mine, self.with_mine + self.without_mine)


def _decode_board(unrevealed_mask, numbers_signature, size):
    """Turn a packed signature of revealed numbers back into a board.

    The signature stores, for each cell index i = row * size + col, the
    revealed number in the 4-bit field starting at bit 4*i.  Counts are at
    most 8, so fields never carry into one another when signatures are added.
    """
    board = []
    for row in range(size):
        cells = []
        for col in range(size):
            index = row * size + col
            if unrevealed_mask >> index & 1:
                cells.append(None)
            else:
                cells.append((numbers_signature >> (4 * index)) & 0xF)
        board.append(tuple(cells))
    return tuple(board)


def best_for_square(square, size=SIZE):
    """Exhaustively find the largest P(S) < 1 with S fixed at `square`.

    Every partially revealed board is determined by the set U of unrevealed
    squares together with the revealed numbers.  Fix U (which must contain
    S).  For a placement of mines on U \\ {S}, define its *signature* as the
    vector of mine counts bordering each revealed square, packed into 4-bit
    fields.  If the revealed numbers are the vector n, then:

    * placements with S empty are consistent exactly when their signature
      is n;
    * placements with S a mine are consistent exactly when their signature
      is n - c, where c is the contribution S itself makes to the counts
      of its revealed neighbours.

    So, grouping all placements on U \\ {S} by signature, each signature
    sigma gives a board (with numbers n = sigma + c) whose counts are
    A = #(signature sigma) placements with S a mine and
    B = #(signature sigma + c) placements with S empty.  Boards with
    B = 0 have P(S) = 1 and are excluded; every board with P(S) < 1 arises
    this way.  A subset-sum DP over the squares of U \\ {S} computes the
    signature counts.  Unrevealed squares bordering no revealed square are
    unconstrained: each doubles both A and B, so they are accounted for by
    a single factor instead of entering the DP.
    """
    cells = [(r, c) for r in range(size) for c in range(size)]
    index = {cell: i for i, cell in enumerate(cells)}
    neighbour_masks = []
    for cell in cells:
        mask = 0
        for other in neighbours(cell, size):
            mask |= 1 << index[other]
        neighbour_masks.append(mask)

    square_index = index[square]
    best = None

    # Every set U of unrevealed squares containing S.
    for unrevealed_mask in range(1 << (size * size)):
        if not (unrevealed_mask >> square_index) & 1:
            continue
        revealed_mask = ((1 << (size * size)) - 1) ^ unrevealed_mask

        # Contribution of each unrevealed square to the signature: one unit
        # in the 4-bit field of each revealed neighbour.
        contributions = {}
        for i, cell in enumerate(cells):
            if not (unrevealed_mask >> i) & 1:
                continue
            contribution = 0
            bordering_revealed = neighbour_masks[i] & revealed_mask
            while bordering_revealed:
                lowest = bordering_revealed & -bordering_revealed
                contribution += 1 << (4 * (lowest.bit_length() - 1))
                bordering_revealed ^= lowest
            contributions[i] = contribution

        if contributions[square_index] == 0:
            # S borders no revealed square, so it is a mine in exactly half
            # of all consistent placements: P(S) = 1/2, never maximal here
            # (the construction already beats it), and on smaller boards it
            # is still recorded correctly by the generic path below if it
            # happens to be the best.  Only skip when a better board is
            # already known.
            if best is not None and best.probability > Fraction(1, 2):
                continue

        # DP: signature -> number of placements of U \ {S} with that signature.
        signature_counts = {0: 1}
        free_factor = 1
        for i, contribution in contributions.items():
            if i == square_index:
                continue
            if contribution == 0:
                free_factor *= 2
                continue
            # "No mine here" keeps every signature; "mine here" shifts it.
            new_counts = dict(signature_counts)
            for signature, count in signature_counts.items():
                shifted = signature + contribution
                new_counts[shifted] = new_counts.get(shifted, 0) + count
            signature_counts = new_counts

        square_contribution = contributions[square_index]
        for signature, with_mine in signature_counts.items():
            without_mine = signature_counts.get(signature + square_contribution, 0)
            if without_mine == 0:
                continue  # P(S) would be 1, which the puzzle excludes.
            if best is not None:
                # Keep the incumbent unless with/(with+without) beats it.
                incumbent = best.probability
                if with_mine * incumbent.denominator <= incumbent.numerator * (
                    with_mine + without_mine
                ):
                    continue
            best = BestBoard(
                square=square,
                board=_decode_board(
                    unrevealed_mask, signature + square_contribution, size
                ),
                with_mine=with_mine * free_factor,
                without_mine=without_mine * free_factor,
            )
    return best


def format_board(board, square=None):
    """Render a board with '-' for unrevealed squares, marking S if given."""
    rows = []
    for r, row in enumerate(board):
        cells = []
        for c, value in enumerate(row):
            if (r, c) == square:
                cells.append("S")
            elif value is None:
                cells.append("-")
            else:
                cells.append(str(value))
        rows.append(" ".join(cells))
    return "\n".join(rows)


def main():
    with_mine, without_mine = count_solutions(BOARD, SQUARE)
    probability = Fraction(with_mine, with_mine + without_mine)
    print("Construction (S is the chosen unrevealed square):")
    print(format_board(BOARD, SQUARE))
    print(
        f"Consistent placements: {with_mine} with a mine on S, "
        f"{without_mine} without."
    )
    print(f"P(S) = {with_mine}/{with_mine + without_mine} = {probability}")
    print()
    print("Exhaustive search over all boards, by symmetry class of S:")
    overall = None
    for square in REPRESENTATIVES:
        best = best_for_square(square)
        print(
            f"  S = {square}: best P(S) < 1 is {best.probability} "
            f"({best.with_mine} placements with a mine on S, "
            f"{best.without_mine} without)"
        )
        if overall is None or best.probability > overall.probability:
            overall = best
    print()
    print(f"Answer: P(S) = {overall.probability}, achieved by the board above.")


if __name__ == "__main__":
    main()
