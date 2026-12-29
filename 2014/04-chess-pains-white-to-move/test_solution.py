"""Tests for the April 2014 "Chess Pains -- White To Move" solver.

Run with:  python3 -m unittest test_solution -v
"""

import unittest

from solution import (
    MATE_SCORE,
    POSITIONS,
    VALUES,
    Board,
    analyse,
    extract,
    move_name,
)

EXPECTED_MOVES = ["h1h7", "d4c6", "a3a5", "e2e8"]  # clockwise from top-left
LEGAL_MOVE_COUNTS = [25, 37, 42, 45]


def play(board, *names):
    """Play coordinate-notation moves, asserting each is legal.

    Returns the list of captured pieces ('.' for non-captures).
    """
    captured = []
    for name in names:
        legal = {move_name(move): move for move in board.legal_moves()}
        if name not in legal:
            raise AssertionError(f"{name} is not legal here; legal: {sorted(legal)}")
        captured.append(board.make(legal[name]))
    return captured


def square(name):
    return (int(name[1]) - 1) * 8 + "abcdefgh".index(name[0])


def material(board):
    """Material balance in centipawns, White minus Black (kings excluded)."""
    total = 0
    for piece in board.squares:
        if piece != ".":
            value = VALUES[piece.upper()]
            total += value if piece.isupper() else -value
    return total


class TestPositions(unittest.TestCase):
    def test_positions_are_sane(self):
        self.assertEqual(len(POSITIONS), 4)
        for (name, fen), legal_count in zip(POSITIONS, LEGAL_MOVE_COUNTS):
            with self.subTest(position=name):
                board = Board(fen)
                self.assertTrue(board.white_to_move)
                self.assertEqual(board.squares.count("K"), 1)
                self.assertEqual(board.squares.count("k"), 1)
                # The side that just moved cannot have left its king in check.
                self.assertFalse(board.in_check(white=False))
                self.assertEqual(len(board.legal_moves()), legal_count)

    def test_expected_moves_are_legal(self):
        for (name, fen), expected in zip(POSITIONS, EXPECTED_MOVES):
            with self.subTest(position=name):
                board = Board(fen)
                self.assertIn(expected, [move_name(m) for m in board.legal_moves()])


class TestExtraction(unittest.TestCase):
    def test_headache(self):
        self.assertEqual(extract(EXPECTED_MOVES), "headache")

    def test_endpoint_ranks_must_be_1_to_8(self):
        with self.assertRaises(ValueError):
            extract(["h1h7", "d4c6", "a3a5", "e2e7"])  # rank 7 twice, no 8


class TestBestMoves(unittest.TestCase):
    """Depth 4 already separates the intended move in every position
    (the solver itself searches depth 5); this keeps the suite fast."""

    @classmethod
    def setUpClass(cls):
        cls.results = [analyse(fen, depth=4) for _, fen in POSITIONS]

    def test_search_picks_expected_moves(self):
        self.assertEqual([r["move"] for r in self.results], EXPECTED_MOVES)

    def test_each_best_move_is_unique_at_depth_4(self):
        self.assertEqual([r["unique"] for r in self.results], [True] * 4)

    def test_scores(self):
        scores = [r["score"] for r in self.results]
        self.assertGreater(scores[0], 400)   # top-left: wins a rook
        self.assertGreater(scores[1], 300)   # top-right: wins bishop/rook
        self.assertGreater(scores[2], 0)     # bottom-right: only move not losing
        self.assertGreater(scores[3], MATE_SCORE - 1000)  # bottom-left: mate


class TestTactics(unittest.TestCase):
    def test_top_left_wins_a_rook(self):
        board = Board(POSITIONS[0][1])
        play(board, "h1h7")
        self.assertTrue(board.in_check(white=False))
        # Only king moves answer the check; the a7-rook cannot capture on
        # h7 because its own king on d7 blocks the rank.
        replies = [move_name(m) for m in board.legal_moves()]
        self.assertEqual(len(replies), 5)
        self.assertTrue(all(r.startswith("d7") for r in replies))
        # Double attack on a7: both rooks take part, Black loses both rooks
        # for one of White's.
        play(board, "d7c8", "a2a7", "a8a7", "h7a7")
        self.assertEqual(material(board), 510)  # R+B+P against N+P

    def test_top_right_knight_takes_bishop_with_threats(self):
        board = Board(POSITIONS[1][1])
        captured = play(board, "d4c6")
        self.assertEqual(captured, ["b"])
        # The knight on c6 attacks the a7-pawn, the b8-rook and the e7-pawn,
        # and vacating d4 opens the b2-queen's diagonal toward g7.
        for target in ("a7", "b8", "e7", "g7"):
            self.assertTrue(board.is_attacked(square(target), by_white=True), target)

    def test_bottom_right_queen_capture_allows_mate(self):
        board = Board(POSITIONS[2][1])
        play(board, "a3a5", "e5a5")  # queen takes the rook, vacating e5
        play(board, "c3g7")          # diagonal c3-g7 is now open
        self.assertTrue(board.in_check(white=False))
        self.assertEqual(board.legal_moves(), [])  # checkmate

    def test_bottom_left_is_mate_in_two(self):
        board = Board(POSITIONS[3][1])
        # No mate in one exists, so mate in two is best possible.
        for move in board.legal_moves():
            captured = board.make(move)
            is_mate = board.in_check(white=False) and not board.legal_moves()
            board.unmake(move, captured)
            self.assertFalse(is_mate, move_name(move))
        play(board, "e2e8")
        self.assertTrue(board.in_check(white=False))
        # The rook sacrifice has exactly one legal answer.
        self.assertEqual([move_name(m) for m in board.legal_moves()], ["d8e8"])
        play(board, "d8e8", "g3g7")
        self.assertTrue(board.in_check(white=False))
        self.assertEqual(board.legal_moves(), [])  # checkmate


if __name__ == "__main__":
    unittest.main()
