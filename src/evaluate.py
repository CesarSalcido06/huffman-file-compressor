"""Evaluate the compressor: size, bits saved vs. fixed-length codes, runtime.

Usage:
    python -m src.evaluate                 # every file in data/
    python -m src.evaluate a.txt b.txt     # chosen files
    python -m src.evaluate --growth        # runtime as input size grows
    python -m src.evaluate --csv out.csv   # also save the results as CSV

For each file it reports:
    chars       number of characters n
    distinct    number of distinct characters k
    orig B      original file size in bytes
    comp B      compressed file size in bytes (header included)
    ratio       comp B / orig B (lower is better)
    fixed bits  bits a fixed-length code needs: n * max(1, ceil(log2 k))
    huff bits   bits of Huffman codes: sum of count * code length
    saved       fixed bits - huff bits, and as a percentage of fixed bits
    bits/char   average Huffman code length, next to the entropy H
                (Huffman always satisfies H <= bits/char < H + 1)
    comp/decomp ms  wall-clock time to compress and to decompress
    exact       whether decompressing gave back the original bytes

The bit counts compare the codes alone; the header is counted in comp B.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
import tempfile
import time
from pathlib import Path

from src.codes import build_code_table
from src.compressor import compress
from src.decompressor import decompress
from src.frequency import count_frequencies
from src.tree import build_tree

DATA = Path(__file__).resolve().parent.parent / "data"


def fixed_length_bits(freq_table: dict[str, int]) -> int:
    """Bits needed to encode the text with a fixed-length code."""
    n = sum(freq_table.values())
    k = len(freq_table)
    if n == 0:
        return 0
    return n * max(1, math.ceil(math.log2(k)))


def huffman_bits(freq_table: dict[str, int]) -> int:
    """Bits needed to encode the text with the Huffman codes."""
    if not freq_table:
        return 0
    table = build_code_table(build_tree(freq_table))
    return sum(count * len(table[char]) for char, count in freq_table.items())


def entropy(freq_table: dict[str, int]) -> float:
    """Shannon entropy in bits per character, the lower bound for any code."""
    n = sum(freq_table.values())
    return 0.0 - sum(c / n * math.log2(c / n) for c in freq_table.values()) if n else 0.0


def evaluate_file(path: Path) -> dict:
    """Compress and decompress path, returning its measurements."""
    path = Path(path)
    freq_table = count_frequencies(path)
    n = sum(freq_table.values())
    fixed = fixed_length_bits(freq_table)
    huff = huffman_bits(freq_table)

    with tempfile.TemporaryDirectory() as tmp:
        packed = Path(tmp) / "packed.huf"
        restored = Path(tmp) / "restored.txt"

        start = time.perf_counter()
        compress(path, packed)
        comp_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        decompress(packed, restored)
        decomp_ms = (time.perf_counter() - start) * 1000

        orig_bytes = path.stat().st_size
        comp_bytes = packed.stat().st_size
        exact = restored.read_bytes() == path.read_bytes()

    return {
        "file": path.name,
        "chars": n,
        "distinct": len(freq_table),
        "orig_bytes": orig_bytes,
        "comp_bytes": comp_bytes,
        "ratio": comp_bytes / orig_bytes if orig_bytes else None,
        "fixed_bits": fixed,
        "huff_bits": huff,
        "saved_bits": fixed - huff,
        "saved_pct": 100 * (fixed - huff) / fixed if fixed else None,
        "bits_per_char": huff / n if n else None,
        "entropy": entropy(freq_table),
        "comp_ms": comp_ms,
        "decomp_ms": decomp_ms,
        "exact": exact,
    }


def _fmt(value, spec: str) -> str:
    return "-" if value is None else format(value, spec)


def print_table(rows: list[dict]) -> None:
    header = (f"{'file':<20} {'chars':>8} {'distinct':>8} {'orig B':>8} {'comp B':>8} "
              f"{'ratio':>6} {'fixed bits':>11} {'huff bits':>10} {'saved':>16} "
              f"{'bits/char':>9} {'H':>6} {'comp ms':>8} {'decomp ms':>9} {'exact':>5}")
    print(header)
    print("-" * len(header))
    for r in rows:
        saved = "-" if r["saved_pct"] is None else f"{r['saved_bits']} ({r['saved_pct']:.1f}%)"
        print(f"{r['file']:<20} {r['chars']:>8} {r['distinct']:>8} {r['orig_bytes']:>8} "
              f"{r['comp_bytes']:>8} {_fmt(r['ratio'], '.3f'):>6} {r['fixed_bits']:>11} "
              f"{r['huff_bits']:>10} {saved:>16} {_fmt(r['bits_per_char'], '.3f'):>9} "
              f"{r['entropy']:>6.3f} {r['comp_ms']:>8.2f} {r['decomp_ms']:>9.2f} "
              f"{'yes' if r['exact'] else 'NO':>5}")


def growth_rows(base: Path, sizes: list[int]) -> list[dict]:
    """Repeat base's text to each target size (in characters) and evaluate."""
    # newline="" turns off line-ending translation, so on Windows "\n" is not
    # written as "\r\n" and each file has exactly the requested size.
    with open(base, encoding="utf-8", newline="") as f:
        text = f.read()
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for size in sizes:
            path = Path(tmp) / f"{base.stem}_{size}.txt"
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write((text * (size // len(text) + 1))[:size])
            rows.append(evaluate_file(path))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate the Huffman compressor")
    parser.add_argument("files", nargs="*", type=Path,
                        help="files to evaluate (default: every .txt in data/)")
    parser.add_argument("--growth", action="store_true",
                        help="time inputs from 1 KB to 1 MB built from paragraph.txt")
    parser.add_argument("--csv", type=Path, help="also write the results to this CSV file")
    args = parser.parse_args(argv)

    if args.growth:
        rows = growth_rows(DATA / "paragraph.txt", [10**3, 10**4, 10**5, 10**6])
    else:
        rows = [evaluate_file(p) for p in (args.files or sorted(DATA.glob("*.txt")))]

    print_table(rows)
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nwrote {args.csv}")
    return 0 if all(r["exact"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
