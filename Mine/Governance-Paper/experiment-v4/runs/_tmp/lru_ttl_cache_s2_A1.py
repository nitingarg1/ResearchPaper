"""
[SPECIFICATION]

LRUCache(capacity: int, ttl_seconds: float)
─────────────────────────────────────────────

A cache that:
  • holds at most `capacity` entries;
  • each entry expires `ttl_seconds` after its last put() or get()-hit;
  • evicts the least-recently-used entry when the cache is at capacity and a
    new entry needs to be inserted (after first purging already-expired entries).

All timing uses time.monotonic() so that wall-clock adjustments (NTP, DST,
manual changes) never prematurely expire or retain entries.

─────────────────────────────────
INPUTS

  capacity (int)
      Maximum number of entries the cache may hold.  Must be ≥ 1.

  ttl_seconds (float | int)
      Time-to-live in monotonic seconds.  Each entry is considered expired
      once this duration has elapsed since the last put() or get()-hit.
      Must be > 0.

─────────────────────────────────
OPERATIONS

  get(key) -> value | None
      • Returns the stored value when `key` exists and its TTL has NOT elapsed.
        The entry is promoted to “most recently used”.
      • Returns None when `key` is absent OR its TTL has elapsed (lazy removal).
      ⚠️ Since None is also returned for a stored‑None value, callers that
         store None cannot distinguish “key missing” from “key present with
         value None” through this API.  This is a documented limitation of the
         interface.

  put(key, value) -> None
      • If `key` already exists: overwrite the value, reset the TTL,
        promote to “most recently used”.
      • If `key` does not exist:
          1. Purge any entries whose TTL has elapsed.
          2. If still at capacity, evict the single least-recently-used entry
             (the one at the front of the internal order among the remaining
             non-expired entries).
          3. Insert the new entry with a fresh TTL, marking it most‑recently-used.
      • Never raises on normal operation.

─────────────────────────────────
EDGE CASES & FAILURE MODES

  1. capacity < 1            → raises ValueError("capacity must be >= 1")
  2. ttl_seconds <= 0        → raises ValueError("ttl_seconds must be > 0")
  3. capacity == 1 works correctly: every put of a new key evicts the prior
     entry (if not expired).
  4. Storing value=None: get() returns None, which is ambiguous with
     “key not found”.  Documented; no workaround offered at this API level.
  5. Key is None: valid — Python dicts accept None as a key.
  6. Unhashable key: Python raises TypeError naturally; not caught.
  7. All entries expired on put: purge removes everything → new entry is
     inserted without any eviction.
  8. Exactly at TTL boundary: comparison is
     time.monotonic() >= expiry_time, so the entry is considered expired
     the instant the clock reaches the threshold.
  9. System clock jumps: mitigated by time.monotonic(), which is immune to
     wall‑clock changes.
  10. Very short ttl_seconds (e.g. 1e-9): entries may expire between
      consecutive operations; handled gracefully (return None / evicted on
      the next put).
  11. put of the same key repeatedly: each call resets the TTL from that
      moment.
  12. get after expiry: lazy‑removes the entry, returns None.  The cache
      shrinks by one, which only affects future eviction decisions when
      capacity is reached again.
  13. Thread safety: NOT thread‑safe.  Callers must provide external locking
      if the cache is shared across threads.

─────────────────────────────────
REQUIREMENT INTERACTIONS

  • LRU ordering vs. TTL:
    get() and put() (on existing key) call move_to_end, making that entry
    the most‑recently‑used.  Expired entries are invisible to get() but
    still occupy space until a get() or put() triggers lazy cleanup.

  • Purging before eviction ensures that expired entries never “block” a
    new insertion — a more intuitive behaviour than evicting a live entry
    while dead entries remain.

  • popitem(last=False) removes the least‑recently‑used entry because
    OrderedDict maintains entries in access order: front = LRU, back = MRU.
"""

from collections import OrderedDict
import time


class LRUCache:

    def __init__(self, capacity: int, ttl_seconds: float):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")
        self.capacity = capacity
        self.ttl_seconds = ttl_seconds
        self._store: OrderedDict = OrderedDict()

    # ── helpers ──────────────────────────────────────────────────────

    def _now(self) -> float:
        return time.monotonic()

    def _is_expired(self, expiry: float) -> bool:
        return self._now() >= expiry

    def _purge_expired(self) -> None:
        now = self._now()
        stale = [k for k, (_, exp) in self._store.items() if now >= exp]
        for k in stale:
            del self._store[k]

    # ── public API ───────────────────────────────────────────────────

    def get(self, key):
        if key not in self._store:
            return None
        value, expiry = self._store[key]
        if self._is_expired(expiry):
            del self._store[key]
            return None
        self._store.move_to_end(key)
        return value

    def put(self, key, value) -> None:
        if key in self._store:
            self._store[key] = (value, self._now() + self.ttl_seconds)
            self._store.move_to_end(key)
            return

        self._purge_expired()
        if len(self._store) >= self.capacity:
            self._store.popitem(last=False)
        self._store[key] = (value, self._now() + self.ttl_seconds)
