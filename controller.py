# Person 4 - Game Controller
# Controls the flow of one game. It does not print or read anything,
# so both the CLI and the GUI can use it.

from game_logic import (
    FIRST_PLAYER,
    PLAYER_1,
    PLAYER_2,
    create_board,
    drop_piece,
    is_draw,
    is_terminal_node,
    winning_move
)
from alpha_beta import DEPTHS, get_ai_move


HUMAN = "human"
LEVELS = tuple(DEPTHS)          # ("easy", "medium", "hard")


class GameController:

    # Each player is either HUMAN or a difficulty level (an AI player).
    #   Human vs Human: GameController()
    #   Human vs AI:    GameController(HUMAN, "hard")
    #   AI vs AI:       GameController("easy", "hard")
    def __init__(self, player_1=HUMAN, player_2=HUMAN):
        for kind in (player_1, player_2):
            if kind != HUMAN and kind not in LEVELS:
                raise ValueError("Player must be human, easy, medium or hard.")

        self.players = {PLAYER_1: player_1, PLAYER_2: player_2}
        self.reset()

    # Start a new game with the same players
    def reset(self):
        self.board = create_board()
        self.current = FIRST_PLAYER
        self.winner = None

    def is_over(self):
        return is_terminal_node(self.board)

    def is_ai_turn(self):
        return not self.is_over() and self.players[self.current] != HUMAN

    # Play the current player's piece in a column.
    # Raises ValueError if the move is not allowed.
    def play(self, col):
        if self.is_over():
            raise ValueError("The game is already over.")

        self.board = drop_piece(self.board, col, self.current)

        if winning_move(self.board, self.current):
            self.winner = self.current
        elif not is_draw(self.board):
            self.current = PLAYER_2 if self.current == PLAYER_1 else PLAYER_1

    # Let the AI choose a column, play it, and return it
    def play_ai_turn(self):
        if not self.is_ai_turn():
            raise ValueError("It is not the AI's turn.")

        level = self.players[self.current]
        col = get_ai_move(self.board, self.current, level)
        self.play(col)
        return col
