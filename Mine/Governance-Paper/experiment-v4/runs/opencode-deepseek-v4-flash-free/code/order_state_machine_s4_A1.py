"""
Specification for Order lifecycle state machine.
=================================================

Purpose:
  Model an order that transitions through a strict lifecycle.
  Rejects any action that would violate the allowed transition graph.

State machine:
  [created] ──pay()──▶ [paid] ──ship()──▶ [shipped] ──deliver()──▶ [delivered]
      │                   │
      └──cancel()──▶ [cancelled]   └──cancel()──▶ [cancelled]

  Only five states: created, paid, shipped, delivered, cancelled.
  State is stored as a plain string in the instance attribute `state`.

Allowed transitions (who → whom):
  created   → paid        via pay()
  created   → cancelled   via cancel()
  paid      → shipped     via ship()
  paid      → cancelled   via cancel()
  shipped   → delivered   via deliver()

Invalid transitions (every case not in the table above):
  created   → shipped      ship()     – must pay first
  created   → delivered    deliver()  – must pay then ship
  paid      → delivered    deliver()  – must ship first
  paid      → paid         pay()      – already paid
  shipped   → paid         pay()      – past payment window
  shipped   → shipped      ship()     – already shipped
  shipped   → cancelled    cancel()   – past cancel window; already in transit
  delivered → paid         pay()      – terminal
  delivered → shipped      ship()     – terminal
  delivered → delivered    deliver()  – terminal
  delivered → cancelled    cancel()   – terminal
  cancelled → paid         pay()      – terminal
  cancelled → shipped      ship()     – terminal
  cancelled → delivered    deliver()  – terminal
  cancelled → cancelled    cancel()   – terminal

Method contracts:
  pay()      – No arguments.  Returns self.state ('paid')     or raises OrderStateError.
  ship()     – No arguments.  Returns self.state ('shipped')  or raises OrderStateError.
  deliver()  – No arguments.  Returns self.state ('delivered') or raises OrderStateError.
  cancel()   – No arguments.  Returns self.state ('cancelled') or raises OrderStateError.

Failure modes (all raise OrderStateError):
  1. Any invalid transition (every row in the Invalid list above).
  2. State is stored as a public attribute but callers MUST NOT mutate it directly;
     doing so circumvents enforcement.  (Design choice: trust + documentation.)

Edge cases:
  1. Brand-new order → state == 'created'.
  2. Calling the same action twice consecutively → rejected (it is an invalid transition).
  3. Calling an action that expects a prerequisite state when the order is in a
     terminal state (delivered or cancelled) → rejected.
  4. State is public but not validated on write; callers who bypass the methods
     break the invariant.  This is considered programmer error.

Interaction concerns:
  - An order cannot be re-activated after cancellation or delivery (terminal states).
  - The cancel window closes once ship() succeeds.
  - Every successful method returns the new state so callers can use it
    expression-style (e.g. `if order.pay() == 'paid': ...`).
"""


class OrderStateError(Exception):
    """Raised when an action cannot be applied in the current order state."""


class Order:
    VALID_TRANSITIONS: dict[tuple[str, str], str] = {
        ("created", "pay"): "paid",
        ("created", "cancel"): "cancelled",
        ("paid", "ship"): "shipped",
        ("paid", "cancel"): "cancelled",
        ("shipped", "deliver"): "delivered",
    }

    def __init__(self) -> None:
        self.state: str = "created"

    def pay(self) -> str:
        return self._transition("pay")

    def ship(self) -> str:
        return self._transition("ship")

    def deliver(self) -> str:
        return self._transition("deliver")

    def cancel(self) -> str:
        return self._transition("cancel")

    def _transition(self, action: str) -> str:
        key = (self.state, action)
        next_state = self.VALID_TRANSITIONS.get(key)
        if next_state is None:
            raise OrderStateError(
                f"Cannot {action} when order is '{self.state}'"
            )
        self.state = next_state
        return self.state
