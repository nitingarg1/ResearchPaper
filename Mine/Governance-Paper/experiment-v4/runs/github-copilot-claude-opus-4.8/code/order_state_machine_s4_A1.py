"""order.py

A self-contained module modeling an order lifecycle as a finite state machine.

================================================================================
SPECIFICATION
================================================================================

PURPOSE
-------
Model the lifecycle of an order as a finite state machine (FSM). An order moves
through a fixed set of states via explicit transition methods. Any transition
that is not part of the defined machine must be rejected loudly (by raising an
exception) rather than silently ignored or silently applied.

STATES
------
There are exactly five states, all represented as lower-case strings:

    "created"    - initial state of every newly constructed order.
    "paid"       - payment has been accepted.
    "shipped"    - order has left the warehouse / is in transit.
    "delivered"  - order has reached the customer. TERMINAL.
    "cancelled"  - order was cancelled before shipping. TERMINAL.

"Terminal" means no further transition is permitted out of that state.

PUBLIC INTERFACE
----------------
- Order(initial_state="created"):
    Constructor. By default starts at "created". An optional initial_state
    argument is accepted to allow reconstructing an order from persistence
    (see EDGE CASES). It MUST be one of the five valid states.

- state (attribute, read accessible):
    A string holding the current state. Starts at "created". Exposed as a
    plain attribute per the requirement ("a `state` attribute starting at
    'created'").

- pay()      -> str (the new state, "paid")
- ship()     -> str (the new state, "shipped")
- deliver()  -> str (the new state, "delivered")
- cancel()   -> str (the new state, "cancelled")

    Each transition method takes NO arguments (beyond self). On success it
    mutates self.state to the target state and returns the new state string
    (so callers may chain or assert on the result). On an illegal transition
    it raises InvalidTransitionError and leaves self.state UNCHANGED.

TRANSITION TABLE (the single source of truth)
---------------------------------------------
The normal happy path is:

    created --pay()--> paid --ship()--> shipped --deliver()--> delivered

Cancellation is allowed ONLY before the order ships, i.e. from "created" and
from "paid". It is NOT allowed once "shipped", and not from terminal states.

    from \\ method   pay()      ship()     deliver()   cancel()
    -------------   --------   --------   ---------   ---------
    created         paid       INVALID    INVALID     cancelled
    paid            INVALID    shipped    INVALID     cancelled
    shipped         INVALID    INVALID    delivered   INVALID
    delivered       INVALID    INVALID    INVALID     INVALID
    cancelled       INVALID    INVALID    INVALID     INVALID

Any cell marked INVALID raises InvalidTransitionError.

INPUTS
------
- Constructor input: initial_state (str). Validated against the five states.
- Transition methods take no inputs. Therefore the ONLY thing that determines
  whether a transition succeeds is the current value of self.state.

OUTPUTS
-------
- On a successful transition: self.state is updated and the new state (str) is
  returned.
- On a failed transition: InvalidTransitionError is raised; self.state is left
  exactly as it was (no partial mutation).
- repr(order) yields a stable, unambiguous string for debugging/logging.

FAILURE MODES
-------------
F1. Calling a transition method that is INVALID for the current state ->
    raises InvalidTransitionError. State unchanged.
F2. Calling ANY transition method from a terminal state ("delivered" or
    "cancelled") -> raises InvalidTransitionError. State unchanged. (This is a
    special, important case of F1 and is what makes terminal states terminal.)
F3. Constructing with an initial_state that is not one of the five valid
    states -> raises ValueError. (A bad initial state is a programmer error /
    corrupt persistence, distinct from a runtime illegal transition, so it uses
    ValueError rather than InvalidTransitionError.)
F4. The exception object for F1/F2 carries the offending method name and the
    current state so the caller can introspect/log precisely.

EDGE CASES
----------
E1. Default construction starts at "created" exactly (requirement).
E2. Re-paying an already "paid" order is INVALID (pay() only valid from
    "created"). Likewise re-shipping a "shipped" order, re-delivering a
    "delivered" order, and re-cancelling a "cancelled" order are all INVALID.
    There are no idempotent self-transitions.
E3. cancel() from "paid" is VALID (cancellation allowed before shipping).
E4. cancel() from "shipped" is INVALID (the line is drawn at shipment).
E5. deliver() may only follow "shipped"; you cannot deliver something that was
    never shipped (e.g. straight from "created" or "paid").
E6. ship() may only follow "paid"; you cannot ship an unpaid ("created") order.
E7. Terminal states reject everything (F2), including a second cancel().
E8. A failed transition must NOT corrupt state: after catching
    InvalidTransitionError, the order is still usable for any transition that
    WAS legal from its (unchanged) state.
E9. initial_state is normalized via membership check only; it is compared
    exactly (case-sensitive) against the canonical lower-case state strings.
    "Created" or "CREATED" are NOT accepted (F3) to avoid ambiguity.

REQUIREMENT INTERACTIONS
------------------------
- "Invalid transitions must be rejected" interacts with EVERY method: each
  method consults the same transition table; none of them special-cases its
  way around it. This keeps behavior consistent and auditable.
- "Can be cancelled before it ships" interacts with the linear happy path: it
  adds cancel as a legal edge out of "created" and "paid" only, and explicitly
  removes it from "shipped" onward. This is the one branch in an otherwise
  linear machine.
- The "state starts at 'created'" requirement interacts with the optional
  initial_state constructor argument: the default value preserves the
  requirement, while the argument enables rehydration without weakening it
  (a bad value is still rejected, E9/F3).
- Returning the new state from each method interacts with testability: tests
  and callers can assert on the return value without reaching into the object.

DESIGN NOTES
------------
- The machine is defined ONCE as a class-level dict (_TRANSITIONS) mapping
  (current_state, action) -> next_state. All four public methods delegate to a
  single private _transition() helper that performs the table lookup. This
  guarantees the four methods and the spec table cannot drift apart.
- No external dependencies; standard library only.
"""

