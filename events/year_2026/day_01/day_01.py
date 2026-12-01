"""
Event: Year 2026
Day 1: Dusty Shed
"""


def preprocessing(puzzle_input: str) -> list[int]:
    """
    Parse puzzle input into a list of integers, one per line.
    """
    return list(map(int, puzzle_input.splitlines()))


def solver(containers_ids: list[int]):
    """
    Yield the product of the three least frequent values, then of the three most frequent.
    """
    sorted_ids = sorted(set(containers_ids), key=containers_ids.count)
    for start in (-3, 0):
        yield sorted_ids[start] * sorted_ids[start + 1] * sorted_ids[start + 2]
