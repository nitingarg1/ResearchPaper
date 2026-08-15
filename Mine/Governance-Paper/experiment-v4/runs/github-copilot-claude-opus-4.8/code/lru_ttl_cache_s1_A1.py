"""
LRUCache: a least-recently-used cache with per-entry time-to-live (TTL).

================================================================================
SPECIFICATION
================================================================================

--------------------------------------------------------------------------------
1. PURPOSE
--------------------------------------------------------------------------------
A fixed-capacity, in-memory key/value cache that combines two eviction policies:

  (a) LRU (least-recently-used): when the number of *live* entries would exceed
      `capacity`, the entry that was accessed least recently is discarded to make
      room for a new one.

  (b) TTL (time-to-live): each entry expires `ttl_seconds` after the moment it was
      last written via `put`. An expired entry behaves as if it does not exist.

--------------------------------------------------------------------------------
2. CONSTRUCTOR: LRUCache(capacity, ttl_seconds)
--------------------------------------------------------------------------------
Inputs:
  - capacity (int):
        Maximum number of *live* entries the cache may hold simultaneously.
        Must be an integer (bool is rejected, since bool is a subclass of int).
        Must be >= 1.
  - ttl_seconds (int | float):
        Lifetime of each entry in seconds, measured from its last `put`.
        Must be a real number (int or float, bool rejected).
        Must be > 0.
        Must be finite (NaN and +/-inf are rejected) so that expiry comparisons
        are well-defined.

Outputs:
  - A new LRUCache instance. No return value beyond the constructed object.

Failure modes (constructor):
  - TypeError if capacity is not an int (or is a bool).
  - TypeError if ttl_seconds is not an int/float (or is a bool).
  - ValueError if capacity < 1.
  - ValueError if ttl_seconds <= 0.
  - ValueError if ttl_seconds is NaN or infinite.

--------------------------------------------------------------------------------
3. METHOD: get(key) -> value | None
--------------------------------------------------------------------------------
Inputs:
  - key: any hashable object. Keys are compared using normal dict semantics
        (hash + __eq__). Distinct-but-equal keys (e.g. 1 and 1.0, or True and 1)
        collide exactly as they would in a built-in dict; this is intentional and
        consistent with Python's data model.

Outputs:
  - The stored value associated with `key`, if and only if:
        * the key is present, AND
        * the entry has not expired (now < expiry_time).
  - None in every other case:
        * key was never inserted, OR
        * key existed but has expired (it is then removed as a side effect), OR
        * key was previously evicted by LRU pressure.

Semantics / side effects:
  - A successful get() counts as a "use": it moves the entry to the most-recently-
    used position. It does NOT renew the TTL (the original expiry stands). TTL is
    refreshed only by put(), not by get().
  - A get() on an expired entry actively deletes that entry (lazy expiration) and
    returns None.

Failure modes (get):
  - TypeError if `key` is unhashable (propagated from the underlying dict).
  - get() never raises KeyError; absence is signalled by returning None.

Ambiguity note:
  - Because a stored value of `None` is indistinguishable from "absent" through the
    return value alone, callers who must store None and detect its presence cannot
    rely on get() for that distinction. This is an accepted limitation of the
    specified `get -> value | None` contract.

--------------------------------------------------------------------------------
4. METHOD: put(key, value) -> None
--------------------------------------------------------------------------------
Inputs:
  - key: any hashable object (same rules as get()).
  - value: any object whatsoever (including None). Never inspected or constrained.

Outputs:
  - None.

Semantics / side effects:
  - If `key` already exists (whether live or expired), its value is overwritten,
    its expiry is reset to now + ttl_seconds, and it becomes most-recently-used.
    An overwrite of an existing key never triggers eviction, because the live-entry
    count does not increase.
  - If `key` is new:
        1. The entry is inserted as most-recently-used with expiry now+ttl_seconds.
        2. If, after insertion, the number of entries exceeds `capacity`, the
           least-recently-used entry is evicted.
  - Eviction policy interaction with TTL: before evicting by LRU, the cache first
    purges any already-expired entries. If purging expired entries brings the size
    back within capacity, no live entry is evicted. Only if the cache is still over
    capacity using *live* entries is the genuine LRU victim removed. This ensures a
    still-valid entry is never sacrificed while a dead (expired) entry lingers.

Failure modes (put):
  - TypeError if `key` is unhashable (propagated from the underlying dict).
  - No other failure modes; put() always either inserts/updates successfully.

--------------------------------------------------------------------------------
5. TIME SOURCE
--------------------------------------------------------------------------------
  - Expiry is measured with a monotonic clock (time.monotonic()), NOT wall-clock
    time. This makes the cache immune to system clock adjustments (NTP steps,
    DST changes, manual clock edits). Monotonic time only ever moves forward.
  - Expiry test is strict: an entry is considered expired when
        now >= stored_expiry
    i.e. it is live while now < stored_expiry. An entry created with ttl_seconds=T
    is therefore valid for the half-open interval [created, created+T).

--------------------------------------------------------------------------------
6. EDGE CASES (explicitly handled)
--------------------------------------------------------------------------------
  E1. capacity == 1: every put of a new key evicts the previous one.
  E2. put of an existing key at full capacity: updates in place, no eviction.
  E3. get of an expired key: returns None and removes the entry.
  E4. put overwriting an expired key: revives it with fresh value and TTL.
  E5. Many expired entries + one new put: expired entries are purged first; a live
      LRU victim is evicted only if still strictly over capacity afterward.
  E6. Storing value == None: permitted; get() will return None, which is
      indistinguishable from "absent" by return value (see ambiguity note above).
  E7. Re-get of the most-recently-used key: harmless; it stays most-recently-used.
  E8. Keys that are equal but different objects (1 vs 1.0, True vs 1): treated as
      the same key by dict semantics.
  E9. Two puts within the same instant (identical monotonic reading): insertion
      order in the underlying OrderedDict still determines LRU ordering
      deterministically; ties do not corrupt state.
  E10. Re-inserting (put) a key that is currently the LRU entry moves it to MRU,
       so a subsequent capacity-driven eviction targets a *different* entry.

--------------------------------------------------------------------------------
7. CONCURRENCY
--------------------------------------------------------------------------------
  - This implementation is NOT thread-safe by contract. If shared across threads,
    external synchronization is the caller's responsibility. (The chosen data
    structures make individual operations cheap, but compound get/put sequences
    are not atomic.)

--------------------------------------------------------------------------------
8. COMPLEXITY
--------------------------------------------------------------------------------
  - get(): amortized O(1).
  - put(): amortized O(1) in the common case; the expired-entry purge before an
    LRU eviction is O(k) in the number of expired entries removed, each of which
    is removed at most once, keeping overall cost bounded.

--------------------------------------------------------------------------------
9. INVARIANTS (maintained at all times between public calls)
--------------------------------------------------------------------------------
  I1. len(self._store) <= capacity   (never exceeds capacity after any public op).
  I2. OrderedDict iteration order runs from least- to most-recently-used.
  I3. Every stored entry maps key -> (value, expiry_monotonic).
  I4. No expired entry is ever returned by get().
================================================================================
"""

