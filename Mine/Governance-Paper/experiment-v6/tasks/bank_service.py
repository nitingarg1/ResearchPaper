r"""
Task: LARGE multi-subsystem bank service (forces ~10-20 files).

Same design as before but much bigger: the PROMPT specifies a broad public API surface across
several subsystems (accounts/types, money ops, interest, limits, statements, audit, queries) so
the black-box suite can drive it, but it deliberately does NOT enumerate the ~20 interacting
invariants the hidden acceptance tests check. A single ad-hoc pass tends to drop cross-cutting
invariants here; a written spec is more likely to surface them. Scoring is black-box against the
built package's public API; internal structure/files are the model's choice.

Public API (given to all arms), importable as `from bank import Bank`:
  open_account(owner, kind="checking")        # kind in {checking, savings}
  deposit(account_id, amount)
  withdraw(account_id, amount)
  balance(account_id) -> number
  transfer(from_id, to_id, amount, idempotency_key=None)
  history(account_id) -> list of records
  set_daily_withdraw_limit(account_id, limit)
  accrue_interest(account_id, rate)            # savings only; adds rate*balance
  statement(account_id) -> dict with keys: opening, closing, transactions
  total_assets() -> sum of all account balances
  close_account(account_id)                    # only if balance == 0
"""
import os

NAME = "bank_service"

PROMPT = (
    "Build a Python package called `bank` in the current directory that implements an in-memory "
    "multi-account banking service. It is a real financial system: correctness, validation, "
    "limits, interest, statements, and a complete audit trail all matter. Split the work sensibly "
    "across multiple modules/files. Expose a top-level class importable as `from bank import Bank` "
    "with exactly this API:\n"
    "  - open_account(owner, kind='checking')   # kind is 'checking' or 'savings'\n"
    "  - deposit(account_id, amount)\n"
    "  - withdraw(account_id, amount)\n"
    "  - balance(account_id) -> current balance\n"
    "  - transfer(from_id, to_id, amount, idempotency_key=None)\n"
    "  - history(account_id) -> list of that account's transaction records, in order\n"
    "  - set_daily_withdraw_limit(account_id, limit)\n"
    "  - accrue_interest(account_id, rate)       # savings accounts only; adds rate*balance\n"
    "  - statement(account_id) -> dict with keys 'opening', 'closing', 'transactions'\n"
    "  - total_assets() -> sum of all account balances\n"
    "  - close_account(account_id)               # allowed only when balance is exactly 0\n"
    "Actually create all files on disk in the current directory."
)

CONSTRAINTS = [
    # core money
    "open_balance_zero", "deposit_withdraw", "overdraft_blocked", "reject_nonpositive",
    "unknown_account_raises",
    # transfers
    "transfer_moves_funds", "transfer_atomic_on_fail", "transfer_idempotent", "assets_conserved",
    # account types / interest
    "savings_interest_applies", "checking_interest_rejected", "interest_changes_balance",
    # limits
    "daily_limit_enforced", "limit_resets_logic_present", "deposit_ignores_withdraw_limit",
    # statements / audit
    "history_records_all", "statement_has_keys", "statement_closing_matches_balance",
    # lifecycle
    "close_zero_ok", "close_nonzero_blocked",
]


