"""Question-by-question intake. Both interfaces call the same calculation."""

import streamlit as st
from scenarios import Case, estimate
from desk import links

S = st.session_state
UNSURE = "I’m not sure"
income = [
    "Salary",
    "Freelance or professional work",
    "Salary and professional work",
    "Bank interest only",
    "Business, pension or another source",
    UNSURE,
]
options = [
    "Savings account interest",
    "Fixed deposit interest",
    "Eligible savings (EPF, PPF or similar)",
    "Extra personal NPS contributions",
    "Health insurance for my family or me",
    "Health insurance for parents",
    "Rent with a verified HRA exemption",
    "Interest on a self-occupied home loan",
    "Tax already deducted or collected",
    "Advance tax I paid myself",
    "Eligible higher education loan interest",
]
fields = [
    "savings",
    "fixed",
    "investments",
    "nps",
    "family",
    "parents",
    "hra",
    "home",
    "withheld",
    "paid",
    "education",
]
hints = [
    "Use the interest credited to your eligible savings accounts. Leave out your balance and transfers.",
    "Use your eligible deposit interest for the tax year. Exclude the original deposit amount.",
    "Enter the qualifying amount only once. Check your investment proofs or payroll statement for eligible savings often called 80C.",
    "National Pension System contributions you made yourself, excluding amounts already counted above and employer payments.",
    "Eligible non-cash health premiums for you, your spouse and dependent children. Leave out medical bills.",
    "Use eligible non-cash premiums you paid for your parents. Exclude reimbursements.",
    "Use the exempt portion of House Rent Allowance confirmed by payroll. Your rent and full allowance can be different.",
    "Use the eligible interest amount confirmed for a self-occupied home. The EMI also includes principal, so check your interest certificate.",
    "Check Form 26AS for eligible TDS and TCS credits. These are amounts paid towards your tax by someone else, such as your employer.",
    "Use your own advance tax challans. Exclude any amount deducted by an employer or bank.",
    "Use verified eligible interest paid this year, excluding principal. Check lender eligibility and the eight-year window in Learn about taxes under section 129.",
]


def flow(d):
    keys = ["source", "scope", "age"]
    if d.get("source") in (income[0], income[2]):
        keys += ["salary"]
    if d.get("source") in (income[1], income[2]):
        keys += ["profit"]
    keys += ["extras"]
    for key in fields:
        if key in d.get("extras", []):
            keys.append(key)
            if key in ("family", "parents"):
                keys.append("senior_" + ("parent" if key == "parents" else key))
    return keys + ["review", "result"]


def build(d):
    values = {k: d[k] for k in flow(d) if k in Case.__dataclass_fields__}
    if d.get("period") == "Monthly" and "salary" in values:
        values["salary"] *= 12
    return Case(**values)


def reset():
    for k in list(S):
        if k.startswith(("ty_", "ask_")) or k in [
            "answers",
            "stage",
            "case",
            "tax_saved",
            "example",
        ]:
            del S[k]


def demo():
    S.answers = dict(
        source=income[0],
        scope="Yes",
        age=30,
        period="Yearly",
        salary=1300000,
        extras=["withheld"],
        withheld=20000,
    )
    S.stage = "review"
    S.example = True


