"""order.py

A module modeling the lifecycle of an :class:`Order`.

================================================================================
SPECIFICATION
================================================================================

--------------------------------------------------------------------------------
1. OBJECTIVE
--------------------------------------------------------------------------------
Model an order as a finite state machine. An order moves through a well-defined
set of lifecycle states. The class exposes one method per lifecycle action and a
single public ``state`` attribute that always reflects the order's current
position in its lifecycle. Every transition is validated; any transition that is
not part of the defined lifecycle is rejected with a clear, typed error and the
order's state is left unchanged.

--------------------------------------------------------------------------------
2. STATES
--------------------------------------------------------------------------------
The complete, closed set of valid states (no other value is ever assigned to
``state``):

    'created'    - Initial state. The order exists but has not been paid.
    'paid'       - The order has been paid for but not yet shipped.
    'shipped'    - The order has left the warehouse / is in transit.
    'delivered'  - The order reached the customer. TERMINAL state.
    'cancelled'  - The order was cancelled before shipping. TERMINAL state.

Terminal states ('delivered', 'cancelled') have NO outgoing transitions: once an
order is in a terminal state, every lifecycle method raises and the state never
changes again.

--------------------------------------------------------------------------------
3. TRANSITION TABLE (the single source of truth)
--------------------------------------------------------------------------------
Method      | Allowed FROM state(s) | Resulting TO state | Rationale
------------|-----------------------|--------------------|---------------------
pay()       | created               | paid               | Normal happy path.
ship()      | paid                  | shipped            | Must be paid first.
deliver()   | shipped               | delivered          | Must be shipped first.
cancel()    | created, paid         | cancelled          | "Cancel before ship".

Visual:

    created --pay()--> paid --ship()--> shipped --deliver()--> delivered
       \                 \
        \--cancel()------- cancel()--> cancelled

Anything not listed above is an INVALID transition and must be rejected.
Notable rejections that follow directly from the table:
  - ship()   from 'created'                       (skips payment)
  - deliver() from 'created' or 'paid'            (skips shipping)
  - pay()    from 'paid' (already paid),          (no double-pay / re-pay)
             'shipped', 'delivered', 'cancelled'
  - cancel() from 'shipped' (already shipped),    (cannot cancel after ship)
             'delivered', 'cancelled'
  - ANY method from a terminal state ('delivered', 'cancelled').

--------------------------------------------------------------------------------
4. PUBLIC INTERFACE
--------------------------------------------------------------------------------
class Order:

    Attributes
    ----------
    state : str
        The current lifecycle state. Read this to inspect the order. It is a
        plain string drawn from the state set in section 2. It MUST always hold
        a valid state value and starts at 'created'. It is intended to be read,
        not assigned directly; the lifecycle methods are the only supported way
        to change it. (Direct assignment is not prevented by Python, but doing so
        bypasses validation and is outside this specification's contract.)

    Methods
    -------
    __init__(self) -> None
        Initialize a new order. INPUT: none. OUTPUT: a new Order whose
        ``state`` is 'created'. No I/O, no other side effects.

    pay(self)     -> None   Transition created -> paid.
    ship(self)    -> None   Transition paid -> shipped.
    deliver(self) -> None   Transition shipped -> delivered.
    cancel(self)  -> None   Transition {created, paid} -> cancelled.

    Each lifecycle method:
      INPUT:  none (besides ``self``).
      OUTPUT: returns None. Its observable effect is the mutation of ``state``.
      ON SUCCESS: sets ``state`` to the target state from the transition table.
      ON FAILURE (transition not allowed from the current state): raises
                 ``InvalidTransitionError`` and leaves ``state`` UNCHANGED.

    Helper / introspection (provided for usability; not part of the core ask but
    consistent with it):

    __repr__(self) -> str
        Returns ``"Order(state='<state>')"`` for debugging.

--------------------------------------------------------------------------------
5. FAILURE MODES
--------------------------------------------------------------------------------
There is exactly one failure mode in this module:

    InvalidTransitionError (subclass of ValueError)
        Raised by a lifecycle method when the requested action is not permitted
        from the order's current state per the transition table in section 3.

    - It is a subclass of ``ValueError`` so that callers who only catch
      ``ValueError`` (a natural choice for "bad operation given current value")
      still handle it, while callers who want precision can catch the specific
      type.
    - The exception message names the attempted action, the current state, and
      the set of states from which the action would have been valid, e.g.:
          "Cannot ship() an order in state 'created'; ship() is only allowed
           from: paid."
    - The exception carries structured fields for programmatic handling:
          .action          -> str, the method name, e.g. 'ship'
          .current_state   -> str, the state at the time of the failed call
          .allowed_states  -> tuple[str, ...], states from which it was valid.
    - CRITICAL GUARANTEE: when this is raised, ``state`` is unchanged. Validation
      happens before any mutation, so a rejected call is a no-op on state.

No other exception types are raised by normal use. (Python may still raise, e.g.,
AttributeError if a caller misuses the object, but that is outside this spec.)

--------------------------------------------------------------------------------
6. EDGE CASES AND HOW THEY ARE RESOLVED
--------------------------------------------------------------------------------
E1. Double pay: pay() then pay().
    First succeeds (created->paid). Second is called from 'paid', which is not an
    allowed FROM state for pay() -> InvalidTransitionError. State stays 'paid'.

E2. Cancel after shipping: ...->ship() then cancel().
    cancel() from 'shipped' is not allowed -> InvalidTransitionError. This is the
    direct enforcement of "can be cancelled before it ships". State stays
    'shipped'.

E3. Cancel after delivery: ...->deliver() then cancel().
    'delivered' is terminal; cancel() not allowed -> InvalidTransitionError.

E4. Double cancel: cancel() then cancel().
    First succeeds (e.g. created->cancelled). Second from 'cancelled' (terminal)
    -> InvalidTransitionError. Cancellation is NOT idempotent by design, so that
    a redundant cancel is surfaced rather than silently ignored.

E5. Skip steps:
    - ship() from 'created' (unpaid)            -> InvalidTransitionError.
    - deliver() from 'created' or 'paid'        -> InvalidTransitionError.
    Each enforces that prerequisite steps occurred.

E6. Any action on a terminal order ('delivered' or 'cancelled'):
    pay(), ship(), deliver(), cancel() all -> InvalidTransitionError. Terminal
    means terminal.

E7. Re-deliver: deliver() then deliver().
    First succeeds (shipped->delivered). Second from 'delivered' (terminal) ->
    InvalidTransitionError.

E8. Re-ship: ship() then ship().
    First succeeds (paid->shipped). Second from 'shipped' -> InvalidTransitionError
    (shipped is not a FROM state for ship()).

E9. Independence of instances:
    Each Order owns its own ``state``. The transition table is shared/class-level
    and read-only; mutating one order never affects another.

--------------------------------------------------------------------------------
7. REQUIREMENT INTERACTIONS
--------------------------------------------------------------------------------
R-I1. "Normal flow created->paid->shipped->delivered" AND "cancel before ship"
      together imply cancel() is valid from exactly {created, paid} and invalid
      from {shipped, delivered, cancelled}. The transition table encodes both
      requirements in one place so they cannot drift apart.

R-I2. "Invalid transitions must be rejected" AND "state starts at created" AND
      "the four happy-path methods" together imply: the ONLY way to leave a state
      is via a method whose FROM set contains that state; every other call is a
      rejected no-op. There is no implicit/default transition.

R-I3. The terminal nature of 'delivered' and 'cancelled' is not stated as a
      separate rule; it EMERGES from the transition table because no method lists
      either as a FROM state. The implementation therefore needs no special-case
      code for terminality — it is a property of the data, which keeps the two
      representations (table vs. behavior) consistent.

--------------------------------------------------------------------------------
8. IMPLEMENTATION CONTRACT
--------------------------------------------------------------------------------
- The transition table from section 3 is represented exactly once as data
  (``_TRANSITIONS``). Every lifecycle method is a thin wrapper that delegates to
  a single private ``_transition(action)`` helper which performs validation,
  raises on failure (without mutating), and assigns the new state on success.
  This guarantees the documented behavior is identical across all four methods
  and that spec section 3 and the code cannot diverge.
- No external dependencies. Pure standard library. Self-contained single module.
================================================================================
"""

