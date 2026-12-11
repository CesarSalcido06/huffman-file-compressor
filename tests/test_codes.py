from itertools import permutations

from src.codes import build_code_table
from src.tree import build_tree

CLRS = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}


def test_each_character_gets_a_unique_code():
    table = build_code_table(build_tree(CLRS))
    assert set(table) == set(CLRS)
    assert len(set(table.values())) == len(table)


def test_no_code_is_a_prefix_of_another():
    table = build_code_table(build_tree(CLRS))
    for x, y in permutations(table.values(), 2):
        assert not y.startswith(x), (x, y)


def test_codes_only_use_zeros_and_ones():
    table = build_code_table(build_tree(CLRS))
    assert all(code and set(code) <= {"0", "1"} for code in table.values())


def test_single_character_gets_code_zero():
    assert build_code_table(build_tree({"a": 5})) == {"a": "0"}


def test_two_characters_get_zero_and_one():
    # Lower frequency is the left child, so it gets "0".
    assert build_code_table(build_tree({"a": 1, "b": 100})) == {"a": "0", "b": "1"}


def test_textbook_example_codes():
    table = build_code_table(build_tree(CLRS))
    assert {c: len(code) for c, code in table.items()} == {
        "a": 1, "b": 3, "c": 3, "d": 3, "e": 4, "f": 4,
    }
    assert sum(CLRS[c] * len(table[c]) for c in CLRS) == 224


def test_codes_satisfy_kraft_equality():
    # A full binary tree's code lengths satisfy sum(2^-len) == 1 exactly.
    table = build_code_table(build_tree({c: i + 1 for i, c in enumerate("huffman tree")}))
    assert sum(2 ** -len(code) for code in table.values()) == 1


def test_deep_tree_does_not_hit_recursion_limit():
    # Fibonacci-like frequencies make the deepest possible (chain) tree.
    fib = [1, 1]
    while len(fib) < 1500:
        fib.append(fib[-1] + fib[-2])
    table = build_code_table(build_tree({chr(0x4E00 + i): f for i, f in enumerate(fib)}))
    assert max(len(code) for code in table.values()) == 1499
