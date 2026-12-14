from __future__ import annotations

import random
import pytest

from data_structures.binary_tree.avl_tree import AVLtree, MyNode


def _assert_avl_invariants(node: MyNode | None) -> tuple[int, list[int]]:
    if node is None:
        return 0, []
    lh, lv = _assert_avl_invariants(node.get_left())
    rh, rv = _assert_avl_invariants(node.get_right())
    assert abs(lh - rh) <= 1, f"AVL unbalanced at {node.get_data()}: lh={lh}, rh={rh}"
    expected_h = max(lh, rh) + 1
    assert node.get_height() == expected_h
    return expected_h, lv + [node.get_data()] + rv


def test_avl_del_node_equal_child_heights_stays_balanced() -> None:
    """Deleting a node whose sibling has equal-height children must use single rotation."""
    tree = AVLtree()
    for v in [10, 5, 20, 15, 25]:
        tree.insert(v)
    tree.del_node(5)
    _, vals = _assert_avl_invariants(tree.root)
    assert vals == [10, 15, 20, 25]


@pytest.mark.parametrize("seed", [16, 23, 129, 163, 183])
def test_avl_randomized_insert_delete_invariants(seed: int) -> None:
    rng = random.Random(seed)
    tree = AVLtree()
    ref: set[int] = set()
    for _ in range(50):
        v = rng.randint(-15, 15)
        if rng.random() < 0.65:
            if v not in ref:
                tree.insert(v)
                ref.add(v)
        elif v in ref:
            tree.del_node(v)
            ref.remove(v)
        _, vals = _assert_avl_invariants(tree.root)
        assert vals == sorted(ref)
