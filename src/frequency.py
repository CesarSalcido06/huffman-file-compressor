"""Stage 1: read a text file and build a character frequency table."""

from __future__ import annotations

from collections import Counter
from pathlib import Path


def count_frequencies(path: Path) -> dict[str, int]:
    """Return a mapping of character to occurrence count for the file at path.

    The file is read as UTF-8 with newline translation turned off, so every
    character is counted exactly as stored (a Windows "\\r\\n" counts as two
    characters). This keeps the table faithful to the original bytes, which
    decompression needs in order to rebuild the file exactly.

    An empty file gives an empty table.
    """
    with open(path, encoding="utf-8", newline="") as f:
        return dict(Counter(f.read()))
