"""Jane Street, April 2014: "Chess Pains -- White To Move".

https://www.janestreet.com/puzzles/chess-pains-white-to-move-index/

The puzzle shows four chess diagrams, White to move in each, and says the
answer is an 8-letter English word.  This solver

1. encodes the four transcribed positions as FEN strings,
2. finds White's best move in each with a small self-contained chess engine
   (legal move generation + negamax alpha-beta search with a capture-only
   quiescence search and a material / piece-square-table evaluation),
3. verifies, again by search, that each best move is the *unique* best move
   at the searched depth, and
4. extracts the answer from the eight endpoint squares of the four moves:
   their ranks are 1..8 in some order, so sorting the endpoints by rank and
   reading off the file letters spells the word.

Honesty note: except for the bottom-left position, which is a forced mate
in 2 that the search proves outright, "best" here means "unique best at
depth 5 under this evaluation function" -- a strong computational check of
the intended tactical move, not a proof of game-theoretic optimality.
See README.md for the per-position tactical analysis and the search limits.

Standard library only.  Run with:  python3 solution.py
"""

from __future__ import annotations

# --------------------------------------------------------------------------
# The four positions, clockwise from the top-left diagram, as transcribed
# from the puzzle image.  Castling and en-passant rights are not shown in
# the diagrams and are irrelevant to every line below, so both FEN fields
# are "-".  White to move in all four.
# --------------------------------------------------------------------------

POSITIONS = [
    (
        "top-left",
        "r7/r2k4/2p5/8/4P3/2n5/R1B5/K6R w - - 0 1",
    ),
    (
        "top-right",
        "kr6/ppp1prpp/2b5/8/2PNPPq1/6P1/PQ4BP/KR6 w - - 0 1",
    ),
    (
        "bottom-right",
        "2b1r2k/ppp3p1/8/4q2r/2B2p2/RPQ1P3/2P5/1K4R1 w - - 0 1",
    ),
    (
        "bottom-left",
        "3rn1k1/pppr1ppp/2q5/8/8/1P4Q1/PBP1RPPP/R5K1 w - - 0 1",
    ),
]

SEARCH_DEPTH = 5  # plies of alpha-beta search, plus quiescence captures

# --------------------------------------------------------------------------
# Evaluation: material plus piece-square tables (centipawns).
# Tables are written from White's point of view, rank 8 first.
# --------------------------------------------------------------------------

VALUES = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 0}

PST = {
    "P": [
        0, 0, 0, 0, 0, 0, 0, 0,
        50, 50, 50, 50, 50, 50, 50, 50,
        10, 10, 20, 30, 30, 20, 10, 10,
        5, 5, 10, 25, 25, 10, 5, 5,
        0, 0, 0, 20, 20, 0, 0, 0,
        5, -5, -10, 0, 0, -10, -5, 5,
        5, 10, 10, -20, -20, 10, 10, 5,
        0, 0, 0, 0, 0, 0, 0, 0,
    ],
    "N": [
        -50, -40, -30, -30, -30, -30, -40, -50,
        -40, -20, 0, 0, 0, 0, -20, -40,
        -30, 0, 10, 15, 15, 10, 0, -30,
        -30, 5, 15, 20, 20, 15, 5, -30,
        -30, 0, 15, 20, 20, 15, 0, -30,
        -30, 5, 10, 15, 15, 10, 5, -30,
        -40, -20, 0, 5, 5, 0, -20, -40,
        -50, -40, -30, -30, -30, -30, -40, -50,
    ],
    "B": [
        -20, -10, -10, -10, -10, -10, -10, -20,
        -10, 0, 0, 0, 0, 0, 0, -10,
        -10, 0, 5, 10, 10, 5, 0, -10,
        -10, 5, 5, 10, 10, 5, 5, -10,
        -10, 0, 10, 10, 10, 10, 0, -10,
        -10, 10, 10, 10, 10, 10, 10, -10,
        -10, 5, 0, 0, 0, 0, 5, -10,
        -20, -10, -10, -10, -10, -10, -10, -20,
    ],
    "R": [
        0, 0, 0, 0, 0, 0, 0, 0,
        5, 10, 10, 10, 10, 10, 10, 5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        0, 0, 0, 5, 5, 0, 0, 0,
    ],
    "Q": [
        -20, -10, -10, -5, -5, -10, -10, -20,
        -10, 0, 0, 0, 0, 0, 0, -10,
        -10, 0, 5, 5, 5, 5, 0, -10,
        -5, 0, 5, 5, 5, 5, 0, -5,
        0, 0, 5, 5, 5, 5, 0, -5,
        -10, 5, 5, 5, 5, 5, 5, -10,
        -10, 0, 5, 0, 0, 0, 0, -10,
        -20, -10, -10, -5, -5, -10, -10, -20,
    ],
    "K": [
        -30, -40, -40, -50, -50, -40, -40, -30,
        -30, -40, -40, -50, -50, -40, -40, -30,
        -30, -40, -40, -50, -50, -40, -40, -30,
        -30, -40, -40, -50, -50, -40, -40, -30,
        -20, -30, -30, -40, -40, -30, -30, -20,
        -10, -20, -20, -20, -20, -20, -20, -10,
        20, 20, 0, 0, 0, 0, 20, 20,
        20, 30, 10, 0, 0, 10, 30, 20,
    ],
}


