"""Order lifecycle state machine.

Models an order moving through its lifecycle:

    created -> paid -> shipped -> delivered

An order may be cancelled while it is still `created` or `paid` (i.e. before
it ships). Once shipped, it can only be delivered. `delivered` and `cancelled`
are terminal states. Any transition not permitted by the rules below raises
``InvalidTransition`` and leaves the order's state unchanged.
"""

from __future__ import annotations


class InvalidTransition(Exception):
    """Raised when a requested state transition is not allowed."""

    def __init__(self, current_state: str, action: str, allowed_from: tuple[str, ...]) -> None:
        self.current_state = current_state
        self.action = action
        self.allowed_from = allowed_from
        super().__init__(
            f"Cannot {action!r} an order in state {current_state!r}; "
            f"{action!r} is only allowed from {list(allowed_from)!r}."
        )


class Order:
    """An order whose lifecycle is governed by an explicit transition table."""

    INITIAL_STATE: str = "created"

    # action -> (allowed source states, resulting state)
    # This is the single source of truth for the lifecycle rules.
    _TRANSITIONS: dict[str, tuple[tuple[str, ...], str]] = {
        "pay": (("created",), "paid"),
        "ship": (("paid",), "shipped"),
        "deliver": (("shipped",), "delivered"),
        "cancel": (("created", "paid"), "cancelled"),
    }

    def __init__(self) -> None:
        self.state: str = self.INITIAL_STATE

    def _transition(self, action: str) -> None:
        allowed_from, target = self._TRANSITIONS[action]
        if self.state not in allowed_from:
            raise InvalidTransition(self.state, action, allowed_from)
        self.state = target

    def pay(self) -> None:
        """created -> paid."""
        self._transition("pay")

    def ship(self) -> None:
        """paid -> shipped."""
        self._transition("ship")

    def deliver(self) -> None:
        """shipped -> delivered."""
        self._transition("deliver")

    def cancel(self) -> None:
        """created|paid -> cancelled (only before the order ships)."""
        self._transition("cancel")

    def __repr__(self) -> str:
        return f"{type(self).__name__}(state={self.state!r})"
