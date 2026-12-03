"""
Event: Year 2026
Day 3: Foggy Forest
"""


from itertools import combinations


def preprocessing(puzzle_input: str) -> set[tuple[int, int]]:
    """
    Collect the coordinates of every '#' in the grid.
    """
    points: set[tuple[int, int]] = set()
    for y, line in enumerate(puzzle_input.splitlines()):
        for x, c in enumerate(line):
            if c == '#':
                points.add((x, y))
    return points


def solver(points: set[tuple[int, int]]):
    """
    Yield the number of axis-aligned squares, then the number of squares in any orientation.
    """
    squares = 0
    losanges = 0
    for (x1, y1), (x2, y2) in combinations(sorted(points), 2):
        dy = x1 - x2
        dx = y2 - y1
        if dx < 0 or (dx == 0 and dy < 0):
            continue
        pt3 = (x1 + dx, y1 + dy)
        if pt3 not in points:
            continue
        pt4 = (x2 + dx, y2 + dy)
        if pt4 in points:
            losanges += 1
            if x1 == x2:
                squares += 1

    yield squares
    yield losanges
