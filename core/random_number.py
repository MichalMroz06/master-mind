import random


def generate_random_numbers(how_many: int) -> list[int]:
    numbers = []
    for _ in range(how_many):
        numbers.append(random.randint(0, 9))
    return numbers


if __name__ == "__main__":
    print(generate_random_numbers(5))