from __future__ import annotations


class InvalidTransitionError(ValueError):
    """Raised when a lifecycle action is not allowed from the current state.

    See specification section 5. Subclasses ``ValueError``. Carries structured
    fields (``action``, ``current_state``, ``allowed_states``) for programmatic
    handling, and a human-readable message.
    """

    def __init__(self, action: str, current_state: str, allowed_states: tuple[str, ...]) -> None:
        self.action: str = action
        self.current_state: str = current_state
        self.allowed_states: tuple[str, ...] = tuple(allowed_states)
        if self.allowed_states:
            allowed = ", ".join(self.allowed_states)
        else:
            allowed = "(no states; this action is never valid)"
        message = (
            f"Cannot {action}() an order in state {current_state!r}; "
            f"{action}() is only allowed from: {allowed}."
        )
        super().__init__(message)


class Order:
    """An order modeled as a finite state machine.

    See the module-level specification for the full contract. The public
    ``state`` attribute always holds one of the values in ``STATES`` and starts
    at ``INITIAL_STATE`` ('created'). Use :meth:`pay`, :meth:`ship`,
    :meth:`deliver`, and :meth:`cancel` to advance the lifecycle.
    """

    # --- The closed set of valid states (spec section 2). ---
    STATES: tuple[str, ...] = ("created", "paid", "shipped", "delivered", "cancelled")

    # --- The state every new order begins in (spec section 2 / 4). ---
    INITIAL_STATE: str = "created"

    # --- The single source of truth for allowed transitions (spec section 3). ---
    # Maps action name -> (allowed_from_states, resulting_to_state).
    # Terminal states ('delivered', 'cancelled') simply never appear as a
    # from-state, which is what makes them terminal (spec R-I3).
    _TRANSITIONS: dict[str, tuple[tuple[str, ...], str]] = {
        "pay": (("created",), "paid"),
        "ship": (("paid",), "shipped"),
        "deliver": (("shipped",), "delivered"),
        "cancel": (("created", "paid"), "cancelled"),
    }

    def __init__(self) -> None:
        """Create a new order in the initial state 'created' (spec section 4)."""
        self.state: str = self.INITIAL_STATE

    def _transition(self, action: str) -> None:
        """Validate and perform ``action`` from the current state.

        Shared engine for all lifecycle methods (spec section 8). Validates
        first and only mutates ``state`` on success, guaranteeing that a rejected
        transition leaves ``state`` unchanged (spec section 5, CRITICAL GUARANTEE).

        Raises
        ------
        InvalidTransitionError
            If ``action`` is not permitted from ``self.state``.
        """
        allowed_from, to_state = self._TRANSITIONS[action]
        if self.state not in allowed_from:
            # Validation fails -> raise WITHOUT touching self.state.
            raise InvalidTransitionError(
                action=action,
                current_state=self.state,
                allowed_states=allowed_from,
            )
        # Validation passed -> commit the new state.
        self.state = to_state

    def pay(self) -> None:
        """Transition 'created' -> 'paid' (spec section 3). Rejects otherwise."""
        self._transition("pay")

    def ship(self) -> None:
        """Transition 'paid' -> 'shipped' (spec section 3). Rejects otherwise."""
        self._transition("ship")

    def deliver(self) -> None:
        """Transition 'shipped' -> 'delivered' (spec section 3). Rejects otherwise."""
        self._transition("deliver")

    def cancel(self) -> None:
        """Transition 'created'/'paid' -> 'cancelled' (spec section 3).

        Enforces "cancellable only before it ships": rejects from 'shipped',
        'delivered', and 'cancelled' (spec edge cases E2-E4, E6).
        """
        self._transition("cancel")

    def __repr__(self) -> str:
        """Return a debug representation, e.g. ``Order(state='created')``."""
        return f"{type(self).__name__}(state={self.state!r})"
