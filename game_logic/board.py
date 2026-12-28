
# Board dimensions
ROWS = 6
COLS = 7

# Cell values
EMPTY = 0
PLAYER_1 = 1
PLAYER_2 = 2

# First player
FIRST_PLAYER = PLAYER_1


# Create and return an empty Connect Four board
def create_board():
    board = []

    for row in range(ROWS):
        board.append([EMPTY] * COLS)

    return board


# Print the board from top to bottom
def print_board(board):
    # Display rows in reverse order because row 0 is the bottom
    for row in range(ROWS - 1, -1, -1):
        print("| " + " ".join(str(cell) for cell in board[row]) + " |")

    print("  0 1 2 3 4 5 6")
