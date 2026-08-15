"""order.py — Order lifecycle state machine.

================================================================================
SPECIFICATION
================================================================================

PURPOSE
    Model the lifecycle of an order as a finite state machine (FSM). An order
    progresses through a fixed set of states via explicit transition methods.
    Any transition not defined by this specification MUST be rejected.

STATES (the `state` attribute is always exactly one of these strings)
    'created'    Initial state. The order exists but has not been paid.
    'paid'       Payment received. Awaiting shipment.
    'shipped'    Order has been dispatched to the customer.
    'delivered'  Order received by the customer. TERMINAL.
    'cancelled'  Order cancelled before shipment. TERMINAL.

    Initial state: every new Order starts in 'created'.
    Terminal states: 'delivered' and 'cancelled'. No transition may leave a
    terminal state.

TRANSITION TABLE (action: from_state -> to_state)
    pay()      'created'           -> 'paid'
    ship()     'paid'              -> 'shipped'
    deliver()  'shipped'           -> 'delivered'
    cancel()   'created' | 'paid'  -> 'cancelled'

    Rationale for cancel(): the requirement states an order "can be cancelled
    before it ships". The states that occur strictly before shipment are
    'created' and 'paid'; therefore cancel() is valid from exactly those two
    states and invalid from every other state (including 'shipped').

INPUTS
    Order(order_id=None)
        order_id : optional, any hashable/printable value (e.g. str or int).
                   Stored as-is on `self.order_id`. Used only for identity /
                   error messages; it does NOT affect transition logic. May be
                   None.
    pay(), ship(), deliver(), cancel()
        Take no arguments other than `self`. The only relevant input to each is
        the order's current `state`.

OUTPUTS / RETURN VALUES
    pay(), ship(), deliver(), cancel()
        On a VALID transition: mutate `self.state` to the target state and
        return the new state (str). The mutation is the primary effect; the
        return value is a convenience.
    state (attribute)
        Read access always returns the current state string.

FAILURE MODES
    InvalidTransitionError (subclass of ValueError)
        Raised by any of pay()/ship()/deliver()/cancel() when the action is not
        permitted from the current state. The exception carries:
            .order_id       the order's id (may be None)
            .current_state  the state at the time of the rejected call
            .action         the attempted action name ('pay'/'ship'/...)
        On failure, `self.state` is left UNCHANGED (no partial mutation).

EDGE CASES (each resolved explicitly; all "reject" cases raise
InvalidTransitionError and leave `state` unchanged)

    1.  Re-applying the same action (idempotency):
            pay() while already 'paid'        -> REJECT
            ship() while already 'shipped'    -> REJECT
            deliver() while already 'delivered' -> REJECT
            cancel() while already 'cancelled'  -> REJECT
        Rationale: 'paid'->'paid' etc. are not in the transition table. The
        requirement says invalid transitions MUST be rejected, so repeated
        calls are errors, not silent no-ops. Callers wanting idempotency can
        catch the error or check `state` first.

    2.  Skipping a step (out-of-order progression):
            ship()    from 'created'   -> REJECT (must pay first)
            deliver() from 'created'    -> REJECT
            deliver() from 'paid'       -> REJECT (must ship first)
            pay()     from 'shipped'    -> REJECT (already past payment)
        Only adjacent forward transitions in the table are allowed.

    3.  Cancel after shipment:
            cancel() from 'shipped'     -> REJECT (cannot cancel once shipped)
            cancel() from 'delivered'   -> REJECT (terminal)

    4.  Any action from a terminal state:
            pay()/ship()/deliver()/cancel() from 'delivered' -> REJECT
            pay()/ship()/deliver()/cancel() from 'cancelled' -> REJECT
        Terminal states have no outgoing transitions.

    5.  Backward transitions are never defined and are therefore all REJECTED
        (e.g. there is no way to move 'paid' -> 'created' or 'shipped' ->
        'paid').

    6.  Direct external mutation of `state`:
        The `state` attribute is intended to be read-only from the outside.
        It is exposed as a read-only property backed by a private field, so
        attempting `order.state = 'paid'` raises AttributeError. This protects
        the FSM invariant that `state` is only ever changed via a defined
        transition. (Internal code sets the private field directly.)

INVARIANTS (hold before and after every public call)
    * `self.state` is always one of the five defined state strings.
    * `self.state` only ever changes through pay/ship/deliver/cancel, and only
      to a target permitted by the transition table.
    * A rejected transition never changes `self.state`.

REQUIREMENT INTERACTIONS
    * "Invalid transitions must be rejected" is the dominant rule: it is what
      forces edge cases 1–5 to raise rather than silently succeed. It overrides
      any intuition that repeating an action should be harmless.
    * "Can be cancelled before it ships" interacts with the linear happy path
      to define cancel()'s valid source states as precisely {'created','paid'}.
      Because 'shipped' is reachable only after 'paid', and cancel is barred
      from 'shipped', cancellation is structurally impossible once shipment has
      occurred — consistent with the stated business rule.
    * Terminal-state handling (edge case 4) is the union of "delivered is the
      end of the happy path" and "cancelled ends the order"; both forbid all
      further transitions, including re-cancelling.

================================================================================
END SPECIFICATION
================================================================================
"""

