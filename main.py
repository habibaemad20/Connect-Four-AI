"""Main entry point.

    python main.py          graphical interface
    python main.py --cli    command line interface
"""

import sys


def main():
    if "--cli" in sys.argv[1:]:
        import cli
        cli.main()
        return

    # imported here so the CLI still works on a computer without Tkinter
    try:
        import tkinter as tk
        from gui import Connect4GUI
        window = tk.Tk()
    except Exception as error:          # no Tkinter, or no display
        print("Could not start the GUI:", error)
        print("Run the command line version instead: python main.py --cli")
        sys.exit(1)

    Connect4GUI(window)
    window.mainloop()


if __name__ == "__main__":
    main()
