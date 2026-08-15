"""Order lifecycle state machine.

Valid path: created -> paid -> shipped -> delivered.
An order may be cancelled while in 'created' or 'paid' (i.e. before it ships).
'delivered' and 'cancelled' are terminal states.
Any other transition is rejected with InvalidTransitionError.
"""

from __future__ import annotations


class InvalidTransitionError(Exception):
    """Raised when an order is asked to perform a transition that is not
    allowed from its current state."""

    def __init__(self, action: str, current_state: str) -> None:
        self.action = action
        self.current_state = current_state
        super().__init__(
            f"Cannot {action!r} an order in state {current_state!r}."
        )


class Order:
    """Models the lifecycle of an order.

    States:
        created -> paid -> shipped -> delivered
        created/paid -> cancelled

    The current state is exposed via the read-only :attr:`state` property.
    """

    # Map of action -> set of states from which that action is permitted,
    # along with the resulting state. Declared once so the rules are explicit
    # and the transition methods remain trivial.
    _TRANSITIONS: dict[str, tuple[frozenset[str], str]] = {
        "pay": (frozenset({"created"}), "paid"),
        "ship": (frozenset({"paid"}), "shipped"),
        "deliver": (frozenset({"shipped"}), "delivered"),
        "cancel": (frozenset({"created", "paid"}), "cancelled"),
    }

    def __init__(self, state: str = "created") -> None:
        valid_states = {"created", "paid", "shipped", "delivered", "cancelled"}
        if state not in valid_states:
            raise ValueError(
                f"Invalid initial state {state!r}; "
                f"must be one of {sorted(valid_states)}."
            )
        self._state = state

    @property
    def state(self) -> str:
        """The current lifecycle state of the order (read-only)."""
        return self._state

    def _transition(self, action: str) -> None:
        allowed_from, target = self._TRANSITIONS[action]
        if self._state not in allowed_from:
            raise InvalidTransitionError(action, self._state)
        self._state = target

    def pay(self) -> None:
        """Mark the order as paid. Valid only from 'created'."""
        self._transition("pay")

    def ship(self) -> None:
        """Mark the order as shipped. Valid only from 'paid'."""
        self._transition("ship")

    def deliver(self) -> None:
        """Mark the order as delivered. Valid only from 'shipped'."""
        self._transition("deliver")

    def cancel(self) -> None:
        """Cancel the order. Valid only before it ships (from 'created' or 'paid')."""
        self._transition("cancel")

    def __repr__(self) -> str:
        return f"{type(self).__name__}(state={self._state!r})"
