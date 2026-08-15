"""Order lifecycle state machine.

Models an order moving through its lifecycle:

    created -> paid -> shipped -> delivered

An order may be cancelled while it is still ``created`` or ``paid`` (i.e.
before it ships). ``delivered`` and ``cancelled`` are terminal states.
Any transition not described above is rejected with ``InvalidTransition``.
"""

from __future__ import annotations


class InvalidTransition(Exception):
    """Raised when an order is asked to make a transition that is not allowed."""

    def __init__(self, state: str, action: str) -> None:
        self.state = state
        self.action = action
        super().__init__(
            f"Cannot {action!r} an order in state {state!r}."
        )


class Order:
    """An order whose ``state`` evolves through a fixed set of transitions.

    The single source of truth is ``_TRANSITIONS``, mapping each action to the
    set of states it may be applied from and the resulting state. Every public
    method delegates to ``_transition`` so the rules cannot diverge.
    """

    CREATED = "created"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

    STATES = frozenset({CREATED, PAID, SHIPPED, DELIVERED, CANCELLED})

    # action -> (set of allowed source states, destination state)
    _TRANSITIONS = {
        "pay": (frozenset({CREATED}), PAID),
        "ship": (frozenset({PAID}), SHIPPED),
        "deliver": (frozenset({SHIPPED}), DELIVERED),
        # Cancellable only before it ships: from created or paid.
        "cancel": (frozenset({CREATED, PAID}), CANCELLED),
    }

    def __init__(self, state: str = CREATED) -> None:
        if state not in self.STATES:
            raise ValueError(f"Unknown initial state {state!r}.")
        self.state = state

    def _transition(self, action: str) -> str:
        allowed_from, destination = self._TRANSITIONS[action]
        if self.state not in allowed_from:
            raise InvalidTransition(self.state, action)
        self.state = destination
        return self.state

    def pay(self) -> str:
        """Move from ``created`` to ``paid``."""
        return self._transition("pay")

    def ship(self) -> str:
        """Move from ``paid`` to ``shipped``."""
        return self._transition("ship")

    def deliver(self) -> str:
        """Move from ``shipped`` to ``delivered``."""
        return self._transition("deliver")

    def cancel(self) -> str:
        """Cancel an order that has not yet shipped (``created`` or ``paid``)."""
        return self._transition("cancel")

    @property
    def is_terminal(self) -> bool:
        """True when no further transitions are possible."""
        return self.state in (self.DELIVERED, self.CANCELLED)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(state={self.state!r})"
