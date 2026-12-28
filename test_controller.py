# Tests for the game controller. Run with: python test_controller.py

from game_logic import PLAYER_1, PLAYER_2
from controller import GameController, HUMAN


def expect_error(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("Expected ValueError")


# turns change, and an illegal move does not change the turn
game = GameController()
for _ in range(6):
    game.play(0)
turn = game.current
expect_error(lambda: game.play(0))      # full column
expect_error(lambda: game.play(7))      # outside the board
assert game.current == turn

# a win ends the game
game = GameController()
for col in (0, 0, 1, 1, 2, 2, 3):
    game.play(col)
assert game.is_over() and game.winner == PLAYER_1
expect_error(lambda: game.play(4))

# filling the last cell with no four in a row is a draw
a = [1, 1, 2, 2, 1, 1, 2]
b = [2, 2, 1, 1, 2, 2, 1]
game = GameController()
game.board = [row[:] for row in (a, b, a, b, a, b)]
game.board[5][6] = 0                    # leave one empty cell
game.current = PLAYER_1                 # the value that was in that cell
game.play(6)
assert game.is_over() and game.winner is None

# AI vs AI always finishes
game = GameController("easy", "medium")
while not game.is_over():
    game.play_ai_turn()

# the AI can move first
game = GameController("easy", HUMAN)
assert game.is_ai_turn()
game.play_ai_turn()
assert game.current == PLAYER_2 and not game.is_ai_turn()

print("All controller tests passed")
