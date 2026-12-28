"""Integration tests: controller, CLI, bridge files and GUI.
Run with: python -m unittest -v test_integration
The GUI tests are skipped if Tkinter or a display is not available.
"""

import builtins
import contextlib
import io
import unittest
from unittest import mock

import ai
import cli
from controller import GameController
from game import ConnectFour, RED, YELLOW

try:
    import tkinter as tk
    import gui
    tk.Tk().destroy()
    HAS_GUI = True
except Exception:
    HAS_GUI = False


def run_cli(answers):
    out = io.StringIO()
    with mock.patch.object(builtins, "input", side_effect=answers), \
            mock.patch("time.sleep"), contextlib.redirect_stdout(out):
        cli.main()
    return out.getvalue()


class CliTests(unittest.TestCase):

    def test_human_vs_human(self):
        out = run_cli(["1", "0", "0", "1", "1", "2", "2", "3", "q"])
        self.assertIn("wins!", out)

    def test_human_vs_ai(self):
        out = run_cli(["2", "2", "n", "q"])
        self.assertIn("played column", out)

    def test_ai_vs_ai(self):
        out = run_cli(["3", "1", "2", "q"])
        self.assertTrue("wins!" in out or "Draw!" in out)


class BridgeTests(unittest.TestCase):

    def test_adapter_follows_controller(self):
        game, control = ConnectFour(), GameController()
        state = game.initial_state()
        for col in (0, 0, 1, 1, 2, 2, 3):
            state = game.take_action(state, col)
            control.play(col)
        self.assertEqual(game.check_terminal(state), RED)
        self.assertEqual(control.winner, 1)
        self.assertEqual(len(game.winning_cells(state)), 4)

    def test_adapter_ai_returns_legal_move(self):
        game = ConnectFour()
        state = game.take_action(game.initial_state(), 3)
        self.assertEqual(game.current_player(state), YELLOW)
        for level in ai.LEVELS:
            self.assertIn(ai.choose_move(game, state, level),
                          game.available_actions(state))


@unittest.skipUnless(HAS_GUI, "Tkinter or display not available")
class GuiTests(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.errors = []
        self.root.report_callback_exception = lambda *e: self.errors.append(e)
        self.app = gui.Connect4GUI(self.root)
        self.app.score = {gui.RED: 0, gui.YELLOW: 0, gui.DRAW: 0}

    def tearDown(self):
        self.app.clear()
        self.root.destroy()
        self.assertEqual(self.errors, [])

    def wait_until(self, condition):
        for _ in range(20000):
            self.root.update()
            if condition():
                return
            self.root.after(2)
        self.fail("GUI did not finish")

    def test_human_vs_human(self):
        self.app.mode.set("Human vs Human")
        self.app.start()
        for col in (0, 0, 1, 1, 2, 2, 3):
            self.wait_until(lambda: not self.app.busy)
            self.app.human_move(col)
        self.wait_until(lambda: self.app.over)
        self.assertEqual(self.app.score[gui.RED], 1)

    def test_human_vs_ai(self):
        self.app.mode.set("Human vs AI")
        self.app.start()
        self.app.human_move(3)
        self.wait_until(lambda: not self.app.busy
                        and sum(c != " " for r in self.app.state for c in r) == 2)

    def test_ai_vs_ai(self):
        self.app.mode.set("AI vs AI")
        self.app.start()
        self.wait_until(lambda: self.app.over)

    def test_menu_and_restart(self):
        for _ in range(2):
            self.app.show_menu()
            self.app.mode.set("AI vs AI")
            self.app.start()
            self.app.start()


if __name__ == "__main__":
    unittest.main()
