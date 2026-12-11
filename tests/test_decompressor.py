from pathlib import Path

import pytest

from src.compressor import compress
from src.decompressor import decompress

DATA = Path(__file__).resolve().parent.parent / "data"


def round_trip(tmp_path: Path, src: Path) -> bytes:
    packed = tmp_path / "out.huf"
    restored = tmp_path / "restored.txt"
    compress(src, packed)
    decompress(packed, restored)
    return restored.read_bytes()


def round_trip_text(tmp_path: Path, text: str) -> bytes:
    src = tmp_path / "in.txt"
    src.write_bytes(text.encode("utf-8"))
    return round_trip(tmp_path, src)


def test_decompressed_file_matches_original_exactly(tmp_path):
    src = DATA / "paragraph.txt"
    assert round_trip(tmp_path, src) == src.read_bytes()


def test_round_trip_on_every_sample_corpus(tmp_path):
    corpora = sorted(DATA.glob("*.txt"))
    assert corpora
    for src in corpora:
        assert round_trip(tmp_path, src) == src.read_bytes(), src.name


@pytest.mark.parametrize("text", [
    "",
    "a",
    "aaaaaaaa",          # one character, payload exactly one byte
    "ab",
    "line one\nline two\n",
    "windows\r\nline\r\nendings\r\n",
    "café, naïve, 日本語, emoji 🎉",
    "\x00\t odd \x7f bytes",
    "x" * 1000 + "y",
])
def test_round_trip_edge_cases(tmp_path, text):
    assert round_trip_text(tmp_path, text) == text.encode("utf-8")


def test_round_trip_large_input(tmp_path):
    text = (DATA / "paragraph.txt").read_text(encoding="utf-8") * 500
    assert round_trip_text(tmp_path, text) == text.encode("utf-8")


def test_rejects_file_that_is_not_compressed(tmp_path):
    bad = tmp_path / "bad.huf"
    bad.write_bytes(b"hello")
    with pytest.raises(ValueError):
        decompress(bad, tmp_path / "out.txt")


def test_rejects_truncated_file(tmp_path):
    src = DATA / "paragraph.txt"
    packed = tmp_path / "out.huf"
    compress(src, packed)
    packed.write_bytes(packed.read_bytes()[:-10])
    with pytest.raises(ValueError):
        decompress(packed, tmp_path / "out.txt")
