"""Jane Street monthly puzzle, March 2014: "Altered States".

Fill a 5x5 grid with letters to maximise the total score, where each of
the 50 U.S. states that can be spelled by a sequence of king moves
(one square at a time, horizontally, vertically or diagonally) scores
its length, counting each state at most once.  Spaces in state names
are ignored, and a path may revisit squares: the statement restricts
only each step to a king move, so e.g. the two A's of ALASKA may be
the same square used twice at different points of the path.

This is a best-score contest, so there is no short closed-form answer.
The grid below was found by the heuristic search implemented in
``search()`` (simulated annealing with a partial-prefix bonus, followed
by single-cell hill climbing), run for many restarts.  Running this
file verifies the grid from scratch: it recomputes exactly which
states are present, reconstructs an explicit king-move path for each
one, checks that no single-cell change improves the score, and prints
the total.

Usage:
    python3 solution.py              # verify the grid and print the score
    python3 solution.py --search 30  # also run 30s of heuristic search
"""

from __future__ import annotations

import argparse
import math
import random
import time

# The 50 states, spaces removed, as they are spelled in the grid.
STATES = (
    "ALABAMA", "ALASKA", "ARIZONA", "ARKANSAS", "CALIFORNIA",
    "COLORADO", "CONNECTICUT", "DELAWARE", "FLORIDA", "GEORGIA",
    "HAWAII", "IDAHO", "ILLINOIS", "INDIANA", "IOWA",
    "KANSAS", "KENTUCKY", "LOUISIANA", "MAINE", "MARYLAND",
    "MASSACHUSETTS", "MICHIGAN", "MINNESOTA", "MISSISSIPPI", "MISSOURI",
    "MONTANA", "NEBRASKA", "NEVADA", "NEWHAMPSHIRE", "NEWJERSEY",
    "NEWMEXICO", "NEWYORK", "NORTHCAROLINA", "NORTHDAKOTA", "OHIO",
    "OKLAHOMA", "OREGON", "PENNSYLVANIA", "RHODEISLAND", "SOUTHCAROLINA",
    "SOUTHDAKOTA", "TENNESSEE", "TEXAS", "UTAH", "VERMONT",
    "VIRGINIA", "WASHINGTON", "WESTVIRGINIA", "WISCONSIN", "WYOMING",
)

SIZE = 5

# Best grid found by the search described in the README.
GRID = (
    "CWIIS",
    "HARSM",
    "DTUOC",
    "OANIL",
    "RKSAL",
)


def neighbours(cell: int) -> tuple[int, ...]:
    """Cells reachable from ``cell`` (0..24, row-major) by one king move."""
    row, col = divmod(cell, SIZE)
    result = []
    for d_row in (-1, 0, 1):
        for d_col in (-1, 0, 1):
            if d_row == 0 and d_col == 0:
                continue
            r, c = row + d_row, col + d_col
            if 0 <= r < SIZE and 0 <= c < SIZE:
                result.append(r * SIZE + c)
    return tuple(result)


NEIGHBOURS = tuple(neighbours(cell) for cell in range(SIZE * SIZE))
# Bitmask of the king-neighbourhood of each cell, for fast set expansion.
NEIGHBOUR_MASK = tuple(
    sum(1 << n for n in NEIGHBOURS[cell]) for cell in range(SIZE * SIZE)
)


def flatten(grid) -> str:
    """Validate a grid (5 strings of 5 capital letters) and flatten it."""
    rows = tuple(grid)
    if len(rows) != SIZE or any(len(row) != SIZE for row in rows):
        raise ValueError("grid must be 5 rows of 5 letters")
    flat = "".join(rows)
    if not flat.isalpha() or flat != flat.upper():
        raise ValueError("grid must contain capital letters only")
    return flat


def letter_masks(flat: str) -> dict[str, int]:
    """Map each letter in the grid to the bitmask of cells containing it."""
    masks: dict[str, int] = {}
    for cell, letter in enumerate(flat):
        masks[letter] = masks.get(letter, 0) | (1 << cell)
    return masks


def expand(mask: int) -> int:
    """Bitmask of all cells one king move away from any cell in ``mask``."""
    result = 0
    while mask:
        lowest = mask & -mask
        result |= NEIGHBOUR_MASK[lowest.bit_length() - 1]
        mask ^= lowest
    return result


def reachable_prefix(flat: str, word: str) -> int:
    """Length of the longest prefix of ``word`` spellable in the grid.

    Dynamic programming over subsets of cells: after reading k letters,
    ``current`` is the set of cells that can be the k-th letter of some
    king-move path spelling the prefix.  Revisiting cells is allowed,
    so no visited-set is tracked.
    """
    masks = letter_masks(flat)
    current = masks.get(word[0], 0)
    if not current:
        return 0
    for index, letter in enumerate(word[1:], start=2):
        current = expand(current) & masks.get(letter, 0)
        if not current:
            return index - 1
    return len(word)


def present_states(grid) -> list[str]:
    """All states spellable in ``grid``, in the order of ``STATES``."""
    flat = flatten(grid)
    return [s for s in STATES if reachable_prefix(flat, s) == len(s)]


def score(grid) -> int:
    """Total score: sum of lengths of the distinct states present."""
    return sum(len(s) for s in present_states(grid))


