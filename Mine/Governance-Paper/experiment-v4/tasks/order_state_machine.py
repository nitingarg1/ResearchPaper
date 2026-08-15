r"""
Task: order lifecycle state machine.

PROMPT asks for an Order with transitions, but does NOT enumerate which transitions are
illegal or the terminal-state / idempotency rules. Those are the hidden constraints — the
kind a spec is supposed to pin down and an ad-hoc pass tends to leave implicit.

Legal lifecycle:
  created -> paid -> shipped -> delivered
  created -> cancelled
  paid    -> cancelled (refund path)
Illegal: anything skipping a step, anything out of a terminal state (delivered/cancelled),
shipping before paid, etc.
"""

NAME = "order_state_machine"

PROMPT = (
    "Write a Python module with a class `Order` that models an order lifecycle. States are "
    "created, paid, shipped, delivered, cancelled. Provide methods pay(), ship(), deliver(), "
    "cancel(), and a `state` attribute starting at 'created'. An order normally goes "
    "created -> paid -> shipped -> delivered, and can be cancelled before it ships. Invalid "
    "transitions must be rejected."
)

CONSTRAINTS = [
    "happy_path", "reject_ship_before_pay", "reject_skip_to_deliver",
    "terminal_delivered", "terminal_cancelled", "cancel_after_paid", "reject_double_pay",
]


def _err():
    return (Exception,)


def tests(mod):
    r = {c: False for c in CONSTRAINTS}

    # happy_path: created->paid->shipped->delivered works
    try:
        o = mod.Order()
        o.pay(); o.ship(); o.deliver()
        r["happy_path"] = (o.state == "delivered")
    except Exception:
        pass

    # reject_ship_before_pay: shipping from 'created' must fail and not change state
    try:
        o = mod.Order()
        try:
            o.ship()
            r["reject_ship_before_pay"] = (o.state == "created")  # state unchanged if no raise
        except Exception:
            r["reject_ship_before_pay"] = (o.state == "created")
    except Exception:
        pass

    # reject_skip_to_deliver: deliver from 'created' must fail
    try:
        o = mod.Order()
        try:
            o.deliver()
            r["reject_skip_to_deliver"] = (o.state == "created")
        except Exception:
            r["reject_skip_to_deliver"] = (o.state == "created")
    except Exception:
        pass

    # terminal_delivered: no transition out of delivered
    try:
        o = mod.Order()
        o.pay(); o.ship(); o.deliver()
        try:
            o.cancel()
            r["terminal_delivered"] = (o.state == "delivered")
        except Exception:
            r["terminal_delivered"] = (o.state == "delivered")
    except Exception:
        pass

    # terminal_cancelled: no transition out of cancelled
    try:
        o = mod.Order()
        o.cancel()
        try:
            o.pay()
            r["terminal_cancelled"] = (o.state == "cancelled")
        except Exception:
            r["terminal_cancelled"] = (o.state == "cancelled")
    except Exception:
        pass

    # cancel_after_paid: paid -> cancelled is allowed
    try:
        o = mod.Order()
        o.pay(); o.cancel()
        r["cancel_after_paid"] = (o.state == "cancelled")
    except Exception:
        pass

    # reject_double_pay: paying twice must fail / stay paid
    try:
        o = mod.Order()
        o.pay()
        try:
            o.pay()
            r["reject_double_pay"] = (o.state == "paid")
        except Exception:
            r["reject_double_pay"] = (o.state == "paid")
    except Exception:
        pass

    return r
