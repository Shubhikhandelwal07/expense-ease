"""Local Q&A. Retrieve selected rule notes or calculate from current session data."""

import re
from functools import lru_cache
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from scenarios import estimate
from insights_engine import forecast, review
from categories import CAT_LIST
from desk import RULES, ACT, RATES


@lru_cache(maxsize=1)
def index_rules():
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    return vec, vec.fit_transform(
        [" ".join([section, name, name, body]) for section, name, body in RULES]
    )


def rule_search(q):
    for token, section in {
        "80e": "§129",
        "80c": "§123",
        "80d": "§126",
        "87a": "§156",
        "80tta": "§153",
        "80ttb": "§153",
        "80ccd": "§124(3)",
        "nps": "§124(3)",
    }.items():
        if token in q.split():
            return next(row for row in RULES if row[0] == section)
    if "section" in q:
        m = re.search(r"section (\d+)", q)
        if m:
            return next((row for row in RULES if row[0].split("(")[0] == "§" + m.group(1)), None)
    vec, mat = index_rules()
    scores = (vec.transform([q]) @ mat.T).toarray()[0]
    idx = int(scores.argmax())
    return RULES[idx] if scores[idx] >= 0.16 else None


def respond(question, tx, opening, case, goals, score, inr, previous=None):
    q = " ".join(re.findall(r"[\w]+", question.lower()))

    def has(pattern):
        return bool(re.search(r"\b(?:" + pattern + r")\b", q))

    def result(msg, why, topic=None):
        return msg, why, topic

    if has("hi|hello|hey|namaste"):
        return result(
            "Ask about spending, unusual payments, weekly forecasts or a tax term like 80D.",
            "Local help",
        )
    if has("crypto|capital gains?|gst|nri|foreign|stock sales?|presumptive|rental income"):
        return result(
            "This case needs a separate review. Check the official guidance with a qualified CA.",
            "Outside the calculator’s scope",
        )
    if has("advance tax|advance payment"):
        return result(
            "Open Advanced → Tax Planner → Advance tax after calculating a scenario. Choose a regime to see its regular cumulative schedule.",
            "No payment or filing is made.",
        )
    if has(
        "80c|80d|80e|80tta|80ttb|80ccd|87a|nps|rebate|cess|hra|home loan|standard deduction|education loan|marginal relief|medical insurance|deposit interest|tax slab|tax slabs|section"
    ):
        rule = rule_search(q.replace("tax slabs", "new regime").replace("tax slab", "new regime"))
        if rule:
            section, name, body = rule
            return result(body, f"Rules Hub · {section} · {name}")
        return result(
            "I could not match that provision. Open Learn about taxes to check the official Act.",
            "No matching rule",
        )
    if has("tax|regimes?|tds|tds kitna|itr"):
        if has("file|filing|return|itr|notice"):
            return result(
                "Expense Ease does not file returns or respond to notices. Check the official portal with a qualified CA.",
                "Outside the calculator’s scope",
            )
        if not case:
            return result(
                "Choose Calculate my tax and complete a new comparison. The practice example stays separate.",
                "No saved calculation",
            )
        new, old = [estimate(case, m)[0] for m in (True, False)]
        k = "Annual tax before credits"
        return result(
            f"Estimated annual tax before credits is {inr(new[k])} under the new regime and {inr(old[k])} under the old regime. The difference is {inr(abs(old[k]-new[k]))}. Check eligibility before deciding.",
            "Saved calculation · 2026–27 · independent of bank entries",
        )
    if has("goals?"):
        return result(
            "\n".join(f"{g['name']} · {inr(g['saved'])} of {inr(g['target'])}" for g in goals)
            or "Create a goal in Budget & goals to track it here.",
            "Session goals",
        )
    if tx.empty:
        return result(
            "Select Home → Load sample data first, then try your question again.", "No entries yet"
        )
    if has("forecast|next week|agle hafte|prediction"):
        test = forecast(tx)
        if not test:
            return result(
                "I need more continuous weekly records. Try the sample household.",
                "Weekly forecast",
            )
        h, err, values, start = test
        method = err.idxmin()
        return result(
            f"The estimate for the week starting {start:%d %b %Y} is {inr(values[method])}. This is the last recorded week, which may already be partly complete.",
            f"{method} · average error {inr(err[method])} over {len(h)} earlier weeks",
        )
    if has("unusual|duplicate|duplicates|suspicious|fraud|repeat|flags?|alerts?"):
        d = review(tx)
        hits = (
            d.Reason.str.contains("Same merchant") if has("repeat|duplicates?") else d.Reason.ne("")
        )
        return result(
            f"{int(hits.sum())} of {len(d)} outgoing payments matched the requested checks. Open Advanced → Forecast & Alerts → Payment review for details.",
            "Whole ledger · flags do not establish fraud.",
        )
    if has("score"):
        return result(
            f"The illustrative money habits score is {score}/100. See Home for the components.",
            "Whole ledger · savings, reserve, investments and categorisation",
        )
    if has("balance"):
        return result(
            f"Closing balance is {inr(opening+tx.Credit.sum()-tx.Debit.sum())}.",
            "Opening balance plus all credits less all debits.",
        )
    aliases = {
        "food": "Dining",
        "grocery": "Groceries",
        "groceries": "Groceries",
        "travel": "Transport",
        "bills": "Bills & Utilities",
        "investment": "Investments",
        "khana": "Dining",
    }
    cat = next((c for c in CAT_LIST if c.lower() in q and c not in ("Income", "Other")), None)
    cat = cat or next((v for k, v in aliases.items() if has(k)), None)
    topic = (
        ("category", cat)
        if cat
        else (
            ("net", None)
            if has("left|saved|bachat|bacha|savings")
            else (
                ("income", None)
                if has("income|credits?|money in|aaya")
                else (
                    ("spending", None)
                    if has(
                        "spending|spent|spend|expense|expenses|money out|kharch|kharcha|paise|paisa|where did"
                    )
                    else None
                )
            )
        )
    )
    if has("why|how did|explain") and not topic and previous:
        topic = previous
    if not topic and has("last month|this month|all time|90 days|30 days|pichle mahine|is mahine"):
        topic = previous or ("spending", None)
    if not topic:
        rule = rule_search(q)
        if rule:
            return result(rule[2], f"Rules Hub · {rule[0]} · {rule[1]}")
        return result(
            "Try ‘Where did my money go?’, ‘Groceries last month’ or ‘What is 80D?’",
            "I couldn't match that question.",
        )
    end = tx.Date.max().normalize()
    start = tx.Date.min().normalize()
    if has("last month|pichle mahine"):
        end = end.replace(day=1) - pd.Timedelta(days=1)
        start = end.replace(day=1)
    elif has("this month|is mahine"):
        start = end.replace(day=1)
    elif has("90 days|30 days"):
        start = end - pd.Timedelta(days=89 if has("90 days") else 29)
    elif has(
        "yesterday|today|last year|last week|this week|january|february|march|april|may|june|july|august|september|october|november|december"
    ) or re.search(r"\d+ days", q):
        return result(
            "Try last month, this month, last 30 days, last 90 days or all time.",
            "Unsupported period",
            topic,
        )
    rows = tx[tx.Date.dt.normalize().between(start, end)]
    source = f"{start:%d %b %Y} – {end:%d %b %Y} · {len(rows)} entries"
    if rows.empty:
        return result("No entries for that period.", source, topic)
    kind, category = topic
    if kind == "category":
        out = rows.loc[rows.Category == category, "Debit"].sum()
        return result(
            f"{category} payments totalled {inr(out)}.", source + " · matching debits", topic
        )
    money = rows.Credit.sum()
    spent = rows.Debit.sum()
    if kind == "income":
        return result(
            f"Money in totalled {inr(money)}. This includes transfers.",
            source + " · all credits",
            topic,
        )
    if kind == "net":
        return result(
            f"{inr(money)} came in and {inr(spent)} went out. The net change was {inr(money-spent)}.",
            source + " · credits minus debits",
            topic,
        )
    totals = rows.groupby("Category").Debit.sum().sort_values(ascending=False)
    msg = f"Money out totalled {inr(spent)}."
    if spent:
        msg += f" The largest category was {totals.index[0]} at {inr(totals.iloc[0])} ({totals.iloc[0]/spent:.0%})."
    return result(msg, source + " · includes transfers and investments", topic)


