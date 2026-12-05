"""
Event: Year 2026
Day 5: Rhythmic Factory
"""

from collections import defaultdict, deque
from collections.abc import Callable, Iterator


def preprocessing(puzzle_input: str) -> list[Callable[[int], int]]:
    """
    Turn each button of the puzzle input into a function.
    """
    buttons: list[Callable[[int], int]] = []
    for button in puzzle_input.split():
        if 'b' in button:
            buttons.append(lambda x: x // 10)
        elif 'o' in button:
            buttons.append(lambda x: int(oct(x)[2:]))
        elif '*' in button:
            buttons.append(lambda x, n=int(button[2]): x * n)
        elif '/' in button:
            buttons.append(lambda x, n=int(button[2]): x // n)
        elif '-' in button:
            buttons.append(lambda x, a=button[1], b=button[4]: int(str(x).replace(a, b)))
        else:
            buttons.append(lambda x, n=int(button[1]): 10 * x + n)
    return buttons


def solver(buttons: list[Callable[[int], int]]) -> Iterator[int]:
    """
    Explore, breadth-first from 0, every value reachable by pressing buttons
    (capped at 9,999), recording each value at the press count where it is
    first reached.
    Part 1 sums the values first reached in 1 to 3 presses.
    Part 2 sums every reachable value.
    """
    presses: defaultdict[int, set[int]] = defaultdict(set)
    queue = deque([(0, 0)])
    seen = {0}
    presses[0].add(0)
    while queue:
        x, p = queue.popleft()
        for button in buttons:
            y = button(x)
            if y in seen or y > 9_999:
                continue
            queue.append((y, p + 1))
            seen.add(y)
            presses[p + 1].add(y)
    yield sum(sum(presses[p]) for p in (1, 2, 3))
    yield sum(sum(p) for p in presses.values())
