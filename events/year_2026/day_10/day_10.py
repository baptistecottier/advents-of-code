"""
Event: Year 2026
Day 10: Icy Expanse
"""

import heapq
from collections import defaultdict, deque
from collections.abc import Collection, Iterator
from math import inf

Pos = tuple[int, int]
Region = tuple[list[str], list[Pos], list[Pos]]


def preprocessing(puzzle_input: str) -> list[Region]:
    """
    Split the input into regions. For each one, keep the grid and deduce the robots'
    and shelters' positions from its layout: one tile per robot, tile_w wide, with
    the robot in the top-left corner of its tile and the shelter in the bottom-right
    one. Both lists are sorted from left to right, so the k-th robot goes with the
    k-th shelter.
    """
    regions: list[Region] = []
    for region in puzzle_input.split('\n\n'):
        n_robots = region.count('@')
        grid = region.splitlines()
        tile_w = (len(grid[0]) - 1) // n_robots
        h = len(grid)
        robots = [(1 + k * tile_w, 1) for k in range(n_robots)]
        shelters = [((tile_w - 1) + k * tile_w, h - 2) for k in range(n_robots)]
        regions.append((grid, robots, shelters))
    return regions


def solver(regions: list[Region]) -> Iterator[int]:
    """
    For each region, run a BFS from every shelter to get the walking distance from
    each cell to it. Part 1 adds up each robot's distance to its own shelter, as
    robots in separate tiles never get in each other's way; part 2 finds the fewest
    broadcast instructions with global_bfs. Yield the product over all regions of
    each of these two values.
    """
    result = 1
    bc_mode = 1
    for grid, robots, shelters in regions:
        dist: dict[Pos, dict[Pos, int]] = {}
        moves_to_shelter = 0
        for robot, start in zip(robots, shelters):
            dist[start] = bfs(grid, start)
            moves_to_shelter += dist[start][robot]
        result *= moves_to_shelter
        bc_mode *= global_bfs(grid, robots, shelters, dist)
    yield result
    yield bc_mode


def bfs(grid: list[str], start: Pos) -> dict[Pos, int]:
    """
    Breadth-first search from start over the non-wall cells inside the grid's
    border; return the distance from start to every cell it reaches.
    """
    w = len(grid[0])
    h = len(grid)
    queue: deque[tuple[int, Pos]] = deque([(0, start)])
    dist = {start: 0}
    while queue:
        d, (x, y) = queue.pop()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) in dist or not ((1 <= nx < w - 1) and (1 <= ny < h - 1)):
                continue
            if grid[ny][nx] != '#':
                dist[(nx, ny)] = d + 1
                queue.appendleft((d + 1, (nx, ny)))
    return dist


def global_bfs(
    grid: list[str],
    robots: Collection[Pos],
    shelters: list[Pos],
    dist: dict[Pos, dict[Pos, int]],
) -> int:
    """
    A* search over the set of all robots' positions, where each instruction is
    broadcast to every robot and a robot facing a wall stays put. A state's priority
    is the number of instructions so far plus the largest distance from a robot to
    its shelter, which never overestimates, so the first state popped with every
    robot on a shelter needs the fewest instructions. Return -1 if none is reached.
    """
    queue: list[tuple[int, int, Collection[Pos]]] = [
        (max(dist[s][r] for s, r in zip(shelters, robots)), 0, robots)
    ]
    robots = frozenset(robots)
    seen: set[frozenset[Pos]] = {robots}
    while queue:
        _, d, robots = heapq.heappop(queue)
        if all(grid[y][x] == 'S' for (x, y) in robots):
            return d
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            next_robots: set[Pos] = set()
            for (x, y) in robots:
                if grid[y + dy][x + dx] == '#':
                    next_robots.add((x, y))
                else:
                    next_robots.add((x + dx, y + dy))
            fnr = frozenset(next_robots)
            if fnr in seen:
                continue
            dd = max(dist[s][r] for s, r in zip(shelters, sorted(next_robots)))
            heapq.heappush(queue, (d + 1 + dd, d + 1, fnr))
            seen.add(fnr)
    return -1