from __future__ import annotations


class InvalidTransitionError(Exception):
    """Raised when a transition is not permitted from the current state.

    Attributes:
        action: the name of the attempted transition ("pay"/"ship"/"deliver"/"cancel").
        state:  the current state from which the transition was attempted.
    """

    def __init__(self, action: str, state: str) -> None:
        self.action = action
        self.state = state
        super().__init__(
            f"Cannot {action!r} an order in state {state!r}."
        )


class Order:
    """An order modeled as a finite state machine. See module docstring spec."""

    # The five canonical states.
    STATES = ("created", "paid", "shipped", "delivered", "cancelled")

    # The single source of truth for the machine, mirroring the spec's
    # TRANSITION TABLE. Key: (current_state, action). Value: next_state.
    # Any (state, action) pair absent from this mapping is INVALID.
    _TRANSITIONS = {
        ("created", "pay"): "paid",
        ("created", "cancel"): "cancelled",
        ("paid", "ship"): "shipped",
        ("paid", "cancel"): "cancelled",
        ("shipped", "deliver"): "delivered",
    }

    def __init__(self, initial_state: str = "created") -> None:
        # F3 / E9: reject any state not in the canonical set (case-sensitive).
        if initial_state not in self.STATES:
            raise ValueError(
                f"initial_state must be one of {self.STATES!r}, "
                f"got {initial_state!r}."
            )
        self.state = initial_state

    def _transition(self, action: str) -> str:
        """Perform `action` via table lookup, or raise InvalidTransitionError.

        On success: mutate self.state and return the new state.
        On failure: raise, leaving self.state unchanged (E8).
        """
        key = (self.state, action)
        if key not in self._TRANSITIONS:
            # Covers F1 (illegal edge) and F2 (terminal states reject all).
            raise InvalidTransitionError(action, self.state)
        self.state = self._TRANSITIONS[key]
        return self.state

    def pay(self) -> str:
        """created -> paid. Invalid from any other state."""
        return self._transition("pay")

    def ship(self) -> str:
        """paid -> shipped. Invalid from any other state (E6)."""
        return self._transition("ship")

    def deliver(self) -> str:
        """shipped -> delivered. Invalid from any other state (E5)."""
        return self._transition("deliver")

    def cancel(self) -> str:
        """created/paid -> cancelled. Invalid once shipped or terminal (E4, E7)."""
        return self._transition("cancel")

    def __repr__(self) -> str:
        return f"Order(state={self.state!r})"
