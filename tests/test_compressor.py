from pathlib import Path

from src.compressor import compress
from src.fileformat import Reader, encode_varint

DATA = Path(__file__).resolve().parent.parent / "data"


def compress_text(tmp_path: Path, text: str) -> bytes:
    src = tmp_path / "in.txt"
    src.write_bytes(text.encode("utf-8"))
    out = tmp_path / "out.huf"
    compress(src, out)
    return out.read_bytes()


def test_compressed_file_is_smaller_than_original(tmp_path):
    # Very short files (a word, a sentence) grow instead, because the stored
    # frequency table costs about 2 bytes per distinct character, which is more
    # than the bits saved. The paragraph is long enough to come out ahead.
    out = tmp_path / "paragraph.huf"
    compress(DATA / "paragraph.txt", out)
    assert out.stat().st_size < (DATA / "paragraph.txt").stat().st_size


def test_empty_file_is_just_a_header(tmp_path):
    assert compress_text(tmp_path, "") == b"HF\x00\x00"


def test_single_character_file_layout(tmp_path):
    # magic, 1 distinct char, 'a' x3, padding 5, payload 000 + 5 padding bits
    assert compress_text(tmp_path, "aaa") == b"HF\x01a\x03\x05\x00"


def test_known_bit_layout(tmp_path):
    # Tree for {a:1, b:2}: a -> "0", b -> "1". "abb" = 011 + 00000 padding.
    assert compress_text(tmp_path, "abb") == b"HF\x02a\x01b\x02\x05\x60"


def test_output_is_deterministic(tmp_path):
    text = (DATA / "paragraph.txt").read_text(encoding="utf-8")
    assert compress_text(tmp_path, text) == compress_text(tmp_path, text)


def test_varint_round_trip():
    for value in (0, 1, 127, 128, 300, 2**32, 2**64 + 5):
        r = Reader(encode_varint(value))
        assert r.varint() == value
        assert r.pos == len(r.data)


def test_small_counts_take_one_byte():
    assert encode_varint(127) == b"\x7f"
    assert encode_varint(128) == b"\x80\x01"
