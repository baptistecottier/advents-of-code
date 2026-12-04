"""
Event: Year 2026
Day 4: Perilous Pier
"""


from collections.abc import Iterator


def preprocessing(puzzle_input: str) -> list[str]:
    """
    Split the puzzle input into barcodes.
    """
    return puzzle_input.splitlines()


def solver(barcodes: list[str]) -> Iterator[int]:
    """
    Yield the answers of both parts.
    """
    yield sum(smallest_inst_len(barcode) for barcode in barcodes)
    yield smallest_inst_len(''.join(barcodes))


def smallest_inst_len(barcode: str) -> int:
    """
    Return the length of the shortest instruction matching a barcode.
    """
    for length in range(1, 1 + len(barcode)):
        letters = ['' for _ in range(length)]
        for idx, color in enumerate(barcode):
            if color == '?':
                continue
            if letters[idx % length] not in [color, '']:
                break
            letters[idx % length] = color
        else:
            return length
    return len(barcode)
