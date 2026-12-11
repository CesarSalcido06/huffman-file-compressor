"""Stage 4: compress a text file using a derived Huffman code table."""

from __future__ import annotations

from pathlib import Path

from src.codes import build_code_table
from src.fileformat import MAGIC, encode_varint
from src.frequency import count_frequencies
from src.tree import build_tree


def compress(input_path: Path, output_path: Path) -> None:
    """Compress the file at input_path, writing the result to output_path.

    See src/fileformat.py for the layout of the output.
    """
    freq_table = count_frequencies(input_path)
    with open(input_path, encoding="utf-8", newline="") as f:
        text = f.read()

    header = bytearray(MAGIC)
    header += encode_varint(len(freq_table))
    # Sorted so the same input always produces byte-identical output.
    for char in sorted(freq_table):
        header += char.encode("utf-8")
        header += encode_varint(freq_table[char])

    if not freq_table:
        header.append(0)  # padding
        Path(output_path).write_bytes(bytes(header))
        return

    table = build_code_table(build_tree(freq_table))
    bits = "".join(table[char] for char in text)
    padding = -len(bits) % 8
    bits += "0" * padding
    payload = int(bits, 2).to_bytes(len(bits) // 8, "big")

    header.append(padding)
    Path(output_path).write_bytes(bytes(header) + payload)
