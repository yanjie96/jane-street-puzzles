"""Solver for Jane Street's August 2014 puzzle, "Number Cross".

The puzzle is an 11x11 crossword grid filled with digits 1-9 (no zeroes).
Every across/down entry must satisfy its clue, no digit may repeat inside an
entry, and no entry value may be used twice.  The requested answer is the
sum of the eight 5-digit entries.

Approach (constraint satisfaction by backtracking search):

1. Transcribe the grid geometry: each entry is a list of (row, col) cells.
2. For every entry, generate its candidate values from the *intrinsic* part
   of its clue alone (e.g. "a square number", "digits sum to 42",
   "divisible by 11"), always with distinct digits from 1-9.
3. Search over entries, always branching on the unassigned entry with the
   fewest remaining candidates (minimum-remaining-values heuristic).  When
   an entry is assigned, prune the candidate lists of every entry that
   shares a cell with it, is linked to it by a relational clue
   (inequalities, multiples, sums/products of other entries, ...), or
   could repeat its value.
4. Independently verify the completed grid against every clue, then sum
   the 5-digit entries.

Only the Python standard library is used.
"""

from __future__ import annotations

import itertools
import math

# --------------------------------------------------------------------------
# Grid geometry, transcribed from the puzzle image.
# Each entry: clue number -> (start row, start col, length), 0-based.
# --------------------------------------------------------------------------

ACROSS = {
    1: (0, 0, 3), 4: (0, 4, 3), 7: (0, 8, 3),
    10: (1, 0, 3), 11: (1, 4, 3), 12: (1, 8, 3),
    13: (2, 0, 3), 14: (2, 4, 7),
    16: (3, 2, 6),
    18: (4, 0, 5), 20: (4, 6, 5),
    24: (5, 0, 4), 25: (5, 7, 4),
    26: (6, 0, 5), 28: (6, 6, 5),
    29: (7, 3, 6),
    31: (8, 0, 7), 34: (8, 8, 3),
    37: (9, 0, 3), 38: (9, 4, 3), 39: (9, 8, 3),
    40: (10, 0, 3), 41: (10, 4, 3), 42: (10, 8, 3),
}

DOWN = {
    1: (0, 0, 3), 2: (0, 1, 3), 3: (0, 2, 7),
    4: (0, 4, 5), 5: (0, 5, 4), 6: (0, 6, 5),
    7: (0, 8, 3), 8: (0, 9, 3), 9: (0, 10, 3),
    15: (2, 7, 6),
    17: (3, 3, 6),
    18: (4, 0, 3), 19: (4, 1, 3),
    21: (4, 8, 7), 22: (4, 9, 3), 23: (4, 10, 3),
    27: (6, 4, 5), 28: (6, 6, 5),
    30: (7, 5, 4),
    31: (8, 0, 3), 32: (8, 1, 3), 33: (8, 2, 3),
    35: (8, 9, 3), 36: (8, 10, 3),
}

# Entry name ("1A", "23D", ...) -> ordered list of cells.
ENTRIES: dict[str, list[tuple[int, int]]] = {}
for _num, (_r, _c, _length) in ACROSS.items():
    ENTRIES[f"{_num}A"] = [(_r, _c + i) for i in range(_length)]
for _num, (_r, _c, _length) in DOWN.items():
    ENTRIES[f"{_num}D"] = [(_r + i, _c) for i in range(_length)]


# --------------------------------------------------------------------------
# Clues.
#
# Intrinsic clues depend only on the entry's own value.  Relational clues
# involve other entries and are expressed as pairwise predicates or as
# three-entry equations  result = f(x, y).
# --------------------------------------------------------------------------

SQUARE_CLUES = {"1A", "4A", "7A", "11A", "12A",
                "1D", "7D", "8D", "18D", "19D", "36D"}
PRIME_CLUES = {"9D", "22D"}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    return all(n % p for p in range(2, math.isqrt(n) + 1))


def _digit_sum(n: int) -> int:
    return sum(int(ch) for ch in str(n))


# Values that other entries can take, used for implied bounds below.
_SQUARE_VALUES = [n for n in (i * i for i in range(10, 32))
                  if len(set(str(n))) == 3 and "0" not in str(n)]
