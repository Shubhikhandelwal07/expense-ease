"""Visible scope and user interface for the annual tax workspace."""

from dataclasses import replace, asdict
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from scenarios import Case, estimate, schedule

ACT = "https://www.incometaxindia.gov.in/documents/d/guest/income_tax_act_2025_as_amended_by_fa_act_2026-pdf"
RATES = "https://www.incometaxindia.gov.in/documents/20117/15766092/FAQs-Budget-2026.pdf#page=64"
PORTAL = "https://www.incometax.gov.in/iec/foportal/"
RULES = [
    (
        "§19",
        "Salary standard deduction",
        "Up to ₹75,000 new or ₹50,000 old, limited to remaining salary. Do not enter a salary figure already reduced by this amount.",
    ),
    (
        "§123",
        "80C · eligible investments",
        "Combined eligible payments capped at ₹1,50,000 in this old regime model. Include only qualifying amounts. Check lock-in and reversal rules separately.",
    ),
    (
        "§124(3)",
        "80CCD(1B) · personal NPS",
        "Additional eligible contribution up to ₹50,000 under the old regime. Exclude employer contributions and amounts counted elsewhere.",
    ),
    (
        "§126",
        "80D · medical insurance",
        "Old regime non-cash premiums only. Self, spouse and dependent children form one group and parents another. Each cap is ₹25,000 or ₹50,000 where a qualifying resident senior is insured in that group. Medical expenditure and checkups excluded.",
    ),
    (
        "§129",
        "80E · education loan interest",
        "Old regime input for verified interest paid from taxable income on an eligible higher education loan for yourself or a qualifying relative. Check the lender, purpose and first year of interest payment. Limited to the initial year and seven following years, ending earlier if interest is fully paid. Exclude principal.",
    ),
    (
        "§153",
        "80TTA / 80TTB · deposit interest",
        "Old regime qualifying savings interest up to ₹10,000. For resident seniors the combined limit is ₹50,000 including eligible term deposits.",
    ),
    (
        "§156",
        "87A · rebate and marginal relief",
        "Resident individual with ordinary income. Old regime up to ₹12,500 at taxable income up to ₹5 lakh. New regime up to ₹60,000 at ₹12 lakh, then marginal relief where slab tax exceeds the excess income.",
    ),
    (
        "§202",
        "115BAC · new regime",
        "The new regime is the default. Income in each ₹4 lakh band up to ₹24 lakh is taxed at 0%, 5%, 10%, 15%, 20% and 25% respectively. Above that, 30%. Business or professional income can restrict switching. Confirm election history and timing.",
    ),
    (
        "Finance Act 2026",
        "Old regime & cess",
        "For residents under 60 the first ₹2.5 lakh is exempt, rising to ₹3 lakh at 60 and ₹5 lakh at 80. Remaining income to ₹5 lakh at 5%, next ₹5 lakh at 20%, then 30%. Both scenarios include 4% health and education cess after rebate.",
    ),
    (
        "§§403–408",
        "Advance tax",
        "Regular schedule on estimated tax after eligible source credits of ₹10,000 or more. Resident seniors without business or professional income are excluded. Special schedules and interest calculations need separate review.",
    ),
    (
        "§516",
        "Rounding",
        "Taxable income and final payable or excess are rounded to ₹10 after ignoring paise. Annual tax shown before credits is unrounded in the worksheet.",
    ),
    (
        "Manual input",
        "HRA and home loan",
        "Enter separately verified old regime HRA exemption and eligible self-occupied home loan interest only. The app does not determine exemption eligibility or calculate property losses for carry-forward.",
    ),
    (
        "Manual review",
        "GST, TDS, capital gains, crypto, foreign income, losses and rental income",
        "Outside this estimator. Check the relevant law and have a qualified professional review the details. TDS and TCS here are entered credits only.",
    ),
]


def links():
    st.markdown(
        f"[Income-tax Act 2025 · amended 2026]({ACT})　/　[Budget 2026 rates]({RATES})　/　[Official portal]({PORTAL})"
    )


