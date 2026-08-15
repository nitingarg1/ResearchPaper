"""
Specification for Order class.

States
------
'created' , 'paid', 'shipped', 'delivered', 'cancelled'

Valid transitions
-----------------
created  --pay()-->  paid
created  --cancel()-->  cancelled
paid     --ship()-->  shipped
paid     --cancel()-->  cancelled
shipped  --deliver()-->  delivered

Transitions not listed above are INVALID.

Inputs to each method
---------------------
pay()      – no arguments.  Returns None.
ship()     – no arguments.  Returns None.
deliver()  – no arguments.  Returns None.
cancel()   – no arguments.  Returns None.

Outputs
-------
Each method either changes self.state to the target state
or raises OrderError (a custom exception) with a descriptive message.

Public attribute:  self.state  (str), initial value 'created'.

Failure modes (every invalid call raises OrderError)
----------------------------------------------------
1. pay() when state is paid       → "Cannot pay order in 'paid' state"
2. pay() when state is shipped    → "Cannot pay order in 'shipped' state"
3. pay() when state is delivered  → "Cannot pay order in 'delivered' state"
4. pay() when state is cancelled  → "Cannot pay order in 'cancelled' state"
5. ship() when state is created   → "Cannot ship order in 'created' state"
6. ship() when state is shipped   → "Cannot ship order in 'shipped' state"
7. ship() when state is delivered → "Cannot ship order in 'delivered' state"
8. ship() when state is cancelled → "Cannot ship order in 'cancelled' state"
9. deliver() when state is created   → "Cannot deliver order in 'created' state"
10. deliver() when state is paid     → "Cannot deliver order in 'paid' state"
11. deliver() when state is delivered → "Cannot deliver order in 'delivered' state"
12. deliver() when state is cancelled → "Cannot deliver order in 'cancelled' state"
13. cancel() when state is shipped    → "Cannot cancel order in 'shipped' state"
14. cancel() when state is delivered  → "Cannot cancel order in 'delivered' state"
15. cancel() when state is cancelled  → "Cannot cancel order in 'cancelled' state"

Edge cases
----------
- Calling pay() twice in a row → failure #1 above.
- Calling ship() twice in a row → failure #6 above.
- Calling deliver() twice in a row → failure #11 above.
- Calling cancel() twice in a row → failure #15 above.
- Cancel after ship → failure #13.
- Deliver before ship → failure #10 (paid → deliver) or failure #9 (created → deliver).
- Ship before pay → failure #5.
- Pay after ship → failure #2.
- Pay after cancel → failure #4.
- Any method call on a terminal state (delivered / cancelled) → always fails.
- No side effects (no I/O, no logging, no external calls).

Design invariants
-----------------
- The state machine is deterministic and synchronous.
- All invalid transitions raise OrderError; valid transitions succeed silently.
- No getters / setters / properties beyond the public attribute self.state.
- No external dependencies – pure Python standard library only.
"""

class OrderError(Exception):
    """Raised when an invalid state transition is attempted."""


class Order:
    """Models an order lifecycle with state-machine semantics."""

    def __init__(self) -> None:
        self.state: str = "created"

    def pay(self) -> None:
        if self.state == "created":
            self.state = "paid"
        elif self.state == "paid":
            raise OrderError("Cannot pay order in 'paid' state")
        elif self.state == "shipped":
            raise OrderError("Cannot pay order in 'shipped' state")
        elif self.state == "delivered":
            raise OrderError("Cannot pay order in 'delivered' state")
        elif self.state == "cancelled":
            raise OrderError("Cannot pay order in 'cancelled' state")

    def ship(self) -> None:
        if self.state == "paid":
            self.state = "shipped"
        elif self.state == "created":
            raise OrderError("Cannot ship order in 'created' state")
        elif self.state == "shipped":
            raise OrderError("Cannot ship order in 'shipped' state")
        elif self.state == "delivered":
            raise OrderError("Cannot ship order in 'delivered' state")
        elif self.state == "cancelled":
            raise OrderError("Cannot ship order in 'cancelled' state")

    def deliver(self) -> None:
        if self.state == "shipped":
            self.state = "delivered"
        elif self.state == "created":
            raise OrderError("Cannot deliver order in 'created' state")
        elif self.state == "paid":
            raise OrderError("Cannot deliver order in 'paid' state")
        elif self.state == "delivered":
            raise OrderError("Cannot deliver order in 'delivered' state")
        elif self.state == "cancelled":
            raise OrderError("Cannot deliver order in 'cancelled' state")

    def cancel(self) -> None:
        if self.state == "created":
            self.state = "cancelled"
        elif self.state == "paid":
            self.state = "cancelled"
        elif self.state == "shipped":
            raise OrderError("Cannot cancel order in 'shipped' state")
        elif self.state == "delivered":
            raise OrderError("Cannot cancel order in 'delivered' state")
        elif self.state == "cancelled":
            raise OrderError("Cannot cancel order in 'cancelled' state")
