
from .board import ROWS, COLS, EMPTY, PLAYER_1, PLAYER_2


# Return all columns that are not full
def get_valid_moves(board):
    valid_moves = []

    for col in range(COLS):
        # Check the top cell of each column
        if board[ROWS - 1][col] == EMPTY:
            valid_moves.append(col)

    return valid_moves


# Find the lowest empty row in the selected column
def get_next_open_row(board, col):
    # Check if column is valid
    if not isinstance(col, int) or isinstance(col, bool) or col < 0 or col >= COLS:
        return None

    for row in range(ROWS):
        if board[row][col] == EMPTY:
            return row

    return None


# Drop a player's piece into a column
# Return a new board without changing the original
def drop_piece(board, col, piece):

    # Check column boundaries
    if not isinstance(col, int) or isinstance(col, bool) or col < 0 or col >= COLS:
        raise ValueError("Column must be an integer between 0 and 6.")

    # Check player number
    if piece not in (PLAYER_1, PLAYER_2):
        raise ValueError("Piece must be PLAYER_1 or PLAYER_2.")

    # Check if the selected column is full
    if col not in get_valid_moves(board):
        raise ValueError("This column is full.")

    # Create a copy of the board
    new_board = [row[:] for row in board]

    # Find the lowest empty row
    row = get_next_open_row(new_board, col)

    # Place the player's piece
    new_board[row][col] = piece

    return new_board
