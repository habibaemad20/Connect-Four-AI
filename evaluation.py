"""Person 6 - Evaluation Function.

Minimax and Alpha-Beta call evaluate() when they reach their depth limit and
the game is not over. Positive = good for the AI, negative = good for the
opponent. Row 0 is the BOTTOM of the board.
"""

from game_logic import ROWS, COLS, EMPTY, PLAYER_1, PLAYER_2, FIRST_PLAYER

# ---------- Weights (explained in DOCUMENTATION.md) ----------
CENTER_WEIGHT = 6       # each disc in the middle column
THREE_WEIGHT = 50       # my window: 3 discs + 1 empty
TWO_WEIGHT = 10         # my window: 2 discs + 2 empty
OPP_THREE_WEIGHT = 80   # opponent's 3 + 1 empty (defence matters more)
OPP_TWO_WEIGHT = 10     # opponent's 2 + 2 empty
PARITY_WEIGHT = 30      # a future threat on a row that favours its owner

# A result that is certain within the next two moves. It is far above any
# positional score, but below minimax.WIN_SCORE (a win actually on the board).
FORCED_WIN = 100_000

# The 69 groups of 4 cells, built once because they never change.
WINDOWS = tuple(
    tuple((r + i * dr, c + i * dc) for i in range(4))
    for r in range(ROWS)
    for c in range(COLS)
    for dr, dc in ((0, 1), (1, 0), (1, 1), (-1, 1))
    if 0 <= r + 3 * dr < ROWS and 0 <= c + 3 * dc < COLS
)


def opponent(piece):
    return PLAYER_2 if piece == PLAYER_1 else PLAYER_1
def player_to_move(board):
    """Equal disc counts mean it is the first player's turn."""
    first = sum(row.count(FIRST_PLAYER) for row in board)
    second = sum(row.count(opponent(FIRST_PLAYER)) for row in board)
    return FIRST_PLAYER if first == second else opponent(FIRST_PLAYER)


def is_playable(board, cell):
    """True if a disc dropped now would land in this empty cell."""
    row, col = cell
    return row == 0 or board[row - 1][col] != EMPTY


def score_window(window, piece):
    """Score one list of 4 cell values from piece's point of view."""
    mine = window.count(piece)
    theirs = window.count(opponent(piece))
    empty = window.count(EMPTY)

    if mine == 3 and empty == 1:
        return THREE_WEIGHT
    if mine == 2 and empty == 2:
        return TWO_WEIGHT
    if theirs == 3 and empty == 1:
        return -OPP_THREE_WEIGHT
    if theirs == 2 and empty == 2:
        return -OPP_TWO_WEIGHT
    return 0


def find_threats(board):
    """For each player, the empty cells that would complete four in a row."""
    threats = {PLAYER_1: set(), PLAYER_2: set()}

    for window in WINDOWS:
        values = [board[r][c] for r, c in window]
        if values.count(EMPTY) != 1:
            continue
        for piece in threats:
            if values.count(piece) == 3:
                threats[piece].add(window[values.index(EMPTY)])

    return threats


def forced_winner(board, threats):
    """Return the player who is certain to win soon, or None.

    1. The player to move has a playable threat: they win now.
    2. Otherwise, the other player has two playable threats: only one can
       be blocked.
    3. Or they have one playable threat with another directly above it:
       blocking the first one gives them the second.
    """
    mover = player_to_move(board)
    other = opponent(mover)

    if any(is_playable(board, cell) for cell in threats[mover]):
        return mover

    playable = [cell for cell in threats[other] if is_playable(board, cell)]

    if len(playable) >= 2:
        return other

    if playable:
        row, col = playable[0]
        if (row + 1, col) in threats[other]:
            return other

    return None


def parity_score(board, threats, ai_piece):
    """Reward threats that cannot be filled yet but sit on a "good" row.

    Counting rows from 1 at the bottom, late in the game the first player
    tends to benefit from threats on rows 1, 3, 5 and the second player
    from rows 2, 4, 6. This is a heuristic, not a guarantee.
    """
    score = 0

    for piece, cells in threats.items():
        # index 0 is row 1, so the first player wants even indexes
        good_index = 0 if piece == FIRST_PLAYER else 1
        for cell in cells:
            if cell[0] % 2 == good_index and not is_playable(board, cell):
                score += PARITY_WEIGHT if piece == ai_piece else -PARITY_WEIGHT

    return score


def evaluate(board, ai_piece):
    """Estimate how good a non-finished board is for ai_piece."""
    threats = find_threats(board)

    winner = forced_winner(board, threats)
    if winner is not None:
        return FORCED_WIN if winner == ai_piece else -FORCED_WIN

    center = [board[r][COLS // 2] for r in range(ROWS)]
    score = CENTER_WEIGHT * (
        center.count(ai_piece) - center.count(opponent(ai_piece))
    )

    score += sum(
        score_window([board[r][c] for r, c in window], ai_piece)
        for window in WINDOWS
    )

    return score + parity_score(board, threats, ai_piece)
