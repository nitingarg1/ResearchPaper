"""
Order Lifecycle Module
======================

SPECIFICATION
-------------

States:
  created, paid, shipped, delivered, cancelled

Valid transitions:
  created  -> paid       (pay)
  created  -> cancelled  (cancel)
  paid     -> shipped    (ship)
  paid     -> cancelled  (cancel)
  shipped  -> delivered  (deliver)

Inputs:
  - Order.__init__()          no arguments; sets state = "created"
  - Order.pay()               no arguments
  - Order.ship()              no arguments
  - Order.deliver()           no arguments
  - Order.cancel()            no arguments

Outputs:
  - Order.state               public attribute (string), updated on valid transitions
  - Each transition method    returns None on success, raises OrderError on failure

Edge cases & failure modes (every combination enumerated):

  FROM        ACTION        RESULT             REASON
  ------      ------        ------             ------
  created     pay           valid
  created     ship          OrderError         must be paid first
  created     deliver       OrderError         must be shipped first
  created     cancel        valid

  paid        pay           OrderError         already paid
  paid        ship          valid
  paid        deliver       OrderError         must be shipped first
  paid        cancel        valid

  shipped     pay           OrderError         cannot pay after shipping
  shipped     ship          OrderError         already shipped
  shipped     deliver       valid
  shipped     cancel        OrderError         cannot cancel after shipping

  delivered   pay           OrderError         terminal state
  delivered   ship          OrderError         terminal state
  delivered   deliver       OrderError         already delivered
  delivered   cancel        OrderError         terminal state

  cancelled   pay           OrderError         terminal state
  cancelled   ship          OrderError         terminal state
  cancelled   deliver       OrderError         terminal state
  cancelled   cancel        OrderError         already cancelled

Requirement interactions:
  1. terminal states (delivered, cancelled) reject every action unconditionally.
  2. idempotent calls (same action twice in a row) always fail, including pay->pay.
  3. cannot skip a state (e.g. created -> delivered directly).
  4. cancellation is a soft guard: allowed from created or paid, disallowed once shipped.
  5. OrderError is a public exception so callers can catch it.
"""


class OrderError(Exception):
    """Raised when an invalid state transition is attempted."""
    pass


class Order:
    """Models an order lifecycle with state machine enforcement."""

    # Internal transition table: current_state -> {allowed_methods}
    _TRANSITIONS = {
        "created":   {"pay", "cancel"},
        "paid":      {"ship", "cancel"},
        "shipped":   {"deliver"},
        "delivered": set(),
        "cancelled": set(),
    }

    def __init__(self):
        self.state = "created"

    def pay(self):
        self._transition("pay")

    def ship(self):
        self._transition("ship")

    def deliver(self):
        self._transition("deliver")

    def cancel(self):
        self._transition("cancel")

    def _transition(self, action: str) -> None:
        allowed = self._TRANSITIONS[self.state]
        if action not in allowed:
            raise OrderError(
                f"Cannot {action} on order in state '{self.state}'"
            )
        # Determine next state from (current_state, action) pair
        _next = {
            ("created", "pay"):     "paid",
            ("created", "cancel"):  "cancelled",
            ("paid", "ship"):       "shipped",
            ("paid", "cancel"):     "cancelled",
            ("shipped", "deliver"): "delivered",
        }
        self.state = _next[(self.state, action)]
