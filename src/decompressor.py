"""Stage 5: decompress a file back to its original contents."""

from __future__ import annotations

from pathlib import Path

from src.fileformat import MAGIC, Reader
from src.tree import build_tree


def decompress(input_path: Path, output_path: Path) -> None:
    """Decompress the file at input_path, writing the result to output_path.

    Reads the frequency table from the header, rebuilds the same Huffman tree
    the compressor used, then walks it bit by bit: 0 goes left, 1 goes right,
    and reaching a leaf outputs its character and restarts from the root.
    Decoding stops after the total number of characters in the table, so the
    padding bits at the end are never decoded.

    Raises ValueError if the file is not a valid compressed file.
    """
    reader = Reader(Path(input_path).read_bytes())
    if reader.take(len(MAGIC)) != MAGIC:
        raise ValueError("not a Huffman-compressed file")

    freq_table: dict[str, int] = {}
    for _ in range(reader.varint()):
        char = reader.char()
        freq_table[char] = reader.varint()
    padding = reader.take(1)[0]
    payload = reader.rest()
    if padding > 7 or (padding and not payload):
        raise ValueError("invalid padding in compressed file")

    total = sum(freq_table.values())
    out: list[str] = []
    if total:
        root = build_tree(freq_table)
        if root.is_leaf():
            # One distinct character: every code is "0", nothing to walk.
            out.append(root.char * total)
        else:
            bits = format(int.from_bytes(payload, "big"), f"0{len(payload) * 8}b")
            node = root
            for bit in bits:
                node = node.left if bit == "0" else node.right
                if node.is_leaf():
                    out.append(node.char)
                    if len(out) == total:
                        break
                    node = root
            if len(out) != total:
                raise ValueError("compressed file is truncated")

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out))