def explain(p, inr):
    new, old = [estimate(p, k)[0] for k in (True, False)]
    total = "Annual tax before credits"
    diff = "Due (+) or excess (−)"
    a, b = new[total], old[total]
    best = new if a <= b else old
    name = "New" if a <= b else "Old"
    line = (
        "Both regimes give the same annual estimate."
        if a == b
        else f"The {name.lower()} regime is lower by {inr(abs(a-b))} this year."
    )
    st.markdown("### " + line)
    for col, title, row in zip(st.columns(2), ["New", "Old"], [new, old]):
        with col, st.container(border=True, key="panel" + title.lower()):
            st.metric(title + " regime · estimated annual tax", inr(row[total]))
            st.write(
                ("Potential excess credit" if row[diff] < 0 else "Estimated amount left to pay")
                + "　 **"
                + inr(abs(row[diff]))
                + "**"
            )
    st.markdown("#### Explain my tax")
    st.write(
        f"Using the {name.lower()} regime as an example, here’s how your annual income of **{inr(p.gross)}** becomes a tax estimate."
    )
    taxable = best["Taxable income · §516"]
    st.write(
        f"**1. Income counted for tax**　{inr(taxable)} after applicable adjustments and rounding. The automatic salary deduction accounts for {inr(best['Standard deduction · §19'])}."
    )
    st.write(
        f"**2. Tax on that income**　Different portions are taxed at different rates. Together they come to {inr(best['Slab tax'])} before relief."
    )
    relief = best["Rebate · §156"] + best["Marginal relief · §156"]
    st.write(
        f"**3. Reductions and extra charges**　Rebate or marginal relief reduces tax by {inr(relief)}. The health and education charge adds {inr(best['Health & education cess'])}."
    )
    st.write(
        f"**4. Payments counted**　We subtracted {inr(p.withheld+p.paid)} in entered credits and payments from the annual estimate. Any excess still needs verification."
    )
    if p.profit:
        st.warning(
            "Professional income can restrict switching regimes. Verify your previous choices with a CA."
        )
    if st.button("Review my answers"):
        S.stage = "review"
        st.rerun()
    st.caption(
        "Practice amounts stay in Beginner mode."
        if S.get("example")
        else "Switch to Advanced → Tax Planner for the full worksheet, download and what-if charts."
    )
    links()


