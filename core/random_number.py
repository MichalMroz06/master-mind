import random


def generate_random_numbers(how_many: int, max_value: int = 9) -> list[int]:
    if max_value < 0:
        raise ValueError("max_value must be non-negative")
    return [random.randint(0, max_value) for _ in range(how_many)]


if __name__ == "__main__":
    print(generate_random_numbers(5, max_value=4))