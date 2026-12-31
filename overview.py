"""A session-only introduction and cash summary for the home page."""

from html import escape
import streamlit as st


def summary(inc, exp):
    net = inc - exp
    return net, net / inc if inc else None


def money_row(inc, exp, bal, inr):
    net, ratio = summary(inc, exp)
    items = [
        ("Money in", inr(inc), "All credits", "in"),
        ("Money out", inr(exp), "All debits", "out"),
        (
            "Money left" if net >= 0 else "Shortfall",
            inr(abs(net)),
            (
                "In minus out"
                if ratio is None
                else f"{abs(ratio):.0%} of money in" + (" over" if net < 0 else " left")
            ),
            "net",
        ),
        ("Closing balance", inr(bal), "Includes earlier funds", "bal"),
    ]
    st.markdown(
        '<div class="moneygrid">'
        + "".join(
            f'<div class="stat m{cls}"><div>{label}</div><strong>{num}</strong><small>{sub}</small></div>'
            for label, num, sub, cls in items
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    st.caption(
        "Transfers and investments count as money out. Money left is the change over the selected period."
    )


def insight(cur, prv, days, inr):
    spend = cur.Debit.sum()
    label = "Spending snapshot"
    if spend:
        totals = cur.groupby("Category").Debit.sum()
        msg = f"{totals.idxmax()} was your biggest outflow at {inr(totals.max())} ({totals.max()/spend:.0%})."
        if days and len(prv):
            delta = spend - prv.Debit.sum()
            msg += (
                f" Money out was {inr(abs(delta))} {'higher' if delta>0 else 'lower'} than in the previous {days} days."
                if delta
                else " Money out was unchanged."
            )
    else:
        msg = "No outgoing payments recorded in this period."
    st.markdown(
        f'<div class="takeaway"><b>{escape(label)}</b>　{escape(msg)}</div>', unsafe_allow_html=True
    )


CSS = """<style>
.moneygrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:10px 0 0}
.stat{background:white;color:#262645;border:1px solid #e3e5ef;padding:clamp(13px,1.5vw,26px);border-radius:18px;font-size:.92rem;font-weight:550}
.stat strong{display:block;font-weight:710;letter-spacing:-.03em;font-size:clamp(19px,1.8vw,31px);font-variant-numeric:tabular-nums;overflow-wrap:anywhere;margin:4px 0}
.stat small{display:block;font-size:.8rem;font-weight:400;color:#565b78}
.min{background:#e2f5ef}.mout{background:#ffede1}.mnet{background:linear-gradient(120deg,#433596,#6852c5);color:white}.mnet small{color:#fafaff}
.takeaway{padding:14px 18px;border-left:4px solid #8973da;background:#eeebff;color:#32315b;border-radius:4px 13px 13px 4px;margin:4px 0 13px}
.rank{margin:14px 0;font-size:.9rem}.rank span{float:right;font-weight:600}
.rankline{background:#eef0f7;border-radius:12px;height:9px;margin-top:6px;overflow:hidden}
.rankline div{height:100%;border-radius:12px}
@media(max-width:1060px){.moneygrid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}}
@media(max-width:480px){.stat{font-size:.83rem;padding:10px}.stat strong{font-size:17px}}
</style>"""
