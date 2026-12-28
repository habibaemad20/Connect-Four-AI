# Person 4 - Command Line Interface
# Run with: python cli.py

import time

from game_logic import (
    COLS,
    EMPTY,
    PLAYER_1,
    PLAYER_2,
    ROWS,
    get_valid_moves
)
from controller import GameController, HUMAN, LEVELS


SYMBOLS = {EMPTY: ".", PLAYER_1: "X", PLAYER_2: "O"}
AI_VS_AI_PAUSE = 0.5            # seconds, so the viewer can follow the game


# ---------- Output ----------

def show_board(board):
    print()
    # row 0 is the bottom, so print the last row first
    for row in range(ROWS - 1, -1, -1):
        print("| " + " ".join(SYMBOLS[cell] for cell in board[row]) + " |")
    print("  " + " ".join(str(col) for col in range(COLS)))
    print()


def player_name(game, piece):
    kind = game.players[piece]
    who = "Human" if kind == HUMAN else "AI " + kind
    return f"Player {piece} ({SYMBOLS[piece]}, {who})"


def show_result(game):
    if game.winner is None:
        print("Draw! The board is full.")
    else:
        print(player_name(game, game.winner), "wins!")


# ---------- Input ----------

# Ask until the user types one of the allowed answers.
# Typing q quits the program.
def ask(prompt, allowed, error):
    while True:
        answer = input(prompt).strip().lower()

        if answer == "q":
            raise KeyboardInterrupt

        if answer in allowed:
            return answer

        print(error)


def ask_level(label):
    options = {str(i): level for i, level in enumerate(LEVELS, start=1)}
    menu = "  ".join(f"{key}) {level}" for key, level in options.items())
    print(f"\n{label} difficulty:  {menu}")
    return options[ask("Choose: ", options, "Please type 1, 2 or 3.")]


def ask_column(game):
    moves = [str(col) for col in get_valid_moves(game.board)]
    prompt = f"{player_name(game, game.current)}, choose a column (q to quit): "
    error = "Illegal move. Available columns: " + " ".join(moves)
    return int(ask(prompt, moves, error))


# Show the mode menu and create the game
def setup_game():
    print("\n1) Human vs Human\n2) Human vs AI\n3) AI vs AI\nq) Quit")
    mode = ask("Choose mode: ", ("1", "2", "3"), "Please type 1, 2, 3 or q.")

    if mode == "1":
        return GameController(HUMAN, HUMAN)

    if mode == "2":
        level = ask_level("AI")
        first = ask("Do you want to move first? (y/n): ",
                    ("y", "n"), "Please type y or n.")
        if first == "y":
            return GameController(HUMAN, level)
        return GameController(level, HUMAN)

    return GameController(ask_level("Player 1 AI"), ask_level("Player 2 AI"))


# ---------- Game loop ----------

def run_game(game):
    ai_vs_ai = HUMAN not in game.players.values()
    show_board(game.board)

    while not game.is_over():
        if game.is_ai_turn():
            name = player_name(game, game.current)
            if ai_vs_ai:
                time.sleep(AI_VS_AI_PAUSE)
            col = game.play_ai_turn()
            print(f"{name} played column {col}")
        else:
            game.play(ask_column(game))

        show_board(game.board)

    show_result(game)


def main():
    print("=== Connect Four ===")

    try:
        while True:
            run_game(setup_game())
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
