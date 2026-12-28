"""Adapter: lets gui.py use the team's game_logic package.

The GUI wants row 0 at the TOP and "R"/"Y"; game_logic has row 0 at the
BOTTOM and 1/2. All rules still come from game_logic.
"""
from game_logic import (ROWS, COLS, PLAYER_1, PLAYER_2, create_board,
                        get_valid_moves, get_next_open_row, drop_piece,
                        winning_move, is_draw)

EMPTY, RED, YELLOW, DRAW = " ", "R", "Y", "Draw"
TO_GUI = {0: EMPTY, PLAYER_1: RED, PLAYER_2: YELLOW}
TO_TEAM = {gui: team for team, gui in TO_GUI.items()}
def to_board(state):
    return [[TO_TEAM[cell] for cell in row] for row in reversed(state)]
def to_state(board):
    return tuple(tuple(TO_GUI[cell] for cell in row) for row in reversed(board))
class ConnectFour:
    rows, cols = ROWS, COLS

    def initial_state(self):
        return to_state(create_board())

    def current_player(self, state):
        discs = sum(cell != EMPTY for row in state for cell in row)
        return RED if discs % 2 == 0 else YELLOW
    def available_actions(self, state):
        return get_valid_moves(to_board(state))
    def landing_row(self, state, col):
        return ROWS - 1 - get_next_open_row(to_board(state), col)
    def take_action(self, state, col):
        piece = TO_TEAM[self.current_player(state)]
        return to_state(drop_piece(to_board(state), col, piece))
    def winning_cells(self, state):
        """Only used to highlight the four winning discs."""
        for r in range(ROWS):
            for c in range(COLS):
                for dr, dc in ((0, 1), (1, 0), (1, 1), (-1, 1)):
                    cells = [(r + i * dr, c + i * dc) for i in range(4)]
                    if state[r][c] != EMPTY and all(
                            0 <= y < ROWS and 0 <= x < COLS and state[y][x] == state[r][c]
                            for y, x in cells):
                        return cells
        return []
    def check_terminal(self, state):
        board = to_board(state)
        for piece in (PLAYER_1, PLAYER_2):
            if winning_move(board, piece):
                return TO_GUI[piece]
        return DRAW if is_draw(board) else None
