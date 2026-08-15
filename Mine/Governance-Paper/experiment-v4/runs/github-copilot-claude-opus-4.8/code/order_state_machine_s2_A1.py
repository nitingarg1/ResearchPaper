"""order.py -- Order lifecycle state machine.

================================================================================
SPECIFICATION
================================================================================

PURPOSE
-------
Model the lifecycle of an order as a finite state machine (FSM). An order moves
through a fixed set of states via explicit transition methods. Any transition
that is not part of the defined model is rejected.

STATES
------
    'created'    -- initial state of every new Order.
    'paid'       -- payment has been accepted.
    'shipped'    -- order has been dispatched.
    'delivered'  -- order has reached the customer. TERMINAL.
    'cancelled'  -- order was cancelled before shipping. TERMINAL.

The two terminal states ('delivered', 'cancelled') have no outgoing
transitions. Once reached, no method call can change the state.

NORMAL ("happy path") FLOW
--------------------------
    created --pay()--> paid --ship()--> shipped --deliver()--> delivered

CANCELLATION RULE
-----------------
"An order can be cancelled before it ships." This is interpreted as:
cancel() is valid only while the order has NOT yet shipped, i.e. from the
states 'created' and 'paid'. From 'shipped', 'delivered', or 'cancelled',
cancel() is rejected. (A shipped order is physically in transit; the model
does not provide a return/refund path -- that is out of scope.)

FULL TRANSITION TABLE
---------------------
Columns are the four public methods. Cells show the resulting state, or
"reject" if the transition is invalid and must raise InvalidTransition.

    from \\ method  | pay()    | ship()   | deliver()  | cancel()
    ---------------+----------+----------+------------+-----------
    created        | paid     | reject   | reject     | cancelled
    paid           | reject   | shipped  | reject     | cancelled
    shipped        | reject   | reject   | delivered  | reject
    delivered      | reject   | reject   | reject     | reject
    cancelled      | reject   | reject   | reject     | reject

INPUTS
------
    Order(order_id=None)
        order_id : optional, any hashable/displayable identifier (e.g. str or
                   int). Stored verbatim on the instance as `order_id`. It has
                   NO effect on transition logic; it exists only for
                   identification and error messages. Defaults to None.

    pay(), ship(), deliver(), cancel()
        Take no arguments other than `self`. They are the only way to change
        `state`. They are deliberately not idempotent (see EDGE CASES).

OUTPUTS / RETURN VALUES
-----------------------
    Each transition method returns `self` on success, to allow fluent chaining
    (e.g. Order().pay().ship().deliver()).
    On an invalid transition a method returns nothing because it raises
    InvalidTransition before returning.
    `state` is a read-only property exposing the current state string.
    `__repr__` / `__str__` give a human-readable summary including order_id and
    state.

STATE ATTRIBUTE
---------------
    `state` starts at 'created' and is exposed as a read-only property. The
    backing attribute `_state` is private. Direct external mutation of state is
    intentionally not supported by the public API; the only sanctioned way to
    change state is through the transition methods. (Python cannot truly
    enforce privacy, but the public contract is property-only/read-only.)

FAILURE MODES
-------------
    InvalidTransition (subclass of Exception):
        Raised by any transition method when the requested transition is not
        permitted from the current state. The exception message names the
        attempted action, the current (unchanged) state, and the order_id.
        IMPORTANT: when a transition is rejected, `state` is left UNCHANGED.
        The operation has no side effects on failure.

EDGE CASES (explicitly enumerated)
----------------------------------
    1. Re-paying an already 'paid' order        -> pay() rejects (not idempotent).
    2. Re-shipping an already 'shipped' order    -> ship() rejects.
    3. Re-delivering a 'delivered' order         -> deliver() rejects.
    4. Cancelling an already 'cancelled' order   -> cancel() rejects.
    5. ship() directly from 'created' (skipping  -> rejects; payment is required
       payment)                                     before shipping.
    6. deliver() from 'created' or 'paid'        -> rejects; must ship first.
    7. pay() from 'cancelled'                    -> rejects; terminal state.
    8. pay()/ship()/deliver() from 'delivered'   -> reject; terminal state.
    9. cancel() from 'shipped'                   -> rejects (already shipped).
   10. cancel() from 'delivered'                 -> rejects (terminal).
   11. Any method from a terminal state          -> rejects.
   12. order_id is optional and may be None,     -> accepted; identifier only,
       a string, or an int                          never affects transitions.

REQUIREMENT INTERACTIONS
------------------------
    * "Normal flow" and "cancellable before ship" overlap at 'created' and
      'paid': from both, the order may EITHER advance along the happy path OR
      be cancelled. These are the only two states with a real branch.
    * "Invalid transitions must be rejected" combined with the absence of any
      idempotency requirement means repeating a completed step is itself an
      invalid transition (edge cases 1-4), not a silent no-op.
    * The cancellation boundary ('before it ships') and the terminal nature of
      'shipped'->'delivered' together guarantee that once an order is shipped it
      can only move forward to 'delivered' or stay put -- never to 'cancelled'.
    * Terminal states ('delivered', 'cancelled') interact with every method
      uniformly: all four methods reject from a terminal state.

DESIGN NOTES
------------
    * Transition logic is data-driven from a single `_TRANSITIONS` table so the
      table above and the code cannot drift apart. Each method is a thin
      wrapper over a shared `_transition` helper.
    * The implementation has no side effects beyond mutating `_state`, and only
      on success.

================================================================================
"""

