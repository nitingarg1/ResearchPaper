"""Order lifecycle state machine.

An Order moves through a well-defined set of states:

    created -> paid -> shipped -> delivered

An order may be cancelled at any point before it ships (i.e. while in the
``created`` or ``paid`` state). Once shipped, it can no longer be cancelled.

Any transition that is not explicitly permitted raises
:class:`InvalidTransition`.
"""

from __future__ import annotations

from typing import Dict, Set


class InvalidTransition(Exception):
    """Raised when an order is asked to perform an illegal state transition."""

    def __init__(self, current_state: str, action: str) -> None:
        self.current_state = current_state
        self.action = action
        super().__init__(
            f"Cannot {action!r} an order in state {current_state!r}."
        )


class Order:
    """Model of an order and its lifecycle.

    The current lifecycle state is exposed via the read-only :attr:`state`
    attribute, which starts at ``'created'``.

    Permitted transitions:

        - ``pay``:     created            -> paid
        - ``ship``:    paid               -> shipped
        - ``deliver``: shipped            -> delivered
        - ``cancel``:  created | paid     -> cancelled
    """

    #: All valid lifecycle states.
    STATES: Set[str] = {"created", "paid", "shipped", "delivered", "cancelled"}

    #: Mapping of action -> {allowed source states -> resulting state}.
    _TRANSITIONS: Dict[str, Dict[str, str]] = {
        "pay": {"created": "paid"},
        "ship": {"paid": "shipped"},
        "deliver": {"shipped": "delivered"},
        "cancel": {"created": "cancelled", "paid": "cancelled"},
    }

    def __init__(self, order_id: object = None) -> None:
        self.order_id = order_id
        self._state = "created"

    @property
    def state(self) -> str:
        """The current lifecycle state of the order (read-only)."""
        return self._state

    def _transition(self, action: str) -> None:
        """Apply ``action`` to the order, mutating its state.

        Raises :class:`InvalidTransition` if the action is not permitted from
        the current state.
        """
        allowed = self._TRANSITIONS[action]
        if self._state not in allowed:
            raise InvalidTransition(self._state, action)
        self._state = allowed[self._state]

    def pay(self) -> "Order":
        """Mark the order as paid (created -> paid)."""
        self._transition("pay")
        return self

    def ship(self) -> "Order":
        """Mark the order as shipped (paid -> shipped)."""
        self._transition("ship")
        return self

    def deliver(self) -> "Order":
        """Mark the order as delivered (shipped -> delivered)."""
        self._transition("deliver")
        return self

    def cancel(self) -> "Order":
        """Cancel the order (created | paid -> cancelled).

        Cancellation is only permitted before the order ships.
        """
        self._transition("cancel")
        return self

    # Convenience predicates -------------------------------------------------

    @property
    def is_terminal(self) -> bool:
        """True if the order is in a final state (delivered or cancelled)."""
        return self._state in {"delivered", "cancelled"}

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"{type(self).__name__}(order_id={self.order_id!r}, state={self._state!r})"


if __name__ == "__main__":
    # Happy path: created -> paid -> shipped -> delivered
    order = Order(order_id=1)
    assert order.state == "created"
    order.pay()
    assert order.state == "paid"
    order.ship()
    assert order.state == "shipped"
    order.deliver()
    assert order.state == "delivered"
    assert order.is_terminal

    # Cancellation before shipping is allowed.
    order = Order(order_id=2)
    order.pay()
    order.cancel()
    assert order.state == "cancelled"

    # Cancellation after shipping is rejected.
    order = Order(order_id=3)
    order.pay()
    order.ship()
    try:
        order.cancel()
    except InvalidTransition:
        pass
    else:  # pragma: no cover
        raise AssertionError("Expected cancel() after ship() to fail.")

    # A terminal order cannot transition further.
    order = Order(order_id=4)
    order.pay()
    order.ship()
    order.deliver()
    try:
        order.pay()
    except InvalidTransition:
        pass
    else:  # pragma: no cover
        raise AssertionError("Expected pay() on a delivered order to fail.")

    print("All self-checks passed.")
