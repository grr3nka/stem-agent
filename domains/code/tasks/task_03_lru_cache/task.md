# LRU cache

Implement a class `LRUCache` in a module imported as `solution`.

- `LRUCache(capacity)` — `capacity` is a positive integer; anything else
  (zero, negative, non-int, `bool`) raises `ValueError`.
- `get(key)` returns the value, or `-1` if the key isn't present. A successful
  get counts as a use (it refreshes recency).
- `put(key, value)` inserts or updates. Updating an existing key refreshes it.
  When the cache grows past `capacity`, evict the least recently used key.

Behaves like the classic O(1) LRU cache.
