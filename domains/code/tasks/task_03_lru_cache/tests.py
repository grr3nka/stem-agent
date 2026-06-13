"""Grader for task_03_lru_cache. Imported as `solution`."""

import pytest

from solution import LRUCache


def test_basic_get_put():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1
    assert c.get(2) == 2


def test_missing_returns_minus_one():
    c = LRUCache(2)
    assert c.get(42) == -1


def test_eviction():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    c.put(3, 3)  # evicts key 1
    assert c.get(1) == -1
    assert c.get(3) == 3


def test_get_refreshes_recency():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    c.get(1)     # 1 is now most recent
    c.put(3, 3)  # so 2 gets evicted, not 1
    assert c.get(2) == -1
    assert c.get(1) == 1
    assert c.get(3) == 3


def test_put_updates_existing():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    c.put(1, 10)  # update + refresh
    c.put(3, 3)   # evicts 2
    assert c.get(1) == 10
    assert c.get(2) == -1
    assert c.get(3) == 3


def test_capacity_one():
    c = LRUCache(1)
    c.put(1, 1)
    assert c.get(1) == 1
    c.put(2, 2)  # evicts 1
    assert c.get(1) == -1
    assert c.get(2) == 2


def test_invalid_capacity_raises():
    for bad in [0, -1, True, 1.5]:
        with pytest.raises(ValueError):
            LRUCache(bad)
