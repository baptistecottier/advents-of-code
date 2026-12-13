"""
Event: Year 2026
Day 12: Unfathomable Workshop
"""

import heapq
from collections import defaultdict, deque
from collections.abc import Iterator
from dataclasses import dataclass, field
from math import inf

Pos = tuple[int, int]


@dataclass
class Room:
    """
    A room type: its recursive diagram of room names (rec) and, for its current
    deployment level, the shortest distances between the openings on its border (mun).
    """
    rec: list[str]
    mun: dict[Pos, dict[Pos, int]]

    def mundanise(self, rooms: dict[str, "Room"], exp: int) -> "Room":
        """
        Summarise this room deployed one level deeper, from the summaries of the room
        types of the level below (rooms): place the border openings of each room of its
        recursive diagram, then run a Dijkstra from each opening on the outer border,
        jumping across sub-rooms with their own summaries and stepping to the facing
        opening of the next sub-room. Return a new room holding the distances between
        outer border openings; this one is left unchanged, as the other room types of
        the level still read its current summary.
        """
        w, h = len(self.rec[0]), len(self.rec)
        layout = Layout(self.rec, rooms, (w, h), pow(w, exp), pow(h, exp))
        layout.inner = layout.expand()
        layout.openings = layout.get_openings()
        return Room(self.rec, {opening: layout.dijkstra(opening) for opening in layout.openings})


@dataclass
class Layout:
    """
    The room being summarised at one level: its recursive diagram (rec), which is
    size = (w, h) sub-rooms, each sub-room covering mun_w x mun_h cells; the summaries
    of the room types of the level below (rooms); the border openings of all its
    sub-rooms (inner) and those on its own outer border (openings).
    """
    rec: list[str]
    rooms: dict[str, Room]
    size: Pos
    mun_w: int
    mun_h: int
    inner: set[Pos] = field(default_factory=set[Pos])
    openings: set[Pos] = field(default_factory=set[Pos])

    def expand(self) -> set[Pos]:
        """
        Place the border openings of every sub-room of the recursive diagram at their
        position in the room being summarised.
        """
        inner: set[Pos] = set()
        for y_room, row in enumerate(self.rec):
            for x_room, room in enumerate(row):
                for (x, y) in self.rooms[room].mun:
                    inner.add((x_room * self.mun_w + x, y_room * self.mun_h + y))
        return inner

    def get_openings(self) -> set[Pos]:
        """
        Keep the openings that lie on the outer border of the room being summarised,
        which is w x mun_w cells wide and h x mun_h cells high.
        """
        w, h = self.size
        return {
            (x, y) for (x, y) in self.inner
            if x * y == 0
            or x == w * self.mun_w - 1
            or y == h * self.mun_h - 1
        }

    def dijkstra(self, opening: Pos) -> dict[Pos, int]:
        """
        Shortest distances from one outer border opening to the other outer border
        openings of the room being summarised, jumping across each sub-room with its
        summary and stepping to the facing opening of the next sub-room.
        """
        distances: dict[Pos, int] = {}
        seen: defaultdict[Pos, float] = defaultdict(lambda: inf)
        seen[opening] = 0
        queue: list[tuple[int, Pos]] = [(0, opening)]
        while queue:
            d, pos = heapq.heappop(queue)

            # Skip this opening if a shorter path to it has already been found
            if pos != opening and seen[pos] < d:
                continue

            # Sub-room holding this opening, and the opening's position inside it
            room, origin, local = self.locate(pos)

            # Every other opening of this sub-room reachable from this one
            for (nx, ny), nd in self.rooms[room].mun[local].items():

                # Position of that opening in the room being summarised
                target = (origin[0] + nx, origin[1] + ny)

                if target in self.openings:
                    distances[target] = d + nd
                    continue

                # Step through the doorway into the next sub-room
                nxt = self.facing(target)
                if nxt is not None and seen[nxt] > d + nd + 1:
                    seen[nxt] = d + nd + 1
                    heapq.heappush(queue, (d + nd + 1, nxt))
        return distances

    def locate(self, pos: Pos) -> tuple[str, Pos, Pos]:
        """
        Find the sub-room holding pos: its room type, its top-left corner in the room
        being summarised, and the position of pos inside it.
        """
        x_room, local_x = divmod(pos[0], self.mun_w)
        y_room, local_y = divmod(pos[1], self.mun_h)
        origin = (x_room * self.mun_w, y_room * self.mun_h)
        return self.rec[y_room][x_room], origin, (local_x, local_y)

    def facing(self, pos: Pos) -> Pos | None:
        """
        The opening of a neighbouring sub-room right next to the opening pos, if any.
        """
        x, y = pos
        for neighbour in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if neighbour in self.inner:
                return neighbour
        return None


def preprocessing(puzzle_input: str) -> dict[str, Room]:
    """
    Read every room type: its name, its recursive diagram, and the distances between
    the border openings of its mundane map, computed once with a BFS.
    """
    rooms: dict[str, Room] = {}
    for room in puzzle_input.split('\n\n\n'):
        _name, _rec, _mun = room.split('\n\n')
        name = _name[-3]
        rec = _rec.splitlines()
        w = len(rec[0])
        mun = paths({(i % (w + 1), i // (w + 1)) for i in range(len(_mun)) if _mun[i] == '.'})
        rooms[name] = Room(rec, mun)
    return rooms


def solver(rooms: dict[str, Room]) -> Iterator[int]:
    """
    Deploy every room type one level deeper nine times: each level summarises a room by
    the distances between its border openings, computed from the summaries of the level
    below. Openings that lead nowhere in any room type are dropped at each level. Yield
    the shortest distance from the left column to the right column of room T.
    """
    w = len(rooms['T'].rec[0])

    exp = 0
    for exp in range(1, 10):
        rooms = clean({name: room.mundanise(rooms, exp) for name, room in rooms.items()})

    max_x = pow(w, exp + 1) - 1
    yield min(
        d for (a, _), cands in rooms['T'].mun.items() for ((x, _), d) in cands.items()
        if a == 0 and x == max_x
    )


def paths(maze: set[Pos]) -> dict[Pos, dict[Pos, int]]:
    """
    BFS from each open cell on the border of a mundane map, stopping at the other
    border cells, to get the shortest distance between every pair of openings.
    """
    distances: dict[Pos, dict[Pos, int]] = {}
    max_x = max(x for x, _ in maze)
    max_y = max(y for _, y in maze)
    entries = {
        (x, y) for (x, y) in maze
        if x in {0, max_x} or y in {0, max_y}}
    for opening in entries:
        distances[opening] = {}
        seen = {opening}
        queue = deque([(0, opening)])
        while queue:
            d, (x, y) = queue.popleft()
            if (x, y) in entries and (x, y) != opening:
                distances[opening][(x, y)] = d
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) in seen or not (0 <= nx <= max_x and 0 <= ny <= max_y):
                    continue
                if (nx, ny) in maze:
                    seen.add((nx, ny))
                    queue.append((d + 1, (nx, ny)))
    return distances


def clean(rooms: dict[str, Room]) -> dict[str, Room]:
    """
    Drop the border openings that lead to no other opening in any room type, so the
    next level only places openings that can be used.
    """
    for opening in list(rooms['T'].mun):
        if all(not v.mun[opening] for v in rooms.values()):
            for r in rooms.values():
                del r.mun[opening]
    return rooms
