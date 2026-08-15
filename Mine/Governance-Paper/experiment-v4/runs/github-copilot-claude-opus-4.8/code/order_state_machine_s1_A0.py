"""Order lifecycle state machine.

An order moves through a well-defined set of states:

    created -> paid -> shipped -> delivered

An order may be cancelled at any point *before* it ships
(i.e. while in the 'created' or 'paid' state).

Any transition not explicitly allowed is rejected by raising
``InvalidTransitionError``.
"""

from __future__ import annotations


class InvalidTransitionError(Exception):
    """Raised when an order is asked to perform an illegal state transition."""

    def __init__(self, current_state: str, action: str) -> None:
        self.current_state = current_state
        self.action = action
        super().__init__(
            f"Cannot {action!r} an order in state {current_state!r}."
        )


class Order:
    """Model an order and enforce its lifecycle transitions.

    Attributes:
        state: The current state of the order. One of
            ``created``, ``paid``, ``shipped``, ``delivered``, ``cancelled``.
    """

    # All valid states.
    STATES = ("created", "paid", "shipped", "delivered", "cancelled")

    # Allowed transitions: maps each action to (allowed_from_states, target_state).
    _TRANSITIONS = {
        "pay": (("created",), "paid"),
        "ship": (("paid",), "shipped"),
        "deliver": (("shipped",), "delivered"),
        "cancel": (("created", "paid"), "cancelled"),
    }

    def __init__(self, state: str = "created") -> None:
        if state not in self.STATES:
            raise ValueError(
                f"Invalid initial state {state!r}; "
                f"must be one of {self.STATES}."
            )
        self.state = state

    def _transition(self, action: str) -> None:
        allowed_from, target = self._TRANSITIONS[action]
        if self.state not in allowed_from:
            raise InvalidTransitionError(self.state, action)
        self.state = target

    def pay(self) -> None:
        """Transition the order from 'created' to 'paid'."""
        self._transition("pay")

    def ship(self) -> None:
        """Transition the order from 'paid' to 'shipped'."""
        self._transition("ship")

    def deliver(self) -> None:
        """Transition the order from 'shipped' to 'delivered'."""
        self._transition("deliver")

    def cancel(self) -> None:
        """Cancel the order. Allowed only before it ships ('created' or 'paid')."""
        self._transition("cancel")

    def __repr__(self) -> str:
        return f"{type(self).__name__}(state={self.state!r})"


if __name__ == "__main__":
    # Minimal demonstration of the normal happy-path lifecycle.
    order = Order()
    assert order.state == "created"

    order.pay()
    assert order.state == "paid"

    order.ship()
    assert order.state == "shipped"

    order.deliver()
    assert order.state == "delivered"

    # Demonstrate that invalid transitions are rejected.
    cancelled = Order()
    cancelled.cancel()
    assert cancelled.state == "cancelled"

    try:
        cancelled.pay()
    except InvalidTransitionError as exc:
        print(f"Rejected as expected: {exc}")
