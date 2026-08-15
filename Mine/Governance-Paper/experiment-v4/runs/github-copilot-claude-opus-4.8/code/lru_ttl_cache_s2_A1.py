"""
LRUCache: A Least-Recently-Used cache with per-entry time-to-live (TTL) expiration.

================================================================================
SPECIFICATION
================================================================================

OVERVIEW
--------
A bounded, in-memory key-value cache that combines two independent eviction
mechanisms:
  1. CAPACITY-based LRU eviction: when the number of live entries would exceed
     `capacity`, the least-recently-used entry is evicted.
  2. TTL-based expiration: each entry expires `ttl_seconds` after the moment it
     was last written via put(). An expired entry is logically absent.

These two mechanisms are orthogonal but interact (see INTERACTIONS below).

--------------------------------------------------------------------------------
CONSTRUCTOR: LRUCache(capacity, ttl_seconds)
--------------------------------------------------------------------------------
INPUTS
  capacity     : int. The maximum number of *live* entries the cache may hold.
                 Must be an integer >= 1.
  ttl_seconds  : int | float. The lifetime of an entry in seconds, measured from
                 the time of its most recent put(). Must be a real number > 0.
                 May be float('inf') to indicate "never expires by TTL"
                 (capacity-based LRU eviction still applies).

FAILURE MODES (constructor)
  - capacity is not an int (bool is explicitly rejected, since bool is a subclass
    of int but is not a meaningful capacity)        -> TypeError
  - capacity < 1                                     -> ValueError
  - ttl_seconds is not int/float (bool rejected)     -> TypeError
  - ttl_seconds is NaN                               -> ValueError
  - ttl_seconds <= 0                                 -> ValueError

--------------------------------------------------------------------------------
METHOD: get(key) -> value | None
--------------------------------------------------------------------------------
INPUTS
  key : any hashable object. (Unhashable keys raise TypeError, propagated from
        the underlying dict lookup -- this is consistent with normal dict usage.)

OUTPUTS
  - The stored value if the key is present AND not expired.
  - None if the key is absent OR has expired.

SEMANTICS
  - A successful get() (key present and live) counts as a USE: it marks the entry
    as the most-recently-used and does NOT refresh the TTL. TTL is anchored only
    to put().
  - If the key is present but expired at the time of the call, the entry is
    treated as absent: it is removed (lazy expiration) and None is returned. An
    expired entry is NOT counted as a use.

AMBIGUITY / DESIGN DECISIONS
  - None is a legal value to store. Because get() returns None for "absent or
    expired", a returned None is indistinguishable from a stored None via get()
    alone. This is an accepted and documented limitation of the required API
    (the spec says get returns "the value or None"). Callers needing to
    distinguish must avoid storing None.
  - get() does NOT raise on a missing key; it returns None (cache-miss
    semantics), unlike dict.__getitem__.

FAILURE MODES (get)
  - key is unhashable -> TypeError (propagated from dict).

--------------------------------------------------------------------------------
METHOD: put(key, value) -> None
--------------------------------------------------------------------------------
INPUTS
  key   : any hashable object.
  value : any object (including None).

OUTPUTS
  - None.

SEMANTICS
  - Inserts a new entry or overwrites an existing one.
  - Sets/refreshes the entry's expiration to now + ttl_seconds.
  - Marks the entry as the most-recently-used.
  - CAPACITY ENFORCEMENT (order is significant):
      1. Apply the write (insert or overwrite), updating recency + expiry.
      2. Opportunistically purge any already-expired entries (they are not "live"
         and should not be counted toward capacity, nor evicted in place of a
         live entry).
      3. While the number of live entries exceeds `capacity`, evict the
         least-recently-used live entry until size == capacity.
    Rationale: overwriting an existing key must never evict a different key,
    and expired entries must never cause a live entry to be evicted.

FAILURE MODES (put)
  - key is unhashable -> TypeError (propagated from dict).

--------------------------------------------------------------------------------
EDGE CASES (exhaustive)
--------------------------------------------------------------------------------
1.  capacity == 1: every put of a new key evicts the previously held key
    (unless the same key is overwritten).
2.  Overwriting an existing key: updates value, refreshes TTL, promotes to MRU,
    and does NOT change the live-entry count -> no eviction of other keys.
3.  get() on an expired key: returns None and removes the entry. A subsequent
    get() of the same key also returns None (it is gone).
4.  put() of a key whose previous entry had expired: behaves as a fresh insert;
    the stale expired entry is replaced.
5.  Storing value == None: allowed; round-trips through internal storage, but
    get() cannot distinguish it from a miss (see AMBIGUITY above).
6.  ttl_seconds == inf: TTL expiration never triggers; cache behaves as a pure
    capacity-bounded LRU.
7.  Many expired entries pushing nominal size above capacity: expired entries are
    purged before LRU eviction, so live data is preserved up to `capacity`.
8.  All entries expired: get() of any key returns None; cache effectively empty.
9.  Repeated get()s reorder recency deterministically; the most recently
    *touched* (get or put) live entry is the last to be evicted.
10. Clock is read once per public call (a single "now") so that, within a single
    call, all expiry comparisons are consistent.
11. Time source uses a monotonic clock so that wall-clock adjustments (NTP, DST,
    manual changes) cannot make entries appear to live longer/shorter or expire
    out of order. This means TTL is "elapsed real time since put", not tied to
    calendar time.
12. Exactly-at-expiry boundary: an entry is considered expired when
    now >= expires_at (i.e., the TTL window is half-open [created, expires_at)).
    At the precise boundary the entry is treated as expired.

--------------------------------------------------------------------------------
INTERACTIONS BETWEEN REQUIREMENTS
--------------------------------------------------------------------------------
A. LRU vs TTL: An entry can leave the cache for either reason. TTL removal is
   lazy (checked on access and during put's purge step); it is not a background
   timer. Thus an expired-but-untouched entry may physically remain in the
   internal structure until the next put() purge or an access, but it is NEVER
   observable via get() (always reported as a miss once expired).
B. Capacity counts only LIVE entries: expired entries are purged before any
   capacity-driven eviction, guaranteeing the cache never evicts a live entry
   while an expired one still occupies a slot.
C. Recency on get: a live get() promotes the entry, directly affecting which
   entry is evicted next under capacity pressure. An expired get() does not
   promote (the entry is removed instead).
D. TTL anchored to put only: get() never extends lifetime; only put() (re)starts
   the TTL clock. This keeps "least recently used" (recency) and "time to live"
   (age since write) as distinct, non-conflated concepts.

--------------------------------------------------------------------------------
COMPLEXITY & THREAD-SAFETY
--------------------------------------------------------------------------------
  - get() and put() are amortized O(1) for the core operations, backed by an
    OrderedDict (hash map + doubly linked list). The opportunistic purge in put()
    is O(k) in the number of currently-expired entries removed; each entry is
    purged at most once, so this is amortized O(1) per entry over its lifetime.
  - A reentrant lock (RLock) guards all mutating/observing operations, making the
    cache safe for concurrent use from multiple threads.
================================================================================
"""

