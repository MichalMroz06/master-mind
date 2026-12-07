"""Game state for the Master mind GUI.

Uses the core mechanics from `field_mechanics.py` (repository root).
Colors are represented by integers in range [0, code_length), because
`field_validation` accepts only values smaller than the code length.
"""
import random
from collections import Counter

from field_mechanics import field_validation

CODE_LENGTH = 5
MAX_ATTEMPTS = 10


class GameState:
    def __init__(self, code_length: int = CODE_LENGTH, max_attempts: int = MAX_ATTEMPTS):
        self.code_length = code_length
        self.max_attempts = max_attempts
        self.secret_code: list[int] = []
        self.history: list[tuple[tuple[int, ...], int, int]] = []
        self.reset()

    def reset(self) -> None:
        self.secret_code = [random.randrange(self.code_length) for _ in range(self.code_length)]
        self.history = []

    def evaluate(self, guess: list[int]) -> tuple[int, int]:
        """Return (black, white) pegs: right color on right / wrong position."""
        exact = [field_validation(i, color, self.secret_code) for i, color in enumerate(guess)]
        black = sum(exact)

        # Count-aware matching, so duplicated colors are not counted twice.
        secret_left = Counter(c for c, hit in zip(self.secret_code, exact) if not hit)
        guess_left = Counter(c for c, hit in zip(guess, exact) if not hit)
        white = sum(min(count, secret_left[color]) for color, count in guess_left.items())
        return black, white

    def submit_guess(self, guess: list[int]) -> tuple[int, int]:
        black, white = self.evaluate(guess)
        self.history.append((tuple(guess), black, white))
        return black, white

    @property
    def is_won(self) -> bool:
        return bool(self.history) and self.history[-1][1] == self.code_length

    @property
    def is_lost(self) -> bool:
        return not self.is_won and len(self.history) >= self.max_attempts

    @property
    def is_over(self) -> bool:
        return self.is_won or self.is_lost

    @property
    def attempts_left(self) -> int:
        return self.max_attempts - len(self.history)
