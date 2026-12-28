"""Play the improved evaluation against the original one.

    python compare_evaluation.py [depth] [number_of_openings]

Each random 4-move opening is played twice, swapping sides. Both players use
the same Alpha-Beta search, so only the evaluation function differs.
"""

import math
import random
import sys

import alpha_beta as search
from evaluation import CENTER_WEIGHT, WINDOWS, evaluate, opponent, score_window
from game_logic import create_board, drop_piece, is_draw, winning_move


def original_evaluate(board, ai_piece):
    """The evaluation before the improvement: centre and windows only."""
    center = [board[r][3] for r in range(6)]
    score = CENTER_WEIGHT * (
        center.count(ai_piece) - center.count(opponent(ai_piece)))
    return score + sum(
        score_window([board[r][c] for r, c in w], ai_piece) for w in WINDOWS)


def play_game(evaluators, opening, depth):
    board, piece = create_board(), 1
    for col in opening:
        board, piece = drop_piece(board, col, piece), opponent(piece)

    while True:
        search.evaluate = evaluators[piece]
        col = search.find_winning_col(board, piece)
        if col is None:
            col = search.alpha_beta(
                board, depth, -math.inf, math.inf, True, piece)[0]
        board = drop_piece(board, col, piece)
        if winning_move(board, piece):
            return piece
        if is_draw(board):
            return 0
        piece = opponent(piece)


def main():
    depth = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    rng, openings = random.Random(2026), []
    while len(openings) < count:
        opening = tuple(rng.randrange(7) for _ in range(4))
        if opening not in openings:
            openings.append(opening)

    wins = losses = draws = 0
    for opening in openings:
        for side in (1, 2):
            winner = play_game(
                {side: evaluate, opponent(side): original_evaluate},
                opening, depth)
            draws += winner == 0
            wins += winner == side
            losses += winner == opponent(side)
        print(f"depth {depth}, {wins + losses + draws} games: "
              f"improved {wins}, original {losses}, draws {draws}", flush=True)


if __name__ == "__main__":
    main()