def _piece_square_values():
    """PIECE_VALUE[piece][square] = signed centipawn contribution.

    Squares are indexed 0=a1, 1=b1, ..., 63=h8.  White pieces contribute
    positively, Black pieces negatively, so a board's evaluation (from
    White's point of view) is the sum over occupied squares.
    """
    table = {}
    for kind, value in VALUES.items():
        for white in (True, False):
            piece = kind if white else kind.lower()
            contributions = []
            for square in range(64):
                file_, rank = square % 8, square // 8
                pst_index = (7 - rank) * 8 + file_ if white else rank * 8 + file_
                score = value + PST[kind][pst_index]
                contributions.append(score if white else -score)
            table[piece] = contributions
    return table


PIECE_VALUE = _piece_square_values()
MATE_SCORE = 100_000

KNIGHT_STEPS = [(1, 2), (2, 1), (2, -1), (1, -2),
                (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING_STEPS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def square_name(square):
    return "abcdefgh"[square % 8] + str(square // 8 + 1)


def move_name(move):
    """Coordinate notation, e.g. 'h1h7' (promotion piece appended)."""
    frm, to, promotion = move
    return square_name(frm) + square_name(to) + promotion.lower()


# --------------------------------------------------------------------------
# Board: FEN parsing, attack detection, move generation, make/unmake.
# Moves are (from_square, to_square, promotion_kind) tuples; the promotion
# kind is '' for non-promotions.  No castling or en passant: the diagrams
# do not specify those rights and no relevant line uses them.
# --------------------------------------------------------------------------


class Board:
    def __init__(self, fen):
        parts = fen.split()
        self.squares = ["."] * 64
        for row_index, row in enumerate(parts[0].split("/")):
            rank = 7 - row_index  # first FEN row is rank 8
            file_ = 0
            for char in row:
                if char.isdigit():
                    file_ += int(char)
                else:
                    self.squares[rank * 8 + file_] = char
                    file_ += 1
        self.white_to_move = len(parts) < 2 or parts[1] == "w"
        # Incremental evaluation (White's point of view) and king squares,
        # indexed [black, white] so kings[white] works with a bool.
        self.score = sum(
            PIECE_VALUE[piece][square]
            for square, piece in enumerate(self.squares)
            if piece != "."
        )
        self.kings = [self.squares.index("k"), self.squares.index("K")]

    def clone(self):
        board = Board.__new__(Board)
        board.squares = self.squares[:]
        board.white_to_move = self.white_to_move
        board.score = self.score
        board.kings = self.kings[:]
        return board

    def is_attacked(self, target, by_white):
        """Is `target` attacked by the given colour?"""
        squares = self.squares
        file_, rank = target % 8, target // 8

        pawn_rank = rank - 1 if by_white else rank + 1
        pawn = "P" if by_white else "p"
        if 0 <= pawn_rank < 8:
            for df in (-1, 1):
                if 0 <= file_ + df < 8 and squares[pawn_rank * 8 + file_ + df] == pawn:
                    return True

        for steps, kind in ((KNIGHT_STEPS, "N"), (KING_STEPS, "K")):
            want = kind if by_white else kind.lower()
            for df, dr in steps:
                f, r = file_ + df, rank + dr
                if 0 <= f < 8 and 0 <= r < 8 and squares[r * 8 + f] == want:
                    return True

        for dirs, kinds in ((BISHOP_DIRS, "BQ"), (ROOK_DIRS, "RQ")):
            wants = kinds if by_white else kinds.lower()
            for df, dr in dirs:
                f, r = file_ + df, rank + dr
                while 0 <= f < 8 and 0 <= r < 8:
                    piece = squares[r * 8 + f]
                    if piece != ".":
                        if piece in wants:
                            return True
                        break
                    f += df
                    r += dr
        return False

    def in_check(self, white):
        return self.is_attacked(self.kings[white], by_white=not white)

    def pseudo_legal_moves(self, white):
        """All moves of the given colour that obey piece movement rules.

        Moves that leave the own king in check are filtered out by the
        caller (make the move, test, unmake).  Capturing the opposing
        king is never generated.
        """
        squares = self.squares
        moves = []
        for square, piece in enumerate(squares):
            if piece == "." or piece.isupper() != white:
                continue
            file_, rank = square % 8, square // 8
            kind = piece.upper()

            if kind == "P":
                step = 1 if white else -1
                start_rank = 1 if white else 6
                last_rank = 7 if white else 0
                one = rank + step
                if squares[one * 8 + file_] == ".":
                    if one == last_rank:
                        moves += [(square, one * 8 + file_, p) for p in "QNRB"]
                    else:
                        moves.append((square, one * 8 + file_, ""))
                        two = rank + 2 * step
                        if rank == start_rank and squares[two * 8 + file_] == ".":
                            moves.append((square, two * 8 + file_, ""))
                for df in (-1, 1):
                    f = file_ + df
                    if 0 <= f < 8:
                        target = squares[one * 8 + f]
                        if target != "." and target.isupper() != white \
                                and target.upper() != "K":
                            if one == last_rank:
                                moves += [(square, one * 8 + f, p) for p in "QNRB"]
                            else:
                                moves.append((square, one * 8 + f, ""))
            elif kind in ("N", "K"):
                steps = KNIGHT_STEPS if kind == "N" else KING_STEPS
                for df, dr in steps:
                    f, r = file_ + df, rank + dr
                    if 0 <= f < 8 and 0 <= r < 8:
                        target = squares[r * 8 + f]
                        if target == "." or (target.isupper() != white
                                             and target.upper() != "K"):
                            moves.append((square, r * 8 + f, ""))
            else:
                if kind == "B":
                    dirs = BISHOP_DIRS
                elif kind == "R":
                    dirs = ROOK_DIRS
                else:  # queen
                    dirs = BISHOP_DIRS + ROOK_DIRS
                for df, dr in dirs:
                    f, r = file_ + df, rank + dr
                    while 0 <= f < 8 and 0 <= r < 8:
                        target = squares[r * 8 + f]
                        if target == ".":
                            moves.append((square, r * 8 + f, ""))
                        else:
                            if target.isupper() != white and target.upper() != "K":
                                moves.append((square, r * 8 + f, ""))
                            break
                        f += df
                        r += dr
        return moves

    def make(self, move):
        """Play a move in place; return the captured piece for unmake()."""
        frm, to, promotion = move
        squares = self.squares
        piece = squares[frm]
        captured = squares[to]
        self.score -= PIECE_VALUE[piece][frm]
        if captured != ".":
            self.score -= PIECE_VALUE[captured][to]
        new_piece = (promotion if piece.isupper() else promotion.lower()) \
            if promotion else piece
        squares[frm] = "."
        squares[to] = new_piece
        self.score += PIECE_VALUE[new_piece][to]
        if piece == "K":
            self.kings[1] = to
        elif piece == "k":
            self.kings[0] = to
        self.white_to_move = not self.white_to_move
        return captured

    def unmake(self, move, captured):
        frm, to, promotion = move
        squares = self.squares
        self.white_to_move = not self.white_to_move
        new_piece = squares[to]
        self.score -= PIECE_VALUE[new_piece][to]
        piece = ("P" if new_piece.isupper() else "p") if promotion else new_piece
        squares[frm] = piece
        squares[to] = captured
        self.score += PIECE_VALUE[piece][frm]
        if captured != ".":
            self.score += PIECE_VALUE[captured][to]
        if piece == "K":
            self.kings[1] = frm
        elif piece == "k":
            self.kings[0] = frm

    def legal_moves(self, white=None):
        if white is None:
            white = self.white_to_move
        legal = []
        for move in self.pseudo_legal_moves(white):
            captured = self.make(move)
            if not self.in_check(white):
                legal.append(move)
            self.unmake(move, captured)
        return legal


# --------------------------------------------------------------------------
# Search: negamax alpha-beta with capture-only quiescence search.
# Scores are centipawns from the side-to-move's point of view; a forced
# mate in n moves scores MATE_SCORE - (2n - 1) for the mating side.
# --------------------------------------------------------------------------


def ordered(board, moves):
    """Captures first (most valuable victim, least valuable attacker),
    then promotions -- cheap ordering that makes alpha-beta prune well."""
    squares = board.squares
    scored = []
    for move in moves:
        frm, to, promotion = move
        target = squares[to]
        score = 0
        if target != ".":
            score = 10 * VALUES[target.upper()] - VALUES[squares[frm].upper()] // 10
        if promotion:
            score += VALUES[promotion]
        scored.append((-score, move))
    scored.sort(key=lambda item: item[0])
    return [move for _, move in scored]


def quiescence(board, alpha, beta, ply):
    """Resolve capture sequences (and all evasions when in check) so the
    static evaluation is only trusted in quiet positions."""
    white = board.white_to_move
    if board.in_check(white):
        best = -10**9
        legal = 0
        for move in ordered(board, board.pseudo_legal_moves(white)):
            captured = board.make(move)
            if board.in_check(white):
                board.unmake(move, captured)
                continue
            legal += 1
            score = -quiescence(board, -beta, -alpha, ply + 1)
            board.unmake(move, captured)
            best = max(best, score)
            alpha = max(alpha, score)
            if alpha >= beta:
                break
        return best if legal else -MATE_SCORE + ply  # checkmated

    stand_pat = board.score if white else -board.score
    if stand_pat >= beta:
        return stand_pat
    alpha = max(alpha, stand_pat)
    best = stand_pat
    captures = [move for move in board.pseudo_legal_moves(white)
                if board.squares[move[1]] != "." or move[2]]
    for move in ordered(board, captures):
        captured = board.make(move)
        if board.in_check(white):
            board.unmake(move, captured)
            continue
        score = -quiescence(board, -beta, -alpha, ply + 1)
        board.unmake(move, captured)
        best = max(best, score)
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    return best


def search(board, depth, alpha, beta, ply=0):
    """Negamax alpha-beta search to `depth` plies, then quiescence."""
    if depth == 0:
        return quiescence(board, alpha, beta, ply)
    white = board.white_to_move
    best = -10**9
    legal = 0
    for move in ordered(board, board.pseudo_legal_moves(white)):
        captured = board.make(move)
        if board.in_check(white):
            board.unmake(move, captured)
            continue
        legal += 1
        score = -search(board, depth - 1, -beta, -alpha, ply + 1)
        board.unmake(move, captured)
        best = max(best, score)
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    if legal == 0:
        return -MATE_SCORE + ply if board.in_check(white) else 0  # mate/stalemate
    return best


def best_move(board, depth):
    """Return (move, score) for the side to move, searching `depth` plies.

    The root uses a narrowing alpha window, so the returned score is exact
    for the best move while inferior moves only get upper bounds.
    """
    alpha = -10**9
    best, best_score = None, -10**9
    for move in ordered(board, board.legal_moves()):
        captured = board.make(move)
        score = -search(board, depth - 1, -10**9, -alpha, ply=1)
        board.unmake(move, captured)
        if score > best_score:
            best, best_score = move, score
        alpha = max(alpha, score)
    return best, best_score


def is_unique_best(board, depth, best, best_score):
    """Prove no other root move ties or beats `best` at this depth.

    For each alternative move a null-window search of the child position
    checks whether its value is at most best_score - 1 (equivalently, the
    child, with the opponent to move, is worth at least 1 - best_score).
    """
    for move in ordered(board, board.legal_moves()):
        if move == best:
            continue
        captured = board.make(move)
        child_value = search(board, depth - 1, -best_score, 1 - best_score, ply=1)
        board.unmake(move, captured)
        if child_value < 1 - best_score:
            return False
    return True


def principal_variation(board, depth):
    """The line both sides choose when each reply is searched to the
    remaining depth.  Returns coordinate-notation move names."""
    board = board.clone()
    line = []
    for remaining in range(depth, 0, -1):
        if not board.legal_moves():
            break
        move, _ = best_move(board, remaining)
        line.append(move_name(move))
        board.make(move)
    return line


def describe_score(score):
    if score > MATE_SCORE - 1000:
        return f"mate in {(MATE_SCORE - score + 1) // 2}"
    if score < -MATE_SCORE + 1000:
        return f"mated in {(MATE_SCORE + score + 1) // 2}"
    return f"{score / 100:+.2f} pawns"


def analyse(fen, depth=SEARCH_DEPTH):
    """Best move, its score, uniqueness at `depth`, and principal variation."""
    board = Board(fen)
    move, score = best_move(board, depth)
    return {
        "move": move_name(move),
        "score": score,
        "unique": is_unique_best(board, depth, move, score),
        "pv": principal_variation(board, depth),
        "legal_moves": len(board.legal_moves()),
    }


# --------------------------------------------------------------------------
# Extraction: the eight endpoint squares of the four best moves have ranks
# 1..8 exactly once each.  Sorting them by rank and reading the file
# letters spells the 8-letter answer.
# --------------------------------------------------------------------------


def extract(moves):
    endpoints = [square for move in moves for square in (move[:2], move[2:4])]
    ranks = sorted(int(square[1]) for square in endpoints)
    if ranks != list(range(1, 9)):
        raise ValueError(f"endpoint ranks are not 1..8: {endpoints}")
    by_rank = sorted(endpoints, key=lambda square: int(square[1]))
    return "".join(square[0] for square in by_rank)


def solve(depth=SEARCH_DEPTH):
    results = []
    for name, fen in POSITIONS:
        result = analyse(fen, depth)
        result["name"] = name
        results.append(result)
    answer = extract([result["move"] for result in results])
    return results, answer


def main():
    results, answer = solve()
    for result in results:
        print(
            f"{result['name']:>12}: best move {result['move']} "
            f"({describe_score(result['score'])}), "
            f"unique best at depth {SEARCH_DEPTH}: {result['unique']}, "
            f"line: {' '.join(result['pv'])}"
        )
    endpoints = [square for result in results
                 for square in (result["move"][:2], result["move"][2:4])]
    print(f"endpoint squares: {' '.join(endpoints)}")
    print("sorted by rank:  " + " ".join(
        sorted(endpoints, key=lambda square: int(square[1]))))
    print(f"Answer: {answer}")


if __name__ == "__main__":
    main()
