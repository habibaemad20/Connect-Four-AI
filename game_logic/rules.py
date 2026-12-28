
from .board import ROWS, COLS, PLAYER_1, PLAYER_2
from .moves import get_valid_moves


# Check if a player has four connected pieces
def winning_move(board, piece):

    # 1. Check horizontal connections
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(board[row][col + i] == piece for i in range(4)):
                return True

    # 2. Check vertical connections
    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(board[row + i][col] == piece for i in range(4)):
                return True

    # 3. Check diagonal connections (bottom-left to top-right)
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(board[row + i][col + i] == piece for i in range(4)):
                return True

    # 4. Check diagonal connections (top-left to bottom-right)
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(board[row - i][col + i] == piece for i in range(4)):
                return True

    return False


# Check if the board is full
def is_draw(board):
    return len(get_valid_moves(board)) == 0


# Check if the game has ended
def is_terminal_node(board):
    return (
        winning_move(board, PLAYER_1)
        or winning_move(board, PLAYER_2)
        or is_draw(board)
    )


# Return the utility value of a game state
def utility(board, player):
    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1

    # Current player wins
    if winning_move(board, player):
        return 1

    # Opponent wins
    if winning_move(board, opponent):
        return -1

    # Game ends in a draw
    if is_draw(board):
        return 0

    # Game is still running
    return None
