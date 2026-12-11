"""Stage 2 and 3: sort characters by frequency and build the Huffman tree."""

from __future__ import annotations

import heapq
from dataclasses import dataclass


@dataclass
class Node:
    char: str | None
    freq: int
    left: "Node | None" = None
    right: "Node | None" = None

    def is_leaf(self) -> bool:
        return self.left is None and self.right is None


def build_tree(freq_table: dict[str, int]) -> Node:
    """Build and return the root Node of the Huffman tree for freq_table.

    Uses a min-priority queue (heap) keyed on frequency. At each step the two
    lowest-frequency nodes are removed and merged under a new parent whose
    frequency is their sum, until one node (the root) is left.

    Ties are broken deterministically so the same input always gives the same
    tree: nodes with equal frequency are ordered by the smallest character
    they contain (for a leaf, its own character). The node popped first
    becomes the left child. A single-character table gives a tree that is
    just one leaf.

    Raises ValueError for an empty table, since there is nothing to encode;
    the compressor handles empty files before getting here.
    """
    if not freq_table:
        raise ValueError("cannot build a Huffman tree from an empty frequency table")

    # Heap entries are (frequency, smallest char in subtree, node). Subtrees
    # never share characters, so the first two fields are always enough to
    # order entries and the Node itself is never compared.
    heap = [(freq, char, Node(char, freq)) for char, freq in freq_table.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        freq_a, min_a, left = heapq.heappop(heap)
        freq_b, min_b, right = heapq.heappop(heap)
        parent = Node(None, freq_a + freq_b, left, right)
        heapq.heappush(heap, (parent.freq, min(min_a, min_b), parent))

    return heap[0][2]
