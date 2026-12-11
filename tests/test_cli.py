from pathlib import Path

from src.cli import describe_change, main

DATA = Path(__file__).resolve().parent.parent / "data"


def test_compress_prints_summary(tmp_path, capsys):
    out = tmp_path / "p.huf"
    assert main(["compress", str(DATA / "paragraph.txt"), str(out)]) == 0
    line = capsys.readouterr().out
    assert "398 B -> 278 B" in line
    assert "ratio 0.698, 30.2% smaller" in line


def test_decompress_prints_summary_and_restores(tmp_path, capsys):
    packed, restored = tmp_path / "p.huf", tmp_path / "r.txt"
    main(["compress", str(DATA / "paragraph.txt"), str(packed)])
    capsys.readouterr()
    assert main(["decompress", str(packed), str(restored)]) == 0
    assert "278 B -> 398 B" in capsys.readouterr().out
    assert restored.read_bytes() == (DATA / "paragraph.txt").read_bytes()


def test_describe_change():
    assert describe_change(100, 70) == "ratio 0.700, 30.0% smaller"
    assert describe_change(100, 150) == "ratio 1.500, 50.0% larger"
    assert describe_change(100, 100) == "ratio 1.000, same size"
    assert describe_change(0, 4) == "ratio n/a, input was empty"


def test_missing_input_gives_error_not_traceback(tmp_path, capsys):
    assert main(["compress", str(tmp_path / "nope.txt"), str(tmp_path / "o.huf")]) == 1
    assert "not found" in capsys.readouterr().err


def test_bad_compressed_file_gives_error(tmp_path, capsys):
    bad = tmp_path / "bad.huf"
    bad.write_bytes(b"hello")
    assert main(["decompress", str(bad), str(tmp_path / "o.txt")]) == 1
    assert "could not decompress" in capsys.readouterr().err
