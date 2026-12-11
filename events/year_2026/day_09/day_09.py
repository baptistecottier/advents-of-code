"""
Event: Year 2026
Day 9: Peaceful Parlor
"""

from collections import deque
from collections.abc import Iterator
from itertools import product


def preprocessing(puzzle_input: str) -> list[list[str]]:
    """
    Turn the puzzle text into a mutable grid of characters, one list per row.
    """
    return [list(line) for line in puzzle_input.splitlines()]


def solver(grid: list[list[str]]) -> Iterator[int]:
    """
    Propagate deductions with a work queue: start with every empty '.' cell; when a
    cell admits a single pipe shape given its neighbours, fill it in and queue its
    still-empty neighbours, whose candidates may have changed. Stop when the queue
    is empty. Yield the weighted score of the completed grid (part 1).
    """
    w = len(grid[0])
    h = len(grid)
    queue = deque((x, y) for x, y in product(range(w), range(h)) if grid[y][x] == '.')
    while queue:
        x, y = queue.popleft()
        if grid[y][x] != '.':
            continue
        candidates = get_candidates(x, y, grid, w, h)
        if len(candidates) != 1:
            continue
        grid[y][x] = candidates.pop()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and grid[ny][nx] == '.':
                queue.append((nx, ny))
    yield time(grid)


def time(grid: list[list[str]]) -> int:
    """
    Sum, over every pipe cell, the weight of its shape (|: 2, -: 3, F: 5, 7: 7,
    L: 11, J: 13) times 1 + y + 1000 * x; '#' and '.' cells count for nothing.
    """
    total_time = 0
    base_times = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
    for y, line in enumerate(grid):
        for x, c in enumerate(line):
            if c in '#.':
                continue
            total_time += base_times[c] * (1 + y + 1000 * x)
    return total_time


def get_candidates(x: int, y: int, grid: list[list[str]], w: int, h: int) -> set[str]:
    """
    Return the pipe shapes possible at (x, y). If two neighbouring pipes point into
    the cell, return the single shape joining them. Otherwise drop from the six
    shapes every one with an end facing the grid edge or a neighbour that cannot
    connect back (an empty '.' neighbour can still connect).
    """
    found: set[str] = set()

    from_above = y > 0 and grid[y - 1][x] in "7|F"
    from_below = y < h - 1 and grid[y + 1][x] in "J|L"
    from_left = x > 0 and grid[y][x - 1] in "F-L"
    from_right = x < w - 1 and grid[y][x + 1] in "-J7"

    if from_above and from_left:
        found = {'J'}
    if from_above and from_right:
        found = {'L'}
    if from_below and from_left:
        found = {'7'}
    if from_below and from_right:
        found = {'F'}
    if from_left and from_right:
        found = {'-'}
    if from_above and from_below:
        found = {'|'}
    if found:
        return found

    candidates: set[str] = {'J', 'L', '7', 'F', '|', '-'}
    if x == 0 or grid[y][x - 1] not in "L-F.":
        candidates.difference_update({'-', 'J', '7'})

    if x == w - 1 or grid[y][x + 1] not in "7J-.":
        candidates.difference_update({'-', 'F', 'L'})

    if y == 0 or grid[y - 1][x] not in "7|F.":
        candidates.difference_update({'J', '|', 'L'})

    if y == h - 1 or grid[y + 1][x] not in "J|L.":
        candidates.difference_update({'7', '|', 'F'})

    return candidates
