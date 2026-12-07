"""Entry point of the Master mind game."""
from gui.app import MasterMindApp


def main() -> None:
    app = MasterMindApp()
    app.mainloop()


if __name__ == "__main__":
    main()
