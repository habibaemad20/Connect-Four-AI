
"""Person 2 - Minimax Algorithm (Connect Four 7x6).

Board: list of 6 rows x 7 columns.
Row 0 is the BOTTOM.
"""

import math

from game_logic import (
    create_board,
    get_valid_moves,
    drop_piece,
    winning_move
)
# The evaluation function lives in evaluation.py (Person 6)
from evaluation import evaluate, opponent

ROWS, COLS = 6, 7
EMPTY, P1, P2 = 0, 1, 2
WIN_SCORE = 1_000_000


# ---------- Minimax Algorithm ----------

def minimax(board, depth, maximizing, ai_piece):
    """Return (best_column, score)."""

    human = opponent(ai_piece)

    # Check winning states
    if winning_move(board, ai_piece):
        return None, WIN_SCORE + depth

    if winning_move(board, human):
        return None, -WIN_SCORE - depth

    moves = get_valid_moves(board)

    # Draw
    if not moves:
        return None, 0

    # Reached maximum search depth
    if depth == 0:
        return None, evaluate(board, ai_piece)

    # Try center columns first
    moves.sort(key=lambda c: abs(c - COLS // 2))

    piece = ai_piece if maximizing else human

    best_col = moves[0]
    best_score = -math.inf if maximizing else math.inf

    for col in moves:

        child = drop_piece(board, col, piece)

        _, score = minimax(
            child,
            depth - 1,
            not maximizing,
            ai_piece
        )

        if maximizing and score > best_score:
            best_col = col
            best_score = score

        elif not maximizing and score < best_score:
            best_col = col
            best_score = score

    return best_col, best_score


def get_best_move(board, ai_piece=P2, depth=4):
    """Return the best column selected by Minimax."""

    col, _ = minimax(board, depth, True, ai_piece)

    return col


# ---------- Testing ----------

if __name__ == "__main__":

    # Test 1: AI should block Player 1
    board = create_board()

    for col in (0, 1, 2):
        board = drop_piece(board, col, P1)

    print(
        "AI should block column 3 ->",
        get_best_move(board)
    )

    # Test 2: AI should win
    board = create_board()

    for col in (0, 1, 2):
        board = drop_piece(board, col, P2)

    print(
        "AI should win in column 3 ->",
        get_best_move(board)
    )
