
from game_logic import (
    ROWS,
    COLS,
    PLAYER_1,
    PLAYER_2,
    FIRST_PLAYER,
    create_board,
    print_board,
    drop_piece,
    get_valid_moves,
    winning_move,
    is_draw,
    is_terminal_node,
    utility
)


# Test 1: Create an empty board
board = create_board()

print("Test 1: Initial Board")
print_board(board)

print("Board dimensions:", ROWS, "x", COLS)
print("First player:", FIRST_PLAYER)
print("Valid moves:", get_valid_moves(board))
print("Is draw:", is_draw(board))
print("Is terminal:", is_terminal_node(board))


# Test 2: Test dropping pieces
board = drop_piece(board, 3, PLAYER_1)
board = drop_piece(board, 4, PLAYER_2)

print("\nTest 2: Board after two moves")
print_board(board)

print("Player 1 won:", winning_move(board, PLAYER_1))
print("Player 2 won:", winning_move(board, PLAYER_2))


# Test 3: Test horizontal winning
board = create_board()

for col in range(4):
    board = drop_piece(board, col, PLAYER_1)

print("\nTest 3: Horizontal Winning")
print_board(board)

print("Player 1 won:", winning_move(board, PLAYER_1))
print("Utility for Player 1:", utility(board, PLAYER_1))
print("Is terminal:", is_terminal_node(board))


# Test 4: Test vertical winning
board = create_board()

for _ in range(4):
    board = drop_piece(board, 2, PLAYER_2)

print("\nTest 4: Vertical Winning")
print_board(board)

print("Player 2 won:", winning_move(board, PLAYER_2))
print("Utility for Player 2:", utility(board, PLAYER_2))


# Test 5: Test diagonal winning
board = create_board()

board = drop_piece(board, 0, PLAYER_1)

board = drop_piece(board, 1, PLAYER_2)
board = drop_piece(board, 1, PLAYER_1)

board = drop_piece(board, 2, PLAYER_2)
board = drop_piece(board, 2, PLAYER_2)
board = drop_piece(board, 2, PLAYER_1)

board = drop_piece(board, 3, PLAYER_2)
board = drop_piece(board, 3, PLAYER_2)
board = drop_piece(board, 3, PLAYER_2)
board = drop_piece(board, 3, PLAYER_1)

print("\nTest 5: Diagonal Winning")
print_board(board)

print("Player 1 won:", winning_move(board, PLAYER_1))


# Test 6: Test invalid moves
print("\nTest 6: Invalid Move")

try:
    drop_piece(board, 7, PLAYER_1)
except ValueError as error:
    print("Invalid move rejected:", error)


# Test 7: Test draw
a = [1, 1, 2, 2, 1, 1, 2]
b = [2, 2, 1, 1, 2, 2, 1]
board = [a[:], b[:], a[:], b[:], a[:], b[:]]

print("\nTest 7: Draw")
print("Is draw:", is_draw(board))
print("Utility for Player 1:", utility(board, PLAYER_1))
print("Is terminal:", is_terminal_node(board))
