"""Graphical interface (Person 5). Run:  python gui.py"""
import tkinter as tk

from game import ConnectFour, RED, YELLOW, DRAW, EMPTY
from ai import choose_move, LEVELS

CELL = 72
BG, PANEL, BOARD, HOLE, TEXT = "#2a1457", "#452683", "#3b5bfd", "#1a0b38", "#f4f6ff"
COLORS = {RED: "#ff4d5a", YELLOW: "#ffd23f", EMPTY: HOLE}
EDGE, GLOW = "#2a43c4", "#6c85ff"
MUTED = "#c3b1ee"
SIDE = "#1c0c40"
SHADES = {COLORS[RED]: ("#c62b3c", "#ff9aa2"), COLORS[YELLOW]: ("#d69e0b", "#fff0a8")}
NAMES = {RED: "Red", YELLOW: "Yellow"}
MODES = ["Human vs Human", "Human vs AI", "AI vs AI"]


def rounded(canvas, x1, y1, x2, y2, r, color, outline="", width=0):
    points = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2,
              x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
    canvas.create_polygon(points, smooth=True, fill=color, outline=outline, width=width)


PINK = ("#ff5fa2", "#ff8a3d")       # gradient: selected / main buttons
VIOLET = ("#7b54d6", "#5a37ab")     # gradient: other buttons
LIGHT = ("#9d7bf0", "#7450cc")      # gradient: mouse over


def gradient_pill(canvas, width, top, height, colors):
    """A capsule filled line by line, fading from colors[0] to colors[1]."""
    a, b = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in colors]
    r = height / 2
    for y in range(height):
        inset = r - (r * r - (r - y - 0.5) ** 2) ** 0.5
        mix = [round(p + (q - p) * y / height) for p, q in zip(a, b)]
        canvas.create_line(2 + inset, top + y, width - 2 - inset, top + y,
                           fill="#%02x%02x%02x" % tuple(mix))


