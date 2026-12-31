import streamlit as st


def welcome(pages, go, sample, icon, est, inr):
    st.markdown(
        """<style>
    .deskhead{display:flex;justify-content:space-between;align-items:center;margin:0 0 8px;gap:10px}
    .deskhead b{font-size:1.45rem;letter-spacing:-.04em}
    .eyebrow{color:#5243ac;font-size:.74rem;font-weight:700;letter-spacing:.13em;text-transform:uppercase}
    .cover{display:flex;align-items:center;justify-content:space-between;border-radius:25px;background:linear-gradient(108deg,#eae7ff 1%,#eeedff 52%,#d6f3ee);padding:clamp(22px,3vw,47px);gap:12px;overflow:hidden}
    .cover svg{width:38%;max-width:380px;flex-shrink:0;margin:-24px 0}
    .headline{font-family:Georgia,serif;font-size:clamp(32px,3.55vw,58px);letter-spacing:-.046em;line-height:1.07;margin:16px 0;color:#21234d}
    .headline i{color:#5843b4}
    .lead,.desc{color:#545c77;font-size:.98rem;line-height:1.55;max-width:460px}
    .desc{font-size:.91rem;min-height:4.7em}
    .taskicon{width:46px;height:46px;border-radius:15px;display:grid;place-items:center}
    .taskname{font-weight:700;letter-spacing:-.03em;font-size:1.17rem;margin:16px 0 5px}
    .line{font-weight:650;font-size:1.22rem;letter-spacing:-.03em;margin-top:12px}
    [class*="st-key-startcard"]{background:white;padding:22px;border-radius:19px;border:1px solid #e3e5f0;box-shadow:0 6px 18px #38356805}
    [class*="st-key-startcard"]:hover{border-color:#bcb1ea;box-shadow:0 6px 22px #3835680c}
    @media(max-width:850px){.cover svg{display:none}.desc{min-height:0}.deskhead{flex-wrap:wrap}.deskhead b{font-size:1.2rem}}
    </style>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="deskhead"><b>Expense Ease</b><span class="chip">India　·　Tax year 2026–27</span></div>',
        unsafe_allow_html=True,
    )
    art = """<svg viewBox="0 0 340 246" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <circle cx="166" cy="122" r="112" fill="#ffffff" opacity=".44"/>
    <circle cx="166" cy="122" r="101" fill="none" stroke="#ada4db" stroke-dasharray="3 6"/>
    <ellipse cx="176" cy="219" rx="115" ry="10" fill="#384b9b" opacity=".10"/>
    <g transform="rotate(-6 170 130)">
    <rect x="72" y="43" width="177" height="172" rx="18" fill="#463990"/>
    <rect x="87" y="26" width="146" height="169" rx="12" fill="#fcfdff" stroke="#a99de6"/>
    <rect x="126" y="17" width="66" height="21" rx="8" fill="#8778da"/>
    <text x="102" y="66" fill="#30305c" font-size="16" font-weight="bold">Tax summary</text>
    <path d="M104 81h70 M104 93h49" stroke="#d4d0f3" stroke-width="6" stroke-linecap="round"/>
    <path d="M105 139l32-24 28 9 46-40" fill="none" stroke="#159882" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="211" cy="84" r="6" fill="#159882"/>
    <path d="M53 142q-2-13 12-13h55q9 0 16 11l6 8h111q12 0 10 13l-9 43q-2 12-16 12H82q-15 0-17-14Z" fill="#7060d4"/>
    <path d="M69 167h181" stroke="#8676e7" stroke-width="2"/>
    <rect x="88" y="181" width="42" height="10" rx="5" fill="#d7ceff"/></g>
    <circle cx="250" cy="165" r="42" fill="#e69b4d"/><circle cx="254" cy="161" r="40" fill="#ffcc75"/>
    <circle cx="254" cy="161" r="32" stroke="#fff0ba" stroke-width="2" fill="none"/>
    <path d="M242 145h25m-25 8h25m-25-8h7c16 0 16 18 0 18h-6l16 16" stroke="#90511f" stroke-width="4" fill="none" stroke-linecap="round"/>
    <circle cx="63" cy="68" r="25" fill="#148d7e"/><path d="m52 68 8 8 14-17" stroke="white" stroke-width="5" stroke-linecap="round" fill="none"/>
    <path d="M289 40v22m-11-11h22M27 162v16m-8-8h16" stroke="#8571d4" stroke-width="4" stroke-linecap="round"/></svg>"""
    st.markdown(
        '<div class="cover"><div><div class="eyebrow">Expense Ease　 /　 Virtual CA</div><div class="headline">Money and taxes,<br><i>one step at a time.</i></div><div class="lead">Explore a fictional household’s spending or follow a worked tax example. No sign-up or documents needed.</div></div>'
        + art.replace("\n", "")
        + "</div>",
        unsafe_allow_html=True,
    )
    if est is not None:
        st.info("Saved comparison　 ·　 Lower annual estimate before credits　 " + inr(est))
    st.markdown('<div class="line">Where would you like to start?</div>', unsafe_allow_html=True)
    cards = [
        (
            "landmark",
            "Calculate my tax",
            "Try a worked example or answer questions to see how an estimate is calculated.",
            "Get started",
            2,
            "#5640b1",
            "#edeaff",
        ),
        (
            "receipt",
            "See where I spend",
            "Add an expense yourself or import a statement to see your spending.",
            "Open my money",
            1,
            "#117c6e",
            "#d7f6ee",
        ),
        (
            "activity",
            "Explore a demo",
            "Walk through a fictional household’s spending, income and cash flow.",
            "Load sample data",
            0,
            "#a65324",
            "#ffebd7",
        ),
    ]
    for i, (col, (pic, title, note, button, page, fg, bg)) in enumerate(zip(st.columns(3), cards)):
        with col, st.container(key="startcard" + str(i)):
            st.markdown(
                f'<div class="taskicon" style="background:{bg}">{icon(pic,fg,24)}</div><div class="taskname">{title}</div><div class="desc">{note}</div>',
                unsafe_allow_html=True,
            )
            if page:
                st.button(
                    button,
                    width="stretch",
                    type="secondary" if i else "primary",
                    on_click=go,
                    args=(pages[page],),
                )
            elif st.button(button, width="stretch"):
                st.session_state.opening = 40000
                st.session_state.tx = sample()
                st.rerun()
    st.caption(
        "Session only　 ·　 Use sample or redacted data. Refreshing may clear your work. No return is filed."
    )
