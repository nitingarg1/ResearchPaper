"""
LRUCache: A least-recently-used cache with per-entry time-to-live (TTL) expiration.

================================================================================
SPECIFICATION
================================================================================

OVERVIEW
--------
A fixed-capacity cache mapping keys to values. Two independent eviction forces:
  1. CAPACITY (LRU): when the number of live entries would exceed `capacity`,
     the least-recently-used entry is evicted to make room.
  2. TTL (time): every entry has an absolute expiry timestamp = (insertion time
     + ttl_seconds). Once the current time passes that timestamp, the entry is
     considered expired and behaves as if absent.

These two forces interact: see "INTERACTIONS" below.

--------------------------------------------------------------------------------
CONSTRUCTOR: LRUCache(capacity, ttl_seconds)
--------------------------------------------------------------------------------
INPUTS
  capacity : int
      Maximum number of LIVE entries the cache may hold simultaneously.
  ttl_seconds : int | float
      Lifetime of each entry in seconds, measured from the moment it is
      inserted (or last overwritten) via put().

VALIDATION / FAILURE MODES (constructor)
  - capacity must be an int (bool is rejected, since bool is a subclass of int
    but is conceptually not a valid capacity). Non-int -> TypeError.
  - capacity must be >= 1. capacity <= 0 -> ValueError.
        Rationale: a zero/negative-capacity cache can never store anything;
        treating this as a usage error is clearer than silently no-op'ing.
  - ttl_seconds must be an int or float (bool rejected; NaN rejected).
        Non-number -> TypeError. NaN -> ValueError.
  - ttl_seconds must be > 0. ttl_seconds <= 0 -> ValueError.
        Rationale: a TTL of 0 (or negative) means every entry is born expired,
        making the cache useless; treat as a usage error.
  - ttl_seconds may be math.inf to mean "never expire by time" (pure LRU). This
    is explicitly allowed (inf > 0 and is not NaN).

--------------------------------------------------------------------------------
TIME SOURCE
--------------------------------------------------------------------------------
  - Uses time.monotonic() as the clock. Monotonic is required because it is not
    affected by wall-clock adjustments (NTP, DST, manual changes), which would
    otherwise corrupt TTL reasoning.
  - "now" is sampled ONCE per public operation, at the start of that operation,
    so all expiry comparisons within a single get()/put() are consistent.
  - An optional `time_func` parameter (defaulting to time.monotonic) is provided
    to allow deterministic testing. It must be a zero-argument callable returning
    a number. If supplied and not callable -> TypeError.

--------------------------------------------------------------------------------
METHOD: get(key) -> value | None
--------------------------------------------------------------------------------
INPUTS
  key : any hashable object.

OUTPUTS
  - Returns the stored value if the key exists AND has not expired.
  - Returns None otherwise (key absent, or key present but expired).

BEHAVIOR
  - On a hit (present and not expired): the entry is marked as most-recently-used.
    The TTL/expiry is NOT refreshed on read (read does not extend lifetime);
    only put() (re)sets the expiry. (This is the common, predictable LRU+TTL
    semantic; refresh-on-read is intentionally NOT done.)
  - On encountering an expired entry during get(): the expired entry is removed
    (lazy eviction) and None is returned.

FAILURE MODES (get)
  - key not hashable -> TypeError (propagated from dict lookup). This mirrors
    standard dict behavior and is not caught/suppressed.

AMBIGUITY RESOLVED
  - Because values may legitimately be None, a return of None from get() does
    NOT, by itself, distinguish "missing/expired" from "stored value is None".
    This is documented as accepted behavior for the required `get -> value|None`
    contract. (A sentinel-based API would be needed to disambiguate, which is
    outside the required interface.)

--------------------------------------------------------------------------------
METHOD: put(key, value) -> None
--------------------------------------------------------------------------------
INPUTS
  key   : any hashable object.
  value : any object (including None).

BEHAVIOR
  - Sets/overwrites the value for `key` and sets its expiry to now + ttl_seconds.
  - Marks the entry as most-recently-used.
  - If `key` already existed (live or expired), it is updated in place and moved
    to most-recently-used; this does NOT count as inserting a new distinct entry
    for capacity purposes (it replaces the existing slot).
  - If `key` is new and inserting it would exceed `capacity`:
        1. First, opportunistically purge any already-expired entries (they are
           dead and should not cause eviction of live LRU entries).
        2. If still at capacity after purging, evict the least-recently-used
           LIVE entry (the oldest in recency order) to make room.
        3. Then insert the new entry as most-recently-used.

FAILURE MODES (put)
  - key not hashable -> TypeError (propagated). Not suppressed.

--------------------------------------------------------------------------------
EDGE CASES (enumerated)
--------------------------------------------------------------------------------
  E1. get() on empty cache -> None.
  E2. get() on a key that never existed -> None.
  E3. get() on a key whose entry has expired -> None, and the entry is removed.
  E4. put() overwriting an existing key updates value and resets its TTL, and
      promotes it to MRU; size does not grow.
  E5. put() a new key when at capacity with all entries live -> the LRU live
      entry is evicted; size stays == capacity.
  E6. put() a new key when at capacity but some entries are expired -> expired
      entries are purged first; a live entry is evicted only if still needed.
  E7. capacity == 1 -> each new distinct key evicts the previous one.
  E8. ttl == math.inf -> entries never expire by time; behaves as pure LRU.
  E9. A get() that promotes a key changes which entry is "least recently used"
      for subsequent capacity evictions.
  E10. Inserting the SAME key repeatedly never triggers capacity eviction of
       other keys (it reuses its own slot).
  E11. Reading an expired entry then immediately put()'ing the same key creates
       a fresh live entry (expiry reset).
  E12. Two entries with identical insertion times are ordered by insertion/
       access sequence (dict/OrderedDict insertion order), which is well-defined.
  E13. Expiry boundary: an entry is expired when now > expiry (strictly greater).
       Exactly at now == expiry the entry is still considered LIVE. (Choosing a
       definite rule avoids ambiguity; "expired" requires the deadline to be
       strictly passed.)

--------------------------------------------------------------------------------
INTERACTIONS BETWEEN REQUIREMENTS
--------------------------------------------------------------------------------
  I1. TTL vs LRU eviction order: When making room in put(), expired entries are
      purged BEFORE evicting any live LRU entry. This ensures we never throw away
      a still-valid (live) least-recently-used entry while dead entries occupy
      slots. Capacity counts only entries currently present in the structure,
      but expired-but-not-yet-purged entries do still occupy a slot until purged
      or accessed; the purge-first policy keeps capacity meaningful for LIVE data.
  I2. Read promotion vs expiry: expiry is checked FIRST on get(); only a live
      entry is promoted to MRU. An expired entry is removed instead of promoted.
  I3. Overwrite vs capacity: overwriting an existing key is never an eviction
      event for other keys, because the key reuses its slot (I10/E10).
  I4. now-sampling consistency: a single sampled `now` per operation guarantees
      that, within one call, an entry cannot be simultaneously treated as both
      live and expired.

--------------------------------------------------------------------------------
COMPLEXITY
--------------------------------------------------------------------------------
  - get(): O(1) amortized (dict lookup + move-to-end).
  - put(): O(1) amortized for the insert/overwrite path; the opportunistic purge
    in the eviction path is O(k) in the number of expired entries scanned from
    the LRU end, but those entries are removed, so total purge work is amortized
    O(1) per inserted entry over the cache's lifetime.

--------------------------------------------------------------------------------
THREAD SAFETY
--------------------------------------------------------------------------------
  - NOT thread-safe. External synchronization is required for concurrent use.
    (Out of scope for the required interface; documented to prevent misuse.)
"""

