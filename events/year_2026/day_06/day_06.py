"""
Event: Year 2026
Day 6: Obscured Airfield
"""

from collections import defaultdict, deque
from collections.abc import Iterable, Iterator
from dataclasses import dataclass


def preprocessing(puzzle_input: str) -> defaultdict[int, set[int]]:
    """
    Build an undirected graph from lines formatted as "src-dst1,dst2,...".
    Each link is stored in both directions, as sets of neighbours.
    """
    connections: defaultdict[int, set[int]] = defaultdict(set)
    for instruction in puzzle_input.splitlines():
        src, dst = instruction.split('-')
        for d in dst.split(','):
            connections[int(src)].add(int(d))
            connections[int(d)].add(int(src))
    return connections


def solver(connections: defaultdict[int, set[int]]) -> Iterator[int | str]:
    """
    Run a BFS from each corner (node with two neighbours) and from the nodes
    1, 2 and 3, then yield the centre of the grid: the node at distance
    size - 1 from the first four starting points. Then locate the light 2026
    from the known positions of the lights 1, 2 and 3: place the other nodes
    that have a single possible cell, until 2026 has a single cell left.
    """
    all_src = connections.keys()
    size = int(len(all_src) ** .5)

    corners = [
        n for n in all_src if len(connections[n]) == 2
    ] + [1, 2, 3]
    distances: defaultdict[int, defaultdict[int, set[int]]] = defaultdict(
        lambda: defaultdict(set)
    )
    for start in corners:
        distances[start] = update_distances(connections, start)

    for n in distances[corners[0]][size - 1]:
        if all(n in distances[corners[i]][size - 1] for i in (1, 2, 3)):
            yield n
            break

    to_place_id = {lid for lid in all_src if lid not in [1, 2, 3, 2026]}
    known_pts: dict[int, tuple[int, int]] = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    candidates_2026 = get_candidates(2026, known_pts, distances, size)
    while len(candidates_2026) > 1:
        for lid in to_place_id:
            candidates = get_candidates(lid, known_pts, distances, size)
            if len(candidates) == 1:
                break
        else:
            break
        pt = candidates.pop()
        known_pts[lid] = pt
        distances[lid] = update_distances(connections, lid)
        to_place_id.remove(lid)
        candidates_2026 = get_candidates(2026, known_pts, distances, size)
    x, y = candidates_2026.pop()
    yield f"{x},{y}"


def update_distances(
    connections: defaultdict[int, set[int]], start: int
) -> defaultdict[int, set[int]]:
    """
    Breadth-first search from start: map each distance to the set of nodes
    found at exactly that distance (start itself, at distance 0, is omitted).
    """
    distances: defaultdict[int, set[int]] = defaultdict(set)
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        n, d = queue.popleft()
        for m in connections[n]:
            if m in seen:
                continue
            distances[d + 1].add(m)
            queue.append((m, d + 1))
            seen.add(m)
    return distances


@dataclass(frozen=True)
class Bounds:
    """
    Window in which a cell can be: min bounds are inclusive, max bounds exclusive.
    """
    min_x: int
    max_x: int
    min_y: int
    max_y: int

    @classmethod
    def from_points(cls, points: Iterable[tuple[int, int]], size: int) -> 'Bounds':
        """
        Window of width size that contains all the given points.
        """
        xs, ys = zip(*points)
        return cls(max(xs) - size, min(xs) + size, max(ys) - size, min(ys) + size)

    def contains(self, x: int, y: int) -> bool:
        """
        Tell whether the cell (x, y) is inside the window.
        """
        return self.min_x <= x < self.max_x and self.min_y <= y < self.max_y


def cells_at_distance(x: int, y: int, d: int, bounds: Bounds) -> Iterator[tuple[int, int]]:
    """
    Yield the cells of the window at Manhattan distance d from the cell (x, y).
    """
    for dx in range(d + 1):
        dy = d - dx
        for nx, ny in ((x + dx, y + dy), (x + dx, y - dy), (x - dx, y + dy), (x - dx, y - dy)):
            if bounds.contains(nx, ny):
                yield nx, ny


def get_candidates(
    light_id: int,
    known_pts: dict[int, tuple[int, int]],
    distances: defaultdict[int, defaultdict[int, set[int]]],
    size: int,
) -> set[tuple[int, int]]:
    """
    Cells compatible with the distances from light_id to every node whose
    position is known: for each of them, the cells at that Manhattan distance,
    kept inside the window of width size that all known points fit in.
    The result is the intersection over all the known nodes.
    """
    candidates = {n: set[tuple[int, int]]() for n in known_pts}
    bounds = Bounds.from_points(known_pts.values(), size)

    for s, (x, y) in known_pts.items():
        for d, v in distances[s].items():
            if light_id not in v:
                continue
            candidates[s].update(cells_at_distance(x, y, d, bounds))

    first, *others = candidates.values()
    return first.intersection(*others)