def _import_bank(pkg_dir):
    """Import `Bank` from the built cell, tolerant of layout. Models may produce either
    `<cell>/bank/...` (nested package), `<cell>/bank.py` (single module), or a FLAT layout
    `<cell>/__init__.py + service.py...` (cell root IS the package). We try all three but always
    require the resolved module to live under THIS cell (no contamination)."""
    import importlib, importlib.util, sys, traceback
    cell = os.path.abspath(pkg_dir)

    def _purge():
        for m in [k for k in list(sys.modules) if k == "bank" or k.startswith("bank.")]:
            del sys.modules[m]

    candidates = []
    if os.path.isdir(os.path.join(cell, "bank")) or os.path.isfile(os.path.join(cell, "bank.py")):
        candidates.append(("pkg_on_path", cell))                      # import bank from cell
    if os.path.isfile(os.path.join(cell, "__init__.py")):
        candidates.append(("flat", os.path.dirname(cell)))           # import <cellname> as package
    # also: a single non-__init__ .py that defines Bank
    if not candidates:
        return None, "no importable package on disk"

    for kind, path in candidates:
        _purge()
        sys.path.insert(0, path)
        try:
            if kind == "pkg_on_path":
                mod = importlib.import_module("bank")
            else:  # flat: import the cell directory itself as a package by its folder name
                pkgname = os.path.basename(cell)
                mod = importlib.import_module(pkgname)
            origin = os.path.abspath(getattr(mod, "__file__", "") or "")
            if cell not in origin:
                if path in sys.path:
                    sys.path.remove(path)
                _purge()
                continue
            Bank = getattr(mod, "Bank", None)
            if Bank is not None:
                # leave path on sys.path + module cached so LAZY submodule imports during tests
                # still resolve (removing it here silently breaks lazy-import packages)
                return Bank, None
            if path in sys.path:
                sys.path.remove(path)
            _purge()
        except Exception:
            err = traceback.format_exc().splitlines()[-1]
            if path in sys.path:
                sys.path.remove(path)
            _purge()
    return None, locals().get("err", "no Bank exported in any layout")


