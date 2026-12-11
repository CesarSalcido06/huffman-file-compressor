from pathlib import Path

from src.frequency import count_frequencies

DATA = Path(__file__).resolve().parent.parent / "data"


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "input.txt"
    path.write_bytes(text.encode("utf-8"))
    return path


def test_counts_each_character(tmp_path):
    path = write(tmp_path, "abracadabra")
    assert count_frequencies(path) == {"a": 5, "b": 2, "r": 2, "c": 1, "d": 1}


def test_empty_file_gives_empty_table():
    assert count_frequencies(DATA / "empty.txt") == {}


def test_single_letter_file():
    assert count_frequencies(DATA / "single_letter.txt") == {"a": 1}


def test_word_corpus():
    assert count_frequencies(DATA / "word.txt") == {
        "c": 1, "o": 2, "m": 1, "p": 1, "r": 1, "e": 1, "s": 2, "i": 1, "n": 1,
    }


def test_spaces_and_newlines_are_counted(tmp_path):
    path = write(tmp_path, "a b\na\n")
    assert count_frequencies(path) == {"a": 2, " ": 1, "b": 1, "\n": 2}


def test_windows_line_endings_are_kept(tmp_path):
    path = write(tmp_path, "a\r\nb\r\n")
    assert count_frequencies(path) == {"a": 1, "b": 1, "\r": 2, "\n": 2}


def test_case_sensitive(tmp_path):
    path = write(tmp_path, "aAa")
    assert count_frequencies(path) == {"a": 2, "A": 1}


def test_non_ascii_characters(tmp_path):
    path = write(tmp_path, "café é")
    assert count_frequencies(path) == {"c": 1, "a": 1, "f": 1, "é": 2, " ": 1}


def test_total_count_matches_length_on_every_corpus():
    for path in DATA.glob("*.txt"):
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        assert sum(count_frequencies(path).values()) == len(text), path.name