def chat(tx, opening, case, goals, score, inr):
    import streamlit as st

    s = st.session_state
    st.caption(
        "English and simple Hinglish questions · Local search and calculations · No external AI service"
    )
    if tx.empty:
        st.info("Load sample data on Home to ask about money. Tax terms work without a ledger.")
    else:
        st.caption(
            f"All entries through {tx.Date.max():%d %b %Y} by default. Dates follow the latest entry. Earlier replies are snapshots."
        )
    prompts = [
        "Where did my money go?",
        "Kitna paisa bacha?",
        "Any unusual payments?",
        "What is 80D?",
    ]
    for i, col in enumerate(st.columns(4)):
        if col.button(prompts[i], width="stretch"):
            s.pending = prompts[i]
    if s.chat and st.button("Clear conversation"):
        s.chat = []
        s.pending = None
        s.pop("topic", None)
        st.rerun()
    typed = st.chat_input("Try ‘Dining this month’ then ‘And last month?’", max_chars=300)
    q = typed or s.pending
    s.pending = None
    if q:
        answer, why, s.topic = respond(q, tx, opening, case, goals, score, inr, s.get("topic"))
        s.chat = (s.chat + [(q, answer, why)])[-15:]
    for question, answer, why in s.chat:
        with st.chat_message("user"):
            st.text(question)
        with st.chat_message("assistant"):
            st.text(answer)
            st.caption(why)
            if why.startswith("Rules Hub"):
                st.markdown(f"[Official Act]({ACT}) · [Budget references]({RATES})")
