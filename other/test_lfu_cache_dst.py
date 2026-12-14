from __future__ import annotations

import random
import pytest

from other.lfu_cache import LFUCache


def test_lfu_cache_reposition_preserves_list_and_evicts_lfu() -> None:
    """Updating/accessing keys across frequencies must not corrupt the doubly-linked list."""
    cache: LFUCache[int, int] = LFUCache(2)
    cache.put(3, 83)
    cache.put(0, 68)
    cache.put(2, 74)
    cache.put(4, 27)
    cache.put(0, 55)
    assert cache.get(0) == 55
    cache.put(0, 70)
    assert cache.get(0) == 70


@pytest.mark.parametrize("seed", [0, 7, 9, 11, 17, 42])
def test_lfu_cache_matches_reference_oracle(seed: int) -> None:
    rng = random.Random(seed)
    cap = rng.choice([1, 2, 3, 5])
    cache: LFUCache[int, int] = LFUCache(cap)
    ref: dict[int, list[int]] = {}
    tick = 0
    for _ in range(60):
        tick += 1
        k = rng.randint(0, 5)
        if rng.random() < 0.5:
            got = cache.get(k)
            if k in ref:
                ref[k][1] += 1
                ref[k][2] = tick
                exp = ref[k][0]
            else:
                exp = None
            assert got == exp
        else:
            v = rng.randint(0, 99)
            cache.put(k, v)
            if k in ref:
                ref[k] = [v, ref[k][1] + 1, tick]
            else:
                if len(ref) == cap:
                    vic = min(ref.keys(), key=lambda x: (ref[x][1], ref[x][2]))
                    del ref[vic]
                ref[k] = [v, 1, tick]
