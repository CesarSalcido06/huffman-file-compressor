"""Derive a binary code for each character by walking the Huffman tree."""

from __future__ import annotations

from src.tree import Node


def build_code_table(root: Node) -> dict[str, str]:
    """Return a mapping of character to its binary string code.

    Walks the tree from the root, appending "0" for each step to a left child
    and "1" for each step to a right child; a leaf's code is the path that
    reached it. Because characters only sit at leaves, no code is a prefix of
    another, so a bit stream can be decoded without separators.

    A tree that is a single leaf (a file with one distinct character) would
    otherwise give that character an empty code, so it is given "0" instead.
    """
    if root.is_leaf():
        return {root.char: "0"}

    table: dict[str, str] = {}
    # Iterative depth-first walk, so very deep trees can't hit Python's
    # recursion limit.
    stack: list[tuple[Node, str]] = [(root, "")]
    while stack:
        node, code = stack.pop()
        if node.is_leaf():
            table[node.char] = code
        else:
            stack.append((node.right, code + "1"))
            stack.append((node.left, code + "0"))
    return table