from __future__ import annotations

import math
import time
from collections import OrderedDict
from typing import Any, Callable, Optional


class LRUCache:
    """Least-recently-used cache with per-entry TTL expiration.

    See the module-level specification for full semantics, edge cases, and
    failure modes.
    """

    __slots__ = ("_capacity", "_ttl", "_time_func", "_store")

    def __init__(
        self,
        capacity: int,
        ttl_seconds: float,
        time_func: Callable[[], float] = time.monotonic,
    ) -> None:
        # --- validate capacity ---
        # Reject bool explicitly: it is an int subclass but not a valid capacity.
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

        # --- validate time_func ---
        if not callable(time_func):
            raise TypeError("time_func must be a zero-argument callable")

        self._capacity: int = capacity
        self._ttl: float = float(ttl_seconds)
        self._time_func: Callable[[], float] = time_func

        # Maps key -> (value, expiry_timestamp). Insertion order in the
        # OrderedDict encodes recency: the leftmost item is least-recently-used,
        # the rightmost is most-recently-used.
        self._store: "OrderedDict[Any, tuple[Any, float]]" = OrderedDict()

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    def _is_expired(self, expiry: float, now: float) -> bool:
        # Per spec E13: expired only when the deadline is strictly passed.
        return now > expiry

    def _purge_expired_from_lru_end(self, now: float) -> None:
        """Remove expired entries starting from the least-recently-used end.

        Stops at the first live entry encountered. This is the opportunistic
        purge used to free slots before a capacity eviction (spec I1/E6).
        Entries that are expired but live further toward the MRU end are still
        cleaned lazily on access; scanning from the LRU end keeps this O(k) in
        the number actually removed.
        """
        store = self._store
        while store:
            # Peek the least-recently-used entry without reordering.
            key = next(iter(store))
            _value, expiry = store[key]
            if self._is_expired(expiry, now):
                del store[key]
            else:
                break

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def get(self, key: Any) -> Optional[Any]:
        """Return the value for `key`, or None if absent or expired.

        On a live hit, the entry is promoted to most-recently-used. TTL is not
        refreshed on read. An expired entry is removed and None is returned.
        """
        now = self._time_func()
        store = self._store

        entry = store.get(key)
        if entry is None:
            return None

        value, expiry = entry
        if self._is_expired(expiry, now):
            # Lazy eviction of the expired entry (spec E3).
            del store[key]
            return None

        # Live hit: promote to MRU (spec: read promotes recency, not TTL).
        store.move_to_end(key, last=True)
        return value

    def put(self, key: Any, value: Any) -> None:
        """Insert or overwrite `key` with `value`, (re)setting its TTL.

        Promotes the entry to most-recently-used. If inserting a new key would
        exceed capacity, expired entries are purged first and, if still needed,
        the least-recently-used live entry is evicted (spec E4-E6, I1, I3).
        """
        now = self._time_func()
        store = self._store
        expiry = now + self._ttl  # now + inf == inf, i.e. never expires.

        if key in store:
            # Overwrite path: update value + expiry, promote to MRU. Does not
            # affect other keys' capacity (spec E4, I3).
            store[key] = (value, expiry)
            store.move_to_end(key, last=True)
            return

        # New-key path: ensure room before inserting.
        if len(store) >= self._capacity:
            # Step 1: purge dead entries from the LRU end (spec I1/E6).
            self._purge_expired_from_lru_end(now)
            # Step 2: if still full of live entries, evict the LRU one (E5).
            if len(store) >= self._capacity:
                store.popitem(last=False)  # remove least-recently-used

        # Step 3: insert as most-recently-used.
        store[key] = (value, expiry)
        # New keys are appended at the MRU end by default; no move needed.
