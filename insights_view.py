import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from insights_engine import forecast, review, demo_rows


def weekly(tx, inr):
    st.markdown("### What might go out in a week?")
    result = forecast(tx)
    if result is None:
        st.info(
            "Use the sample household or add at least 14 consecutive weeks of records with outgoing payments. Gaps start a fresh history."
        )
        return
    h, err, values, date = result
    best = err.idxmin()
    a, b, c = st.columns(3)
    a.metric("Estimated money out", inr(values[best]))
    b.metric("Lowest past error", best)
    c.metric("Average miss", inr(err[best]))
    end = date + pd.Timedelta(days=6)
    st.caption(
        f"Estimate for {date:%d %b} – {end:%d %b %Y} · The last recorded week is held back because it may be incomplete. This estimate covers the whole week, including days already recorded."
    )
    st.write(
        f"Over {len(h)} earlier weeks, **{best}** came closest on average. Each prediction uses only records before its test week."
    )
    a, b = st.columns([1.5, 1])
    palette = ["#5845B5", "#158675", "#D47C42"]
    with a:
        method = st.selectbox(
            "Compare actual payments with", list(err.index), index=list(err.index).index(best)
        )
        fig = go.Figure()
        fig.add_bar(x=h.index, y=h.Actual, marker_color="#CFCAF5", name="Recorded")
        fig.add_scatter(
            x=h.index, y=h[method], mode="lines+markers", line_color="#14776E", name=method
        )
        fig.update_layout(
            height=280,
            margin=dict(l=0, r=10, t=8, b=0),
            legend=dict(orientation="h"),
            hovermode="x unified",
            yaxis_tickprefix="₹",
            xaxis_tickformat="%d %b",
        )
        st.plotly_chart(fig, width="stretch")
    with b:
        st.markdown("**Average weekly error**")
        st.caption("Shorter bars mean smaller misses.")
        for name, color in zip(err.index, palette):
            st.markdown(
                f'<div class="rank">{name}<span>{inr(err[name])}</span><div class="rankline"><div style="background:{color};width:{100*err[name]/max(1,err.max())}%"></div></div></div>',
                unsafe_allow_html=True,
            )
    with st.expander("How the three estimates work"):
        st.write("**4-week mean** averages the previous four weekly totals.")
        st.write("**Ridge** learns how the last two weeks relate to the following week.")
        st.write(
            "**Calendar** looks at each day of the month, such as rent on the 3rd. Each date gets one extra observation equal to the overall daily average."
        )
        st.write(
            "The first and last weeks are excluded. Within the latest uninterrupted run of weeks with entries, days without entries count as zero. Missing records can distort the result. All debits count, including investments and transfers."
        )
        st.caption(
            "The same weeks are used to choose and describe the best method. Its error may be optimistic. This is an educational estimate."
        )
        st.table(
            pd.DataFrame(
                {
                    "Method": list(values),
                    "Estimate": [inr(x) for x in values.values()],
                    "Average error": [inr(v) for v in err],
                }
            )
        )
        st.download_button(
            "Download weekly comparison",
            h.round(2).to_csv(index_label="Week starting"),
            "weekly-comparison.csv",
            "text/csv",
        )


def alerts(tx, inr):
    st.markdown("### Which payments deserve a second look?")
    st.caption(
        "Review prompts only. The model cannot confirm fraud or decide whether a payment was authorised."
    )
    example = st.toggle("Try three fictional cafe payments", value=False)
    if example:
        st.info(
            "Temporary preview · Two payments of ₹620 and one of ₹18,000. Your ledger, forecast and PDF stay unchanged."
        )
    d = review(demo_rows(tx) if example else tx)
    flagged = d[d.Reason.ne("")].copy()
    a, b, c = st.columns(3)
    a.metric("Payments checked", len(d))
    b.metric("Review prompts", len(flagged))
    c.metric("Possible repeats", int(d.Reason.str.contains("Same merchant").sum()))
    if len(d) < 30:
        st.caption(
            "Only rule checks are active. The model needs at least 30 outgoing transactions."
        )
    if not flagged.empty:
        flagged = flagged.sort_values(["Date", "Debit"], ascending=False)
        for _, r in flagged.head(4).iterrows():
            with st.container(border=True):
                x, y = st.columns([3, 1])
                x.text(str(r.Merchant)[:50])
                y.markdown("**" + inr(r.Debit) + "**")
                st.caption(f"{r.Date:%d %b %Y} · {r.Category} · Category median {inr(r.Median)}")
                st.write(r.Reason)
                if pd.notna(r.Score):
                    st.caption(f"Isolation Forest score {r.Score:.3f} · review threshold 0.640")
    else:
        st.info("No payments crossed the review thresholds.")
    with st.expander("See all payments and how they were checked"):
        st.write(
            "Rules check for repeated amounts at the same merchant within three days, round payments of ₹10,000 or more outside rent and investments, and payments above three times the median in categories with at least five payments."
        )
        st.write(
            "Isolation Forest looks for uncommon combinations of amount, size relative to the category median, merchant frequency, weekday and day of month across this ledger. Higher scores indicate more unusual combinations. The fixed threshold is illustrative. Scores are not probabilities."
        )
        st.caption(
            "No labelled fraud data was used. Adding entries can change the scores. The model runs locally on the Streamlit server."
        )
        st.dataframe(
            d[["Date", "Merchant", "Category", "Debit", "Median", "Score", "Reason"]].sort_values(
                "Score", ascending=False
            ),
            hide_index=True,
            width="stretch",
        )
