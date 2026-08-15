"""Order lifecycle state machine.

Models an order as a finite state machine over the states:
``created``, ``paid``, ``shipped``, ``delivered``, ``cancelled``.

Happy path:    created -> paid -> shipped -> delivered
Cancellation:  allowed only before the order ships (from ``created`` or
               ``paid``); ``shipped``, ``delivered`` and ``cancelled`` cannot
               be cancelled.

``delivered`` and ``cancelled`` are terminal states. Any transition not
permitted from the current state is rejected with ``InvalidTransitionError``.

Note: this class is a pure state model with no side effects. It is not
thread-safe; transitions assume single-threaded access.
"""

from types import MappingProxyType


class InvalidTransitionError(Exception):
    """Raised when a requested transition is not allowed from the current state.

    The offending ``from_state`` and ``action`` are attached for programmatic
    handling.
    """

    def __init__(self, from_state, action):
        self.from_state = from_state
        self.action = action
        super().__init__(
            f"Cannot {action!r} an order in state {from_state!r}"
        )


class Order:
    """A simple order whose lifecycle is governed by a finite state machine."""

    INITIAL_STATE = "created"

    # Transition table: current_state -> (action -> next_state).
    # Wrapped in read-only proxies so the specification cannot be mutated
    # globally at runtime.
    _TRANSITIONS = MappingProxyType({
        "created":   MappingProxyType({"pay": "paid", "cancel": "cancelled"}),
        "paid":      MappingProxyType({"ship": "shipped", "cancel": "cancelled"}),
        "shipped":   MappingProxyType({"deliver": "delivered"}),
        "delivered": MappingProxyType({}),
        "cancelled": MappingProxyType({}),
    })

    def __init__(self):
        self.state = self.INITIAL_STATE

    def _transition(self, action):
        # Fail fast (and with the declared exception type) if ``state`` has
        # been set to a value outside the known state set, rather than leaking
        # a KeyError.
        allowed = self._TRANSITIONS.get(self.state)
        if allowed is None or action not in allowed:
            raise InvalidTransitionError(self.state, action)
        self.state = allowed[action]

    def pay(self):
        """created -> paid."""
        self._transition("pay")

    def ship(self):
        """paid -> shipped."""
        self._transition("ship")

    def deliver(self):
        """shipped -> delivered."""
        self._transition("deliver")

    def cancel(self):
        """Cancel the order (only allowed from 'created' or 'paid')."""
        self._transition("cancel")
