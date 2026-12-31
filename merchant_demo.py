"""Read-only experiment. No real transactions are used for training."""

import streamlit as st
from categories import explain
from merchant_model import classify, suggest, report


@st.cache_data
def results():
    return report()


def preview():
    with st.container(border=True, key="panelmerchant"):
        st.markdown("### What did this payment buy?")
        st.caption("Try an expense description. This preview leaves the ledger unchanged.")
        preset = st.segmented_control(
            "Examples",
            ["Pizza order", "Unclear transfer", "New shop"],
            default="Pizza order",
            label_visibility="collapsed",
        )
        sample = {
            "Pizza order": "UPI / DOMINOS / INDORE",
            "Unclear transfer": "UPI / RAMESH / 01924",
            "New shop": "Rosefield clothing",
        }
        desc = st.text_input(
            "Payment description",
            sample.get(preset, ""),
            max_chars=180,
            key="preview_" + str(preset),
        )
        rule, word = explain(desc)
        match = classify(desc)
        final = suggest(desc)
        a, b = st.columns(2)
        a.metric("Keyword rule", rule)
        b.metric("Machine learning", match.category if match.method == "ML" else "Needs review")
        if final.category == "Other":
            st.info(
                "Check this payment manually. "
                + (
                    "The keyword and model disagree."
                    if final.method == "Conflict"
                    else "There isn’t enough matching text to suggest a category."
                )
            )
        elif final.method == "Keyword":
            st.write(
                f"**Suggested by a keyword · {final.category}**　 The model did not find a clear match."
            )
        else:
            st.write(
                f"**Suggested category · {final.category}**　 The closest training example was “{match.example}”."
            )
        if word:
            st.caption(f"Keyword found · {word}")
        with st.expander("How it works and where it fails"):
            st.write(
                "The model removes payment codes and compares short groups of letters with 60 labelled examples. A close match suggests the nearest example’s category. Weak or competing matches go to review."
            )
            st.caption(
                f"Closest text similarity · {match.score:.2f} on a 0–1 scale. This measures shared text, not the probability of a correct answer."
            )
            rows = results()
            cols = st.columns(3)
            for c, col in zip(cols, ("Rules", "ML", "Combined")):
                c.metric(
                    col + " · correct", f"{sum(r[col]==r['Expected'] for r in rows)} / {len(rows)}"
                )
            st.caption(
                "30 hand-written test descriptions with different merchant names. Some category words repeat. Unassigned rows count as misses. Results apply only to this synthetic set."
            )
            failed = st.checkbox("Show only missed or unassigned examples", True)
            st.dataframe(
                [r for r in rows if not failed or r["Combined"] != r["Expected"]],
                hide_index=True,
                width="stretch",
            )