def find_path(grid, word: str) -> list[tuple[int, int]] | None:
    """One explicit king-move path spelling ``word``, as (row, col) pairs.

    Depth-first search; cells may be revisited, but consecutive cells
    must differ by a king move.  Returns None if the word is absent.
    """
    flat = flatten(grid)

    def search_from(index: int, cell: int, path: list[int]) -> bool:
        if index == len(word):
            return True
        for nxt in NEIGHBOURS[cell]:
            if flat[nxt] == word[index]:
                path.append(nxt)
                if search_from(index + 1, nxt, path):
                    return True
                path.pop()
        return False

    for start, letter in enumerate(flat):
        if letter == word[0]:
            path = [start]
            if search_from(1, start, path):
                return [divmod(cell, SIZE) for cell in path]
    return None


def best_single_cell_change(grid) -> tuple[int, str]:
    """Best score reachable by changing exactly one cell, and that grid.

    Used as a local-optimality certificate: for the submitted grid this
    equals the grid's own score, so no one-letter edit improves it.
    (That is a local statement only; it does not prove global
    optimality for this best-score contest.)
    """
    flat = flatten(grid)
    best_score = score(grid)
    best_flat = flat
    for cell in range(SIZE * SIZE):
        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            if letter == flat[cell]:
                continue
            candidate = flat[:cell] + letter + flat[cell + 1:]
            rows = tuple(
                candidate[r * SIZE:(r + 1) * SIZE] for r in range(SIZE)
            )
            candidate_score = score(rows)
            if candidate_score > best_score:
                best_score = candidate_score
                best_flat = candidate
    return best_score, best_flat


# ---------------------------------------------------------------------------
# Heuristic search that produced the grid above.
#
# The exact score is a very flat, discontinuous function of the grid
# (most single-letter changes score the same), so annealing is run on a
# shaped objective: the true score plus a small bonus for every state
# whose longest spellable prefix is long.  That bonus rewards grids
# that are "close" to spelling extra states and gives the annealer a
# gradient to follow.  Each annealing run is followed by hill climbing
# on the true score over all single-cell changes.
# ---------------------------------------------------------------------------

# Letters weighted by how much score is at stake in states containing
# them; used to propose plausible letters during annealing.
LETTER_WEIGHTS = {
    "A": 299, "N": 290, "I": 242, "O": 226, "S": 199, "R": 188,
    "E": 174, "T": 143, "H": 129, "L": 128, "M": 119, "C": 102,
    "W": 93, "D": 82, "U": 77, "K": 73, "G": 58, "Y": 51,
    "V": 45, "P": 35, "F": 17, "B": 15, "X": 14, "J": 9, "Z": 7,
}


def shaped_score(flat: str) -> tuple[float, int]:
    """(shaped objective, true score) for a flattened grid."""
    true = 0
    shaped = 0.0
    for state in STATES:
        prefix = reachable_prefix(flat, state)
        if prefix == len(state):
            true += len(state)
            shaped += len(state)
        else:
            shaped += 0.03 * prefix * prefix / len(state)
    return shaped, true


def _random_letter(rng: random.Random) -> str:
    if rng.random() < 0.05:
        return chr(ord("A") + rng.randrange(26))
    return rng.choices(
        list(LETTER_WEIGHTS), weights=list(LETTER_WEIGHTS.values())
    )[0]


def _hill_climb(flat: str) -> tuple[int, str]:
    """Repeatedly take the best single-cell change until none improves."""
    while True:
        rows = tuple(flat[r * SIZE:(r + 1) * SIZE] for r in range(SIZE))
        best, candidate = best_single_cell_change(rows)
        if candidate == flat:
            return best, flat
        flat = candidate


def search(seconds: float, seed: int = 201403) -> tuple[int, tuple[str, ...]]:
    """Anneal + hill-climb restarts for ``seconds``; return the best grid."""
    rng = random.Random(seed)
    deadline = time.monotonic() + seconds
    best_score = -1
    best_flat = ""
    while time.monotonic() < deadline:
        flat = "".join(_random_letter(rng) for _ in range(SIZE * SIZE))
        current, _ = shaped_score(flat)
        run_best_score = shaped_score(flat)[1]
        run_best_flat = flat
        iterations = 20000
        for step in range(iterations):
            temperature = 5.0 * (1 - step / iterations) ** 2 + 0.02
            cell = rng.randrange(SIZE * SIZE)
            letter = _random_letter(rng)
            if letter == flat[cell]:
                continue
            candidate = flat[:cell] + letter + flat[cell + 1:]
            value, true = shaped_score(candidate)
            if value >= current or rng.random() < math.exp(
                (value - current) / temperature
            ):
                flat, current = candidate, value
                if true > run_best_score:
                    run_best_score, run_best_flat = true, flat
        climbed_score, climbed_flat = _hill_climb(run_best_flat)
        if climbed_score > best_score:
            best_score, best_flat = climbed_score, climbed_flat
    rows = tuple(best_flat[r * SIZE:(r + 1) * SIZE] for r in range(SIZE))
    return best_score, rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--search",
        type=float,
        metavar="SECONDS",
        help="run the heuristic search for this many seconds first",
    )
    args = parser.parse_args()

    grid = GRID
    if args.search:
        found_score, found_grid = search(args.search)
        print(f"search found score {found_score}:")
        for row in found_grid:
            print(row)
        if found_score > score(grid):
            grid = found_grid
        print()

    states = present_states(grid)
    total = sum(len(s) for s in states)
    print("Grid:")
    for row in grid:
        print(row)
    print(f"\nStates present ({len(states)}):")
    for state in states:
        path = find_path(grid, state)
        assert path is not None  # present_states and find_path must agree
        pretty = " -> ".join(f"({r},{c})" for r, c in path)
        print(f"  {state:<15} {len(state):>2}  {pretty}")
    local_best, _ = best_single_cell_change(grid)
    print(f"\nBest score after changing any single cell: {local_best}")
    print(f"Answer: {total}")


if __name__ == "__main__":
    main()
