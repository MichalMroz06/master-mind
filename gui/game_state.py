from core.random_number import generate_random_numbers
from mechanics.field_mechanics import field_validation, is_in_array

CODE_LENGTH = 5
MAX_ATTEMPTS = 6

HistoryEntry = tuple[tuple[int, ...], tuple[str, ...], int]


class GameState:
    def __init__(self, code_length: int = CODE_LENGTH, max_attempts: int = MAX_ATTEMPTS):
        self.code_length = code_length
        self.max_attempts = max_attempts
        self.secret_code: list[int] = []
        self.history: list[HistoryEntry] = []
        self.reset()

    def reset(self) -> None:
        self.secret_code = generate_random_numbers(
            self.code_length,
            max_value=self.code_length - 1,
        )
        self.history = []

    def evaluate_slots(self, guess: list[int] | tuple[int, ...]) -> tuple[str, ...]:
        """Return per-slot status ('green', 'yellow', 'red') using field_mechanics."""
        statuses: list[str] = []
        for field_id, user_choice in enumerate(guess):
            if field_validation(field_id, user_choice, self.secret_code):
                statuses.append("green")
            elif is_in_array(user_choice, self.secret_code):
                statuses.append("yellow")
            else:
                statuses.append("red")
        return tuple(statuses)

    def submit_guess(self, guess: list[int] | tuple[int, ...]) -> tuple[str, ...]:
        statuses = self.evaluate_slots(guess)
        exact_matches = sum(1 for status in statuses if status == "green")
        self.history.append((tuple(guess), statuses, exact_matches))
        return statuses

    @property
    def is_won(self) -> bool:
        return bool(self.history) and self.history[-1][2] == self.code_length

    @property
    def is_lost(self) -> bool:
        return not self.is_won and len(self.history) >= self.max_attempts

    @property
    def is_over(self) -> bool:
        return self.is_won or self.is_lost

    @property
    def attempts_left(self) -> int:
        return self.max_attempts - len(self.history)