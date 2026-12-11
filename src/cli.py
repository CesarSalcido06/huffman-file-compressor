"""Command line entry point: compress or decompress a file.

Usage:
    python -m src.cli compress   input.txt  output.huf
    python -m src.cli decompress input.huf  output.txt

Each command prints a one-line summary of the sizes and the time taken.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from src.compressor import compress
from src.decompressor import decompress


def describe_change(before: int, after: int) -> str:
    """Describe how a size changed, e.g. 'ratio 0.698, 30.2% smaller'."""
    if before == 0:
        return "ratio n/a, input was empty"
    ratio = after / before
    if after < before:
        return f"ratio {ratio:.3f}, {(1 - ratio) * 100:.1f}% smaller"
    if after > before:
        return f"ratio {ratio:.3f}, {(ratio - 1) * 100:.1f}% larger"
    return "ratio 1.000, same size"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Huffman file compressor")
    subparsers = parser.add_subparsers(dest="command", required=True)

    compress_parser = subparsers.add_parser("compress")
    compress_parser.add_argument("input", type=Path)
    compress_parser.add_argument("output", type=Path)

    decompress_parser = subparsers.add_parser("decompress")
    decompress_parser.add_argument("input", type=Path)
    decompress_parser.add_argument("output", type=Path)

    args = parser.parse_args(argv)

    start = time.perf_counter()
    try:
        if args.command == "compress":
            compress(args.input, args.output)
        else:
            decompress(args.input, args.output)
    except FileNotFoundError:
        print(f"error: {args.input} not found", file=sys.stderr)
        return 1
    except (ValueError, UnicodeDecodeError) as e:
        print(f"error: could not {args.command} {args.input}: {e}", file=sys.stderr)
        return 1
    ms = (time.perf_counter() - start) * 1000

    before = args.input.stat().st_size
    after = args.output.stat().st_size
    if args.command == "compress":
        print(f"compressed {args.input} -> {args.output}: {before} B -> {after} B "
              f"({describe_change(before, after)}) in {ms:.1f} ms")
    else:
        print(f"decompressed {args.input} -> {args.output}: {before} B -> {after} B "
              f"in {ms:.1f} ms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
