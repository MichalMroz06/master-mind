"""Main window of the Master mind game (Tkinter)."""
import tkinter as tk
from tkinter import messagebox, ttk

from gui.game_state import GameState

PALETTE = [
    "#e74c3c", "#2ecc71", "#3498db", "#f1c40f",
    "#9b59b6", "#e67e22", "#1abc9c", "#ecf0f1",
]
STATUS_COLORS = {
    "green": "#2ecc71",
    "yellow": "#f1c40f",
    "red": "#e74c3c",
}
EMPTY_COLOR = "#2c3e50"
BACKGROUND = "#1b2631"
OUTLINE_COLOR = "#566573"
ACTIVE_OUTLINE_COLOR = "#f4d03f"


class MasterMindApp(tk.Tk):
    SLOT_SIZE = 40
    PADDING = 10
    INDICATOR_SIZE = 12
    INDICATOR_GAP = 4
    ROW_SPACING = 22  # extra vertical space below each row for mini indicators

    def __init__(self) -> None:
        super().__init__()
        self.title("Master mind")
        self.configure(bg=BACKGROUND)
        self.resizable(False, False)

        self.game = GameState()
        if self.game.code_length > len(PALETTE):
            raise ValueError("Code length is bigger than the number of available colors")

        self.current_guess: list[int] = []
        self.slot_ids: dict[tuple[int, int], int] = {}
        self.indicator_ids: dict[tuple[int, int], int] = {}
        self.status_var = tk.StringVar()

        self._build_board()
        self._build_palette()
        self._build_controls()
        self._bind_keys()
        self._start_round()

    # ---------- layout ----------

    def _row_stride(self) -> int:
        return self.SLOT_SIZE + self.ROW_SPACING

    def _build_board(self) -> None:
        n = self.game.code_length
        width = self.PADDING * 2 + n * self.SLOT_SIZE + (n - 1) * self.PADDING
        # +1 row at top for secret code (-1), plus max_attempts rows below
        total_rows = self.game.max_attempts + 1
        height = self.PADDING * 2 + total_rows * self._row_stride()
        self.canvas = tk.Canvas(self, width=width, height=height, bg=BACKGROUND, highlightthickness=0)
        self.canvas.pack(padx=10, pady=(10, 0))

    def _build_palette(self) -> None:
        frame = tk.Frame(self, bg=BACKGROUND)
        frame.pack(pady=10)
        for index in range(self.game.code_length):
            swatch = tk.Canvas(frame, width=40, height=40, bg=BACKGROUND, highlightthickness=0, cursor="hand2")
            swatch.create_oval(2, 2, 38, 38, fill=PALETTE[index], outline=OUTLINE_COLOR, width=2)
            swatch.create_text(20, 20, text=str(index + 1), fill="#17202a", font=("Helvetica", 12, "bold"))
            swatch.bind("<Button-1>", lambda _event, i=index: self._on_color(i))
            swatch.pack(side="left", padx=4)

    def _build_controls(self) -> None:
        tk.Label(self, textvariable=self.status_var, bg=BACKGROUND, fg="white").pack()
        buttons = tk.Frame(self, bg=BACKGROUND)
        buttons.pack(pady=10)
        ttk.Button(buttons, text="Undo", command=self._on_undo).pack(side="left", padx=4)
        ttk.Button(buttons, text="Check", command=self._on_submit).pack(side="left", padx=4)
        ttk.Button(buttons, text="New game", command=self._start_round).pack(side="left", padx=4)

    def _bind_keys(self) -> None:
        self.bind("<Return>", lambda _event: self._on_submit())
        self.bind("<BackSpace>", lambda _event: self._on_undo())
        for index in range(self.game.code_length):
            self.bind(f"<Key-{index + 1}>", lambda _event, i=index: self._on_color(i))

    # ---------- geometry helpers ----------

    def _slot_xy(self, row: int, col: int) -> tuple[int, int]:
        """Row -1 is the hidden secret code at the top of the board."""
        x = self.PADDING + col * (self.SLOT_SIZE + self.PADDING)
        y = self.PADDING + (row + 1) * self._row_stride()
        return x, y

    def _indicator_xy(self, row: int, col: int) -> tuple[int, int]:
        """Small circle centered directly beneath slot (row, col)."""
        slot_x, slot_y = self._slot_xy(row, col)
        x = slot_x + (self.SLOT_SIZE - self.INDICATOR_SIZE) / 2
        y = slot_y + self.SLOT_SIZE + self.INDICATOR_GAP
        return x, y

    # ---------- drawing ----------

    def _draw_board(self) -> None:
        self.canvas.delete("all")
        self.slot_ids.clear()
        self.indicator_ids.clear()
        size = self.SLOT_SIZE
        ind_size = self.INDICATOR_SIZE

        for row in range(-1, self.game.max_attempts):
            for col in range(self.game.code_length):
                x, y = self._slot_xy(row, col)
                self.slot_ids[(row, col)] = self.canvas.create_oval(
                    x, y, x + size, y + size, fill=EMPTY_COLOR, outline=OUTLINE_COLOR, width=2
                )
                if row == -1:
                    self.canvas.create_text(
                        x + size / 2, y + size / 2, text="?", fill="#aeb6bf",
                        font=("Helvetica", 16, "bold"), tags="secret_mark",
                    )
                else:
                    ix, iy = self._indicator_xy(row, col)
                    self.indicator_ids[(row, col)] = self.canvas.create_oval(
                        ix, iy, ix + ind_size, iy + ind_size, fill=EMPTY_COLOR, outline=OUTLINE_COLOR, width=1
                    )

    def _paint_row(self, row: int, values: list[int] | tuple[int, ...], active: bool) -> None:
        outline = ACTIVE_OUTLINE_COLOR if active else OUTLINE_COLOR
        for col in range(self.game.code_length):
            fill = PALETTE[values[col]] if col < len(values) else EMPTY_COLOR
            self.canvas.itemconfig(self.slot_ids[(row, col)], fill=fill, outline=outline)

    def _paint_indicators(self, row: int, statuses: tuple[str, ...]) -> None:
        for col, status in enumerate(statuses):
            color = STATUS_COLORS.get(status, EMPTY_COLOR)
            self.canvas.itemconfig(self.indicator_ids[(row, col)], fill=color, outline=OUTLINE_COLOR)

    def _refresh_current_row(self) -> None:
        row = len(self.game.history)
        if row < self.game.max_attempts:
            self._paint_row(row, self.current_guess, active=True)

    def _update_status(self, message: str | None = None) -> None:
        self.status_var.set(message or f"Attempts left: {self.game.attempts_left}")

    # ---------- actions ----------

    def _start_round(self) -> None:
        self.game.reset()
        self.current_guess = []
        self._draw_board()
        self._refresh_current_row()
        self._update_status()

    def _on_color(self, color_index: int) -> None:
        if self.game.is_over or len(self.current_guess) >= self.game.code_length:
            return
        self.current_guess.append(color_index)
        self._refresh_current_row()

    def _on_undo(self) -> None:
        if self.game.is_over or not self.current_guess:
            return
        self.current_guess.pop()
        self._refresh_current_row()

    def _on_submit(self) -> None:
        if self.game.is_over:
            return
        if len(self.current_guess) < self.game.code_length:
            self._update_status("Fill all slots first")
            return

        row = len(self.game.history)
        statuses = self.game.submit_guess(self.current_guess)
        self._paint_row(row, self.current_guess, active=False)
        self._paint_indicators(row, statuses)
        self.current_guess = []

        if self.game.is_over:
            self._finish()
        else:
            self._refresh_current_row()
            self._update_status()

    def _finish(self) -> None:
        self.canvas.delete("secret_mark")
        self._paint_row(-1, self.game.secret_code, active=False)
        if self.game.is_won:
            message = f"You won in {len(self.game.history)} attempts!"
        else:
            message = "You lost. The secret code is revealed at the top."
        self._update_status(message)
        messagebox.showinfo("Master mind", message)