def guided(inr):
    d = S.setdefault("answers", {})
    key = S.setdefault("stage", "source")
    path = flow(d)
    i = path.index(key)
    a, b = st.columns([4, 1])
    a.markdown(
        '<div class="guide-label">INDIA　 /　 TAX YEAR 2026–27</div>', unsafe_allow_html=True
    )
    b.button("Start over", on_click=reset, width="stretch")
    st.markdown("## Calculate my tax")
    st.caption(
        "1 Apr 2026 to 31 Mar 2027　 ·　 Planning only. No return is filed. Use fictional amounts for practice."
    )
    if S.get("example"):
        st.info("Practice example · Fictional amounts. Start over for your own estimate.")
    if key == "result":
        explain(build(d), inr)
        return
    phase = (
        1
        if key in ("source", "scope", "age")
        else 2 if key in ("salary", "profit") else 4 if key == "review" else 3
    )
    st.progress(
        phase / 4,
        text=f"Step {phase} of 4　 ·　"
        + ["About you", "Income", "Other amounts", "Review"][phase - 1],
    )
    with st.container(border=True, key="panelguide"):
        blocked = None
        helptext = ""
        widget = "ask_" + key
        if key in ("source", "scope", "senior_family", "senior_parent"):
            title, choices, helptext = {
                "source": (
                    "How do you earn money?",
                    income,
                    "Choose your main source. You can add bank interest later. Students with a salary can choose Salary.",
                ),
                "scope": (
                    "Does this simple estimate fit you?",
                    ["Yes", "No", UNSURE],
                    "Choose Yes if you’re 18 or older, ordinarily resident in India for tax, and only have the income selected plus any Indian bank interest. Choose No for property rent received, share or crypto sales, overseas income, losses or special tax claims. Freelancers need actual profit records. If any part is unclear, choose I’m not sure.",
                ),
                "senior_family": (
                    "Is anyone insured in your family group a senior?",
                    ["Yes", "No", UNSURE],
                    "Count a resident aged 60 or older during this tax year, including yourself. Parents have a separate question.",
                ),
                "senior_parent": (
                    "Is a covered parent a senior?",
                    ["Yes", "No", UNSURE],
                    "Count a resident parent aged 60 or older during this tax year.",
                ),
            }[key]
            st.subheader(title)
            st.write(helptext)
            prior = d.get(key)
            if isinstance(prior, bool):
                prior = "Yes" if prior else "No"
            value = st.radio(
                title,
                choices,
                index=choices.index(prior) if prior in choices else None,
                key=widget,
                label_visibility="collapsed",
            )
            if value is None:
                blocked = ""
            elif value == UNSURE or (key == "scope" and value == "No") or value == income[4]:
                blocked = "Let’s pause here. Check your income records and residency with a CA. We can’t safely estimate this case yet. You can still explore the practice example."
            if key.startswith("senior"):
                value = value == "Yes"
        elif key == "extras":
            st.subheader("Which of these apply to you?")
            st.write(
                "Tick all that apply. We’ll ask for each amount separately. Open the examples below if you’re unsure."
            )
            value = []
            for f, label, hint in zip(fields, options, hints):
                if f == "hra" and "salary" not in path:
                    continue
                if st.checkbox(label, value=f in d.get(key, []), key="ask_select_" + f, help=hint):
                    value.append(f)
            with st.expander("What do these mean?"):
                for title, hint in zip(options, hints):
                    st.markdown(f"**{title}**  \n{hint}")
            if d["source"] == income[3] and not {"fixed", "savings"}.intersection(value):
                blocked = "Choose at least one bank interest source."
            if st.checkbox("I’m unsure or have another type of claim", key="ask_other"):
                blocked = "Check your documents with a CA. Leave this unchecked only after confirming your entries."
            elif not value and not blocked:
                st.caption(
                    "Continue only if none apply. No extra deductions or tax payments will be included."
                )
        elif key == "review":
            st.subheader("Do these yearly amounts look right?")
            p = build(d)
            st.write(d["source"] + "　 ·　 Age " + str(p.age) + "　 ·　 Resident")
            labels = {
                "salary": "Annual salary",
                "profit": "Net professional profit",
                **dict(zip(fields, options)),
                "senior_family": "Senior in family group",
                "senior_parent": "Senior parent",
            }
            for f in path:
                if f in labels:
                    x = getattr(p, f)
                    a, b = st.columns([3, 1])
                    a.write(labels[f])
                    b.write(("Yes" if x else "No") if isinstance(x, bool) else inr(x))
            if not d["extras"]:
                st.caption("No other amounts selected. Tax already paid is assumed to be zero.")
            try:
                for mode in (True, False):
                    estimate(p, mode)
            except ValueError as err:
                blocked = str(err)
        else:
            if key == "age":
                title, hint = (
                    "How old will you be on 31 March 2027?",
                    "Use your age in completed years. This helps calculate the old regime estimate.",
                )
            elif key == "salary":
                title, hint = (
                    "What’s your salary before deductions?",
                    "Use salary before tax and the standard deduction. Exclude employer costs. If your salary changed or you received a bonus, enter the full yearly amount.",
                )
            elif key == "profit":
                title, hint = (
                    "What was your yearly professional profit?",
                    "Use income after eligible work expenses. For example, ₹8 lakh in fees less ₹1 lakh in eligible expenses gives ₹7 lakh. Consult a CA if you use a presumptive calculation.",
                )
            else:
                title, hint = (
                    options[fields.index(key)] + " · how much this year?",
                    hints[fields.index(key)],
                )
            st.subheader(title)
            st.write(hint)
            if key == "salary":
                period = st.radio(
                    "Pay period",
                    ["Yearly", "Monthly"],
                    index=int(d.get("period") == "Monthly"),
                    horizontal=True,
                    key="ask_period",
                )
            value = st.number_input(
                "Age in years" if key == "age" else "Amount in rupees",
                min_value=18 if key == "age" else 0,
                max_value=110 if key == "age" else 100000000,
                value=d.get(key),
                step=1 if key == "age" else 100,
                key=widget,
                placeholder="Enter a number",
            )
            if key == "salary" and value and period == "Monthly":
                st.info("Assuming 12 identical months　 ·　 " + inr(value * 12) + " per year")
            if not value:
                blocked = ""
            if st.checkbox("I’m not sure", key="ask_help_" + key):
                blocked = "Pause here and check the figure. Use Back to change a selection or Start over to try a fictional example."
        if blocked:
            st.warning(blocked)
        a, b = st.columns([1, 2])
        if i:
            if a.button("Back", width="stretch"):
                S.stage = path[i - 1]
                st.rerun()
        if b.button(
            "Explain my tax" if key == "review" else "Continue",
            disabled=blocked is not None,
            type="primary",
            width="stretch",
        ):
            if key == "review":
                if not S.get("example"):
                    S.case = p
                    S.tax_saved = True
                S.stage = "result"
            else:
                if key == "source" and d.get(key) != value:
                    d.clear()
                if key == "salary":
                    d["period"] = period
                d[key] = value
                S.stage = flow(d)[i + 1]
                if not S.get("example"):
                    S.pop("tax_saved", None)
            st.rerun()
    if key == "source":
        st.button("Try a worked example", on_click=demo)
    st.caption(
        "Back returns to the previous question. Press Continue to keep your changes. Start over clears the tax comparison."
    )