def library():
    links()
    st.caption(
        "Selected provisions for tax year 2026–27. Open the full Act above and use Ctrl+F for other sections. Legacy numbers are search aids."
    )
    full_text()
    q = st.text_input("Find a rule", placeholder="Try 80D, 156, NPS or advance tax").strip().lower()
    found = [r for r in RULES if q in " ".join(r).lower()]
    if not found:
        st.info("No local entry. Search the full Act or check with a CA.")
    for section, name, note in found:
        with st.expander(section + "   ·   " + name, expanded=bool(q)):
            st.write(note)


def planner(inr):
    s = st.session_state
    saved = s.get("case", Case()) if s.get("tax_saved") else Case()

    def clear():
        s.pop("tax_saved", None)
        s.pop("case", None)
        for k in ("answers", "stage", "example"):
            s.pop(k, None)
        for k in list(s):
            if k.startswith("ty_"):
                del s[k]

    a, b = st.columns([4, 1])
    a.markdown("**India　 /　 01 Apr 2026 – 31 Mar 2027**　 ·　 Annual amounts in INR")
    b.button("Reset inputs", on_click=clear)
    st.caption(
        "Educational estimate only. Confirm eligibility with a CA before acting. No filing, interest, penalties, surcharge or regime election checks."
    )
    scope = st.selectbox(
        "Which situation fits?",
        [
            "Choose a tax situation",
            "Resident individual · ordinary salary, deposits or regular professional profit only",
            "Non-resident or special residency",
            "Capital gains, VDA, rent, losses, foreign or special-rate income",
            "Presumptive income, other claims, tax relief or complex case",
        ],
        index=1 if s.get("tax_saved") else 0,
        key="ty_scope",
    )
    if not scope.startswith("Resident individual"):
        s.pop("tax_saved", None)
        if scope != "Choose a tax situation":
            st.warning("This case needs a separate calculation. No estimate is displayed.")
        else:
            st.info(
                "Choose a tax situation to start. For a first test, use a resident aged 30 with ₹13 lakh salary and no other entries."
            )
        links()
        return

    def field(name, label, col, step=1000):
        return col.number_input(label, 0, 100000000, getattr(saved, name), step, key="ty_" + name)

    left, right = st.columns([1.1, 1])
    with left, st.container(border=True, key="panelincome"):
        st.markdown("#### 01　Income")
        a, b = st.columns(2)
        age = a.number_input("Age at 31 Mar 2027", 18, 110, saved.age, key="ty_age")
        salary = field("salary", "Salary before HRA & standard deduction", b, 10000)
        profit = field("profit", "Net professional profit", a)
        savings = field("savings", "Eligible savings interest", b)
        fixed = field("fixed", "Eligible bank FD interest", a)
        if profit and len(s.tx):
            work = s.tx.loc[s.tx.Category == "Work Expenses", "Debit"].sum()
            if work:
                st.caption(
                    f"All-time ledger work expenses　{inr(work)}. Confirm dates and eligibility separately. Avoid counting expenses twice."
                )
        st.caption(
            "Enter normal-rate taxable profit after expenses, excluding presumptive cases. Never use turnover or all bank credits as profit."
        )
        if profit:
            st.warning(
                "Confirm your right to choose the old regime, including prior elections and filing requirements."
            )
    with right, st.container(border=True, key="panelclaims"):
        st.markdown("#### 02　Deductions & credits")
        st.caption("Use verified amounts once each. Leave inapplicable claims at zero.")
        with st.expander("Investments, loans & insurance"):
            a, b = st.columns(2)
            inv = field("investments", "Eligible savings · 80C", a)
            education = field("education", "Eligible education loan interest · 80E", a)
            nps = field("nps", "Additional personal NPS", b)
            hra = field("hra", "Exempt HRA only", a)
            home = field("home", "Eligible self-occupied interest", b)
            family = field("family", "Self / family premium", a)
            parents = field("parents", "Parents’ premium", b)
            st.caption(
                "Eligible non-cash premiums only. Tick the relevant box if a covered person is a resident aged 60+, including yourself."
            )
            sf = st.checkbox("Senior insured in family group", saved.senior_family, key="ty_sf")
            sp = st.checkbox("Senior parent insured", saved.senior_parent, key="ty_sp")
        a, b = st.columns(2)
        withheld = field("withheld", "Eligible TDS / TCS", a, 100)
        paid = field("paid", "Advance tax paid", b, 100)
        st.caption(
            "Check credits against your tax records. The regular advance schedule assumes eligible source credits are available."
        )
    case = Case(
        salary,
        profit,
        savings,
        fixed,
        age,
        hra,
        home,
        inv,
        nps,
        family,
        parents,
        sf,
        sp,
        withheld,
        paid,
        education,
    )
    if case != saved:
        s.pop("tax_saved", None)
    if st.button("Compare regimes", type="primary", width="stretch"):
        try:
            for mode in (True, False):
                estimate(case, mode)
        except ValueError as err:
            st.error(str(err))
            return
        for k in ("answers", "stage", "example"):
            s.pop(k, None)
        s.case = case
        s.tax_saved = True
    if not s.get("tax_saved"):
        return
    (n, nd), (o, od) = [estimate(case, m) for m in (True, False)]
    total = "Annual tax before credits"
    x, y = n[total], o[total]
    st.markdown(
        "### "
        + (
            "Same annual tax"
            if x == y
            else f"{'New' if x<y else 'Old'} regime is lower by {inr(abs(x-y))}"
        )
    )
    for col, name, r in zip(st.columns(2), ["New", "Old"], [n, o]):
        with col, st.container(border=True, key="panel" + name.lower()):
            st.metric(name + " regime · annual tax", inr(r[total]))
            diff = r["Due (+) or excess (−)"]
            st.markdown(
                "**"
                + ("Potential excess credit" if diff < 0 else "Estimated balance due")
                + "　"
                + inr(abs(diff))
                + "**"
            )
    t, u, v, w = st.tabs(["Calculation", "What if?", "Advance tax", "Review checklist"])
    with t:
        st.caption(
            "Deductions are shown as positive amounts used. Credits reduce the balance. Headline figures display whole rupees."
        )
        df = pd.DataFrame(
            {
                "Line": list(n),
                "New (INR)": [float(i) for i in n.values()],
                "Old (INR)": [float(i) for i in o.values()],
            }
        )
        st.dataframe(df, hide_index=True, width="stretch")
        for name, detail in [("New", nd), ("Old", od)]:
            with st.expander(name + " regime by slab"):
                for lo, hi, rate, part, charge in detail:
                    st.write(f"{inr(lo)} – {inr(hi)}　 ·　 {inr(part)} × {rate}% = ₹{charge:,.2f}")
                if not detail:
                    st.write("No taxable income.")
        report = pd.concat(
            [
                pd.DataFrame(
                    {
                        "Line": [f"TY 2026-27 · {k}" for k in asdict(case)],
                        "New (INR)": list(map(int, asdict(case).values())),
                        "Old (INR)": list(map(int, asdict(case).values())),
                    }
                ),
                df,
            ]
        )
        st.download_button(
            "Download worksheet (CSV)",
            report.to_csv(index=False).encode("utf-8-sig"),
            "ExpenseEase-Estimate-2026-27.csv",
            "text/csv",
        )
    with u:
        more = st.slider("Additional qualifying savings · §123", 0, 150000, 0, 5000)
        extra = st.slider("Additional personal NPS · §124(3)", 0, 50000, 0, 1000)
        premium = st.slider("Additional eligible family premium", 0, 50000, 0, 1000)
        monthly = st.slider("Separate monthly savings goal", 0, 50000, 0, 500, key="ty_monthly")
        st.caption(
            f"Extra cash set aside per year　{inr(monthly*12)}. This goal does not reduce taxable income."
        )
        alt = replace(case, investments=inv + more, nps=nps + extra, family=family + premium)
        revised = estimate(alt, False)[0][total]
        st.write(
            "Change in old regime annual tax　 **"
            + inr(y - revised)
            + " lower**. The new regime stays unchanged."
        )
        f = go.Figure()
        for name, vals, c in [
            ("Current", [x, y], "#5642BE"),
            ("Scenario", [x, revised], "#138579"),
        ]:
            f.add_bar(name=name, x=["New", "Old"], y=list(map(float, vals)), marker_color=c)
        f.update_layout(height=265, margin=dict(t=10, b=15), yaxis_tickprefix="₹")
        st.plotly_chart(f, width="stretch")
        st.caption("Only the tax effect is shown. Contributions and premiums are cash outflows.")
        with st.expander("How would a higher salary affect both regimes?"):
            space = 5000000 - case.gross
            if space:
                points = sorted(set([0] + [min(space, k * 25000) for k in range(1, 41)]))
                fig = go.Figure()
                for mode, name, color in [(True, "New", "#5746BB"), (False, "Old", "#128778")]:
                    vals = [
                        float(estimate(replace(case, salary=salary + k), mode)[0][total])
                        for k in points
                    ]
                    fig.add_scatter(
                        x=[salary + k for k in points], y=vals, name=name, line_color=color
                    )
                fig.update_layout(
                    height=300,
                    xaxis_title="Gross salary (₹)",
                    yaxis_title="Annual tax (₹)",
                    margin=dict(t=20),
                )
                st.plotly_chart(fig, width="stretch")
                st.caption(
                    "All other original entries held fixed, including HRA. Slider adjustments above are excluded."
                )
            else:
                st.caption("At the upper limit for this calculator.")
    with v:
        reg = st.radio("Planning regime", ["New", "Old"], horizontal=True)
        rows = schedule(case, x if reg == "New" else y)
        if rows:
            st.table([{"By": d, "Cumulative": str(p) + "%", "Target": inr(z)} for d, p, z in rows])
        else:
            st.info(
                "No regular instalments under these assumptions. Check your tax situation and credits."
            )
        st.caption(
            "Cumulative targets before deducting advance payments. Do not add the rows. Actual timing, credit eligibility, earlier shortfalls and any interest need review."
        )
    with w:
        for item in [
            "Reconcile Form 16, interest certificates and profit records",
            "Verify deductions, residency and regime election",
            "Reconcile AIS, Form 26AS and payment challans",
            "Check exceptions, filing dates and computed tax with a CA",
        ]:
            st.checkbox(item, key="ty_review_" + item + str(hash(case)))
    links()