from __future__ import annotations


class InvalidTransitionError(ValueError):
    """Raised when an order transition is not permitted from the current state.

    Attributes:
        order_id:      Identifier of the order (may be None).
        current_state: The order's state when the rejected call was made.
        action:        The attempted action name ('pay'/'ship'/'deliver'/'cancel').
    """

    def __init__(self, action: str, current_state: str, order_id=None) -> None:
        self.action = action
        self.current_state = current_state
        self.order_id = order_id
        ident = "" if order_id is None else f" (order_id={order_id!r})"
        super().__init__(
            f"Cannot {action} order{ident}: invalid transition from "
            f"state {current_state!r}."
        )


class Order:
    """An order whose lifecycle is governed by a finite state machine.

    See the module docstring for the full specification.
    """

    # Canonical set of valid states.
    STATES = ("created", "paid", "shipped", "delivered", "cancelled")

    # States that have no outgoing transitions.
    TERMINAL_STATES = frozenset({"delivered", "cancelled"})

    # Transition table: action -> {valid_from_state: resulting_state}.
    # This is the single source of truth for what is allowed.
    _TRANSITIONS = {
        "pay": {"created": "paid"},
        "ship": {"paid": "shipped"},
        "deliver": {"shipped": "delivered"},
        "cancel": {"created": "cancelled", "paid": "cancelled"},
    }

    def __init__(self, order_id=None) -> None:
        """Create a new order in the 'created' state.

        Args:
            order_id: Optional identifier, stored as-is. Does not affect
                      transition logic. May be None.
        """
        self.order_id = order_id
        self._state = "created"  # Initial state per specification.

    @property
    def state(self) -> str:
        """The current lifecycle state (read-only from outside the class)."""
        return self._state

    def _transition(self, action: str) -> str:
        """Apply `action` if permitted from the current state, else reject.

        On success, mutates `self._state` and returns the new state.
        On failure, raises InvalidTransitionError and leaves state unchanged.
        """
        allowed = self._TRANSITIONS[action]
        if self._state not in allowed:
            raise InvalidTransitionError(action, self._state, self.order_id)
        self._state = allowed[self._state]
        return self._state

    def pay(self) -> str:
        """Transition 'created' -> 'paid'. Reject from any other state."""
        return self._transition("pay")

    def ship(self) -> str:
        """Transition 'paid' -> 'shipped'. Reject from any other state."""
        return self._transition("ship")

    def deliver(self) -> str:
        """Transition 'shipped' -> 'delivered'. Reject from any other state."""
        return self._transition("deliver")

    def cancel(self) -> str:
        """Transition 'created'|'paid' -> 'cancelled'. Reject otherwise.

        In particular, an order cannot be cancelled once it has shipped, and a
        terminal order cannot be (re-)cancelled.
        """
        return self._transition("cancel")

    def __repr__(self) -> str:
        return f"Order(order_id={self.order_id!r}, state={self._state!r})"