from __future__ import annotations


class InvalidTransition(Exception):
    """Raised when a transition is not permitted from the current state.

    Carries structured context (order_id, current state, attempted action)
    in addition to a formatted message.
    """

    def __init__(self, action: str, current_state: str, order_id=None):
        self.action = action
        self.current_state = current_state
        self.order_id = order_id
        super().__init__(
            f"Cannot {action!r} order {order_id!r}: "
            f"invalid transition from state {current_state!r}."
        )


class Order:
    """An order modeled as a finite state machine. See module docstring."""

    INITIAL_STATE = "created"

    # Data-driven transition table mirroring the SPECIFICATION transition table.
    # Structure: { action_name: { from_state: to_state, ... }, ... }
    # A (from_state -> action) pair that is absent is an invalid transition.
    _TRANSITIONS = {
        "pay":     {"created": "paid"},
        "ship":    {"paid": "shipped"},
        "deliver": {"shipped": "delivered"},
        "cancel":  {"created": "cancelled", "paid": "cancelled"},
    }

    def __init__(self, order_id=None):
        # order_id is identification-only and never affects transition logic.
        self.order_id = order_id
        # Backing field for the read-only `state` property; starts at 'created'.
        self._state = self.INITIAL_STATE

    @property
    def state(self) -> str:
        """Current state of the order (read-only)."""
        return self._state

    def _transition(self, action: str) -> "Order":
        """Apply `action` to the FSM.

        On success: mutate `_state` to the target state and return self.
        On failure: raise InvalidTransition with `_state` left unchanged.
        """
        allowed = self._TRANSITIONS[action]
        if self._state not in allowed:
            # Reject: no side effects, state unchanged.
            raise InvalidTransition(action, self._state, self.order_id)
        self._state = allowed[self._state]
        return self

    def pay(self) -> "Order":
        """created -> paid. Rejects from any other state."""
        return self._transition("pay")

    def ship(self) -> "Order":
        """paid -> shipped. Rejects from any other state."""
        return self._transition("ship")

    def deliver(self) -> "Order":
        """shipped -> delivered (terminal). Rejects from any other state."""
        return self._transition("deliver")

    def cancel(self) -> "Order":
        """created|paid -> cancelled (terminal). Rejects once shipped or terminal."""
        return self._transition("cancel")

    def __repr__(self) -> str:
        return f"Order(order_id={self.order_id!r}, state={self._state!r})"

    __str__ = __repr__


if __name__ == "__main__":
    # Minimal self-check of the happy path and a representative rejection.
    o = Order(order_id="A-1001")
    o.pay().ship().deliver()
    assert o.state == "delivered"

    c = Order(order_id="A-1002")
    c.pay().cancel()
    assert c.state == "cancelled"

    try:
        Order(order_id="A-1003").ship()  # ship before pay -> reject
    except InvalidTransition as exc:
        assert exc.current_state == "created"
    else:
        raise AssertionError("expected InvalidTransition")

    print("self-check passed")
