"""Order lifecycle state machine.

Models an order moving through its lifecycle with explicit, validated
state transitions. Invalid transitions raise InvalidTransition.

Lifecycle:
    created --pay--> paid --ship--> shipped --deliver--> delivered

Cancellation is allowed only before the order ships:
    created --cancel--> cancelled
    paid    --cancel--> cancelled

'delivered' and 'cancelled' are terminal states.
"""

from __future__ import annotations


class InvalidTransition(Exception):
    """Raised when an action is not allowed from the order's current state."""

    def __init__(self, action: str, state: str, allowed_from: frozenset[str]) -> None:
        self.action = action
        self.state = state
        self.allowed_from = allowed_from
        allowed = ", ".join(sorted(allowed_from)) or "(none)"
        super().__init__(
            f"Cannot {action!r} an order in state {state!r}; "
            f"allowed only from: {allowed}."
        )


class Order:
    """An order with a validated lifecycle.

    Attributes:
        state: Current lifecycle state. Starts at 'created'.
    """

    # All states an order can occupy.
    STATES: frozenset[str] = frozenset(
        {"created", "paid", "shipped", "delivered", "cancelled"}
    )

    # States from which no further transition is possible.
    TERMINAL_STATES: frozenset[str] = frozenset({"delivered", "cancelled"})

    # Transition table: action -> (set of valid source states, target state).
    # This single source of truth keeps every method's rules consistent.
    _TRANSITIONS: dict[str, tuple[frozenset[str], str]] = {
        "pay": (frozenset({"created"}), "paid"),
        "ship": (frozenset({"paid"}), "shipped"),
        "deliver": (frozenset({"shipped"}), "delivered"),
        "cancel": (frozenset({"created", "paid"}), "cancelled"),
    }

    def __init__(self, state: str = "created") -> None:
        if state not in self.STATES:
            raise ValueError(
                f"Invalid initial state {state!r}; "
                f"must be one of: {', '.join(sorted(self.STATES))}."
            )
        self.state = state

    def _transition(self, action: str) -> None:
        """Apply a named action, enforcing the transition table."""
        allowed_from, target = self._TRANSITIONS[action]
        if self.state not in allowed_from:
            raise InvalidTransition(action, self.state, allowed_from)
        self.state = target

    def pay(self) -> None:
        """Move from 'created' to 'paid'."""
        self._transition("pay")

    def ship(self) -> None:
        """Move from 'paid' to 'shipped'."""
        self._transition("ship")

    def deliver(self) -> None:
        """Move from 'shipped' to 'delivered'."""
        self._transition("deliver")

    def cancel(self) -> None:
        """Cancel the order. Allowed only from 'created' or 'paid'."""
        self._transition("cancel")

    @property
    def is_terminal(self) -> bool:
        """True if the order is in a terminal state ('delivered' or 'cancelled')."""
        return self.state in self.TERMINAL_STATES

    def __repr__(self) -> str:
        return f"{type(self).__name__}(state={self.state!r})"
