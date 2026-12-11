"""
Event: Year 2026
Day 11: Sprawling Warehouse
"""

from collections.abc import Iterator
from math import inf

Bound = int | float
Range = tuple[Bound, Bound, int]


def preprocessing(puzzle_input: str) -> list[list[str]]:
    """
    Split each instruction line into its whitespace-separated tokens.
    """
    return [line.split() for line in puzzle_input.splitlines()]


def solver(instructions: list[list[str]]) -> Iterator[Bound]:
    """
    Yield the final value of acc when the program starts at 2026, found by running
    the single range [2026, 2026] (part 1), then the number of starting values that
    end at 2026, found by running every integer counted once and reading the count
    of the range holding 2026 (part 2).
    """
    yield run_on_ranges([(2026, 2026, 1)], instructions)[0][0]
    ranges = run_on_ranges([(-inf, inf, 1)], instructions)
    for r in ranges:
        if r[0] <= 2026 <= r[1]:
            yield r[2]
            break


def run_on_ranges(ranges: list[Range], instructions: list[list[str]]) -> list[Range]:
    """
    Run the program on inclusive ranges of acc values, each with the count of
    starting values that lead to it. Each instruction shifts or flips its ranges,
    splitting them at the threshold of its strict inequality when it is conditional,
    then overlapping ranges are summed.
    """
    for items in instructions:
        if items[2] == "acc":
            offset, op = int(items[4]), shift
        else:
            offset, op = int(items[2]), flip

        new_ranges: list[Range]
        if 'if' not in items:
            new_ranges = [op(*r, offset) for r in ranges]

        else:
            bound = int(items[8])
            moving: tuple[Bound, Bound] = (-inf, bound - 1)
            staying: tuple[Bound, Bound] = (bound, inf)
            if items[7] == '>':
                moving, staying = (bound + 1, inf), (-inf, bound)

            new_ranges = []
            for start, end, count in ranges:
                lo, hi = max(start, staying[0]), min(end, staying[1])
                if lo <= hi:
                    new_ranges.append((lo, hi, count))

                lo, hi = max(start, moving[0]), min(end, moving[1])
                if lo <= hi:
                    new_ranges.append(op(lo, hi, count, offset))

        ranges = combine(new_ranges)
    return ranges


def flip(start: Bound, end: Bound, count: int, constant: Bound) -> Range:
    """
    Image of the range [start, end] under acc -> constant - acc, with its bounds
    swapped so that the start stays the smaller one.
    """
    return (constant - end, constant - start, count)


def shift(start: Bound, end: Bound, count: int, offset: Bound) -> Range:
    """
    Image of the range [start, end] under acc -> acc + offset.
    """
    return (offset + start, offset + end, count)


def combine(ranges: list[Range]) -> list[Range]:
    """
    Turn possibly overlapping ranges into consecutive disjoint ones: each range adds
    its count at its start and removes it after its end, and the events are swept in
    order with a running total, which is the count of the piece up to the next event.
    """
    new_ranges: list[Range] = []
    count = 0
    changes = sorted([(s, c) for s, _, c in ranges] + [(e + 1, -c) for _, e, c in ranges])
    pieces: list[tuple[Bound, int]] = []
    while changes:
        p, d = changes.pop(0)
        while changes and changes[0][0] == p:
            d += changes.pop(0)[1]
        count += d
        pieces.append((p, count))
    s, d = pieces.pop(0)
    while pieces:
        new_ranges.append((s, pieces[0][0] - 1, d))
        s, d = pieces.pop(0)
    return new_ranges
