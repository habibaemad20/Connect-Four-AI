"""Tests for the evaluation function and AI decisions.
Run with: python -m unittest -v test_evaluation
"""

import math
import random
import unittest
from unittest import mock

from game_logic import create_board, drop_piece, is_draw, is_terminal_node, utility, winning_move
from evaluation import FORCED_WIN, WINDOWS, evaluate
from minimax import WIN_SCORE, minimax
from alpha_beta import alpha_beta, get_ai_move


def play(columns):
    """Board after the players alternate in these columns (player 1 first)."""
    board = create_board()
    for i, col in enumerate(columns):
        board = drop_piece(board, col, 1 + i % 2)
    return board


# (name, moves, column that wins or must be blocked). Player 1 made the line.
THREATS = [
    ("horizontal", [0, 0, 1, 1, 2], 3),
    ("vertical", [2, 3, 2, 3, 2], 2),
    ("diagonal up", [0, 1, 1, 2, 3, 2, 2, 3, 6, 3, 6], 3),
    ("diagonal down", [6, 5, 5, 4, 3, 4, 4, 3, 0, 3, 0], 3),
]


class TacticsTests(unittest.TestCase):

    def test_boards_really_contain_threats(self):
        for name, moves, col in THREATS:
            with self.subTest(name):
                after = drop_piece(play(moves), col, 1)
                self.assertTrue(winning_move(after, 1))

    def test_ai_blocks(self):
        for name, moves, col in THREATS:
            for level in ("medium", "hard"):
                with self.subTest(name=name, level=level):
                    self.assertEqual(get_ai_move(play(moves), 2, level), col)

    def test_easy_blocks_when_not_random(self):
        for name, moves, col in THREATS:
            with self.subTest(name), mock.patch("random.random", return_value=0.99):
                self.assertEqual(get_ai_move(play(moves), 2, "easy"), col)

    def test_ai_wins_immediately(self):
        for name, moves, col in THREATS:
            # one wasted move by player 2 gives player 1 the turn again
            waste = next(c for c in (6, 5, 0) if c != col)
            board = drop_piece(play(moves), waste, 2)
            for level in ("easy", "medium", "hard"):
                with self.subTest(name=name, level=level):
                    self.assertEqual(get_ai_move(board, 1, level), col)

    def test_win_is_preferred_to_block(self):
        board = play([0, 6, 1, 6, 2, 6])    # both players have three
        self.assertEqual(get_ai_move(board, 1, "medium"), 3)


class ScoringTests(unittest.TestCase):

    def test_there_are_69_windows(self):
        self.assertEqual(len(WINDOWS), 69)

    def test_empty_board_is_neutral(self):
        self.assertEqual(evaluate(create_board(), 1), 0)

    def test_center_is_better_than_edge(self):
        self.assertGreater(evaluate(play([3]), 1), evaluate(play([0]), 1))
        self.assertEqual(get_ai_move(create_board(), 1, "medium"), 3)

    def test_playable_threat_for_player_to_move(self):
        board = play([0, 0, 1, 1, 2, 6])    # player 1 to move, column 3 wins
        self.assertEqual(evaluate(board, 1), FORCED_WIN)
        self.assertEqual(evaluate(board, 2), -FORCED_WIN)

    def test_two_playable_threats_cannot_both_be_blocked(self):
        board = play([1, 1, 2, 2, 3])       # open at columns 0 and 4
        self.assertEqual(evaluate(board, 1), FORCED_WIN)
        self.assertEqual(evaluate(board, 2), -FORCED_WIN)

    def test_stacked_threats(self):
        # player 2 to move; player 1 has threats in column 3, rows 1 and 2
        board = [[1, 1, 1, 0, 2, 0, 2],
                 [1, 1, 1, 0, 2, 0, 0],
                 [2, 2, 0, 0, 0, 0, 0]] + [[0] * 7 for _ in range(3)]
        self.assertEqual(evaluate(board, 1), FORCED_WIN)

    def test_floating_threat_is_not_forced(self):
        board = play([0, 1, 1, 2, 3, 2, 2, 6])   # gap at row 4 of column 3
        self.assertLess(abs(evaluate(board, 1)), FORCED_WIN)

    def test_forced_score_is_below_a_real_win(self):
        self.assertLess(FORCED_WIN, WIN_SCORE)

    def test_board_is_not_modified(self):
        board = play([3, 3, 2, 4])
        before = [row[:] for row in board]
        evaluate(board, 1)
        self.assertEqual(board, before)


class SearchTests(unittest.TestCase):

    def test_alpha_beta_matches_minimax(self):
        rng = random.Random(6)
        checked = 0
        while checked < 40:
            board = play([])
            for i in range(rng.randrange(20)):
                open_cols = [c for c in range(7) if board[5][c] == 0]
                board = drop_piece(board, rng.choice(open_cols), 1 + i % 2)
                if is_terminal_node(board):
                    break
            if is_terminal_node(board):
                continue
            piece = 1 if sum(map(sum, board)) % 3 == 0 else 2
            full = minimax(board, 3, True, piece)
            pruned = alpha_beta(board, 3, -math.inf, math.inf, True, piece)
            self.assertEqual(full, pruned)
            checked += 1


class TerminalTests(unittest.TestCase):

    def test_draw(self):
        a, b = [1, 1, 2, 2, 1, 1, 2], [2, 2, 1, 1, 2, 2, 1]
        board = [row[:] for row in (a, b, a, b, a, b)]
        self.assertTrue(is_draw(board) and is_terminal_node(board))
        self.assertEqual(utility(board, 1), 0)
        self.assertIsNone(get_ai_move(board, 1, "hard"))
        self.assertEqual(minimax(board, 2, True, 1), (None, 0))

    def test_win(self):
        board = play([0, 0, 1, 1, 2, 2, 3])
        self.assertEqual((utility(board, 1), utility(board, 2)), (1, -1))
        self.assertEqual(minimax(board, 2, True, 1), (None, WIN_SCORE + 2))


if __name__ == "__main__":
    unittest.main()
