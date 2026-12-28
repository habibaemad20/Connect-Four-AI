# Person 3 - AI Optimization & Difficulty

import math
import random
import time

from game_logic import (
    COLS,
    PLAYER_1,
    PLAYER_2,
    create_board,
    get_valid_moves,
    drop_piece,
    winning_move
)
from minimax import minimax, evaluate, opponent, WIN_SCORE


# search depth for each level
DEPTHS = {
    "easy": 2,
    "medium": 4,
    "hard": 6
}

# chance that easy level plays a random column
EASY_RANDOM = 0.3


def alpha_beta(board, depth, alpha, beta, maximizing, ai_piece):
    human = opponent(ai_piece)

    if winning_move(board, ai_piece):
        return None, WIN_SCORE + depth

    if winning_move(board, human):
        return None, -WIN_SCORE - depth

    moves = get_valid_moves(board)

    if not moves:
        return None, 0

    if depth == 0:
        return None, evaluate(board, ai_piece)

    # center columns are usually better, so we get more cutoffs
    moves.sort(key=lambda c: abs(c - COLS // 2))
    best_col = moves[0]

    if maximizing:
        best_score = -math.inf

        for col in moves:
            child = drop_piece(board, col, ai_piece)
            score = alpha_beta(child, depth - 1, alpha, beta, False, ai_piece)[1]

            if score > best_score:
                best_score = score
                best_col = col

            alpha = max(alpha, best_score)
            if alpha >= beta:
                break

    else:
        best_score = math.inf

        for col in moves:
            child = drop_piece(board, col, human)
            score = alpha_beta(child, depth - 1, alpha, beta, True, ai_piece)[1]

            if score < best_score:
                best_score = score
                best_col = col

            beta = min(beta, best_score)
            if alpha >= beta:
                break

    return best_col, best_score


# returns a column that wins right now, or None
def find_winning_col(board, piece):
    for col in get_valid_moves(board):
        if winning_move(drop_piece(board, col, piece), piece):
            return col

    return None


# this is the function the game should call
def get_ai_move(board, ai_piece=PLAYER_2, level="medium"):
    level = level.lower()

    if level not in DEPTHS:
        raise ValueError("Level must be easy, medium or hard.")

    moves = get_valid_moves(board)

    if not moves:
        return None

    # no need to search if we can win now
    col = find_winning_col(board, ai_piece)
    if col is not None:
        return col

    # easy level makes mistakes sometimes
    if level == "easy" and random.random() < EASY_RANDOM:
        return random.choice(moves)

    col, score = alpha_beta(board, DEPTHS[level], -math.inf, math.inf, True, ai_piece)
    return col


# compare minimax with alpha beta
if __name__ == "__main__":
    board = create_board()
    board = drop_piece(board, 3, PLAYER_1)

    for level, depth in DEPTHS.items():
        start = time.time()
        col1, score1 = minimax(board, depth, True, PLAYER_2)
        t1 = time.time() - start

        start = time.time()
        col2, score2 = alpha_beta(board, depth, -math.inf, math.inf, True, PLAYER_2)
        t2 = time.time() - start

        print(level, "- depth", depth)
        print("  minimax   :", col1, score1, f"{t1:.3f}s")
        print("  alpha beta:", col2, score2, f"{t2:.3f}s")
