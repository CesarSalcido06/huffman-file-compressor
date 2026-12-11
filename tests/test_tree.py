import pytest

from src.tree import Node, build_tree


def leaf_depths(node: Node, depth: int = 0) -> dict[str, int]:
    """Map each character to its depth (code length) in the tree."""
    if node.is_leaf():
        return {node.char: depth}
    return {**leaf_depths(node.left, depth + 1), **leaf_depths(node.right, depth + 1)}


def internal_nodes(node: Node):
    if node.is_leaf():
        return
    yield node
    yield from internal_nodes(node.left)
    yield from internal_nodes(node.right)


# Classic textbook example (CLRS): optimal code lengths are known.
CLRS = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}


def test_single_character_file_builds_single_node_tree():
    root = build_tree({"a": 7})
    assert root.is_leaf()
    assert root.char == "a"
    assert root.freq == 7


def test_more_frequent_characters_get_shorter_paths():
    depths = leaf_depths(build_tree(CLRS))
    for x in CLRS:
        for y in CLRS:
            if CLRS[x] > CLRS[y]:
                assert depths[x] <= depths[y], (x, y)


def test_textbook_example_code_lengths():
    depths = leaf_depths(build_tree(CLRS))
    assert depths == {"a": 1, "b": 3, "c": 3, "d": 3, "e": 4, "f": 4}
    # Total encoded bits (weighted path length) is the known optimum of 224.
    assert sum(CLRS[c] * depths[c] for c in CLRS) == 224


def test_empty_table_raises():
    with pytest.raises(ValueError):
        build_tree({})


def test_leaves_are_exactly_the_input_characters():
    table = {"x": 1, "y": 2, "z": 3, " ": 4, "\n": 5}
    assert set(leaf_depths(build_tree(table))) == set(table)


def test_root_frequency_is_total_count():
    assert build_tree(CLRS).freq == sum(CLRS.values())


def test_every_internal_node_has_two_children_and_summed_frequency():
    for node in internal_nodes(build_tree(CLRS)):
        assert node.char is None
        assert node.left is not None and node.right is not None
        assert node.freq == node.left.freq + node.right.freq


def test_two_characters_get_one_bit_each():
    root = build_tree({"a": 1, "b": 100})
    assert leaf_depths(root) == {"a": 1, "b": 1}
    assert root.left.char == "a"  # lower frequency popped first -> left


def test_ties_are_broken_alphabetically():
    root = build_tree({"b": 1, "a": 1})
    assert root.left.char == "a"
    assert root.right.char == "b"


def test_same_input_always_gives_same_tree():
    table = {c: 1 for c in "the quick brown fox"}
    assert build_tree(table) == build_tree(dict(reversed(table.items())))
