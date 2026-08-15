"""Order lifecycle state machine.

Models an order moving through its lifecycle with explicit, validated
state transitions:

    created -> paid -> shipped -> delivered

An order may be cancelled from any pre-shipment state (created or paid).
Once shipped, an order can no longer be cancelled. Any transition not
permitted by the rules above is rejected with InvalidTransitionError.
"""

from __future__ import annotations


class InvalidTransitionError(Exception):
    """Raised when a requested state transition is not allowed.

    Attributes:
        current_state: The order's state when the transition was attempted.
        action: The transition method that was attempted (e.g. "ship").
    """

    def __init__(self, current_state: str, action: str) -> None:
        self.current_state = current_state
        self.action = action
        super().__init__(
            f"Cannot {action!r} an order in state {current_state!r}."
        )


class Order:
    """An order with a validated lifecycle.

    States:
        created   -- initial state, order placed but not paid
        paid      -- payment received, awaiting shipment
        shipped   -- order dispatched, no longer cancellable
        delivered -- order received by the customer (terminal)
        cancelled -- order cancelled before shipment (terminal)

    Normal flow:
        created -> paid -> shipped -> delivered

    Cancellation is permitted only from 'created' or 'paid'.
    """

    CREATED = "created"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

    # Maps each transition action to the set of states it may be invoked
    # from and the resulting state. This is the single source of truth
    # for the lifecycle rules.
    _TRANSITIONS = {
        "pay": ({CREATED}, PAID),
        "ship": ({PAID}, SHIPPED),
        "deliver": ({SHIPPED}, DELIVERED),
        "cancel": ({CREATED, PAID}, CANCELLED),
    }

    def __init__(self) -> None:
        self.state = self.CREATED

    def _transition(self, action: str) -> None:
        allowed_from, new_state = self._TRANSITIONS[action]
        if self.state not in allowed_from:
            raise InvalidTransitionError(self.state, action)
        self.state = new_state

    def pay(self) -> None:
        """Move the order from 'created' to 'paid'."""
        self._transition("pay")

    def ship(self) -> None:
        """Move the order from 'paid' to 'shipped'."""
        self._transition("ship")

    def deliver(self) -> None:
        """Move the order from 'shipped' to 'delivered'."""
        self._transition("deliver")

    def cancel(self) -> None:
        """Cancel the order. Allowed only from 'created' or 'paid'."""
        self._transition("cancel")

    def __repr__(self) -> str:
        return f"{type(self).__name__}(state={self.state!r})"