_PRIME_VALUES = [n for n in range(100, 1000)
                 if is_prime(n) and len(set(str(n))) == 3 and "0" not in str(n)]
# 31-down has digit sum 6 with distinct digits, so its digits are {1, 2, 3}.
_SUM6_VALUES = [int("".join(p)) for p in itertools.permutations("123")]


def _is_product_of_square_and_even(n: int) -> bool:
    """29-across = 4-across (a square) x 35-down (even, 3 digits)."""
    return any(n % s == 0 and 100 <= n // s <= 999 and (n // s) % 2 == 0
               for s in _SQUARE_VALUES)


def _has_three_digit_prime_factor(n: int) -> bool:
    """5-down is a multiple of 9-down (a 3-digit prime), and longer, so the
    quotient is at least 2."""
    return any(n % p == 0 and n // p >= 2 for p in _PRIME_VALUES)


def intrinsic_predicate(name: str):
    """Return a predicate on the entry's value from its own clue alone."""
    if name in SQUARE_CLUES:
        return lambda n: math.isqrt(n) ** 2 == n
    if name in PRIME_CLUES:
        return is_prime
    table = {
        "14A": lambda n: _digit_sum(n) == 42,          # digits sum to 42
        "16A": lambda n: n % 6 == 0,                   # divisible by 6
        "26A": lambda n: _digit_sum(n) == 26,          # digits sum to 26
        "28A": lambda n: list(str(n)) == sorted(str(n)),   # ascending
        "31A": lambda n: n % 3 == 0,                   # divisible by 3
        "34A": lambda n: n % 3 == 0,                   # divisible by 3
        "37A": lambda n: list(str(n)) == sorted(str(n)),   # ascending
        "39A": lambda n: n % 2 == 0 and is_prime(n // 2),  # twice a prime
        "41A": lambda n: n % 25 == 0,                  # divisible by 25
        "42A": lambda n: n % 2 == 1,                   # odd
        "2D": lambda n: n % 11 == 0,                   # divisible by 11
        "4D": lambda n: _digit_sum(n) == 16,           # digits sum to 16
        "6D": lambda n: _digit_sum(n) == 35,           # digits sum to 35
        "15D": lambda n: n % 11 == 0,                  # divisible by 11
        "17D": lambda n: n % 9 == 0,                   # divisible by 9
        "21D": lambda n: _digit_sum(n) == 41,          # digits sum to 41
        "28D": lambda n: n % 125 == 0,                 # divisible by 125
        "30D": lambda n: list(str(n)) == sorted(str(n), reverse=True),
        "31D": lambda n: _digit_sum(n) == 6,           # digits sum to 6
        "35D": lambda n: n % 2 == 0,                   # even
        # Implied bounds from relational clues, used only to shrink the
        # search space; the relational clues themselves are still enforced
        # separately during search and verification.
        # 20-across read backwards is also the largest 5-digit entry, in
        # particular larger than itself read forwards.
        "20A": lambda n: int(str(n)[::-1]) > n,
        # 25-across = 42-across (<= 987) + 7-down (a square <= 961).
        "25A": lambda n: n <= 987 + 961,
        # 18-across = 37-across (>= 123) + 6-down; 6-down's digits sum to
        # 35 with distinct digits, so they are {5,6,7,8,9} and it is
        # at least 56789.
        "18A": lambda n: n >= 123 + 56789,
        "29A": _is_product_of_square_and_even,
        "5D": _has_three_digit_prime_factor,
        # 6-down = 2 x 27-down, so 6-down is even; 27-down is half of a
        # permutation of {5,6,7,8,9}.
        "27D": lambda n: 56789 // 2 <= n <= 98765 // 2,
        # 32/33-down are multiples of 31-down, distinct from it.
        "32D": lambda n: any(n % m == 0 and n // m >= 2
                             for m in _SUM6_VALUES),
        "33D": lambda n: any(n % m == 0 and n // m >= 2
                             for m in _SUM6_VALUES),
    }
    if name == "6D":
        table["6D"] = lambda n: _digit_sum(n) == 35 and n % 2 == 0
    return table.get(name, lambda n: True)


# Pairwise relational clues: (entry_a, entry_b, predicate(value_a, value_b)).
PAIR_CLUES = [
    ("10A", "23D", lambda a, b: a < b),                    # smaller than 23-down
    ("40A", "1A", lambda a, b: a > b),                     # greater than 1-across
    ("23D", "32D", lambda a, b: a > b),                    # larger than 32-down
    ("27D", "6D", lambda a, b: 2 * a == b),                # half of 6-down
    ("5D", "9D", lambda a, b: a % b == 0),                 # multiple of 9-down
    ("32D", "31D", lambda a, b: a % b == 0),               # multiple of 31-down
    ("33D", "31D", lambda a, b: a % b == 0),               # multiple of 31-down
    ("24A", "5D", lambda a, b: sorted(str(a)) == sorted(str(b))),  # same digits
]

# Global clues, expanded into pairwise form.  Entry values are all distinct,
# so "smallest/largest" can be stated with strict inequalities.  Only
# same-length entries need comparing: a longer entry is automatically a
# larger number.
for _name, _cells in ENTRIES.items():
    if len(_cells) == 3 and _name != "13A":
        # 13-across is the smallest number in the grid.
        PAIR_CLUES.append(("13A", _name, lambda a, b: a < b))
    if len(_cells) == 7 and _name != "3D":
        # 3-down is the largest number in the grid.
        PAIR_CLUES.append(("3D", _name, lambda a, b: a > b))
    if len(_cells) == 5 and _name != "20A":
        # 20-across, read forwards or backwards, is the largest 5-digit
        # number in the grid.
        PAIR_CLUES.append(
            ("20A", _name, lambda a, b: a > b and int(str(a)[::-1]) > b))

# Three-entry equations: (result, x, y, f) meaning value[result] = f(value[x], value[y]).
EQUATION_CLUES = [
    ("18A", "37A", "6D", lambda x, y: x + y),    # 37-across + 6-down
    ("25A", "42A", "7D", lambda x, y: x + y),    # 42-across + 7-down
    ("38A", "39A", "13A", lambda x, y: x - y),   # 39-across - 13-across
    ("29A", "4A", "35D", lambda x, y: x * y),    # 4-across x 35-down
]


# --------------------------------------------------------------------------
# Candidate generation
# --------------------------------------------------------------------------

# A candidate is (value, digits tuple).  Permutations of each length are
# generated once and shared between entries of that length.
_PERMUTATIONS: dict[int, list[tuple[int, tuple[int, ...]]]] = {}


def _permutations(length: int) -> list[tuple[int, tuple[int, ...]]]:
    if length not in _PERMUTATIONS:
        out = []
        for digits in itertools.permutations(range(1, 10), length):
            value = 0
            for d in digits:
                value = value * 10 + d
            out.append((value, digits))
        _PERMUTATIONS[length] = out
    return _PERMUTATIONS[length]


def _from_digit_set(digits: tuple[int, ...]):
    """All (value, digits) permutations of a fixed set of digits."""
    out = []
    for perm in itertools.permutations(digits):
        value = 0
        for d in perm:
            value = value * 10 + d
        out.append((value, perm))
    return out


def _direct_candidates(name: str):
    """Generate candidates directly for entries whose clue fixes the digit
    set or the order, instead of filtering every permutation.  Returns
    None when there is no shortcut."""
    # Digit sums with distinct digits can force the exact digit set:
    # 14A: 7 digits summing to 42 (total 1+..+9 = 45, so 1 and 2 are out);
    # 21D: 7 digits summing to 41 (1 and 3 are out);
    # 6D: 5 digits summing to 35, i.e. {5,6,7,8,9};
    # 31D: 3 digits summing to 6, i.e. {1,2,3}.
    digit_sets = {
        "14A": (3, 4, 5, 6, 7, 8, 9),
        "21D": (2, 4, 5, 6, 7, 8, 9),
        "6D": (5, 6, 7, 8, 9),
        "31D": (1, 2, 3),
    }
    if name in digit_sets:
        pred = intrinsic_predicate(name)
        return [c for c in _from_digit_set(digit_sets[name]) if pred(c[0])]
    if name in SQUARE_CLUES:
        return [(n, tuple(int(ch) for ch in str(n))) for n in _SQUARE_VALUES]
    if name in PRIME_CLUES:
        return [(n, tuple(int(ch) for ch in str(n))) for n in _PRIME_VALUES]
    if name in ("28A", "37A"):  # strictly ascending digits
        length = len(ENTRIES[name])
        return _from_digit_set_ordered(length, reverse=False)
    if name == "30D":           # strictly descending digits
        return _from_digit_set_ordered(len(ENTRIES[name]), reverse=True)
    if name == "29A":           # square x even 3-digit number
        out = []
        for s in _SQUARE_VALUES:
            for q in range(100, 1000, 2):
                n = s * q
                text = str(n)
                if len(text) == 6 and "0" not in text \
                        and len(set(text)) == 6:
                    out.append((n, tuple(int(ch) for ch in text)))
        return out
    if name == "5D":            # multiple of a 3-digit prime
        out = []
        for p in _PRIME_VALUES:
            for q in range(2, 10000 // p + 1):
                n = p * q
                text = str(n)
                if len(text) == 4 and "0" not in text \
                        and len(set(text)) == 4:
                    out.append((n, tuple(int(ch) for ch in text)))
        return sorted(set(out))
    return None


def _from_digit_set_ordered(length: int, reverse: bool):
    out = []
    for combo in itertools.combinations(range(1, 10), length):
        digits = combo[::-1] if reverse else combo
        value = 0
        for d in digits:
            value = value * 10 + d
        out.append((value, digits))
    return out


def initial_domains() -> dict[str, list[tuple[int, tuple[int, ...]]]]:
    """Candidates for each entry satisfying its intrinsic clue, with
    distinct digits 1-9 (the no-repeat rule is built into the permutations).
    """
    domains = {}
    for name, cells in ENTRIES.items():
        direct = _direct_candidates(name)
        if direct is not None:
            domains[name] = direct
        else:
            pred = intrinsic_predicate(name)
            domains[name] = [cand for cand in _permutations(len(cells))
                             if pred(cand[0])]
    return domains


# --------------------------------------------------------------------------
# Search
# --------------------------------------------------------------------------

def _shared_cells() -> dict[str, dict[str, list[tuple[int, int]]]]:
    """For each entry, the entries crossing it and the digit positions at
    which they cross: neighbours[a][b] = [(pos_in_a, pos_in_b), ...]."""
    neighbours: dict[str, dict[str, list[tuple[int, int]]]] = {
        name: {} for name in ENTRIES}
    names = list(ENTRIES)
    for i, a in enumerate(names):
        pos_in_a = {cell: k for k, cell in enumerate(ENTRIES[a])}
        for b in names[i + 1:]:
            shared = [(pos_in_a[cell], k)
                      for k, cell in enumerate(ENTRIES[b]) if cell in pos_in_a]
            if shared:
                neighbours[a][b] = shared
                neighbours[b][a] = [(pb, pa) for pa, pb in shared]
    return neighbours


NEIGHBOURS = _shared_cells()

# Pair clues indexed by entry: name -> [(other, predicate, name_is_first)].
_PAIR_INDEX: dict[str, list] = {}
for _a, _b, _fn in PAIR_CLUES:
    _PAIR_INDEX.setdefault(_a, []).append((_b, _fn, True))
    _PAIR_INDEX.setdefault(_b, []).append((_a, _fn, False))


def _prune(domains, assigned, name, candidate):
    """Return new domains after assigning `candidate` to `name`, or None if
    some unassigned entry is left with no candidates."""
    value, digits = candidate
    trial = dict(assigned)
    trial[name] = candidate

    # Reject immediately if this assignment completes an equation clue
    # incorrectly.
    for result, x, y, fn in EQUATION_CLUES:
        if result in trial and x in trial and y in trial:
            if trial[result][0] != fn(trial[x][0], trial[y][0]):
                return None

    affected = set(NEIGHBOURS[name])
    affected.update(other for other, _, _ in _PAIR_INDEX.get(name, []))
    for result, x, y, _fn in EQUATION_CLUES:
        if name in (result, x, y):
            affected.update((result, x, y))
    affected.discard(name)

    new_domains = dict(domains)
    for other in affected:
        if other in assigned:
            continue
        shared = NEIGHBOURS[name].get(other, [])
        pair_checks = [(fn, is_first)
                       for b, fn, is_first in _PAIR_INDEX.get(name, [])
                       if b == other]
        # If two members of an equation are now known, the third is forced.
        forced = None
        equation_check = None
        for result, x, y, fn in EQUATION_CLUES:
            trio = (result, x, y)
            if name not in trio or other not in trio:
                continue
            known = {k: trial[k][0] for k in trio if k in trial}
            if len(known) == 2 and other not in known:
                if other == result:
                    forced = fn(known[x], known[y])
                elif other == x:
                    equation_check = lambda v, fn=fn, k=known, y=y, r=result: fn(v, k[y]) == k[r]
                else:
                    equation_check = lambda v, fn=fn, k=known, x=x, r=result: fn(k[x], v) == k[r]

        kept = []
        for cand_value, cand_digits in domains[other]:
            if cand_value == value:            # no entry value used twice
                continue
            if any(cand_digits[pb] != digits[pa] for pa, pb in shared):
                continue                        # crossing digits must agree
            if any(not (fn(value, cand_value) if is_first
                        else fn(cand_value, value))
                   for fn, is_first in pair_checks):
                continue                        # relational clue
            if forced is not None and cand_value != forced:
                continue
            if equation_check is not None and not equation_check(cand_value):
                continue
            kept.append((cand_value, cand_digits))
        if not kept:
            return None
        new_domains[other] = kept
    return new_domains


def _search(domains, assigned):
    if len(assigned) == len(ENTRIES):
        return assigned
    # Branch on the most constrained unassigned entry.
    name = min((n for n in ENTRIES if n not in assigned),
               key=lambda n: len(domains[n]))
    used_values = {cand[0] for cand in assigned.values()}
    for candidate in domains[name]:
        if candidate[0] in used_values:
            continue
        pruned = _prune(domains, assigned, name, candidate)
        if pruned is None:
            continue
        result = _search(pruned, {**assigned, name: candidate})
        if result is not None:
            return result
    return None


def solve() -> dict[str, int]:
    """Return {entry name: value} for a completed grid satisfying all clues."""
    solution = _search(initial_domains(), {})
    if solution is None:
        raise RuntimeError("no solution found")
    return {name: cand[0] for name, cand in solution.items()}


# --------------------------------------------------------------------------
# Verification (independent of the search machinery)
# --------------------------------------------------------------------------

def build_grid(values: dict[str, int]) -> list[list[int | None]]:
    """Place entry values into an 11x11 grid (None = black cell)."""
    grid: list[list[int | None]] = [[None] * 11 for _ in range(11)]
    for name, cells in ENTRIES.items():
        for (r, c), ch in zip(cells, str(values[name])):
            digit = int(ch)
            if grid[r][c] is not None and grid[r][c] != digit:
                raise ValueError(f"crossing conflict at {(r, c)}")
            grid[r][c] = digit
    return grid


def verify(values: dict[str, int]) -> bool:
    """Check every puzzle rule and clue against a proposed assignment."""
    if set(values) != set(ENTRIES):
        return False
    # Digits 1-9, correct lengths, no digit repeated within an entry.
    for name, cells in ENTRIES.items():
        text = str(values[name])
        if len(text) != len(cells) or "0" in text:
            return False
        if len(set(text)) != len(text):
            return False
    # No entry value used more than once.
    if len(set(values.values())) != len(values):
        return False
    # Crossings agree.
    try:
        build_grid(values)
    except ValueError:
        return False
    # Intrinsic, pairwise, and equation clues.
    if any(not intrinsic_predicate(name)(values[name]) for name in ENTRIES):
        return False
    if any(not fn(values[a], values[b]) for a, b, fn in PAIR_CLUES):
        return False
    if any(values[result] != fn(values[x], values[y])
           for result, x, y, fn in EQUATION_CLUES):
        return False
    return True


def answer(values: dict[str, int] | None = None) -> int:
    """Sum of the eight 5-digit entries."""
    if values is None:
        values = solve()
    return sum(v for name, v in values.items() if len(ENTRIES[name]) == 5)


def main() -> None:
    values = solve()
    assert verify(values), "solver produced a grid that fails verification"
    for row in build_grid(values):
        print(" ".join("#" if cell is None else str(cell) for cell in row))
    print(answer(values))


if __name__ == "__main__":
    main()
