"""
LRU Cache with Per-Entry TTL Expiration
========================================

SPECIFICATION
-------------

Overview
~~~~~~~~
A fixed-capacity cache that combines two independent eviction mechanisms:
  1. LRU (Least Recently Used): when the number of *live* entries would exceed
     `capacity`, the least-recently-used entry is evicted to make room.
  2. TTL (Time To Live): every entry expires `ttl_seconds` after the moment it
     was inserted (or last refreshed by a `put`). Expired entries are treated as
     if they do not exist.

Public interface
~~~~~~~~~~~~~~~~~
  - LRUCache(capacity, ttl_seconds)
  - get(key) -> value | None
  - put(key, value) -> None

----------------------------------------------------------------------------
CONSTRUCTOR: LRUCache(capacity, ttl_seconds)
----------------------------------------------------------------------------
Inputs:
  - capacity (int):
      Maximum number of simultaneously-live entries the cache may hold.
      Must be an integer (bool is rejected: bool is a subclass of int but is
      not a meaningful capacity).
      Must be >= 1. A capacity of 0 (a cache that can never hold anything) is
      considered a usage error and is rejected, because every put would be an
      immediate eviction and that almost certainly indicates a bug at the call
      site. If a no-op cache is genuinely desired the caller can special-case it.
  - ttl_seconds (int | float):
      The lifetime of each entry, in seconds, measured from insertion time.
      Must be a real number (int or float; bool rejected).
      Must be > 0. A non-positive TTL would mean entries expire at or before the
      instant they are written (never retrievable), which is treated as a usage
      error. NaN is rejected. +inf is permitted and means "never expires by
      time" (the cache then behaves as a pure LRU cache).

Outputs / effects:
  - Returns a new, empty cache instance.

Failure modes:
  - TypeError if capacity is not an int (or is a bool).
  - TypeError if ttl_seconds is not an int/float (or is a bool).
  - ValueError if capacity < 1.
  - ValueError if ttl_seconds <= 0 or is NaN.

----------------------------------------------------------------------------
METHOD: put(key, value) -> None
----------------------------------------------------------------------------
Inputs:
  - key: any hashable object. Used as a dictionary key.
  - value: any object, stored verbatim. `None` is a legal value and is stored;
      note this creates ambiguity for `get` (see get's contract / edge cases).

Behavior:
  - The current time is sampled once at the start of the call ("now").
  - Insertion / refresh semantics:
      * If `key` is absent (or present but already expired), a new entry is
        created with expiry = now + ttl_seconds and marked most-recently-used.
      * If `key` is present and still live, its value is overwritten, its expiry
        is reset to now + ttl_seconds (a put fully refreshes the TTL), and it is
        marked most-recently-used.
  - Capacity enforcement:
      * Conceptually, expired entries do not count toward capacity. Before
        deciding on eviction, all entries that are expired as of "now" are
        purged. This means a put may resurrect capacity occupied only by stale
        entries without evicting any live entry.
      * After inserting/refreshing, if the number of live entries exceeds
        `capacity`, evict exactly one entry: the least-recently-used live entry.
        Because we purge first and insert one entry, at most one eviction per
        put is ever required.
      * The just-inserted/just-refreshed key is the most-recently-used entry and
        is therefore never the one evicted by its own put.

Outputs / effects:
  - Returns None.
  - Mutates internal state: entry table and recency order.

Failure modes:
  - TypeError if key is not hashable (raised by the underlying dict).
  - No other failures; any value is accepted.

Idempotency / interactions:
  - Repeated puts of the same key keep it live and recent indefinitely
    (each put restarts its TTL).

----------------------------------------------------------------------------
METHOD: get(key) -> value | None
----------------------------------------------------------------------------
Inputs:
  - key: any hashable object.

Behavior:
  - The current time is sampled once at the start of the call ("now").
  - If `key` is not present: return None. No state change.
  - If `key` is present but expired (expiry <= now): the entry is removed
    (lazy expiration) and None is returned. This is an observable cleanup.
  - If `key` is present and live (expiry > now): mark it most-recently-used and
    return its stored value.

Outputs:
  - The stored value when the key is live.
  - None when the key is absent or expired.

Edge cases / known ambiguity:
  - A stored value of `None` is indistinguishable from "absent/expired" via the
    return value of `get`, by design of the required signature. Callers needing
    to disambiguate must use a sentinel value instead of None. This is an
    accepted limitation of the specified API, not a bug.

Failure modes:
  - TypeError if key is not hashable (raised by the underlying dict).

----------------------------------------------------------------------------
CROSS-CUTTING CONCERNS / EDGE CASES
----------------------------------------------------------------------------
Time source:
  - A monotonic clock (time.monotonic) is used so that wall-clock adjustments
    (NTP, DST, manual changes) cannot make entries appear to expire early or
    live forever. TTL is a duration, and monotonic time is the correct basis
    for durations.
  - Expiration test is strict: an entry is expired when now >= expiry, i.e.
    expiry <= now. An entry retrieved at exactly its expiry instant is
    considered expired. (With monotonic float time, exact equality is
    effectively never hit in practice; the rule is defined for completeness.)

Boundary on capacity == number of live entries:
  - Inserting a brand-new key when there are exactly `capacity` live entries
    triggers exactly one LRU eviction. Inserting/refreshing an *existing* live
    key never grows the live-set size and therefore never evicts.

Recency definition:
  - Both get (on a live hit) and put (insert or refresh) count as "use" and move
    the key to most-recently-used. A get that misses (absent/expired) and a put
    that only purges do not promote any surviving key's recency beyond the
    normal rules above.

Eviction vs. expiration ordering inside put:
  - Purge-expired happens first, then insert/refresh, then (if still over
    capacity) LRU-evict. Doing it in this order guarantees we never evict a live
    entry while a dead one is still occupying a slot.

Concurrency:
  - This implementation is NOT thread-safe. Concurrent access from multiple
    threads requires external synchronization. (No locking is added so the
    single-thread path stays allocation- and contention-free.)

Determinism:
  - Given a fixed sequence of operations and timings, behavior is fully
    deterministic. Ordering of entries is maintained by an insertion-ordered
    mapping (OrderedDict), with explicit move-to-end on use.

Complexity:
  - get: O(1) amortized.
  - put: O(1) amortized, except the expired-purge step which is O(k) in the
    number of entries that have expired since they were last touched. Each entry
    is purged at most once per lifetime, so the amortized cost remains O(1) per
    operation.
"""

