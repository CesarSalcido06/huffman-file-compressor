from pathlib import Path

import pytest

from src.evaluate import (entropy, evaluate_file, fixed_length_bits,
                          growth_rows, huffman_bits, main)

DATA = Path(__file__).resolve().parent.parent / "data"
CLRS = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}


def test_fixed_length_bits():
    assert fixed_length_bits(CLRS) == 100 * 3      # 6 symbols need 3 bits
    assert fixed_length_bits({"a": 5}) == 5         # one symbol still needs 1 bit
    assert fixed_length_bits({"a": 1, "b": 1}) == 2
    assert fixed_length_bits({}) == 0


def test_huffman_bits_textbook_example():
    assert huffman_bits(CLRS) == 224


def test_huffman_never_worse_than_fixed_length():
    for path in DATA.glob("*.txt"):
        row = evaluate_file(path)
        assert row["huff_bits"] <= row["fixed_bits"], path.name


def test_average_code_length_within_one_bit_of_entropy():
    for path in DATA.glob("*.txt"):
        row = evaluate_file(path)
        if row["chars"] and row["distinct"] > 1:
            assert row["entropy"] <= row["bits_per_char"] < row["entropy"] + 1, path.name


def test_entropy():
    assert entropy({"a": 1, "b": 1}) == pytest.approx(1.0)
    assert entropy({"a": 7}) == 0.0
    assert entropy({}) == 0.0


def test_every_sample_round_trips_exactly():
    assert all(evaluate_file(p)["exact"] for p in DATA.glob("*.txt"))


def test_empty_file_row():
    row = evaluate_file(DATA / "empty.txt")
    assert row["ratio"] is None and row["saved_pct"] is None
    assert row["comp_bytes"] == 4


def test_growth_rows_hit_requested_sizes():
    rows = growth_rows(DATA / "paragraph.txt", [1000, 5000])
    assert [r["chars"] for r in rows] == [1000, 5000]
    assert all(r["exact"] for r in rows)


def test_main_writes_csv(tmp_path, capsys):
    out = tmp_path / "results.csv"
    assert main(["--csv", str(out)]) == 0
    assert out.read_text().splitlines()[0].startswith("file,chars,distinct")
    assert "paragraph.txt" in capsys.readouterr().out