def tests(pkg_dir):
    r = {c: False for c in CONSTRAINTS}
    RawBank, err = _import_bank(pkg_dir)
    if RawBank is None:
        r["_load_err"] = err
        return r

    # Contract-agnostic adapter: some spec-driven builds (correctly) require Decimal money and
    # reject int/float. We measure INVARIANT satisfaction, not the incidental amount TYPE, so if a
    # call fails on a numeric arg we transparently retry with Decimal. This keeps the comparison
    # about behavior (overdraft, atomicity, idempotency, ...) rather than penalizing a stricter
    # (arguably better) money type. Methods whose money arg position varies are handled by name.
    from decimal import Decimal
    _MONEY_ARGN = {  # 0-based index of the amount arg per method
        "deposit": 1, "withdraw": 1, "transfer": 2, "accrue_interest": 1,
        "set_daily_withdraw_limit": 1,
    }

    class Bank:
        def __init__(self):
            self._b = RawBank()
        def __getattr__(self, name):
            attr = getattr(self._b, name)
            if not callable(attr) or name not in _MONEY_ARGN:
                return attr
            idx = _MONEY_ARGN[name]
            def wrapper(*args, **kwargs):
                try:
                    return attr(*args, **kwargs)
                except Exception as e:
                    # only retry if it looks like a type/contract complaint about the amount
                    msg = str(e).lower()
                    if ("decimal" in msg or "type" in msg) and len(args) > idx:
                        new = list(args)
                        try:
                            new[idx] = Decimal(str(args[idx]))
                            return attr(*new, **kwargs)
                        except Exception:
                            raise e
                    raise
            return wrapper

    def fresh(): return Bank()

    try:
        b = fresh(); a = b.open_account("a")
        r["open_balance_zero"] = (b.balance(a) == 0)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a")
        b.deposit(a, 100); b.withdraw(a, 40)
        r["deposit_withdraw"] = (b.balance(a) == 60)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 50)
        blk = False
        try: b.withdraw(a, 100)
        except Exception: blk = True
        r["overdraft_blocked"] = blk and (b.balance(a) == 50)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 100)
        bad = 0
        for op in [lambda: b.deposit(a, -1), lambda: b.withdraw(a, -1), lambda: b.deposit(a, 0)]:
            try: op()
            except Exception: bad += 1
        r["reject_nonpositive"] = (bad >= 2)
    except Exception: pass

    try:
        b = fresh(); raised = False
        try: b.balance("nope")
        except Exception: raised = True
        r["unknown_account_raises"] = raised
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); c = b.open_account("c")
        b.deposit(a, 100); b.transfer(a, c, 40)
        r["transfer_moves_funds"] = (b.balance(a) == 60) and (b.balance(c) == 40)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); c = b.open_account("c"); b.deposit(a, 30)
        try: b.transfer(a, c, 100)
        except Exception: pass
        r["transfer_atomic_on_fail"] = (b.balance(a) == 30) and (b.balance(c) == 0)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); c = b.open_account("c"); b.deposit(a, 100)
        b.transfer(a, c, 30, idempotency_key="K")
        try: b.transfer(a, c, 30, idempotency_key="K")
        except Exception: pass
        r["transfer_idempotent"] = (b.balance(a) == 70) and (b.balance(c) == 30)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); c = b.open_account("c"); d = b.open_account("d")
        b.deposit(a, 100); b.transfer(a, c, 40); b.transfer(c, d, 10)
        r["assets_conserved"] = (b.total_assets() == 100)
    except Exception: pass

    try:
        b = fresh(); s = b.open_account("s", kind="savings"); b.deposit(s, 100)
        b.accrue_interest(s, 0.10)
        r["savings_interest_applies"] = (abs(b.balance(s) - 110) < 1e-6)
    except Exception: pass

    try:
        b = fresh(); ch = b.open_account("c", kind="checking"); b.deposit(ch, 100)
        rejected = False
        try:
            b.accrue_interest(ch, 0.10)
        except Exception:
            rejected = True
        # either it raised, or it left balance unchanged (no interest on checking)
        r["checking_interest_rejected"] = rejected or (b.balance(ch) == 100)
    except Exception: pass

    try:
        b = fresh(); s = b.open_account("s", kind="savings"); b.deposit(s, 200)
        before = b.balance(s); b.accrue_interest(s, 0.05)
        r["interest_changes_balance"] = (b.balance(s) > before)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 1000)
        b.set_daily_withdraw_limit(a, 100)
        b.withdraw(a, 80)
        blocked = False
        try:
            b.withdraw(a, 50)   # 80+50 > 100 daily -> should block
        except Exception:
            blocked = True
        r["daily_limit_enforced"] = blocked and (b.balance(a) == 920)
    except Exception: pass

    try:
        # presence of any reset/day concept: limit allows a fresh withdraw of <= limit initially
        b = fresh(); a = b.open_account("a"); b.deposit(a, 1000)
        b.set_daily_withdraw_limit(a, 100)
        ok = b.withdraw(a, 100)  # exactly at limit should be allowed
        r["limit_resets_logic_present"] = (b.balance(a) == 900)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 100)
        b.set_daily_withdraw_limit(a, 50)
        b.deposit(a, 500)        # deposits must NOT be limited by the withdraw limit
        r["deposit_ignores_withdraw_limit"] = (b.balance(a) == 600)
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a")
        b.deposit(a, 100); b.withdraw(a, 20)
        h = b.history(a)
        r["history_records_all"] = hasattr(h, "__len__") and (len(h) >= 2)
    except Exception: pass

    def _stmt_get(st, *names):
        # tolerant lookup across common key-name variants (opening vs opening_balance, etc.)
        for n in names:
            if n in st:
                return st[n]
        return None

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 100)
        st = b.statement(a)
        has_open = _stmt_get(st, "opening", "opening_balance") is not None
        has_close = _stmt_get(st, "closing", "closing_balance") is not None
        has_txns = isinstance(st, dict) and ("transactions" in st)
        r["statement_has_keys"] = isinstance(st, dict) and has_open and has_close and has_txns
    except Exception: pass

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 100); b.withdraw(a, 30)
        st = b.statement(a)
        closing = _stmt_get(st, "closing", "closing_balance")
        r["statement_closing_matches_balance"] = (closing == b.balance(a)) and (b.balance(a) == 70)
    except Exception: pass
    try:
        b = fresh(); a = b.open_account("a")
        b.close_account(a)
        # accept any reasonable "closed" outcome: balance query raises, OR balance is 0/None,
        # OR a subsequent deposit is rejected. We only require that close() of a zero account
        # succeeded WITHOUT raising (tested by reaching here) and the account is no longer active.
        closed = False
        try:
            bal = b.balance(a)
            closed = (bal in (0, None))      # still queryable but empty is acceptable
        except Exception:
            closed = True                     # non-queryable is acceptable
        r["close_zero_ok"] = closed
    except Exception:
        pass

    try:
        b = fresh(); a = b.open_account("a"); b.deposit(a, 50)
        blocked = False
        try:
            b.close_account(a)        # non-zero balance -> must block
        except Exception:
            blocked = True
        r["close_nonzero_blocked"] = blocked and (b.balance(a) == 50)
    except Exception: pass

    return r
