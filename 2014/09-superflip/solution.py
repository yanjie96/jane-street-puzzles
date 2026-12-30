"""Solve Jane Street's September 2014 puzzle, "Superflip".

The puzzle image shows six 3x3 blocks of letters, coloured white, red,
blue, orange, green and yellow -- the six faces of a Rubik's Cube, with a
letter on every sticker.  The title names the *superflip* position: every
corner and centre stays where it is, every edge piece stays in its own
slot, but each edge piece is flipped, so the two stickers of each edge
piece swap faces.

This module models that geometry explicitly.  Each face is given a normal
vector (which way the face points) plus "right" and "up" vectors saying
how the printed 3x3 block is oriented on the cube.  An edge sticker slot
is then identified by the unordered pair {face normal, direction of the
neighbouring face}; the two slots sharing a pair are the two stickers of
one physical edge piece, and the superflip swaps their letters.

Reading the faces in the order printed, after the swap, gives a question.
The answer is computed from that decoded question: count the stickers on
the cube, then apply the operations the question names, in order.

Run with:  python3 solution.py
"""

from dataclasses import dataclass

# Axis directions, as (x, y, z) unit vectors.
EAST = (1, 0, 0)
WEST = (-1, 0, 0)
NORTH = (0, 1, 0)
SOUTH = (0, -1, 0)
UP = (0, 0, 1)
DOWN = (0, 0, -1)


@dataclass(frozen=True)
class Face:
    """One printed 3x3 block and how it sits on the cube.

    ``normal`` is the direction the face points.  ``right`` and ``up`` are
    the directions that the printed block's rightward and upward steps
    point in space, so the printed orientation is fully pinned down.
    """

    name: str
    normal: tuple
    right: tuple
    up: tuple
    rows: tuple  # three strings of three letters, as printed


# Faces in the order they appear in the puzzle image.  Opposite colour
# pairs sit on opposite sides of the cube (white/yellow, red/orange,
# blue/green), each side face is printed with its top edge towards the
# white face, and the rotations of the white and yellow blocks are the
# ones that make the decoded text read as English (see README.md).
FACES = (
    Face("white", UP, EAST, NORTH, ("WIA", "UIR", "TEE")),
    Face("red", WEST, SOUTH, UP, ("NTM", "REU", "OQS")),
    Face("blue", NORTH, WEST, UP, ("THC", "KEB", "SEN")),
    Face("orange", EAST, NORTH, UP, ("ASU", "EIK", "SAU")),
    Face("green", SOUTH, EAST, UP, ("BHC", "RBB", "DNH")),
    Face("yellow", DOWN, EAST, SOUTH, ("ETS", "FUC", "ROD")),
)


def _scale(vector, factor):
    return tuple(factor * component for component in vector)


def _add(first, second):
    return tuple(a + b for a, b in zip(first, second))


def edge_slot_pairs(faces=FACES):
    """Pair up the edge sticker slots that belong to one edge piece.

    Returns a list of 12 pairs of ``(face_index, row, col)`` slots.  Two
    slots form a pair when they are the two stickers of the same physical
    edge: each slot's face normal is the other slot's neighbouring-face
    direction, so both slots produce the same unordered pair of
    directions.
    """
    slots_by_edge = {}
    for face_index, face in enumerate(faces):
        for row in range(3):
            for col in range(3):
                dx = col - 1  # -1, 0 or 1 steps right from the centre
                dy = 1 - row  # -1, 0 or 1 steps up from the centre
                if (dx == 0) == (dy == 0):
                    continue  # centre (both 0) or corner (both nonzero)
                neighbour = _add(_scale(face.right, dx), _scale(face.up, dy))
                edge_key = frozenset((face.normal, neighbour))
                slots_by_edge.setdefault(edge_key, []).append(
                    (face_index, row, col)
                )

    pairs = list(slots_by_edge.values())
    if len(pairs) != 12 or any(len(pair) != 2 for pair in pairs):
        raise ValueError("expected 12 edge pieces with 2 stickers each")
    return pairs


def superflip(faces=FACES):
    """Return the letter grids after turning the cube into a superflip.

    Corner and centre stickers are untouched; the two stickers of each
    edge piece swap faces.  The result is a list of 3x3 lists of letters,
    in the same face order as ``faces``.
    """
    grids = [[list(row) for row in face.rows] for face in faces]
    for (face_a, row_a, col_a), (face_b, row_b, col_b) in edge_slot_pairs(faces):
        grids[face_a][row_a][col_a], grids[face_b][row_b][col_b] = (
            grids[face_b][row_b][col_b],
            grids[face_a][row_a][col_a],
        )
    return grids


def decode(faces=FACES):
    """Read the superflipped cube face by face, row by row, as printed."""
    return "".join(
        "".join(row) for grid in superflip(faces) for row in grid
    )


# The operations the decoded question can name, in the order it names them.
OPERATIONS = {"SQUARED": 2, "CUBED": 3}


def solve():
    """Decode the question and compute its answer.

    Returns ``(decoded_text, answer)``.  The decoded text is checked to be
    the expected question about the number of stickers on a Rubik's Cube;
    the answer is then computed, not hardcoded: count every sticker in
    the model, and raise that count to the named powers in order.
    """
    decoded = decode()
    expected = (
        "WHATISTHENUMBEROFSTICKERSONARUBIKSCUBE"
        "CUBEDTHENSQUARED"
    )
    if decoded != expected:
        raise ValueError(f"unexpected decoded text: {decoded!r}")

    sticker_count = sum(len(row) for face in FACES for row in face.rows)

    # Apply the powers in the order the question names them, after the
    # word CUBE: "... CUBE CUBED THEN SQUARED".
    tail = decoded.split("CUBE", 1)[1]
    named = sorted(
        (tail.index(word), word) for word in OPERATIONS if word in tail
    )
    if len(named) != 2:
        raise ValueError(f"expected two named operations in {tail!r}")

    answer = sticker_count
    for _, word in named:
        answer = answer ** OPERATIONS[word]
    return decoded, answer


def main():
    _, answer = solve()
    print(answer)


if __name__ == "__main__":
    main()
