"""Adapter: lets gui.py use the team's AI (alpha_beta.py)."""
from alpha_beta import get_ai_move
from game import TO_TEAM, to_board

# name shown in the GUI -> level name used by alpha_beta.py
LEVELS = {"Easy": "easy", "Medium": "medium", "Hard": "hard"}


def choose_move(game, state, level):
    piece = TO_TEAM[game.current_player(state)]
    return get_ai_move(to_board(state), piece, level)
