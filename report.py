"""One-page PDF, generated in memory from the visible ledger window."""

from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from scenarios import estimate


def amount(x):
    s = str(abs(int(round(x))))
    tail = s[-3:]
    s = s[:-3]
    while s:
        tail = s[-2:] + "," + tail
        s = s[:-2]
    return ("-" if round(x) < 0 else "") + tail


def render_report(cur, start, end, balance, case=None, demo=False):
    out = BytesIO()
    c = Canvas(out, pagesize=A4)
    c.setTitle("Expense Ease | Financial overview")
    c.setAuthor("Expense Ease")
    ink = "#232544"
    muted = "#565D77"
    violet = "#5544B2"
    teal = "#14766B"

    def box(x, y, w, h, color, r=12):
        c.setFillColor(HexColor(color))
        c.roundRect(x, y, w, h, r, fill=1, stroke=0)

    def text(x, y, s, size=10, color=ink, bold=False, right=False, width=510, font=None):
        font = font or ("Helvetica-Bold" if bold else "Helvetica")
        size = min(size, size * width / max(1, stringWidth(s, font, size)))
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        (c.drawRightString if right else c.drawString)(x, y, s)

    income, expense = cur.Credit.sum(), cur.Debit.sum()
    net = income - expense
    box(0, 0, 596, 843, "#FCFBFF", 0)
    box(36, 776, 26, 26, violet, 8)
    text(41, 784, "EE", 12, "#FFFFFF", True)
    text(71, 784, "EXPENSE EASE", 11, violet, True)
    text(558, 784, "SAMPLE ENTRIES INCLUDED" if demo else "SESSION SUMMARY", 9, muted, True, True)
    text(36, 735, "Financial overview", 34, font="Times-Bold")
    text(37, 710, f"{start:%d %b %Y}  –  {end:%d %b %Y}     /     {len(cur)} entries", 11, muted)
    text(558, 710, "INR   /   Whole rupees", 10, muted, right=True)
    for j, (label, value, color) in enumerate(
        [
            ("Money in", income, "#DCF4EC"),
            ("Money out", expense, "#FFEBD9"),
            ("Money left" if net >= 0 else "Shortfall", abs(net), violet),
        ]
    ):
        x = 36 + 177 * j
        box(x, 612, 168, 77, color)
        tone = ink if j != 2 else "#FFFFFF"
        text(x + 14, 663, label, 11, tone, True)
        text(x + 14, 630, amount(value), 22, tone, True, width=141)
    text(37, 585, "Opening balance", 10, muted)
    text(163, 585, amount(balance - net), 11, bold=True, width=118)
    text(318, 585, "Closing balance", 10, muted)
    text(558, 585, amount(balance), 11, bold=True, right=True, width=128)
    text(
        37,
        562,
        "Money out includes transfers and investments. The closing balance includes funds from earlier periods.",
        9,
        muted,
    )
    text(36, 518, "Where the money went", 19, font="Times-Bold")
    text(558, 519, "SHARE OF MONEY OUT", 8, muted, True, True)
    data = cur[cur.Debit > 0].groupby("Category").Debit.sum().sort_values(ascending=False)
    rows = list(data.head(5).items())
    if len(data) > 5:
        rows.append(("Remaining categories", data.iloc[5:].sum()))
    for i, (label, v) in enumerate(rows):
        y = 484 - i * 27
        text(37, y, str(label), 10, width=123)
        box(171, y, 218, 8, "#E9E8F4", 4)
        box(
            171,
            y,
            218 * v / expense,
            8,
            [violet, teal, "#E78557", "#9E82CB", "#D3A543", "#8595B6"][i],
            min(4, 109 * v / expense),
        )
        text(443, y, f"{v/expense:.1%}", 10, muted, right=True)
        text(558, y, amount(v), 10, bold=True, right=True, width=104)
    if not rows:
        text(37, 478, "No outgoing transactions in this period.", 11, muted)
    box(36, 111, 523, 181, "#EEEBFD")
    text(53, 264, "Annual tax comparison", 17, font="Times-Bold")
    text(541, 264, "01 APR 2026 – 31 MAR 2027", 9, violet, True, True)
    if case is not None:
        text(
            53,
            243,
            "Separate scenario from saved answers. Bank entries do not determine these amounts.",
            9,
            muted,
        )
        a, b = [estimate(case, new)[0] for new in (True, False)]
        for x, label in [(402, "New regime"), (541, "Old regime")]:
            text(x, 218, label, 10, violet, True, True)
        for i, (label, key) in enumerate(
            [
                ("Taxable income", "Taxable income · §516"),
                ("Annual tax before credits", "Annual tax before credits"),
                ("Balance after payments", "Due (+) or excess (−)"),
            ]
        ):
            y = 195 - 23 * i
            text(53, y, label, 10)
            for x, r in [(402, a), (541, b)]:
                text(x, y, amount(r[key]), 11, bold=True, right=True, width=125)
        text(
            53,
            125,
            "A negative balance indicates possible excess credit. Check the figures before filing.",
            9,
            muted,
        )
    else:
        text(53, 227, "No annual estimate included", 13, bold=True)
        text(
            53,
            201,
            "The dashboard summarises cash flow. A tax estimate needs separate yearly inputs.",
            10,
            muted,
        )
        text(
            53,
            175,
            "To add one, complete the tax planner, return to Home and select Include annual tax.",
            10,
            muted,
        )
        text(53, 149, "Practice examples remain separate from saved calculations.", 10, muted)
    text(
        37,
        78,
        "For educational use only. Review categories and verify tax estimates with a qualified professional.",
        9,
        muted,
    )
    text(37, 46, "EXPENSE EASE    /    DESIGN EXPERIENCE", 8, violet, True)
    text(558, 46, "01   /   01", 9, muted, True, True)
    c.showPage()
    c.save()
    return out.getvalue()