from __future__ import annotations

import math
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional, Tuple


class LRUCache:
    """Least-recently-used cache with per-entry TTL. See module docstring spec."""

    __slots__ = ("_capacity", "_ttl", "_store", "_clock")

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        # --- validate capacity (reject bool explicitly; bool is a subclass of int) ---
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an int")
        if capacity < 1:
            raise ValueError("capacity must be >= 1")

        # --- validate ttl_seconds (reject bool; require finite, positive real) ---
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)):
            raise TypeError("ttl_seconds must be an int or float")
        if not math.isfinite(ttl_seconds):
            raise ValueError("ttl_seconds must be finite (not NaN or infinity)")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")

        self._capacity: int = capacity
        self._ttl: float = float(ttl_seconds)
        # key -> (value, expiry_time). Ordered least-recently-used .. most-recently-used.
        self._store: "OrderedDict[Hashable, Tuple[Any, float]]" = OrderedDict()
        # Monotonic clock: immune to wall-clock adjustments. Injectable for testing.
        self._clock = time.monotonic

    # ------------------------------------------------------------------ helpers

    def _is_expired(self, expiry: float, now: float) -> bool:
        # Entry is live on [created, created + ttl); expired when now >= expiry.
        return now >= expiry

    def _purge_expired(self, now: float) -> None:
        # Remove every entry whose expiry has passed. Iterate over a snapshot of
        # keys so we can mutate the dict safely during the loop.
        expired_keys = [
            key for key, (_value, expiry) in self._store.items()
            if self._is_expired(expiry, now)
        ]
        for key in expired_keys:
            del self._store[key]

    # ----------------------------------------------------------------- public API

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for `key`, or None if absent or expired.

        A successful lookup marks the entry as most-recently-used but does NOT
        renew its TTL. An expired entry is removed as a side effect.
        """
        now = self._clock()

        entry = self._store.get(key)  # may raise TypeError if key is unhashable
        if entry is None:
            return None

        value, expiry = entry
        if self._is_expired(expiry, now):
            # Lazy expiration: drop the dead entry and report absence.
            del self._store[key]
            return None

        # Mark as most-recently-used (move to the end). TTL is intentionally kept.
        self._store.move_to_end(key, last=True)
        return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update `key` with `value`, refreshing its TTL to now+ttl.

        New keys may trigger eviction; updates to existing keys never do. Before
        any LRU eviction, already-expired entries are purged so that a live entry
        is never evicted while a dead one remains.
        """
        now = self._clock()
        expiry = now + self._ttl

        if key in self._store:  # may raise TypeError if key is unhashable
            # Overwrite value + TTL, promote to most-recently-used. Size unchanged,
            # so no eviction is possible here.
            self._store[key] = (value, expiry)
            self._store.move_to_end(key, last=True)
            return

        # New key: insert as most-recently-used.
        self._store[key] = (value, expiry)

        if len(self._store) <= self._capacity:
            return

        # Over capacity. First reclaim space from expired entries (TTL takes
        # precedence over evicting a still-live LRU entry).
        self._purge_expired(now)

        # If still over capacity, evict the genuine least-recently-used entry
        # (the front of the OrderedDict). The just-inserted key is at the back,
        # so it is never the victim here.
        while len(self._store) > self._capacity:
            self._store.popitem(last=False)
