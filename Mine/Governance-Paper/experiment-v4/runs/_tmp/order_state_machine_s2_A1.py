"""
Specification for Order class.

=== STATES ===
- 'created'   (initial)
- 'paid'
- 'shipped'
- 'delivered' (terminal)
- 'cancelled' (terminal)

=== VALID TRANSITIONS ===
  created   -> paid       (via pay())
  created   -> cancelled  (via cancel())
  paid      -> shipped    (via ship())
  paid      -> cancelled  (via cancel())
  shipped   -> delivered  (via deliver())

=== INVALID TRANSITIONS (must raise ValueError) ===
  created   -> shipped    (via ship())      -- skipped pay
  created   -> delivered  (via deliver())   -- skipped pay & ship
  paid      -> deliver    (via deliver())   -- skipped ship
  paid      -> paid       (via pay())       -- already paid
  shipped   -> paid       (via pay())       -- already past paid
  shipped   -> shipped    (via ship())      -- already shipped
  shipped   -> cancelled  (via cancel())    -- already shipped
  shipped   -> delivered  is the ONLY valid transition from shipped
  delivered -> paid       (via pay())       -- terminal
  delivered -> shipped    (via ship())      -- terminal
  delivered -> delivered  (via deliver())   -- terminal
  delivered -> cancelled  (via cancel())    -- terminal
  cancelled -> paid       (via pay())       -- terminal
  cancelled -> shipped    (via ship())      -- terminal
  cancelled -> delivered  (via deliver())   -- terminal
  cancelled -> cancelled  (via cancel())    -- terminal

=== EDGE CASES ===
- Each method is idempotent-toward-failure: calling a method whose transition
  is not allowed from the current state always raises ValueError.
- State transitions are one-way; no "undo" or "refund" paths.
- The state attribute is readable at any time; it is mutated only by the
  four transition methods above.
- No external dependencies; pure Python stdlib.

=== INPUTS ===
  Order.__init__():
    (none)  ->  state = 'created'

  Order.pay():
    (none)  ->  raises ValueError if state != 'created'
                otherwise sets state = 'paid', returns None

  Order.ship():
    (none)  ->  raises ValueError if state != 'paid'
                otherwise sets state = 'shipped', returns None

  Order.deliver():
    (none)  ->  raises ValueError if state != 'shipped'
                otherwise sets state = 'delivered', returns None

  Order.cancel():
    (none)  ->  raises ValueError if state not in ('created', 'paid')
                otherwise sets state = 'cancelled', returns None

=== OUTPUTS ===
  Each method returns None on success.
  On failure a ValueError is raised with a human-readable message.

=== FAILURE MODES ===
  - Calling a method that is not a valid successor from the current state.
  - Calling any method on a terminal state (delivered, cancelled).
  - Calling a method that would skip an intermediate state.

=== INTERACTIONS ===
  - Once cancelled the order is frozen; no other state change is possible.
  - Once delivered the order is frozen; no other state change is possible.
  - ship() checks only for 'paid', so it implicitly rejects 'created' orders.
  - cancel() checks only for 'created' or 'paid', so after shipping it is rejected.
"""


class Order:
    def __init__(self):
        self.state = "created"

    def pay(self):
        if self.state != "created":
            raise ValueError(
                f"Cannot pay from state '{self.state}'"
            )
        self.state = "paid"

    def ship(self):
        if self.state != "paid":
            raise ValueError(
                f"Cannot ship from state '{self.state}'"
            )
        self.state = "shipped"

    def deliver(self):
        if self.state != "shipped":
            raise ValueError(
                f"Cannot deliver from state '{self.state}'"
            )
        self.state = "delivered"

    def cancel(self):
        if self.state not in ("created", "paid"):
            raise ValueError(
                f"Cannot cancel from state '{self.state}'"
            )
        self.state = "cancelled"
