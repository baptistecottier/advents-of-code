"""
Rewrite the [[bin]] list of rustfw/Cargo.toml from the Rust solutions that exist.

Cargo fails to load a manifest whose bins point to missing files, so `cargo check` and
rust-analyzer need exactly one entry per non-empty events/year_YYYY/day_DD/day_DD.rs.
Everything before the first [[bin]] (package and dependencies) is left untouched.

    python pythonfw/sync_cargo.py
"""

# Standard imports
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "events"
MANIFEST = ROOT / "rustfw" / "Cargo.toml"


def solutions() -> list[tuple[int, int]]:
    """(year, day) of every non-empty Rust solution, in order."""
    found = []
    for path in EVENTS.glob("year_*/day_*/day_*.rs"):
        year, day = path.parts[-3][5:], path.parts[-2][4:]
        if re.fullmatch(r"\d{4}", year) and re.fullmatch(r"\d{2}", day) \
                and path.read_text(encoding="utf-8").strip():
            found.append((int(year), int(day)))
    return sorted(found)


def sync() -> int:
    """Rewrite the bins of the manifest and return how many there are."""
    text = MANIFEST.read_text(encoding="utf-8")
    header = text.split("[[bin]]", maxsplit=1)[0].rstrip()
    bins = [f'[[bin]]\nname = "{year}-{day:02}"\n'
            f'path = "../events/year_{year}/day_{day:02}/day_{day:02}.rs"\n'
            for year, day in solutions()]
    MANIFEST.write_text(header + "\n\n\n" + "\n\n".join(bins), encoding="utf-8")
    return len(bins)


if __name__ == "__main__":
    print(f"{sync()} bins written to {MANIFEST.relative_to(ROOT)}")