def index_pdf(raw, progress):
    from io import BytesIO
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTTextContainer

    pages = []
    for i, page in enumerate(extract_pages(BytesIO(raw), maxpages=1200)):
        pages.append(
            " ".join(
                " ".join(obj.get_text() for obj in page if isinstance(obj, LTTextContainer)).split()
            )
        )
        if i % 10 == 0:
            progress(i + 1)
    return pages


def full_text():
    import hashlib

    with st.expander("Search the full Act on this device"):
        st.markdown(
            f"Download the [official Act PDF]({ACT}) and select the saved file here. Use the original text PDF only. Indexing runs in this Streamlit session and can take a few minutes."
        )
        pdf = st.file_uploader("Income-tax Act PDF", type=["pdf"], key="act_pdf")
        if pdf is None:
            return
        if pdf.size > 35 * 1024 * 1024:
            st.warning("File exceeds the 35 MB local limit. Use the official viewer.")
            return
        fingerprint = hashlib.sha256(pdf.getvalue()).hexdigest()
        if fingerprint != st.session_state.get("indexed"):
            if not st.button("Index PDF"):
                return
            status = st.empty()
            try:
                pages = index_pdf(pdf.getvalue(), lambda n: status.caption(f"Reading page {n} …"))
                if not any(pages):
                    raise ValueError()
            except Exception:
                st.error(
                    "Could not read this document. Try the original text PDF or use Ctrl+F in the official viewer."
                )
                return
            finally:
                status.empty()
            st.session_state.pages_act = pages
            st.session_state.indexed = fingerprint
        pages = st.session_state.pages_act
        st.caption(
            f"Indexed {len(pages)} pages (limit 1,200). Uploaded text is unverified. Matches do not create calculation rules."
        )
        term = (
            st.text_input("Word or exact phrase", placeholder="e.g. capital asset").strip().lower()
        )
        if term:
            hits = [
                (i + 1, p, p.lower().find(term)) for i, p in enumerate(pages) if term in p.lower()
            ]
            st.write(f"{len(hits)} matching pages. First 20 shown.")
            for i, p, j in hits[:20]:
                st.markdown(f"**PDF page {i}**")
                st.text(p[max(0, j - 120) : j + len(term) + 190])
