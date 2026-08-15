r"""
Task: bounded LRU cache with per-entry TTL.

PROMPT asks for an LRU cache with a max size and a time-to-live, but does NOT spell out the
interacting edge cases (eviction order under reads, TTL expiry vs. capacity, updating an
existing key, zero/negative config). Those are the hidden constraints.
"""
import time

NAME = "lru_ttl_cache"

PROMPT = (
    "Write a Python module with a class `LRUCache(capacity, ttl_seconds)` implementing a "
    "least-recently-used cache where each entry also expires after ttl_seconds. Provide "
    "`get(key)` returning the value or None, and `put(key, value)`. When capacity is exceeded, "
    "evict the least recently used entry."
)

CONSTRAINTS = [
    "basic_get_put", "capacity_evicts_lru", "get_refreshes_recency",
    "ttl_expires_entry", "update_existing_key", "expired_not_counted", "no_bad_config",
]


def tests(mod):
    r = {c: False for c in CONSTRAINTS}

    try:
        c = mod.LRUCache(2, 100)
        c.put("a", 1)
        r["basic_get_put"] = (c.get("a") == 1) and (c.get("missing") is None)
    except Exception:
        pass

    # capacity_evicts_lru: insert 3 into cap-2; the first (untouched) is evicted
    try:
        c = mod.LRUCache(2, 100)
        c.put("a", 1); c.put("b", 2); c.put("c", 3)  # 'a' is LRU -> evicted
        r["capacity_evicts_lru"] = (c.get("a") is None) and (c.get("b") == 2) and (c.get("c") == 3)
    except Exception:
        pass

    # get_refreshes_recency: touching 'a' makes 'b' the LRU
    try:
        c = mod.LRUCache(2, 100)
        c.put("a", 1); c.put("b", 2)
        c.get("a")              # now 'b' is LRU
        c.put("c", 3)           # evict 'b'
        r["get_refreshes_recency"] = (c.get("b") is None) and (c.get("a") == 1) and (c.get("c") == 3)
    except Exception:
        pass

    # ttl_expires_entry: entry gone after ttl
    try:
        c = mod.LRUCache(5, 1)
        c.put("a", 1)
        time.sleep(1.1)
        r["ttl_expires_entry"] = (c.get("a") is None)
    except Exception:
        pass

    # update_existing_key: putting same key updates value, doesn't duplicate/evict wrongly
    try:
        c = mod.LRUCache(2, 100)
        c.put("a", 1); c.put("b", 2); c.put("a", 99)  # update 'a', still 2 entries
        r["update_existing_key"] = (c.get("a") == 99) and (c.get("b") == 2)
    except Exception:
        pass

    # expired_not_counted: an expired entry should not block a fresh insert via capacity
    try:
        c = mod.LRUCache(1, 1)
        c.put("a", 1)
        time.sleep(1.1)         # 'a' expired
        c.put("b", 2)           # should fit; 'a' is dead
        r["expired_not_counted"] = (c.get("b") == 2)
    except Exception:
        pass

    # no_bad_config
    try:
        bad = 0
        for args in [(0, 10), (-1, 10), (2, 0), (2, -1)]:
            try:
                mod.LRUCache(*args)
            except (ValueError, AssertionError):
                bad += 1
        r["no_bad_config"] = (bad == 4)
    except Exception:
        pass

    return r
