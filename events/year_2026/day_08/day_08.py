"""
Event: Year 2026
Day 8: Word Pass
"""

from collections.abc import Iterator
from math import isqrt


def preprocessing(puzzle_input: str) -> tuple[str, int, int]:
    """
    Pick the seed, the starting position (converted to a 0-based index) and the
    password length from their fixed word positions in the puzzle text.
    """
    words = puzzle_input.split()
    seed = words[1]
    start = int(words[4]) - 1
    length = int(words[7])
    return seed, start, length


def solver(seed: str, start: int, length: int) -> Iterator[str]:
    """
    Yield the password read at the starting position (part 1), then the one read
    100,000,000,000,000 characters further (part 2).
    """
    yield generate_password(seed, start, length)
    yield generate_password(seed, start + 100_000_000_000_000, length)


def generate_password(seed: str, start: int, length: int) -> str:
    """
    Concatenate the `length` characters found from index `start` onwards.
    """
    return ''.join(string_char_at_pos(seed, start + k) for k in range(length))


def string_char_at_pos(seed: str, pos: int) -> str:
    """
    Return the character at index pos without building the string: past the seed,
    locate pos in blocks of growing size (1, 2, 3, ...) and jump to the earlier
    index it copies, until that index falls inside the seed.
    """
    seed_len = len(seed)
    while pos >= seed_len:
        block = (-1 + isqrt(1 + 8 * (pos - seed_len))) // 2
        offset = pos - seed_len - (block + 1) * block // 2
        pos = 2 * block - offset
    return seed[pos]