class Pill(tk.Canvas):
    """Rounded button that looks the same on Windows and Mac."""
    def __init__(self, parent, text, command, width=120, color=VIOLET):
        super().__init__(parent, width=width, height=46, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2")
        self.text, self.w, self.color = text, width, color
        self.command, self.hover, self.down = command, False, False
        self.paint()
        self.bind("<Enter>", lambda e: self.set_state(hover=True))
        self.bind("<Leave>", lambda e: self.set_state(hover=False, down=False))
        self.bind("<ButtonPress-1>", lambda e: self.set_state(down=True))
        self.bind("<ButtonRelease-1>", self.release)

    def set_state(self, **changes):
        self.__dict__.update(changes)
        self.paint()

    def release(self, event):
        clicked = self.down
        self.set_state(down=False)
        if clicked:
            self.command()          # last line: it may destroy this button

    def paint(self):
        self.delete("all")
        y = 4 if self.down else 0
        colors = self.color if not self.hover or self.color == PINK else LIGHT
        gradient_pill(self, self.w, 5, 40, ("#150833", "#150833"))   # shadow
        gradient_pill(self, self.w, 1 + y, 40, colors)
        self.create_text(self.w / 2, 21 + y, text=self.text, fill="white",
                         font=("Segoe UI", 11, "bold"))

    def select(self, on):
        self.color = PINK if on else VIOLET
        self.paint()


class Connect4GUI:
    def __init__(self, root):
        self.root = root
        self.game = ConnectFour()          # try ConnectFour(7, 8) for a bigger board
        self.job = None                    # pending animation or AI move
        root.title("Connect Four")
        root.configure(bg=BG)
        root.resizable(False, False)
        root.bind("<Key>", self.on_key)
        self.show_menu()

    # ---------- screens ----------
    def clear(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        for widget in self.root.winfo_children():
            widget.destroy()
        self.canvas = None

    def choice(self, parent, label, variable, options):
        frame = tk.Frame(parent, bg=BG)
        frame.pack()
        tk.Label(frame, text=label, bg=BG, fg=MUTED, font=("Segoe UI", 11)).pack(pady=(10, 4))
        row = tk.Frame(frame, bg=BG)
        row.pack()
        pills = {}

        def pick(value):
            variable.set(value)
            for name, pill in pills.items():
                pill.select(name == value)

        for option in options:
            width = 154 if len(option) > 8 else 96
            pills[option] = Pill(row, option, lambda v=option: pick(v), width)
            pills[option].pack(side="left", padx=4)
        pick(variable.get())
        return frame

    def show_menu(self):
        self.clear()
        for variable in (getattr(self, "mode", None), getattr(self, "human", None)):
            if variable:
                for modes, name in variable.trace_info():
                    variable.trace_remove(modes, name)
        if not hasattr(self, "mode"):
            self.mode = tk.StringVar(value=MODES[1])
            self.red_level = tk.StringVar(value="Medium")
            self.yellow_level = tk.StringVar(value="Medium")
            self.human = tk.StringVar(value="Red")
        side = tk.Frame(self.root, bg=SIDE, padx=16, pady=24)
        side.pack(side="left", fill="y")
        menu = tk.Frame(self.root, bg=BG, padx=40, pady=30)
        menu.pack(side="left")
        tk.Label(side, text="Connect Four", bg=SIDE, fg=TEXT,
                 font=("Segoe UI", 20, "bold")).pack()
        hero = tk.Canvas(side, width=220, height=136, bg=SIDE, highlightthickness=0)
        hero.pack(pady=18)
        tk.Label(side, text="Get four discs in a row:\nacross, down or diagonal.\n\n"
                 "Click a column or press 1-7.", bg=SIDE, fg=MUTED,
                 font=("Segoe UI", 10)).pack()
        Pill(side, "Exit", self.root.destroy, 200).pack(side="bottom")
        rounded(hero, 4, 4, 216, 132, 20, BOARD)
        pattern = ["....R..", "...RY..", ".YRYY..", "YRYRRY."]
        for r, line in enumerate(pattern):
            for c, mark in enumerate(line):
                color = COLORS.get(mark, HOLE)
                hero.create_oval(12 + c * 29, 12 + r * 29, 36 + c * 29, 36 + r * 29,
                                 fill=color, width=0)
        self.choice(menu, "Game mode", self.mode, MODES)
        options = tk.Frame(menu, bg=BG, width=360, height=170)
        options.pack()
        options.pack_propagate(False)       # keeps the window size steady
        human = self.choice(options, "You play (Red starts)", self.human, ["Red", "Yellow"])
        red = self.choice(options, "Red AI level", self.red_level, list(LEVELS))
        yellow = self.choice(options, "Yellow AI level", self.yellow_level, list(LEVELS))

        def refresh(*_):
            for frame in (human, red, yellow):
                frame.pack_forget()
            mode = self.mode.get()
            if mode == "Human vs AI":
                human.pack()
                (yellow if self.human.get() == "Red" else red).pack()
            elif mode == "AI vs AI":
                red.pack()
                yellow.pack()

        for variable in (self.mode, self.human):
            if variable.trace_info():
                variable.trace_remove("write", variable.trace_info()[0][1])
            variable.trace_add("write", refresh)
        refresh()

        def new_match():
            self.score = {RED: 0, YELLOW: 0, DRAW: 0}
            self.start()

        Pill(menu, "\u25b6  Start game", new_match, 220, PINK).pack(pady=(8, 0))

    def start(self):
        self.clear()
        self.state = self.game.initial_state()
        self.busy, self.hover, self.over = False, None, False
        side = tk.Frame(self.root, bg=SIDE, padx=16, pady=18)
        side.pack(side="left", fill="y")
        main = tk.Frame(self.root, bg=BG, padx=20, pady=8)
        main.pack(side="left")
        tk.Label(side, text="Connect Four", bg=SIDE, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack()
        tk.Label(side, text=self.mode.get(), bg=SIDE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(pady=(0, 14))
        self.cards = tk.Canvas(side, width=210, height=196, bg=SIDE, highlightthickness=0)
        self.cards.pack()
        self.status = tk.Label(side, bg=SIDE, fg=TEXT, font=("Segoe UI", 13, "bold"),
                               wraplength=200, height=3)
        self.status.pack(pady=6)
        Pill(side, "Main menu", self.show_menu, 210).pack(side="bottom", pady=3)
        Pill(side, "\u21bb  Restart", self.start, 210, PINK).pack(side="bottom", pady=3)
        self.canvas = tk.Canvas(main, width=self.game.cols * CELL, bg=BG,
                                height=(self.game.rows + 1) * CELL, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", lambda e: self.human_move(e.x // CELL))
        self.canvas.bind("<Motion>", self.on_hover)
        self.next_turn()

    def show_score(self):
        """One card per player; the player to move gets a coloured border."""
        cards = self.cards
        cards.delete("all")
        turn = None if self.over else self.game.current_player(self.state)
        for player, y in ((RED, 3), (YELLOW, 87)):
            rounded(cards, 3, y, 207, y + 74, 20, PANEL,
                    COLORS[player] if player == turn else "", 3)
            cards.create_oval(16, y + 19, 52, y + 55, fill=COLORS[player], width=0)
            who = "Computer" if self.is_ai(player) else "Player"
            if self.is_ai(player):
                level = self.red_level if player == RED else self.yellow_level
                who += f" ({level.get()})"
            cards.create_text(64, y + 26, text=NAMES[player], anchor="w", fill=TEXT,
                              font=("Segoe UI", 13, "bold"))
            cards.create_text(64, y + 49, text=who, anchor="w", fill=MUTED,
                              font=("Segoe UI", 9))
            cards.create_text(186, y + 37, text=self.score[player], fill=TEXT,
                              font=("Segoe UI", 20, "bold"))
        cards.create_text(105, 180, text=f"Draws {self.score[DRAW]}", fill=MUTED,
                          font=("Segoe UI", 11))

    # ---------- turns ----------
    def is_ai(self, player):
        mode = self.mode.get()
        if mode == "AI vs AI":
            return True
        return mode == "Human vs AI" and NAMES[player] != self.human.get()

    def next_turn(self):
        self.job, self.busy = None, False
        self.show_score()
        self.draw()
        result = self.game.check_terminal(self.state)
        if result:
            self.over = True
            self.score[result] += 1
            self.show_score()
            self.status.config(text="Draw" if result == DRAW else f"{NAMES[result]} wins!",
                               fg=TEXT if result == DRAW else COLORS[result])
            self.draw()
            return
        player = self.game.current_player(self.state)
        note = " (AI is thinking)" if self.is_ai(player) else "'s turn"
        self.status.config(text=NAMES[player] + note, fg=COLORS[player])
        if self.is_ai(player):
            self.busy = True
            self.job = self.root.after(400, self.ai_move)

    def ai_move(self):
        level = self.red_level if self.game.current_player(self.state) == RED else self.yellow_level
        self.animate(choose_move(self.game, self.state, LEVELS[level.get()]))

    def human_move(self, col):
        if self.busy or self.over:
            return
        if col not in self.game.available_actions(self.state):
            self.status.config(text="That column is full. Pick another one.", fg=TEXT)
            return
        self.animate(col)

    def animate(self, col):
        self.busy = True
        player = self.game.current_player(self.state)
        target = self.game.landing_row(self.state, col) + 1
        self.draw()

        def fall(y):
            self.canvas.delete("falling")
            if y >= target:
                self.state = self.game.take_action(self.state, col)
                self.next_turn()
                return
            self.disc(col, y, COLORS[player], "falling")
            self.job = self.root.after(16, fall, y + 0.35)

        fall(0)

    # ---------- input and drawing ----------
    def on_key(self, event):
        if self.canvas and event.char.isdigit() and 1 <= int(event.char) <= self.game.cols:
            self.human_move(int(event.char) - 1)

    def on_hover(self, event):
        col = min(max(event.x // CELL, 0), self.game.cols - 1)
        if col != self.hover:
            self.hover = col
            if not self.busy:
                self.draw()

    def disc(self, col, row, color, tag="", outline=""):
        x, y = col * CELL + 8, row * CELL + 8
        size = CELL - 16
        oval = self.canvas.create_oval
        if color == HOLE:
            oval(x - 3, y - 3, x + size + 3, y + size + 3, fill=EDGE, width=0, tags=tag)
            oval(x, y, x + size, y + size, fill=HOLE, width=0, tags=tag)
            return
        shade, shine = SHADES[color]
        oval(x, y, x + size, y + size, fill=shade, width=0, tags=tag)
        oval(x + 3, y + 2, x + size - 3, y + size - 6, fill=color, width=0, tags=tag)
        oval(x + 13, y + 13, x + size - 13, y + size - 15, outline=shade, width=2, tags=tag)
        oval(x + 14, y + 8, x + 28, y + 16, fill=shine, width=0, tags=tag)
        if outline:
            oval(x - 3, y - 3, x + size + 3, y + size + 3, outline=outline, width=5, tags=tag)

    def draw(self):
        self.canvas.delete("all")
        g = self.game
        width, height = g.cols * CELL, (g.rows + 1) * CELL
        rounded(self.canvas, 0, CELL + 6, width, height, 26, EDGE)   # depth under the board
        rounded(self.canvas, 0, CELL, width, height - 6, 26, BOARD)
        player = g.current_player(self.state)
        can_play = (self.hover is not None and not self.busy and not self.over
                    and self.hover in g.available_actions(self.state))
        if can_play:        # light up the column under the mouse
            x = self.hover * CELL
            self.canvas.create_rectangle(x + 2, CELL + 8, x + CELL - 2, height - 8,
                                         fill=GLOW, width=0)
        winners = g.winning_cells(self.state)
        for r in range(g.rows):
            for c in range(g.cols):
                self.disc(c, r + 1, COLORS[self.state[r][c]],
                          outline="white" if (r, c) in winners else "")
        if can_play:
            self.disc(self.hover, 0, COLORS[player])


if __name__ == "__main__":
    window = tk.Tk()
    Connect4GUI(window)
    window.mainloop()