from __future__ import annotations

import math
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional


class LRUCache:
    """A least-recently-used cache with per-entry TTL expiration.

    See module docstring for the full specification.
    """

    __slots__ = ("_capacity", "_ttl", "_data", "_clock")

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        # --- validate capacity ---
        # Reject bool explicitly: bool is a subclass of int but not a valid capacity.
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError(
                f"capacity must be an int, got {type(capacity).__name__}"
            )
        if capacity < 1:
            raise ValueError(f"capacity must be >= 1, got {capacity}")

        # --- validate ttl_seconds ---
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)):
            raise TypeError(
                f"ttl_seconds must be an int or float, got {type(ttl_seconds).__name__}"
            )
        if math.isnan(ttl_seconds):
            raise ValueError("ttl_seconds must not be NaN")
        if ttl_seconds <= 0:
            raise ValueError(f"ttl_seconds must be > 0, got {ttl_seconds}")

        self._capacity: int = capacity
        self._ttl: float = float(ttl_seconds)
        # Maps key -> (value, expiry_time). Insertion order encodes recency:
        # leftmost == least-recently-used, rightmost == most-recently-used.
        self._data: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        # Monotonic clock for duration-correct expiry.
        self._clock = time.monotonic

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the live value for `key`, or None if absent/expired."""
        now = self._clock()

        entry = self._data.get(key)
        if entry is None:
            return None

        value, expiry = entry
        if expiry <= now:
            # Lazy expiration: remove the dead entry and report a miss.
            del self._data[key]
            return None

        # Live hit: promote to most-recently-used.
        self._data.move_to_end(key)
        return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or refresh `key` -> `value`, enforcing TTL and capacity."""
        now = self._clock()
        expiry = now + self._ttl  # now + inf == inf, so infinite TTL never expires.

        # 1) Purge entries that are dead as of `now` so they do not count toward
        #    capacity. Collect first to avoid mutating during iteration.
        expired_keys = [k for k, (_v, exp) in self._data.items() if exp <= now]
        for k in expired_keys:
            del self._data[k]

        # 2) Insert or refresh. Either way the key becomes most-recently-used
        #    and its TTL is reset.
        if key in self._data:
            self._data[key] = (value, expiry)
            self._data.move_to_end(key)
        else:
            self._data[key] = (value, expiry)  # appended at MRU end by default

        # 3) Enforce capacity. At most one live entry can be over the limit,
        #    because we purged dead entries and added exactly one. The evicted
        #    entry is the leftmost (least-recently-used), never the key we just
        #    wrote (it sits at the MRU end).
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)
