#!/usr/bin/env python3
"""
Regenerate Figures 1-4 for the Cureus manuscript at publication resolution.
Outputs both 300-DPI PNG and vector PDF for each figure.

Fixes editor point #10 (blurry figures). Also fixes source typos:
  - "Canoncal" -> "Canonical"
  - "acceptel" -> "accepted"

No network. matplotlib only.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.lines import Line2D
import os

OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})

# palette
NAVY   = "#3d5a80"
TEAL   = "#3f7d7b"
GREEN  = "#6a8f5f"
ORANGE = "#c08a3e"
GREY   = "#6b7280"
RED    = "#9c5a5a"
STEEL  = "#4a7a96"
INK    = "#22303f"


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"),
                    bbox_inches="tight", pad_inches=0.15,
                    dpi=300, facecolor="white")
    plt.close(fig)
    print("wrote", name + ".png / .pdf")


def box(ax, x, y, w, h, text, fc=NAVY, tc="white", fs=9, round_=True, ec=None):
    style = "round,pad=0.02,rounding_size=0.06" if round_ else "square,pad=0.02"
    p = FancyBboxPatch((x, y), w, h, boxstyle=style,
                       fc=fc, ec=ec or fc, lw=1.0, zorder=2)
    ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            color=tc, fontsize=fs, zorder=3, wrap=True)
    return (x + w/2, y + h/2)


def arrow(ax, p1, p2, color=INK, lw=1.2, style="-|>", ls="-"):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=11,
                        color=color, lw=lw, linestyle=ls,
                        shrinkA=2, shrinkB=2, zorder=1)
    ax.add_patch(a)


# ---------------------------------------------------------------------------
# FIGURE 1 — Reference architecture
# ---------------------------------------------------------------------------
def figure1():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.text(50, 98, "Resilient Payment Infrastructure for High-Scale Insurance Platforms",
            ha="center", va="top", fontsize=14, fontweight="bold", color=NAVY)

    # Upstream systems
    up = ["Customer Portal /\nMobile App", "Call Center /\nAgent Portal",
          "Claims System", "Billing System", "Refund / Commission\nSystem"]
    xs = [3, 22, 41, 58, 75]; w = 17; h = 6; y = 88
    up_centers = []
    for x, t in zip(xs, up):
        up_centers.append(box(ax, x, y, w, h, t, fc=NAVY, fs=8))

    # Intent APIs
    api_y = 78
    a1 = box(ax, 8, api_y, 24, 6, "Create Payment\nIntent API", fc=TEAL, fs=8)
    a2 = box(ax, 36, api_y, 26, 6, "Payment Status\nQuery API", fc=NAVY, fs=8)
    a3 = box(ax, 66, api_y, 24, 6, "Cancel / Void /\nReissue API", fc=GREEN, fs=8)
    for c in up_centers:
        arrow(ax, (c[0], y), (c[0], api_y+6))

    # Orchestration core band
    core_y = 58; 
    ax.add_patch(FancyBboxPatch((4, core_y-1), 92, 18,
                 boxstyle="round,pad=0.02,rounding_size=0.3",
                 fc="#eef2f6", ec="#c9d4de", lw=1, zorder=0))
    ax.text(50, core_y+16.5, "Payment Orchestration Core", ha="center",
            va="center", fontsize=9, fontweight="bold", color=NAVY)
    orch = box(ax, 38, core_y+8, 24, 6, "Payment\nOrchestrator", fc=NAVY, fs=9)
    idem = box(ax, 70, core_y+8, 22, 6, "Idempotency\nService", fc=TEAL, fs=8)
    stm  = box(ax, 34, core_y+1, 32, 5, "Canonical Payment State Machine",
               fc=GREEN, fs=8)
    rules= box(ax, 70, core_y+1, 22, 5, "Business Rules &\nEligibility Engine",
               fc=STEEL, fs=8)
    ci   = box(ax, 8, core_y+8, 22, 6, "Create Payment\nIntent API", fc=TEAL, fs=8)
    sq   = box(ax, 8, core_y+1, 22, 5, "Payment Status\nQuery API", fc=TEAL, fs=8)
    for c in (a1, a2, a3):
        arrow(ax, (c[0], api_y), (orch[0], core_y+14))
    arrow(ax, (idem[0], core_y+8), (orch[0]+12, core_y+11), color=GREY)
    arrow(ax, (orch[0], core_y+8), (stm[0], core_y+6), color=GREY)
    arrow(ax, (rules[0], core_y+3), (orch[0]+12, core_y+9), color=GREY)

    # Data layer
    dl_y = 46
    ax.text(2, dl_y+8, "Payment Data Layer", fontsize=8.5,
            fontweight="bold", color=INK, ha="left")
    data = ["Payment\nLedger", "Token Vault /\nBank Profile", "Provider\nReference Store",
            "Exception\nQueue"]
    dxs = [16, 34, 52, 72]
    for x, t in zip(dxs, data):
        box(ax, x, dl_y, 16, 6, t, fc=NAVY, fs=8)
    arrow(ax, (orch[0], core_y+8), (24, dl_y+6))

    # Event-driven layer
    ev_y = 35
    ax.text(2, ev_y+8, "Event-Driven Processing Layer", fontsize=8.5,
            fontweight="bold", color=INK, ha="left")
    ev = ["Payment\nEvent Bus", "Retry\nScheduler", "Dead Letter\nQueue",
          "Notification\nService"]
    ecol = [NAVY, ORANGE, GREY, GREEN]
    prev = None
    for x, t, c in zip([16, 34, 52, 72], ev, ecol):
        cc = box(ax, x, ev_y, 16, 6, t, fc=c, fs=8)
        if prev: arrow(ax, (prev[0]+8, ev_y+3), (x, ev_y+3), color=GREY)
        prev = cc
    arrow(ax, (24, dl_y), (24, ev_y+6))

    # Rails band
    rb_y = 10
    ax.add_patch(FancyBboxPatch((4, rb_y-1), 64, 22,
                 boxstyle="round,pad=0.02,rounding_size=0.3",
                 fc="#f3f6f2", ec="#cdd9c6", lw=1, zorder=0))
    ax.text(6, rb_y+20, "External Payment Rails and Providers",
            fontsize=8.5, fontweight="bold", color=INK, ha="left")
    rails = ["Check Print Vendor /\nPositive Pay", "EFT / ACH\nProcessor",
             "Card\nProcessor", "Digital Wallet /\nPush Payment"]
    rxs = [6, 22, 38, 52]
    rcs = []
    for x, t in zip(rxs, rails):
        rcs.append(box(ax, x, rb_y+11, 15, 6, t, fc=NAVY, fs=7.5))
        box(ax, x, rb_y+2, 15, 6, "", fc=GREEN)
    for c in rcs:
        arrow(ax, (c[0], ev_y), (c[0], rb_y+17), color=GREY)
    bank = box(ax, 52, rb_y+2, 15, 6, "Bank Settlement /\nReturn Files", fc=STEEL, fs=7.5)

    # Ops band
    ax.add_patch(FancyBboxPatch((72, rb_y-1), 24, 22,
                 boxstyle="round,pad=0.02,rounding_size=0.3",
                 fc="#eef2f6", ec="#c9d4de", lw=1, zorder=0))
    ax.text(84, rb_y+20, "Operations, Risk &\nObservability",
            fontsize=8.5, fontweight="bold", color=INK, ha="center")
    ops = ["Business Payment Dashboard", "Alerting & Monitoring",
           "Payment Ops Workbench", "General Ledger", "Fraud / Risk Review"]
    for i, t in enumerate(ops):
        box(ax, 73, rb_y+16-i*3.4, 22, 2.8, t, fc=STEEL, fs=7)
    arrow(ax, (bank[0], rb_y+8), (72, rb_y+10), color=GREY)

    save(fig, "Figure1_architecture")


# ---------------------------------------------------------------------------
# FIGURE 2 — State machine
# ---------------------------------------------------------------------------
def figure2():
    fig, ax = plt.subplots(figsize=(13, 8.5))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.text(50, 98, "Canonical Payment State Machine",
            ha="center", va="top", fontsize=15, fontweight="bold", color=NAVY)

    S = {}
    W, H = 15, 6.5
    def st(name, x, y, fc=NAVY):
        # store center + geometry for edge routing to box borders
        c = box(ax, x, y, W, H, name, fc=fc, fs=9)
        S[name] = dict(x=x, y=y, cx=x+W/2, cy=y+H/2)
        return c

    # Row 1 (top): happy path left->right
    st("Created",           8, 82, NAVY)
    st("Validated",        30, 82, TEAL)
    st("Submitted",        52, 82, NAVY)
    st("Accepted",         74, 82, GREEN)
    # Row 2
    st("Failed",            8, 66, RED)
    st("Unknown",          41, 66, GREY)
    st("Pending\nSettlement", 74, 66, TEAL)
    # Row 3
    st("Reissue\nPending", 41, 48, STEEL)
    st("Returned",         63, 48, ORANGE)
    st("Settled",          85, 48, NAVY)
    # Row 4
    st("Cancelled",        63, 30, GREY)
    st("Reconciled",       85, 30, STEEL)

    def edge(a, b, side_a, side_b, label="", color=INK, ls="-", lpos=0.5, loff=(0,0)):
        A, B = S[a], S[b]
        def pt(s, side):
            if side == "R": return (s['x']+W, s['cy'])
            if side == "L": return (s['x'],   s['cy'])
            if side == "T": return (s['cx'],  s['y']+H)
            if side == "B": return (s['cx'],  s['y'])
        p1, p2 = pt(A, side_a), pt(B, side_b)
        arrow(ax, p1, p2, color=color, ls=ls)
        if label:
            lx = p1[0] + (p2[0]-p1[0])*lpos + loff[0]
            ly = p1[1] + (p2[1]-p1[1])*lpos + loff[1]
            ax.text(lx, ly, label, fontsize=7, style="italic",
                    ha="center", va="center", color="#333",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))

    # start marker
    ax.add_patch(Circle((3.5, 85.2), 1.4, color="black", zorder=3))
    arrow(ax, (4.9, 85.2), (8, 85.2), color=INK)
    ax.text(3.5, 81.5, "Start", fontsize=8, style="italic", ha="center")

    # happy path
    edge("Created", "Validated", "R", "L", "data validation\npassed", loff=(0,3.2))
    edge("Validated", "Submitted", "R", "L", "sent to\nrail/provider", loff=(0,3.2))
    edge("Submitted", "Accepted", "R", "L", "provider\naccepted", loff=(0,3.2))
    edge("Accepted", "Pending\nSettlement", "B", "T", "settlement\npending", loff=(7,0))
    # failure / unknown
    edge("Created", "Failed", "B", "T", "validation\nfailed", color=RED, loff=(-5,0))
    edge("Submitted", "Unknown", "B", "T", "timeout /\nno response", color=GREY, loff=(7,0))
    edge("Unknown", "Submitted", "T", "B", "status inquiry\nconfirms acceptance",
         color=GREY, loff=(-11,0))
    edge("Failed", "Unknown", "R", "L", "manual or\nautomated review", color=ORANGE, loff=(0,2.5))
    # settlement outcomes
    edge("Pending\nSettlement", "Settled", "B", "T", "settlement\nconfirmed", loff=(6,0))
    edge("Pending\nSettlement", "Returned", "B", "L", "return\nreceived", color=ORANGE, loff=(3,3))
    edge("Settled", "Reconciled", "B", "T", "matched w/\nbank & ledger", loff=(7,0))
    # returned -> reissue / cancelled
    edge("Returned", "Reissue\nPending", "L", "R", "corrected\ndata received", color=STEEL, loff=(0,2.5))
    edge("Returned", "Cancelled", "B", "T", "stop\npayment", color=GREY, loff=(5,0))
    # reissue safe retry back to submitted
    edge("Reissue\nPending", "Submitted", "T", "B", "safe retry using\nidempotency key",
         color=STEEL, ls="--", lpos=0.72, loff=(4,0))
    # reconciled loop back for returns matched to original
    edge("Reconciled", "Reissue\nPending", "B", "B", "return matched w/ original", lpos=0.5, loff=(0,-12))

    save(fig, "Figure2_state_machine")


# ---------------------------------------------------------------------------
# Generic sequence-diagram helper
# ---------------------------------------------------------------------------
def sequence(name, title, actors, steps, notes=None, alts=None, footer=None):
    fig, ax = plt.subplots(figsize=(12, 7.5))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.text(50, 98, title, ha="center", va="top",
            fontsize=13, fontweight="bold", color=NAVY)

    n = len(actors)
    xs = [6 + i*(88/(n-1)) for i in range(n)]
    top = 90; bottom = 6
    cols = [NAVY, TEAL, RED, STEEL, ORANGE, GREEN, NAVY, TEAL, RED, STEEL, ORANGE, GREEN]
    for x, a, c in zip(xs, actors, cols):
        box(ax, x-5.2, top, 10.4, 5, a, fc=c, fs=6.8)
        ax.add_line(Line2D([x, x], [bottom, top], color="#b8c2cc",
                    lw=0.8, ls=(0, (4, 3)), zorder=0))

    ystep = (top - bottom - 8) / (len(steps) + 1)
    y = top - 4
    for i, (src, dst, label, ret) in enumerate(steps, 1):
        y -= ystep
        x1, x2 = xs[src], xs[dst]
        style = "-|>"
        ls = "--" if ret else "-"
        if x1 == x2:
            ax.annotate("", xy=(x1+3, y-1.2), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1))
            tx = x1 + 4
        else:
            arrow(ax, (x1, y), (x2, y), color=INK, ls=ls)
            tx = min(x1, x2) + abs(x2-x1)/2
        ax.text(tx, y+1.1, f"{i}  {label}", fontsize=6.6, ha="center",
                va="bottom", color=INK)

    if notes:
        for (x, yy, txt) in notes:
            ax.text(xs[0]-5, yy, txt, fontsize=6.6, style="italic",
                    ha="left", va="center", color="#444",
                    bbox=dict(boxstyle="round,pad=0.3", fc="#fdf6e3", ec="#d9c58a"))

    if alts:
        aw = 88/len(alts) - 2
        for j, (h, items, col) in enumerate(alts):
            ax0 = 6 + j*(aw+3)
            ax.add_patch(FancyBboxPatch((ax0, 1), aw, 14,
                         boxstyle="round,pad=0.2", fc="white", ec=col, lw=1.2))
            ax.text(ax0+1.5, 13.5, "alt  " + h, fontsize=7, fontweight="bold",
                    color=col, va="top")
            for k, it in enumerate(items):
                ax.text(ax0+1.5, 11-k*2.2, "• " + it, fontsize=6.2, va="top")

    if footer:
        ax.text(50, 0.5, footer, ha="center", fontsize=7.5,
                style="italic", color="#444")
    save(fig, name)


def figure3():
    actors = ["Claims\nSystem", "Payment\nIntent API", "Payment\nOrchestrator",
              "Idempotency\nService", "Rules\nEngine", "State\nMachine",
              "EFT/ACH\nProcessor", "Event\nBus", "General\nLedger",
              "Notification", "Payment\nOps"]
    steps = [
        (0,1,"Create payment intent (claimId, payeeId, amount, type)",0),
        (1,2,"Submit payment intent",0),
        (2,3,"Check idempotency key",0),
        (3,2,"No duplicate found",1),
        (2,4,"Validate payee, claim status, eligibility",0),
        (4,2,"Validation passed",1),
        (2,5,"Create payment record (state = Validated)",0),
        (2,6,"Submit EFT payment request",0),
        (6,2,"Accepted with providerReferenceId",1),
        (2,5,"Update state = Accepted",0),
        (2,7,"Publish PaymentAccepted event",0),
        (7,9,"Send payment initiated notification",0),
        (6,8,"Settlement / return report",0),
    ]
    alts = [
        ("Settlement Successful",
         ["Update state = Settled", "Post to General Ledger",
          "Ledger posting successful", "Update state = Reconciled",
          "Publish PaymentReconciled"], GREEN),
        ("Payment Returned",
         ["Update state = Returned", "Publish PaymentReturned",
          "Request corrected info", "Create exception task"], ORANGE),
        ("Amount / Provider Mismatch",
         ["Mark reconciliation exception", "Route to payment ops queue"], RED),
    ]
    sequence("Figure3_EFT_sequence",
             "Sequence Diagram for EFT-Based Insurance Claim Disbursement",
             actors, steps, alts=alts)


def figure4():
    actors = ["Billing/\nClaims", "Payment\nIntent API", "Idempotency\nService",
              "Payment\nOrchestrator", "Payment\nProvider", "Payment\nState Store"]
    steps = [
        (0,1,"Submit payment request (idempotencyKey = claim123-payee456-amt789-v1)",0),
        (1,2,"Reserve idempotency key",0),
        (2,1,"Key reserved",1),
        (1,3,"Process payment",0),
        (3,4,"Submit payment",0),
        (4,3,"Payment accepted",1),
        (0,4,"Retry same payment request (same idempotencyKey)",0),
        (0,1,"Retry: check idempotency key",0),
        (1,2,"Existing request found",0),
        (1,3,"Fetch existing payment result",0),
        (3,5,"Return original paymentId, Accepted state",0),
        (3,1,"Return existing payment result",1),
        (1,0,"Return existing payment result",1),
    ]
    notes = [(0, 62, "Network timeout occurs\nbefore response\nreaches caller")]
    sequence("Figure4_idempotent_retry",
             "Idempotent Retry Flow for Preventing Duplicate Insurance Payments",
             actors, steps, notes=notes,
             footer="No duplicate provider call.")


if __name__ == "__main__":
    figure1()
    figure2()
    figure3()
    figure4()
    print("done")
