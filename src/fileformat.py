"""On-disk layout of a compressed file, shared by compressor and decompressor.

Layout, in order:

    magic       2 bytes   b"HF", identifies a compressed file
    n           varint    number of distinct characters
    n entries:
      char      1-4 bytes the character in UTF-8 (its first byte says how long)
      count     varint    how many times it occurs in the original
    padding     1 byte    number of 0 bits (0-7) added to fill the last byte
    payload     bytes     the Huffman codes of the text, packed 8 bits per byte

The decompressor rebuilds the same tree from the stored counts, because
build_tree is deterministic. Counts use a varint (7 bits per byte, high bit
set on every byte but the last) so a count under 128 takes a single byte,
which keeps the header small enough that short files still shrink.

An empty original is stored as magic, n = 0, padding = 0 and no payload.
"""

from __future__ import annotations

MAGIC = b"HF"


def encode_varint(value: int) -> bytes:
    """Encode a non-negative integer, 7 bits per byte, least significant first."""
    if value < 0:
        raise ValueError("varint cannot be negative")
    out = bytearray()
    while True:
        low = value & 0x7F
        value >>= 7
        if value:
            out.append(low | 0x80)
        else:
            out.append(low)
            return bytes(out)


class Reader:
    """Read the header fields from compressed bytes, tracking the position."""

    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0

    def take(self, n: int) -> bytes:
        if self.pos + n > len(self.data):
            raise ValueError("compressed file is truncated")
        chunk = self.data[self.pos:self.pos + n]
        self.pos += n
        return chunk

    def varint(self) -> int:
        value = shift = 0
        while True:
            byte = self.take(1)[0]
            value |= (byte & 0x7F) << shift
            if not byte & 0x80:
                return value
            shift += 7

    def char(self) -> str:
        lead = self.data[self.pos] if self.pos < len(self.data) else None
        if lead is None:
            raise ValueError("compressed file is truncated")
        if lead < 0x80:
            length = 1
        elif lead >> 5 == 0b110:
            length = 2
        elif lead >> 4 == 0b1110:
            length = 3
        elif lead >> 3 == 0b11110:
            length = 4
        else:
            raise ValueError("invalid character in compressed file header")
        return self.take(length).decode("utf-8")

    def rest(self) -> bytes:
        chunk = self.data[self.pos:]
        self.pos = len(self.data)
        return chunk
