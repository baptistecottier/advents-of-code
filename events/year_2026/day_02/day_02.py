"""
Event: Year 2026
Day 2: Fulminating Farmland
"""


def preprocessing(puzzle_input: str) -> list[str]:
    """
    Split the puzzle input into a list of characters.
    """
    return list(puzzle_input)


def solver(program: list[str]):
    """
    Yield the position reached when walking the pattern in the given order, then in the sorted one.
    """
    pattern = "roygbv" * len(program)
    for prog in (program, sorted(program, key="rvbgyo".index)):
        idx = 0
        while prog:
            idx = pattern.index(prog.pop(0), idx + 1)
        yield idx