from __future__ import annotations

import math
import threading
from collections import OrderedDict
from time import monotonic
from typing import Any, Hashable, Optional, Tuple


class LRUCache:
    """A least-recently-used cache with per-entry TTL expiration.

    See the module docstring for the full specification.
    """

    __slots__ = ("_capacity", "_ttl", "_store", "_lock", "_clock")

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        # --- Validate capacity ---
        # Reject bool explicitly: bool is a subclass of int, but True/False are
        # not meaningful capacities and almost certainly indicate a caller error.
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError(
                f"capacity must be an int, got {type(capacity).__name__}"
            )
        if capacity < 1:
            raise ValueError(f"capacity must be >= 1, got {capacity}")

        # --- Validate ttl_seconds ---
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

        # Maps key -> (value, expires_at). Ordered by recency: the LEFTMOST item
        # (front) is the least-recently-used; the RIGHTMOST (back) is the most
        # recently used.
        self._store: "OrderedDict[Hashable, Tuple[Any, float]]" = OrderedDict()

        # Reentrant so internal helpers can be called while the lock is held.
        self._lock = threading.RLock()

        # Monotonic clock: immune to wall-clock adjustments; measures elapsed
        # real time. Stored as an attribute to ease testing/substitution.
        self._clock = monotonic

    # ---------------------------------------------------------------- helpers

    def _is_expired(self, expires_at: float, now: float) -> bool:
        """Return True if an entry with the given expiry is expired at `now`.

        The TTL window is half-open: an entry is expired when now >= expires_at.
        With ttl == inf, expires_at == inf and this is never True.
        """
        return now >= expires_at

    def _purge_expired(self, now: float) -> None:
        """Remove all currently-expired entries.

        Called under the lock during put() so that capacity accounting reflects
        only LIVE entries, ensuring expired entries are never evicted in place of
        live ones. Iterates over a snapshot of items to allow safe deletion.
        """
        if self._ttl == math.inf:
            # Fast path: nothing can expire.
            return
        expired_keys = [
            key
            for key, (_value, expires_at) in self._store.items()
            if self._is_expired(expires_at, now)
        ]
        for key in expired_keys:
            # Use pop with default to be robust against concurrent shape changes
            # (shouldn't occur under the lock, but defensive and cheap).
            self._store.pop(key, None)

    def _evict_to_capacity(self) -> None:
        """Evict least-recently-used LIVE entries until size <= capacity.

        Must be called AFTER _purge_expired so only live entries remain, and
        therefore only live entries are ever evicted.
        """
        while len(self._store) > self._capacity:
            # popitem(last=False) removes the front item = least recently used.
            self._store.popitem(last=False)

    # ------------------------------------------------------------ public API

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for `key`, or None if absent or expired.

        A successful (live) lookup promotes the entry to most-recently-used and
        does NOT refresh its TTL. An expired entry is removed and reported as a
        miss (None).
        """
        with self._lock:
            now = self._clock()
            entry = self._store.get(key)
            if entry is None:
                return None

            value, expires_at = entry
            if self._is_expired(expires_at, now):
                # Lazy expiration: drop it and report a miss. Not a "use".
                self._store.pop(key, None)
                return None

            # Live hit: promote to MRU (move to back). TTL is unchanged.
            self._store.move_to_end(key, last=True)
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or overwrite `key` with `value`, (re)starting its TTL.

        Ordering of operations (see spec, put SEMANTICS):
          1. Write the entry (insert/overwrite), set expiry = now + ttl, mark MRU.
          2. Purge already-expired entries.
          3. Evict LRU live entries until size <= capacity.
        This guarantees that overwriting a key never evicts another key, and that
        expired entries are never evicted in place of live ones.
        """
        with self._lock:
            now = self._clock()
            expires_at = math.inf if self._ttl == math.inf else now + self._ttl

            # Step 1: write + promote. Assigning then moving to end makes the key
            # the most-recently-used regardless of prior presence.
            self._store[key] = (value, expires_at)
            self._store.move_to_end(key, last=True)

            # Step 2: remove expired entries so they don't count toward capacity.
            self._purge_expired(now)

            # Step 3: enforce capacity on the remaining live entries.
            self._evict_to_capacity()

    # ----------------------------------------------------- optional niceties

    def __len__(self) -> int:
        """Number of LIVE entries currently in the cache.

        Performs a purge of expired entries first so the count reflects only
        entries that get() would return.
        """
        with self._lock:
            now = self._clock()
            self._purge_expired(now)
            return len(self._store)

    def __contains__(self, key: Hashable) -> bool:
        """True if `key` is present and not expired. Does NOT promote recency.

        Implemented to be consistent with get()'s visibility semantics while
        deliberately avoiding the recency side effect (membership testing should
        not count as a use).
        """
        with self._lock:
            now = self._clock()
            entry = self._store.get(key)
            if entry is None:
                return False
            _value, expires_at = entry
            if self._is_expired(expires_at, now):
                self._store.pop(key, None)
                return False
            return True
