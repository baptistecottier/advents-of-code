"""
Event: Year 2026
Day 7: Lava Flows
"""

from collections.abc import Iterable, Iterator
from typing import cast

from sympy import linsolve, symbols


def preprocessing(puzzle_input: str) -> tuple[list[str], list[str]]:
    """
    Turn each line ("at", "from" or "between") into two linear expressions equal
    to zero, one per axis, and list the coordinates of every named point.
    """
    equations: list[str] = []
    unknowns: set[str] = set()
    for instruction in puzzle_input.splitlines():
        items = instruction.split()
        pt = items[0]
        unknowns.update({f"{pt}x", f"{pt}y"})
        if 'at' in items:
            x, y = map(int, items[3].split(','))
            equations += [f"{pt}x - {x}", f"{pt}y - {y}"]
        elif 'from' in items:
            src = items[-1]
            x, y = map(int, items[2].split(','))
            unknowns.update({f"{src}x", f"{src}y"})
            equations += [f"{src}x - {pt}x + {x}", f"{src}y - {pt}y + {y}"]
        elif 'between' in items:
            src2 = items[-1]
            src1 = items[-3]
            unknowns.update({f"{src1}x", f"{src1}y", f"{src2}x", f"{src2}y"})
            equations += [f"{src1}x + {src2}x - 2 * {pt}x", f"{src1}y + {src2}y - 2 * {pt}y"]
    return equations, list(unknowns)


def solver(equations: list[str], unknowns: list[str]) -> Iterator[str]:
    """
    Solve the whole linear system with SymPy, then yield the "x,y" position of
    SHOVEL (part 1) and of X (part 2).
    """
    shovel_x_idx = unknowns.index('SHOVELx')
    shovel_y_idx = unknowns.index('SHOVELy')
    x_x_idx = unknowns.index('Xx')
    x_y_idx = unknowns.index('Xy')
    solutions = linsolve(equations, symbols(', '.join(unknowns)))
    (values,) = cast(Iterable[tuple[object, ...]], solutions)

    yield f"{values[shovel_x_idx]},{values[shovel_y_idx]}"
    yield f"{values[x_x_idx]},{values[x_y_idx]}"
