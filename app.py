"""Expense Ease – your pocket CA. Streamlit app for Indian households & gig workers (all amounts in ₹).
Run: streamlit run app.py
The annual tax worksheet and chat use the same deterministic engine.
Data lives only in st.session_state (in-memory) – wipe it from the Privacy page.
"""

import math, re
from datetime import date, timedelta
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Expense Ease · Virtual CA", page_icon=":material/currency_rupee:", layout="wide"
)
CREAM, NAVY, TEAL, CORAL, SUN, VIOLET = (
    "#F6F7FC",
    "#202641",
    "#5746BB",
    "#E8684A",
    "#F4B942",
    "#128778",
)
MINT, LAV, ROSE, INK, MUTE = "#7FCBCB", VIOLET, CORAL, NAVY, "#5F6B7C"
PAL = [
    TEAL,
    VIOLET,
    CORAL,
    SUN,
    "#5DB5B6",
    "#9C8FE6",
    "#F09A83",
    "#F8D27E",
    "#2C5F73",
    "#B9B0EE",
    "#7FCBCB",
    "#9AA5B4",
]
TODAY = date.today()

from html import escape
from ledger import overlaps

# ───────────────────────── 1. Design system: light virtual CA ─────────────────────────
CSS = """
:root{color-scheme:light}
html,body{background:@CREAM@;color:@NAVY@}
.stApp,section[data-testid=stSidebar],[data-testid=stPopoverBody],[data-testid=stExpander],[data-testid=stAlert],[data-testid=stChatMessage],[data-testid=stFileUploaderDropzone]{color:@NAVY@}
.stApp{background:@CREAM@;font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;font-size:15px;line-height:1.5}
header[data-testid=stHeader]{background:transparent}
[data-testid=stBottom],[data-testid=stBottom]>div{background:transparent!important}

/* ── text: always navy on light surfaces ── */
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp p,.stApp li,.stApp label,.stApp summary,[data-testid=stWidgetLabel] p,.stTabs [role=tab] p,.stApp textarea,.stApp input,[data-baseweb=select] [value],[data-baseweb=select] div{color:@NAVY@!important}
h1{font-weight:700!important;letter-spacing:-.02em;font-size:2.15rem!important}
h2,h3{font-weight:650!important;letter-spacing:-.01em}
[data-testid=stWidgetLabel] p,.stApp label p{font-size:.86rem;font-weight:500}
[data-testid=stCaptionContainer],[data-testid=stCaptionContainer] p{color:@MUTE@!important;font-size:.82rem}
::placeholder{color:#8B96A6!important;opacity:1}
.sub{color:@MUTE@;margin-top:-10px;font-size:1rem}
.pt{font-weight:600;font-size:1.02rem;margin-bottom:8px;color:@NAVY@}

/* ── inputs ── */
[data-baseweb=input],[data-baseweb=base-input],[data-baseweb=select]>div,[data-baseweb=textarea]{background:#fff!important;border-color:rgba(30,42,58,.16)!important;border-radius:10px!important}
[data-testid=stNumberInput] button{background:#FFFFFF!important;color:@NAVY@!important}
[data-baseweb=popover],[data-baseweb=popover] ul,[data-baseweb=menu],[data-baseweb=calendar]{background:#fff!important;color:@NAVY@!important}
[data-baseweb=popover] li,[data-baseweb=popover] [role=option],[data-baseweb=calendar] *{color:@NAVY@!important}
[data-baseweb=popover] li:hover,[data-baseweb=popover] [aria-selected=true]{background:rgba(15,139,141,.1)!important}
[data-baseweb=slider] [role=slider]{background:@TEAL@!important;box-shadow:none!important}
[data-testid=stSliderThumbValue],[data-testid=stSliderTickBarMin],[data-testid=stSliderTickBarMax]{color:@NAVY@!important}
[data-testid=stFileUploaderDropzone]{background:#fff;border:1.5px dashed rgba(30,42,58,.25);border-radius:12px}
[data-testid=stFileUploaderDropzone] *{color:@NAVY@!important}
[data-testid=stFileUploaderDropzone] button *{color:inherit!important}
[data-testid=stChatInput]{background:#fff;border:1px solid rgba(30,42,58,.16);border-radius:14px}
[data-testid=stChatMessage]{background:#fff;border:1px solid rgba(30,42,58,.08);border-radius:14px}

/* ── surfaces ── */
section[data-testid=stSidebar]{background:#FFFFFF;border-right:1px solid rgba(30,42,58,.1)}
[data-testid=stVerticalBlockBorderWrapper]{background:#ffffff;border:1px solid rgba(30,42,58,.1)!important;border-radius:16px;box-shadow:0 1px 2px rgba(30,42,58,.04),0 8px 24px rgba(30,42,58,.05)}
[data-testid=stVerticalBlockBorderWrapper]:has(.hero){background:linear-gradient(135deg,@TEAL@,@VIOLET@)!important;border:0!important;box-shadow:0 10px 28px rgba(15,139,141,.25)}
[data-testid=stVerticalBlockBorderWrapper]:has(.hero) .kl,[data-testid=stVerticalBlockBorderWrapper]:has(.hero) .kd,[data-testid=stVerticalBlockBorderWrapper]:has(.hero) .kv,[data-testid=stVerticalBlockBorderWrapper]:has(.hero) .up,[data-testid=stVerticalBlockBorderWrapper]:has(.hero) .dn{color:#fff!important}
[data-testid=stVerticalBlockBorderWrapper]:has(.hero) .ic{background:rgba(255,255,255,.2)!important;color:#fff!important}
[data-testid=stExpander] details{background:#ffffff;border:1px solid rgba(30,42,58,.1);border-radius:12px}
[data-testid=stPopoverBody]{background:#fff!important;border:1px solid rgba(30,42,58,.12);border-radius:14px}
[data-testid=stAlert]{border-radius:12px}

/* ── tabs ── */
.stTabs [data-baseweb=tab-highlight]{background:@TEAL@}
.stTabs [role=tab] p{font-size:.92rem;font-weight:500}
.stApp .stTabs [aria-selected=true] p{color:@TEAL@!important;font-weight:600}

/* ── custom components ── */
.k{display:flex;gap:14px;align-items:center;color:@NAVY@} .ic{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;flex:none;color:@TEAL@}
.kl{color:@MUTE@;font-size:.84rem;font-weight:500} .kv{font-size:1.5rem;font-weight:700;line-height:1.25;color:@NAVY@;letter-spacing:-.01em} .kd{font-size:.8rem;color:@MUTE@}
.up{color:#0B7173;font-weight:600} .dn{color:#C94E31;font-weight:600}
.row{display:flex;align-items:center;gap:12px;padding:9px 0;border-bottom:1px solid rgba(30,42,58,.08);color:@NAVY@}
.row .t{flex:1} .row .n{font-weight:600;font-size:.92rem;color:@NAVY@} .row .d{color:@MUTE@;font-size:.78rem}
.bar{height:8px;background:rgba(30,42,58,.1);border-radius:9px;overflow:hidden} .bar>div{height:100%;border-radius:9px;background:linear-gradient(90deg,#3FB0B2,@TEAL@)}
.banner{margin-bottom:14px;background:rgba(244,185,66,.18);border:1px solid rgba(244,185,66,.55);border-radius:14px;padding:13px 18px;font-size:1rem;color:@NAVY@}
.banner svg,.chip svg{margin-right:6px}
.logo{width:40px;height:40px;border-radius:12px;background:@NAVY@;color:#fff;display:flex;align-items:center;justify-content:center;flex:none}
.brand{font-weight:700;font-size:1.2rem;letter-spacing:-.01em;color:@NAVY@}
.chip{background:#fff;border:1px solid rgba(30,42,58,.12);border-radius:999px;padding:7px 14px;font-size:.85rem;font-weight:500;display:inline-block;color:@NAVY@}

/* ── buttons: every variant has an explicit background AND text colour ── */
.stApp button p,button p{color:inherit!important}
button[data-testid^="stBaseButton-secondary"],[data-testid=stBaseLinkButton-secondary],[data-testid=stPopoverButton],[data-testid=stPopover] button{background:#fff!important;border:1px solid rgba(30,42,58,.18)!important;color:@NAVY@!important;border-radius:12px;font-weight:500}
button[data-testid^="stBaseButton-secondary"]:hover,[data-testid=stBaseLinkButton-secondary]:hover,[data-testid=stPopoverButton]:hover,[data-testid=stPopover] button:hover{border-color:@TEAL@!important;color:@TEAL@!important;background:#F2FAFA!important}
button[data-testid^="stBaseButton-primary"]{background:@TEAL@!important;color:#fff!important;border:0!important;border-radius:12px;font-weight:600}
button[data-testid^="stBaseButton-primary"]:hover{background:#0B7173!important;color:#fff!important}
button[data-testid^="stBaseButton-primary"]:disabled{background:#B9C4C8!important;color:#fff!important}
button[data-testid="stBaseButton-segmented_control"]{background:#fff!important;color:@NAVY@!important;border:1px solid rgba(30,42,58,.18)!important;font-weight:500}
button[data-testid="stBaseButton-segmented_controlActive"]{background:@TEAL@!important;color:#fff!important;border:1px solid @TEAL@!important;font-weight:600}
section[data-testid=stSidebar] button[data-testid^="stBaseButton-secondary"]{justify-content:flex-start;text-align:left;background:transparent!important;border:0!important;padding:.6rem .9rem;font-size:.95rem}
section[data-testid=stSidebar] button[data-testid^="stBaseButton-secondary"] div{justify-content:flex-start;text-align:left}
section[data-testid=stSidebar] button[data-testid^="stBaseButton-secondary"]:hover{background:rgba(30,42,58,.07)!important;color:@NAVY@!important}
section[data-testid=stSidebar] button[data-testid^="stBaseButton-primary"]{justify-content:flex-start;text-align:left;background:@NAVY@!important;color:#fff!important;font-size:.95rem;padding:.6rem .9rem}
section[data-testid=stSidebar] button[data-testid^="stBaseButton-primary"] div{justify-content:flex-start;text-align:left}
[data-testid=stMainBlockContainer]{padding-top:3.5rem;padding-inline:clamp(1rem,3.4vw,4rem)}
[data-testid=stMain] .k:has(.kv){background:#ffffff;border:1px solid #DFE3F0;border-radius:16px;padding:15px 12px;gap:9px;min-height:128px;box-shadow:0 3px 9px #422d1605}
[data-testid=stMain] .k.featured:has(.kv){background:#493D99;border-color:#493D99}
.k.featured :is(.kl,.kv,.kd){color:#fff}
.k.featured .ic{background:#ffffff23!important;color:white!important}
.k:has(.kv) .ic{height:34px;width:34px}
.k .kv{font-size:clamp(1.07rem,1.5vw,1.6rem);font-variant-numeric:tabular-nums}
.k .kl{font-size:.82rem}
.k .kd{font-size:.75rem}
[data-testid=stCaptionContainer] p{color:#596678!important}
@media(min-width:641px) and (max-width:1290px){.k:has(.kv) .ic{display:none}}
@media(max-width:640px){[data-testid=stMain] .k:has(.kv){min-height:86px}}
[data-testid=stSidebarUserContent]{padding-top:1.2rem!important}
[data-testid=stSidebar] [data-testid=stVerticalBlock]{gap:.55rem}
section[data-testid=stSidebar] button[data-testid^="stBaseButton-primary"]{background:#eeeaff!important;color:#44359e!important}
.stApp [data-testid=stSidebar] button p,.stApp [data-testid=stMain] button p{color:inherit!important}
.logo{background:linear-gradient(135deg,#7762df,#46369d);box-shadow:0 5px 12px #5943c52b}
[data-testid=stMain] [data-testid=stVerticalBlock][style*="border:"]{background:#fff;border-radius:18px!important;border-color:#e1e4ef!important}
[data-testid=stMainBlockContainer]{max-width:1490px;padding-top:3.3rem}
[data-testid=stMain] .k.featured:has(.kv){background:linear-gradient(120deg,#392e85,#6552ca)}
[data-testid=stMain] .k:has(.kv){min-height:114px;box-shadow:0 5px 17px #28338007}
[data-testid=stMain] [data-testid=stNumberInput] button{background:#f1f0fb!important}
[data-testid=stMain] h1{letter-spacing:-.035em}
[data-testid=stMain] [data-testid=stVerticalBlock]:has(>div>div>div>div>.pt),[data-testid=stMain] [data-testid=stVerticalBlock]:has(>div>div>div>div>div>.pt),[data-testid=stMain] [class*="st-key-panel"]{background:white;border-radius:18px!important;border-color:#e1e4ef!important;box-shadow:0 6px 18px #392e8506}
.st-key-panelnew{background:linear-gradient(105deg,#e5faf4,white)!important}
.st-key-panelold{background:linear-gradient(105deg,#ede9ff,white)!important}
.guide-label{font-size:12px;letter-spacing:.13em;color:#5243ac;font-weight:700;padding-top:12px}
.st-key-panelguide{padding:clamp(16px,2vw,32px)!important}
.st-key-panelguide [data-testid=stRadio] [role=radiogroup]{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:10px!important;width:100%!important}
.st-key-panelguide [data-testid=stRadio] label{background:#f7f7fd;border:1px solid #e6e5f3;border-radius:12px;padding:12px 16px;width:100%}
.st-key-panelguide [data-testid=stRadio] label:has(input:checked){background:#eeebff;border-color:#8674d1}
#MainMenu,footer{visibility:hidden}
"""
for _k, _v in dict(
    CREAM=CREAM, NAVY=NAVY, TEAL=TEAL, CORAL=CORAL, SUN=SUN, VIOLET=VIOLET, MUTE=MUTE
).items():
    CSS = CSS.replace(f"@{_k}@", _v)
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

# Minimal line icons (24x24 grid, stroke only) – used instead of emojis
_P = {
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
    "card": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    "scale": '<path d="M12 3v18M5 21h14M5 7h14"/><path d="M5 7 2 14a3 3 0 0 0 6 0z"/><path d="M19 7l-3 7a3 3 0 0 0 6 0z"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "wallet": '<path d="M3 7a2 2 0 0 1 2-2h13v4"/><path d="M3 7v11a2 2 0 0 0 2 2h15V9H5a2 2 0 0 1-2-2z"/><circle cx="16.5" cy="14.5" r="1"/>',
    "in": '<path d="M17 7 7 17"/><path d="M17 17H7V7"/>',
    "out": '<path d="M7 17 17 7"/><path d="M7 7h10v10"/>',
    "coins": '<circle cx="9" cy="9" r="6"/><path d="M15.5 9.5A6 6 0 1 1 9.5 15.5"/>',
    "receipt": '<path d="M5 3h14v18l-3-2-2 2-2-2-2 2-2-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "lifebuoy": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="m5.6 5.6 3.5 3.5M14.9 14.9l3.5 3.5M18.4 5.6l-3.5 3.5M9.1 14.9l-3.5 3.5"/>',
    "bulb": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.9.7 1.5 1.6 1.5 2.6h4c0-1 .6-1.9 1.5-2.6A6 6 0 0 0 12 3z"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.1a2 2 0 0 0 2-1.5L21.5 8H6"/>',
    "car": '<path d="M4 16v-4l2-5h12l2 5v4"/><path d="M3 16h18v3H3z"/><path d="M4 12h16"/>',
    "utensils": '<path d="M6 3v8M3 3v5a3 3 0 0 0 6 0V3M6 11v10"/><path d="M17 21V3c-2.5 1.5-4 4-4 8h4"/>',
    "zap": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "trend": '<path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "trenddown": '<path d="m3 7 6 6 4-4 8 8"/><path d="M15 17h6v-6"/>',
    "bag": '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "pill": '<path d="m10.5 20.5-7-7a4.95 4.95 0 0 1 7-7l7 7a4.95 4.95 0 0 1-7 7z"/><path d="m8.5 8.5 7 7"/>',
    "film": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/>',
    "laptop": '<rect x="4" y="5" width="16" height="11" rx="2"/><path d="M2 20h20"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
    "repeat": '<path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>',
    "file": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M16 7l3 3"/>',
    "check": '<path d="m5 12 5 5 9-10"/>',
    "alert": '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17.5v.01"/>',
    "trophy": '<path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 6H3v2a4 4 0 0 0 4 4M17 6h4v2a4 4 0 0 1-4 4M12 14v4M8 21h8M10 18h4"/>',
    "sparkle": '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    "landmark": '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 21h18"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "rupee": '<path d="M6 4h12"/><path d="M6 9h12"/><path d="M8.5 4c4.5 0 6.5 1.8 6.5 5s-2 5-6.5 5H7l8 7"/>',
}


def ico(n, c="currentColor", s=18, w=1.8):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px">{_P.get(n, _P["receipt"])}</svg>'


def inr(x):
    """Indian grouping: 150000 -> ₹1,50,000"""
    x = int(round(x))
    s = str(abs(x))
    if len(s) > 3:
        s = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", s[:-3]) + "," + s[-3:]
    return ("-" if x < 0 else "") + "₹" + s


TINT = {
    "teal": ("rgba(15,139,141,.12)", TEAL),
    "violet": ("rgba(109,91,208,.12)", VIOLET),
    "coral": ("rgba(232,104,74,.12)", CORAL),
    "sun": ("rgba(244,185,66,.24)", "#B8820C"),
}


def kpi(
    icon,
    label,
    val,
    cur=None,
    prev=None,
    inverse=False,
    hero=False,
    tint="teal",
    note="vs prior period",
):
    bg, fg = TINT[tint]
    d = ""
    if prev:
        p = (cur - prev) / prev * 100
        good = (p >= 0) != inverse
        d = f'<span class="{"up" if good else "dn"}">{"↑" if p >= 0 else "↓"} {abs(p):.1f}%</span> <span class="kd">{note}</span>'
    with st.container(border=False):
        st.markdown(
            f'<div class="k {"featured" if hero else ""}"><div class="ic" style="background:{bg};color:{fg}">{ico(icon, s=20)}</div><div><div class="kl">{label}</div><div class="kv">{val}</div><div>{d or "<span class=kd>&nbsp;</span>"}</div></div></div>',
            unsafe_allow_html=True,
        )


def bar(pct, color=None):
    c = f"background:{color};" if color else ""
    return f'<div class="bar"><div style="width:{min(100, max(0, pct)):.0f}%;{c}"></div></div>'


def style(fig, h=280):
    fig.update_layout(
        height=h,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=INK, size=12),
        showlegend=bool(fig.layout.showlegend),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(30,42,58,.08)", tickprefix="₹", tickformat="~s"),
    )
    return fig


def show(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def title(t):
    st.markdown(f'<div class="pt">{t}</div>', unsafe_allow_html=True)


from desk import planner, library, estimate

# ───────────────────────── 4. Categorisation, ingestion, sample data ─────────────────────────
from categories import CAT_LIST
from merchant_model import suggest
from merchant_demo import preview as merchant_preview
from statements import read_upload, sample

EMO = {
    "Groceries": "cart",
    "Rent": "home",
    "Transport": "car",
    "Dining": "utensils",
    "Bills & Utilities": "zap",
    "Investments": "trend",
    "Shopping": "bag",
    "Health": "pill",
    "Entertainment": "film",
    "Work Expenses": "laptop",
    "Income": "briefcase",
    "UPI Transfers": "repeat",
    "Other": "receipt",
}
COLS = ["Date", "Merchant", "Debit", "Credit", "Category", "Source"]

# ───────────────────────── 5. Session state (local, in-memory) ─────────────────────────
S = st.session_state
S.setdefault(
    "tx",
    pd.DataFrame(columns=COLS).astype(
        {"Date": "datetime64[ns]", "Debit": "float64", "Credit": "float64"}
    ),
)
S.setdefault("opening", 0)

S.setdefault("page", ":material/home:  Overview")
S.setdefault("goals", [])
S.setdefault("chat", [])
S.setdefault("pending", None)
S.setdefault(
    "budgets",
    {
        "Groceries": 9000,
        "Dining": 4000,
        "Transport": 4000,
        "Shopping": 5000,
        "Entertainment": 1500,
        "Bills & Utilities": 4000,
    },
)

tx = S.tx.copy()
tx["Date"] = pd.to_datetime(tx["Date"])
has = not tx.empty
anchor = tx.Date.max() if has else pd.Timestamp(TODAY)
EST = None
if S.get("tax_saved"):
    N_TAX, O_TAX = [estimate(S.case, m)[0]["Annual tax before credits"] for m in (True, False)]
    EST = min(N_TAX, O_TAX)


def window(days, back=0):
    end = anchor - pd.Timedelta(days=days * back)
    return tx[(tx.Date > end - pd.Timedelta(days=days)) & (tx.Date <= end)] if days else tx


def monthly_spend():
    return tx.Debit.sum() / max(1, tx.Date.dt.to_period("M").nunique()) if has else 0


def balance():
    return S.opening + tx.Credit.sum() - tx.Debit.sum()


def health_score():
    """0-100 composite: savings rate 40, emergency fund 30, investing 20, tidy categories 10."""
    if not has:
        return 0, []
    inc, exp = tx.Credit.sum(), tx.Debit.sum()
    sr = (inc - exp) / inc if inc else 0
    em = balance() / monthly_spend() if monthly_spend() else 0
    inv = tx[tx.Category == "Investments"].Debit.sum() / inc if inc else 0
    tidy = 1 - (tx.Category == "Other").mean()
    parts = [
        ("Savings rate", min(40, max(0, sr / 0.3 * 40)), 40, f"{sr*100:.0f}% saved (aim 30%+)"),
        ("Emergency fund", max(0, min(30, em / 6 * 30)), 30, f"{em:.1f} months covered (aim 6)"),
        ("Investing", min(20, inv / 0.1 * 20), 20, f"{inv*100:.0f}% of income invested (aim 10%+)"),
        ("Categorised", tidy * 10, 10, f"{tidy*100:.0f}% of transactions sorted"),
    ]
    return round(sum(p[1] for p in parts)), parts


def next_advance():
    for d, pct in [
        (date(2026, 6, 15), 15),
        (date(2026, 9, 15), 45),
        (date(2026, 12, 15), 75),
        (date(2027, 3, 15), 100),
    ]:
        if d >= TODAY:
            return d, pct
    return date(2027, 3, 15), 100


def insights():
    out = []
    if has:
        sp = tx.Debit.sum()
        cat = tx.groupby("Category").Debit.sum()
        inc = tx.Credit.sum()
        if sp and cat.get("Dining", 0) / sp > 0.12:
            out.append(
                (
                    "utensils",
                    f"Dining is {cat['Dining']/sp*100:.0f}% of your spend. Trimming 20% saves about {inr(cat['Dining']*.2/max(1,tx.Date.dt.to_period('M').nunique()))} a month.",
                )
            )
        if inc and cat.get("Rent", 0) / inc > 0.4:
            out.append(
                ("home", "Rent is over 40% of income. Consider a cheaper place or a flatmate.")
            )
        if (tx.Category == "Other").sum():
            out.append(("tag", f"{(tx.Category=='Other').sum()} transactions need a category."))
        m = tx.groupby(tx.Date.dt.to_period("M")).Credit.sum()
        if len(m) > 2 and m.std() > 0.3 * m.mean():
            out.append(
                (
                    "activity",
                    "Your income swings month to month. Budget on your lowest month, not the average.",
                )
            )
        if balance() / max(1, monthly_spend()) < 3:
            out.append(("lifebuoy", "Emergency fund is below 3 months of expenses."))

    return out


ALERTS = insights()


# ───────────────────────── 6. Sidebar ─────────────────────────
def nav_to(p):
    S.page = p


CA_PAGES = [
    ":material/trending_up:  Forecast & Alerts",
    ":material/folder_open:  Compliance & Vault",
    ":material/receipt_long:  Invoice Scanner",
    ":material/handshake:  Nudges & Notes",
    ":material/rocket_launch:  Startup Simulator",
]
PAGES = [
    ":material/home:  Overview",
    ":material/credit_card:  Transactions",
    ":material/balance:  Tax Planner",
    ":material/flag:  Budget & Goals",
    ":material/menu_book:  Rules Hub",
    ":material/chat_bubble:  Expense Ease",
    ":material/lock:  Privacy",
]
from overview import money_row, insight, CSS as overview_css

with st.sidebar:
    st.markdown(
        f'<div class="k" style="margin:4px 0 14px"><div class="logo">{ico("rupee", "#fff", 22, 2)}</div><div><div class="brand">Expense Ease</div><div class="kd">Virtual CA workspace</div></div></div>',
        unsafe_allow_html=True,
    )
    view = (
        st.segmented_control(
            "View",
            ["Beginner", "Advanced"],
            default="Beginner",
            key="viewsel",
            label_visibility="collapsed",
        )
        or "Beginner"
    )
    if has and tx.Source.eq("Sample").any():
        st.caption("Demo entries included")
    NAV = PAGES[:6] + (CA_PAGES if view == "Advanced" else []) + [PAGES[6]]
    if S.page not in NAV:
        S.page = PAGES[0]
    simple = [
        "Home",
        "My money",
        "Calculate my tax",
        "Budget & goals",
        "Learn about taxes",
        "Ask Expense Ease",
        "Privacy",
    ]
    for p_ in NAV:
        st.button(
            p_ if view == "Advanced" else p_.split("  ")[0] + "  " + simple[PAGES.index(p_)],
            key="nav" + p_,
            width="stretch",
            type="primary" if S.page == p_ else "secondary",
            on_click=nav_to,
            args=(p_,),
        )
    page = S.page
    st.caption("INDIA   /   TY 2026–27")
    st.caption("For planning only. Verify tax estimates with a CA before filing.")
    if has:
        st.caption(f"Ledger through {anchor:%d %b %Y}")
        if st.button("Review transactions", width="stretch", key="review"):
            S.page = PAGES[1]
            st.rerun()


def header(t, sub):
    a, q, b, c = st.columns([4, 1.4, 0.8, 2.1])
    a.markdown(f"# {t}")
    a.markdown(f'<div class="sub">{sub}</div>', unsafe_allow_html=True)
    q.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
    with q.popover(":material/add: Quick add", width="stretch"):  # available on every page
        with st.form("hqa", clear_on_submit=True):
            kind = st.radio("Type", ["Expense", "Income"], horizontal=True)
            amt = st.number_input("Amount (₹)", 0, 10**8, 0, 100)
            m = st.text_input("Merchant / note")
            cat = st.selectbox("Category", ["Auto"] + CAT_LIST)
            if st.form_submit_button("Add", type="primary") and m and amt:
                c_ = (
                    "Income"
                    if kind == "Income"
                    else (suggest(m).category if cat == "Auto" else cat)
                )
                S.tx = pd.concat(
                    [
                        S.tx,
                        pd.DataFrame(
                            [
                                dict(
                                    Date=pd.Timestamp(TODAY),
                                    Merchant=m,
                                    Debit=amt if kind == "Expense" else 0,
                                    Credit=amt if kind == "Income" else 0,
                                    Category=c_,
                                    Source="Manual",
                                )
                            ]
                        ),
                    ],
                    ignore_index=True,
                )
                st.rerun()
    b.markdown(
        f'<div class="chip" style="margin-top:14px">{ico("bell", s=15)}{len(ALERTS)}</div>',
        unsafe_allow_html=True,
    )
    c.markdown(
        f'<div class="chip" style="margin-top:14px">{ico("calendar", s=15)}{TODAY:%d %b %Y} · TY 2026–27</div>',
        unsafe_allow_html=True,
    )


# ───────────────────────── Page: Overview ─────────────────────────
if (
    page == PAGES[2]
    and view == "Beginner"
    and S.get("stage") == "result"
    and not S.get("tax_saved")
    and not S.get("example")
):
    S.stage = "review"
if page == PAGES[0]:
    if not has:
        from welcome import welcome

        welcome(PAGES, nav_to, sample, ico, EST, inr)
        st.stop()
    st.markdown(overview_css, unsafe_allow_html=True)
    header(
        "Financial overview",
        (
            "Sample household · Fictional entries included"
            if tx.Source.eq("Sample").any()
            else "Cash flow and spending for this session."
        ),
    )
    actions = [
        ("Upload statement", 1),
        ("Calculate my tax", 2),
        ("Budget & goals", 3),
        ("Ask Expense Ease", 5),
    ]
    with st.expander("Quick actions", expanded=view == "Advanced"):
        for col, (lbl, tg) in zip(st.columns(4), actions):
            col.button(lbl, key=f"qa{tg}", width="stretch", on_click=nav_to, args=(PAGES[tg],))
    per = (
        st.segmented_control(
            "Period",
            ["Last 30 days", "Last 90 days", "All time"],
            default="Last 30 days",
            label_visibility="collapsed",
        )
        or "Last 30 days"
    )
    days = {"Last 30 days": 30, "Last 90 days": 90, "All time": 0}[per]
    cur, prv = window(days), (window(days, 1) if days else tx.iloc[0:0])
    start = anchor - pd.Timedelta(days=days - 1) if days else tx.Date.min()
    st.caption(
        f"{start:%d %b %Y} – {anchor:%d %b %Y} · {len(cur)} entries · Ends on the latest entry"
    )
    inc, exp = cur.Credit.sum(), cur.Debit.sum()
    money_row(inc, exp, balance(), inr)
    insight(cur, prv, days, inr)
    from report import render_report

    export, options = st.columns([1, 2])
    include = False
    if EST is not None:
        include = options.checkbox(
            "Include annual tax",
            value=False,
            help="Add the latest saved tax inputs as a separate annual comparison. Check before sharing.",
        )
    else:
        options.caption("One-page summary for this period. Merchant names are omitted.")
    export.download_button(
        "Download PDF",
        render_report(
            cur,
            start,
            anchor,
            balance(),
            S.case if include else None,
            bool(tx.Source.eq("Sample").any()),
        ),
        file_name=f"ExpenseEase-{start:%Y%m%d}-{anchor:%Y%m%d}.pdf",
        mime="application/pdf",
        on_click="ignore",
        width="stretch",
        icon=":material/download:",
    )
    a, b = st.columns([1.35, 1])
    with a, st.container(border=True, key="panel0"):
        title("How your balance changed")
        if has:
            d = (tx.Credit - tx.Debit).groupby(tx.Date).sum().cumsum() + S.opening
            if days:
                d = d[d.index > anchor - pd.Timedelta(days=days)]
            f = go.Figure(
                go.Scatter(
                    x=d.index,
                    y=d.values,
                    mode="lines+markers",
                    marker_size=5,
                    line=dict(color=TEAL, width=3, shape="hv"),
                    hovertext=[inr(v) for v in d.values],
                    hoverinfo="text+x",
                )
            )
            f.update_yaxes(rangemode="normal")
            show(style(f, 285))
        else:
            st.caption("Your balance trend appears here.")
    with b, st.container(border=True, key="panel1"):
        title("Where your money went")
        totals = cur[cur.Debit > 0].groupby("Category").Debit.sum().sort_values(ascending=False)
        if len(totals):
            chart = st.segmented_control(
                "Breakdown",
                ["Top categories", "Donut"],
                default="Top categories",
                label_visibility="collapsed",
            )
            if chart == "Donut":
                f = go.Figure(
                    go.Pie(
                        labels=totals.index,
                        values=totals.values,
                        hole=0.62,
                        marker=dict(colors=PAL),
                        textinfo="none",
                        hovertemplate="%{label} · %{percent}<extra></extra>",
                    )
                )
                f.add_annotation(text=inr(exp), showarrow=False)
                f.update_layout(showlegend=True, legend=dict(font_size=11))
                show(style(f, 250))
            else:
                bars = list(totals.head(4).items())
                if len(totals) > 4:
                    bars.append(("Remaining categories", totals.iloc[4:].sum()))
                for i, (cat, amount) in enumerate(bars):
                    st.markdown(
                        f'<div class="rank"><span>{inr(amount)} · {amount/exp:.0%}</span>{escape(str(cat))}<div class="rankline"><div style="background:{PAL[i]};width:{amount/exp*100:.3f}%"></div></div></div>',
                        unsafe_allow_html=True,
                    )
        else:
            st.caption("No money went out in this period.")
    r, taxcol = st.columns([1.35, 1])
    with taxcol, st.container(border=True, key="panelannual"):
        title("Your yearly tax plan")
        st.caption("1 Apr 2026 – 31 Mar 2027 · Separate from the spending filter")
        if EST is None:
            st.write("Start with a few questions. You can practise with a fictional salary first.")
        else:
            st.metric("Lower annual estimate before credits", inr(EST))
            st.caption(
                "Based on the last saved tax answers. Your bank entries do not change this estimate."
            )
        st.button(
            "Open tax planner", key="annualjump", on_click=nav_to, args=(PAGES[2],), width="stretch"
        )
        with st.expander("Compare money in and out"):
            if days and len(prv):
                for name, x, y in [("In", inc, prv.Credit.sum()), ("Out", exp, prv.Debit.sum())]:
                    st.write(f"{name} · {inr(x)} now, {inr(y)} in the previous {days} days.")
            else:
                st.caption("Select a shorter period with earlier entries to compare.")
    with r, st.container(border=True, key="panel2"):
        title("Recent transactions")
        for _, x in cur.sort_values("Date", ascending=False).head(4).iterrows():
            amt = (
                f'<span class="up">+ {inr(x.Credit)}</span>'
                if x.Credit
                else f"<span>– {inr(x.Debit)}</span>"
            )
            st.markdown(
                f'<div class="row"><div class="ic" style="background:rgba(30,42,58,.06);width:38px;height:38px;font-size:1rem">{ico(EMO.get(x.Category, "receipt"), s=17)}</div><div class="t"><div class="n">{escape(str(x.Merchant[:24]))}</div><div class="d">{x.Date:%d %b %Y} · {x.Category}</div></div><div class="n">{amt}</div></div>',
                unsafe_allow_html=True,
            )
        if not has:
            st.caption("Nothing yet.")
    st.caption(
        "The score and notes below use all entries. The cash flow chart follows the period filter."
    )
    a, b, r = st.columns([1.2, 1.7, 1.6])
    with a, st.container(border=True, key="panel3"):
        title("Money habits · sample score")
        sc, parts = health_score()
        f = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=sc,
                number=dict(suffix="/100", font=dict(size=28, color=INK)),
                gauge=dict(
                    axis=dict(range=[0, 100], visible=False),
                    bar=dict(color=TEAL, thickness=0.35),
                    bgcolor="rgba(30,42,58,.08)",
                    borderwidth=0,
                ),
            )
        )
        show(style(f, 170))
        for n, v, mx, note in parts:
            st.markdown(f'<div class="kd">{n}: {note}</div>', unsafe_allow_html=True)
    with b, st.container(border=True, key="panel4"):
        title("Cash flow")
        if has:
            w = cur if days else tx
            key = w.Date.dt.to_period("W" if days == 30 else "M").astype(str)
            g = w.groupby(key)[["Credit", "Debit"]].sum()
            f = go.Figure(
                [
                    go.Bar(x=g.index, y=g.Credit, marker_color=TEAL, name="Inflow"),
                    go.Bar(x=g.index, y=-g.Debit, marker_color=ROSE, name="Outflow"),
                ]
            )
            f.update_layout(
                barmode="relative", showlegend=True, legend=dict(orientation="h", y=1.12)
            )
            show(style(f, 260))
        else:
            st.caption("Inflow vs outflow appears here.")
    with r, st.container(border=True, key="panel5"):
        title("Review notes")
        st.caption(
            "Open Tax Planner for a personal estimate and advance schedule."
            if EST is None
            else "Tax estimate saved. See Tax Planner for credits and dates."
        )

        for e, t in ALERTS[:5]:
            st.markdown(
                f'<div class="row"><div class="ic" style="background:rgba(30,42,58,.06);width:38px;height:38px;font-size:1rem">{ico(e, s=17)}</div><div class="t d" style="color:{INK};font-size:.85rem">{t}</div></div>',
                unsafe_allow_html=True,
            )
    if S.goals:
        with st.container(border=True, key="panel6"):
            title("Savings goals")
            cols = st.columns(len(S.goals[:4]))
            for col, g in zip(cols, S.goals[:4]):
                col.markdown(
                    f'**{escape(str(g["name"]))}**<div class="kd">{inr(g["saved"])} of {inr(g["target"])}</div>{bar(g["saved"]/g["target"]*100)}',
                    unsafe_allow_html=True,
                )

# ───────────────────────── Page: Transactions ─────────────────────────
elif page == PAGES[1]:
    header(
        "Transactions",
        "Upload statements, add entries, and fix categories. Every chart updates instantly.",
    )
    merchant_preview()
    a, b = st.columns(2)
    with a, st.container(border=True, key="panel7"):
        title("Smart statement upload")
        st.caption(
            "Use demo files only. Dates can be DD/MM/YYYY or YYYY-MM-DD. Each row needs a description and one positive debit or credit."
        )
        version = S.get("upload_seq", 0)
        up = st.file_uploader(
            "Choose CSV, Excel or PDF",
            type=["csv", "xlsx", "xls", "pdf"],
            key=f"statement{version}",
        )
        if "receipt" in S:
            st.success(S.pop("receipt"))
        if up:
            try:
                up.seek(0)
                batch = read_upload(up)
                if batch.empty:
                    st.warning("No valid rows. Check dates, descriptions and amounts.")
                else:
                    dup = overlaps(S.tx, batch)
                    st.caption(
                        f"{len(batch)} valid rows · {batch.attrs.get('invalid',0)} skipped · {sum(dup)} possible repeats"
                    )
                    if batch.attrs.get("invalid"):
                        st.warning("Invalid rows are excluded. Check the file before importing.")
                    st.caption(
                        "Check suggested categories before import. Change any category in the table. Credits are outside the expense model."
                    )
                    preview = batch.assign(Repeat=dup).reset_index(drop=True)
                    edited = st.data_editor(
                        preview,
                        hide_index=True,
                        width="stretch",
                        height=220,
                        disabled=[k for k in preview.columns if k != "Category"],
                        column_config={
                            "Category": st.column_config.SelectboxColumn(
                                options=CAT_LIST, required=True
                            )
                        },
                    )
                    batch["Category"] = edited.Category.to_numpy()
                    st.caption(
                        f"{int((batch.Category=='Other').sum())} rows labelled Other · review before saving"
                    )
                    skip = (
                        st.checkbox(
                            "Skip matching date, merchant and amounts", True, key=f"dedup{version}"
                        )
                        if dup.any()
                        else True
                    )
                    use = batch.loc[~dup] if skip else batch
                    st.caption(
                        f"Money in {inr(use.Credit.sum())} · Money out {inr(use.Debit.sum())}"
                    )
                    if st.button(f"Import {len(use)} rows", disabled=use.empty, type="primary"):
                        S.tx = pd.concat([S.tx, use], ignore_index=True)
                        S.receipt = f"Added {len(use)} transactions."
                        S.upload_seq = version + 1
                        st.rerun()
            except Exception as err:
                st.error(f"Check your statement format. {err}")
        c1, c2 = st.columns(2)
        if c1.button(":material/auto_awesome: Load sample data", disabled=has, width="stretch"):
            S.opening = 40000
            S.tx = sample()
            st.rerun()
        if has:
            c1.caption("Clear the session first to switch to demo data.")
        S.opening = c2.number_input("Opening balance (₹)", 0, 10**9, int(S.opening), 5000)
    with b, st.container(border=True, key="panel8"):
        title("Quick add")
        with st.form("qa", clear_on_submit=True):
            x, y = st.columns(2)
            dt = x.date_input("Date", TODAY)
            m = y.text_input("Merchant / note")
            x, y = st.columns(2)
            cat = x.selectbox("Category", ["Auto"] + CAT_LIST)
            amt = y.number_input("Amount (₹)", 0, 10**8, 0, 100)
            kind = st.radio("Type", ["Expense", "Income"], horizontal=True)
            if st.form_submit_button("Add transaction", type="primary"):
                if m and amt:
                    S.tx = pd.concat(
                        [
                            S.tx,
                            pd.DataFrame(
                                [
                                    dict(
                                        Date=pd.Timestamp(dt),
                                        Merchant=m,
                                        Debit=amt if kind == "Expense" else 0,
                                        Credit=amt if kind == "Income" else 0,
                                        Category=(
                                            "Income"
                                            if kind == "Income"
                                            else (suggest(m).category if cat == "Auto" else cat)
                                        ),
                                        Source="Manual",
                                    )
                                ]
                            ),
                        ],
                        ignore_index=True,
                    )
                    st.rerun()
                else:
                    st.warning("Enter a merchant and an amount.")
    with st.container(border=True, key="panel9"):
        title("All transactions (edit categories, add or delete rows)")
        q = st.text_input(
            "Search merchant", placeholder="e.g. zomato", label_visibility="collapsed"
        )
        view = (
            S.tx
            if not q
            else S.tx[S.tx.Merchant.str.contains(q, case=False, na=False, regex=False)]
        )
        ed = st.data_editor(
            view[COLS].reset_index(drop=True),
            hide_index=True,
            width="stretch",
            num_rows="dynamic",
            disabled=["Source"] if not q else COLS,
            column_config={
                "Category": st.column_config.SelectboxColumn(options=CAT_LIST),
                "Date": st.column_config.DateColumn(format="DD MMM YYYY"),
            },
        )
        if not q and not ed.equals(S.tx[COLS].reset_index(drop=True)):
            ed = ed.dropna(subset=["Date"]).assign(
                Debit=lambda d: d.Debit.fillna(0),
                Credit=lambda d: d.Credit.fillna(0),
                Source=lambda d: d.Source.fillna("Manual"),
                Category=lambda d: d.Category.fillna("Other"),
            )
            bad = (
                ed.Debit.lt(0)
                | ed.Credit.lt(0)
                | ed.Merchant.fillna("").str.strip().eq("")
                | ~(ed.Debit.gt(0) ^ ed.Credit.gt(0))
            )
            if bad.any():
                st.warning(
                    "Each row needs a merchant and either a debit or a credit. Invalid edits are not saved."
                )
            else:
                S.tx = ed.reset_index(drop=True)
                st.rerun()
        st.caption(
            ":green[●] Check automatic suggestions · edit any category. :orange[●] 'Other' rows need a category."
        )

# ───────────────────────── Page: Tax Planner ─────────────────────────
elif page == PAGES[2]:
    if view == "Beginner":
        from guide import guided

        guided(inr)
    else:
        header("Tax Planner", "Compare both regimes and see what changes your estimate.")
        planner(inr)


# ───────────────────────── Page: Budget & Goals ─────────────────────────
elif page == PAGES[3]:
    header("Budget & Goals", "Plan monthly spending, build an emergency fund and chase real goals.")
    t1, t2, t3, t4 = st.tabs(
        [
            ":material/bar_chart: Monthly budget",
            ":material/flag: Goals",
            ":material/trending_up: SIP planner",
            ":material/health_and_safety: Emergency fund",
        ]
    )
    with t1:
        mon = tx[tx.Date.dt.to_period("M") == anchor.to_period("M")] if has else tx
        with st.expander("Edit budgets"):
            for k in list(S.budgets):
                S.budgets[k] = st.number_input(k, 0, 10**7, int(S.budgets[k]), 500, key=f"b{k}")
        with st.container(border=True, key="panel10"):
            title(f"{anchor:%B %Y}: spent vs budget")
            for k, bud in S.budgets.items():
                sp = mon[mon.Category == k].Debit.sum()
                p = sp / bud * 100 if bud else 0
                ob = '<span class="dn"> · over budget</span>' if p > 100 else ""
                st.markdown(
                    f'<div class="kd"><b>{ico(EMO.get(k, "receipt"), s=14)} {k}</b>: {inr(sp)} of {inr(bud)} ({p:.0f}%){ob}</div>{bar(p, ROSE if p > 100 else None)}<div style="height:8px"></div>',
                    unsafe_allow_html=True,
                )
    with t2:
        with st.form("goal", clear_on_submit=True):
            a, b, c, d = st.columns(4)
            n = a.text_input("Goal", placeholder="Goa trip")
            t = b.number_input("Target (₹)", 1, 10**9, 100000, 5000)
            s = c.number_input("Saved (₹)", 0, 10**9, 0, 1000)
            mo = d.number_input("Months", 1, 240, 12)
            if st.form_submit_button("Add goal", type="primary") and n and t > 0:
                S.goals.append(dict(name=n, target=t, saved=s, months=mo))
                st.rerun()
        for i, g in enumerate(S.goals):
            with st.container(border=True, key=f"panel11_{i}"):
                a, b = st.columns([4, 1])
                need = max(0, g["target"] - g["saved"]) / g["months"]
                a.markdown(
                    f'**{escape(str(g["name"]))}** · {inr(g["saved"])} of {inr(g["target"])}<div class="kd">Save {inr(need)} a month for {g["months"]} months</div>{bar(g["saved"]/g["target"]*100)}',
                    unsafe_allow_html=True,
                )
                if b.button("Delete", key=f"gd{i}"):
                    S.goals.pop(i)
                    st.rerun()
    with t3:
        with st.container(border=True, key="panel12"):
            a, b, c = st.columns(3)
            sip = a.slider("Monthly SIP (₹)", 500, 100000, 10000, 500)
            yrs = b.slider("Years", 1, 40, 15)
            rt = c.slider("Expected return (% p.a.)", 4, 18, 12)
            r_ = rt / 1200
            yr = list(range(yrs + 1))
            val = [sip * (((1 + r_) ** (12 * y) - 1) / r_) * (1 + r_) if y else 0 for y in yr]
            inv = [sip * 12 * y for y in yr]
            f = go.Figure(
                [
                    go.Scatter(
                        x=yr,
                        y=val,
                        fill="tozeroy",
                        line=dict(color=TEAL, width=3),
                        fillcolor="rgba(15,139,141,.14)",
                        name="Value",
                    ),
                    go.Scatter(
                        x=yr, y=inv, line=dict(color=LAV, width=2, dash="dot"), name="Invested"
                    ),
                ]
            )
            f.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12))
            show(style(f, 280))
            k = st.columns(2)
            with k[0]:
                kpi("trend", "Projected value", inr(val[-1]))
            with k[1]:
                kpi("coins", "You invest", inr(inv[-1]))
            st.caption("Illustration only. Returns are not guaranteed.")
    with t4:
        with st.container(border=True, key="panel13"):
            ms = balance() / monthly_spend() if monthly_spend() else 0
            st.markdown(f"### {ms:.1f} months covered", unsafe_allow_html=True)
            st.markdown(
                bar(ms / 6 * 100)
                + f'<div class="kd">Target: 6 months of expenses = {inr(monthly_spend()*6)}. Gap: {inr(max(0, monthly_spend()*6-balance()))}</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                "This example models six months of outflows. Irregular income can change the reserve you need."
            )

# ───────────────────────── Page: Rules Hub ─────────────────────────
elif page == PAGES[4]:
    header("Rules Hub", "Search selected rules or open the full official Act.")
    library()


# ───────────────────────── Page: Chat ─────────────────────────
elif page == PAGES[5]:
    from assistant import chat

    header("Ask Expense Ease", "Explore spending, forecasts and selected tax terms.")
    chat(tx, S.opening, S.case if S.get("tax_saved") else None, S.goals, health_score()[0], inr)

elif page == CA_PAGES[0]:
    from insights_view import weekly, alerts

    header("Forecast & Alerts", "Compare weekly estimates and review unusual payments.")
    st.markdown(overview_css, unsafe_allow_html=True)
    panel = (
        st.segmented_control(
            "View analysis",
            ["Weekly forecast", "Payment review", "Monthly cash flow"],
            default="Weekly forecast",
            key="analysis_mode",
            label_visibility="collapsed",
        )
        or "Weekly forecast"
    )
    if panel == "Weekly forecast":
        weekly(tx, inr)
    elif panel == "Monthly cash flow":
        if not has:
            st.info("Load or add transactions to see a forecast.")
        else:
            m = tx.groupby(tx.Date.dt.to_period("M"))[["Credit", "Debit"]].sum()
            if len(m) > 3 and anchor.day < 25:
                m = m.iloc[:-1]  # drop a partial latest month
            h = m.tail(6)
            ia, ea = h.Credit.mean(), h.Debit.mean()
            lo_i, hi_e = h.Credit.min(), h.Debit.max()
            hz = st.slider("Months ahead", 3, 12, 6)
            bal = balance()
            xs = [f"+{i}m" for i in range(hz + 1)]
            base = [bal + (ia - ea) * i for i in range(hz + 1)]
            cau = [bal + (lo_i - hi_e) * i for i in range(hz + 1)]
            run = "No shortfall" if lo_i - hi_e >= 0 else f"{bal / (hi_e - lo_i):.1f} months"
            c = st.columns(4)
            with c[0]:
                kpi("in", "Avg monthly income", inr(ia))
            with c[1]:
                kpi("out", "Avg monthly spend", inr(ea), tint="violet")
            with c[2]:
                kpi("lifebuoy", "Cautious runway", run, tint="sun")
            with c[3]:
                kpi(
                    "activity",
                    "Income volatility",
                    f"{h.Credit.std() / ia * 100:.0f}%" if ia and len(h) > 1 else "–",
                    tint="coral",
                )
            with st.container(border=True, key="panel14"):
                title("Projected balance")
                f = go.Figure(
                    [
                        go.Scatter(
                            x=xs,
                            y=base,
                            name="Base (average months)",
                            line=dict(color=TEAL, width=3),
                        ),
                        go.Scatter(
                            x=xs,
                            y=cau,
                            name="Cautious (worst income, worst spend)",
                            line=dict(color=ROSE, width=3, dash="dot"),
                        ),
                    ]
                )
                f.add_hline(y=0, line_color="rgba(30,42,58,.25)")
                f.update_layout(showlegend=True, legend=dict(orientation="h", y=1.15))
                show(style(f, 300))
                st.caption(
                    f"Built from your last {len(h)} recorded months. Simple averages, not a prediction. Cautious case assumes your lowest-income month and highest-spend month repeat."
                )
    else:
        if has:
            alerts(tx, inr)
        else:
            st.info("Load sample data on Home to review payments.")
elif page == CA_PAGES[1]:
    header(
        "Compliance & Vault",
        "Sample tasks only. Replace illustrative dates with verified deadlines.",
    )

    def nxt(day):
        return (
            TODAY.replace(day=day)
            if TODAY.day <= day
            else (TODAY.replace(day=1) + timedelta(days=32)).replace(day=day)
        )

    if "tasks" not in S:
        tds_q = min(
            d
            for d in [
                date(TODAY.year, 10, 31),
                date(TODAY.year, 1, 31),
                date(TODAY.year, 5, 31),
                date(TODAY.year, 7, 31),
                date(TODAY.year + 1, 1, 31),
            ]
            if d >= TODAY
        )
        S.tasks = [
            dict(name=n, due=d, status="To do")
            for n, d in [
                ("GSTR-1 (monthly filers)", nxt(11)),
                ("GSTR-3B", nxt(20)),
                ("TDS deposit", nxt(7)),
                ("TDS return (quarterly)", tds_q),
                ("Advance tax instalment", next_advance()[0]),
                ("ITR filing (non-audit)", date(2027, 7, 31)),
            ]
        ]
    t1, t2 = st.tabs(
        [":material/calendar_month: Deadline board", ":material/folder_open: Document vault"]
    )
    with t1:
        with st.expander(":material/add: Add task"):
            with st.form("nt", clear_on_submit=True):
                a, b = st.columns(2)
                n = a.text_input("Task")
                dt = b.date_input("Due", TODAY + timedelta(days=7))
                if st.form_submit_button("Add", type="primary") and n:
                    S.tasks.append(dict(name=n, due=dt, status="To do"))
                    st.rerun()
        stat = ["To do", "In progress", "Done"]
        for col, sname in zip(st.columns(3), stat):
            with col, st.container(border=True, key="panel16_" + sname):
                title(f"{sname} ({sum(t['status'] == sname for t in S.tasks)})")
                for i, t in enumerate(S.tasks):
                    if t["status"] != sname:
                        continue
                    left = (t["due"] - TODAY).days
                    cls = "dn" if left < 0 or left <= 3 else "up"
                    st.markdown(
                        f'<div class="row"><div class="t"><div class="n">{escape(str(t["name"]))}</div><div class="d">{t["due"]:%d %b %Y} · <span class="{cls}">{"overdue" if left < 0 else f"{left} days"}</span></div></div></div>',
                        unsafe_allow_html=True,
                    )
                    a, b, c = st.columns(3)
                    k = stat.index(sname)
                    if k > 0 and a.button(":material/chevron_left:", key=f"l{i}"):
                        t["status"] = stat[k - 1]
                        st.rerun()
                    if k < 2 and b.button(":material/chevron_right:", key=f"r{i}"):
                        t["status"] = stat[k + 1]
                        st.rerun()
                    if c.button(":material/delete:", key=f"d{i}"):
                        S.tasks.pop(i)
                        st.rerun()
        st.caption(
            "Illustrative dates only. Check your registration, filing frequency and any official extensions."
        )
    with t2:
        S.setdefault("vault", [])
        tag = st.selectbox(
            "Tag", ["Invoice", "Bank statement", "KYC (PAN/Aadhaar)", "Form 16 / AIS", "Other"]
        )
        for f in st.file_uploader("Add documents", accept_multiple_files=True) or []:
            if not any(v["name"] == f.name and v["size"] == f.size for v in S.vault):
                S.vault.append(dict(name=f.name, size=f.size, tag=tag, data=f.getvalue(), on=TODAY))
        with st.container(border=True, key="panel17"):
            title(f"{len(S.vault)} documents (kept only in this session)")
            for i, v in enumerate(S.vault):
                a, b = st.columns([5, 1])
                a.markdown(
                    f'<div class="row"><div class="t"><div class="n">{ico("file", s=15)} {escape(str(v["name"]))}</div><div class="d">{v["tag"]} · {v["size"] / 1024:.0f} KB · {v["on"]:%d %b %Y}</div></div></div>',
                    unsafe_allow_html=True,
                )
                b.download_button(
                    ":material/download:", v["data"], file_name=v["name"], key=f"vd{i}"
                )
elif page == CA_PAGES[2]:
    header(
        "Invoice Scanner",
        "Paste OCR text (or upload a photo) and get structured fields plus GSTIN validation.",
    )
    G36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    STATES = {
        "07": "Delhi",
        "08": "Rajasthan",
        "09": "Uttar Pradesh",
        "19": "West Bengal",
        "23": "Madhya Pradesh",
        "24": "Gujarat",
        "27": "Maharashtra",
        "29": "Karnataka",
        "33": "Tamil Nadu",
        "36": "Telangana",
    }

    def gstin_ok(g):  # official mod-36 checksum
        t = sum(
            (lambda p: p // 36 + p % 36)(G36.index(c) * (1 if i % 2 == 0 else 2))
            for i, c in enumerate(g[:14])
        )
        return G36[(36 - t % 36) % 36] == g[14]

    num = lambda s: float(s.replace(",", ""))
    img = st.file_uploader(
        "Photo of bill (optional, needs Tesseract OCR installed)", type=["png", "jpg", "jpeg"]
    )
    if img:
        try:
            import pytesseract
            from PIL import Image

            S.inv_text = pytesseract.image_to_string(Image.open(img))
        except Exception:
            st.info(
                "OCR isn't installed here. Run `pip install pytesseract pillow` and install Tesseract, or paste the text below."
            )
    if st.button("Use sample invoice"):
        S.inv_text = "TAX INVOICE\nInvoice No: INV-2026/114\nDate: 14/10/2026\nGSTIN: 27AAPFU0939F1ZV\nDesign services\nTaxable value 50,000.00\nCGST 4,500.00\nSGST 4,500.00\nGrand Total 59,000.00"
    txt = st.text_area("Invoice / bill text", S.get("inv_text", ""), height=170)
    if txt:
        gst = re.findall(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b", txt.upper())
        g1 = lambda p: (re.search(p, txt, re.I) or [None, None])[1]
        inv_no, dt_, tot = (
            g1(r"invoice\s*(?:no\.?|number|#)\s*[:\-]?\s*([A-Z0-9\-/]+)"),
            g1(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})"),
            g1(r"(?:grand\s*total|total\s*amount|amount\s*payable)[^\d]{0,15}([\d,]+\.?\d*)"),
        )
        taxable = g1(r"taxable[^\d]{0,15}([\d,]+\.?\d*)")
        tax = sum(
            num(x) for x in re.findall(r"(?:cgst|sgst|igst)[^\d]{0,15}([\d,]+\.?\d*)", txt, re.I)
        )
        with st.container(border=True, key="panel18"):
            title("Extracted fields")
            st.write(
                {
                    "Invoice no": inv_no,
                    "Date": dt_,
                    "Taxable value": inr(num(taxable)) if taxable else None,
                    "GST": inr(tax) if tax else None,
                    "Total": inr(num(tot)) if tot else None,
                }
            )
            for g in gst:
                st.write(
                    (":green[●]" if gstin_ok(g) else ":red[●]")
                    + f" GSTIN {g} · "
                    + ("valid checksum" if gstin_ok(g) else "checksum FAILED, check for typos")
                    + (f" · {STATES.get(g[:2], 'state code ' + g[:2])}" if g[:2] in STATES else "")
                )
            if not gst:
                st.warning("No GSTIN found.")
            if taxable and tot:
                st.write(
                    ":green[●] Totals add up"
                    if abs(num(taxable) + tax - num(tot)) < 1
                    else ":orange[●] Taxable + GST doesn't match the total. Review the bill."
                )
            if tot and st.button("Add as business expense", type="primary"):
                S.tx = pd.concat(
                    [
                        S.tx,
                        pd.DataFrame(
                            [
                                dict(
                                    Date=pd.Timestamp(TODAY),
                                    Merchant=f"Invoice {inv_no or ''}".strip(),
                                    Debit=num(tot),
                                    Credit=0,
                                    Category="Work Expenses",
                                    Source="Manual",
                                )
                            ]
                        ),
                    ],
                    ignore_index=True,
                )
                st.success("Added.")
elif page == CA_PAGES[3]:
    header("Nudges & Notes", "Draft client reminders and turn call notes into action items.")
    t1, t2 = st.tabs([":material/forum: Nudge composer", ":material/mic: Meeting notes to tasks"])
    with t1, st.container(border=True, key="panel19"):
        a, b = st.columns(2)
        who = a.text_input("Client name", "Rahul")
        ph = b.text_input("WhatsApp number (10 digits, optional)")
        kind = st.selectbox(
            "Reminder type", ["Advance tax", "Documents needed", "Payment follow-up", "GST filing"]
        )
        amt = st.number_input("Amount (₹)", 0, 10**9, 0, 1000)
        due = st.date_input("Due date", next_advance()[0])
        body = {
            "Advance tax": f"Hi {who}, your advance tax instalment of {inr(amt)} is due on {due:%d %b %Y}. Please pay via the e-filing portal and share the challan.",
            "Documents needed": f"Hi {who}, to file your return please share Form 16, bank statements and 80C/80D proofs by {due:%d %b %Y}.",
            "Payment follow-up": f"Hi {who}, a gentle reminder that {inr(amt)} is pending since {due:%d %b %Y}. Kindly confirm the payment date.",
            "GST filing": f"Hi {who}, GST return filing is due on {due:%d %b %Y}. Please send your sales and purchase data by {due - timedelta(days=3):%d %b}.",
        }[kind]
        msg = st.text_area("Message", body, height=110)
        from urllib.parse import quote

        c1, c2 = st.columns(2)
        c1.link_button(
            ":material/send: Open in WhatsApp",
            f"https://wa.me/{'91' + ph if ph.isdigit() and len(ph) == 10 else ''}?text={quote(msg)}",
            width="stretch",
        )
        c2.link_button(
            ":material/mail: Open in email",
            f"mailto:?subject={quote(kind + ' reminder')}&body={quote(msg)}",
            width="stretch",
        )
        st.caption(
            "This opens WhatsApp or your mail app with the text ready. Nothing is sent automatically."
        )
    with t2, st.container(border=True, key="panel20"):
        tr = st.text_area(
            "Paste call transcript or notes",
            "Please send the Form 16 by Friday. We will file GSTR-3B before the 20th. Rahul needs to pay advance tax this month. Follow up on the rent receipts next week.",
            height=130,
        )
        acts = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+|\n", tr)
            if re.search(
                r"\b(send|file|pay|submit|share|follow up|need|will|please|collect|review)\b",
                s,
                re.I,
            )
        ]
        for x in acts:
            st.markdown(f"- :green[●] {x}")
        if acts and st.button("Add these to the deadline board", type="primary"):
            S.setdefault("tasks", [])
            S.tasks += [
                dict(name=x[:60], due=TODAY + timedelta(days=7), status="To do") for x in acts
            ]
            st.success("Added with a default due date of 7 days. Edit them on the board.")
        st.caption(
            "Paste text from your recorder or phone's transcript. Audio-to-text itself isn't built in."
        )
elif page == CA_PAGES[4]:
    header("Startup Simulator", "Cap table and dilution across funding rounds.")
    with st.container(border=True, key="panel21"):
        a, b, c = st.columns(3)
        fa = a.slider("Founder A share (%)", 0, 100, 60)
        esop = b.slider("ESOP pool (%)", 0, 25, 10)
        c.write("")
        st.caption(
            "Founder B gets the rest of the founders' share. Edit the rounds below (amounts in ₹)."
        )
        R = st.data_editor(
            pd.DataFrame(
                [
                    dict(Round="Seed", Investment=20000000, PreMoney=80000000),
                    dict(Round="Series A", Investment=100000000, PreMoney=400000000),
                ]
            ),
            num_rows="dynamic",
            hide_index=True,
            width="stretch",
        )
    pool = 100 - esop
    own = {
        "Founder A": pool * fa / 100,
        "Founder B": pool * (100 - fa) / 100,
        "ESOP pool": float(esop),
    }
    hist = [("Start", dict(own), None)]
    for _, r in R.dropna().iterrows():
        post = r.PreMoney + r.Investment
        if post <= 0:
            continue
        own = {k: v * r.PreMoney / post for k, v in own.items()}
        own[f"{r.Round} investors"] = r.Investment / post * 100
        hist.append((r.Round, dict(own), post))
    tbl = pd.DataFrame({n: o for n, o, _ in hist}).fillna(0).T
    with st.container(border=True, key="panel22"):
        title("Ownership after each round")
        f = go.Figure(
            [
                go.Bar(name=c, x=tbl.index, y=tbl[c], marker_color=PAL[i % 12])
                for i, c in enumerate(tbl.columns)
            ]
        )
        f.update_layout(barmode="stack", showlegend=True, legend=dict(orientation="h", y=1.15))
        f.update_yaxes(tickprefix="", ticksuffix="%", tickformat=".0f")
        show(style(f, 300))
        st.dataframe(tbl.round(2).astype(str) + "%", width="stretch")
    last = hist[-1]
    if last[2]:
        c = st.columns(3)
        with c[0]:
            kpi("tag", "Post-money valuation", inr(last[2]))
        with c[1]:
            kpi(
                "user",
                "Founder A stake value",
                inr(last[2] * last[1]["Founder A"] / 100),
                tint="violet",
            )
        with c[2]:
            kpi(
                "trenddown",
                "Founders' total dilution",
                f"{100 - (last[1]['Founder A'] + last[1]['Founder B']) / (100 - esop) * 100:.1f}%",
                tint="coral",
            )
    st.caption(
        "Simple model: each round dilutes everyone pro-rata (no pool top-ups, convertibles or liquidation preferences)."
    )

# ───────────────────────── Page: Privacy ─────────────────────────
else:
    header("Privacy & Security", "Use synthetic statements and invoices for this demo.")
    st.markdown(
        f'<div class="banner">{ico("alert", "#B8820C")} <b>Educational prototype, consult a certified CA for final filings.</b></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    a, b = st.columns(2)
    with a:
        kpi("lock", "Local session only", "In-memory", tint="teal")
        st.caption(
            "Streamlit processes files in the Python server session. In local mode this runs on your computer. Hosted apps send uploads to the host."
        )
    with b:
        kpi("key", "In transit", "Use HTTPS", tint="violet")
        st.caption(
            "Running locally keeps traffic on your machine. If you host the app, serve it over HTTPS."
        )
    with st.container(border=True, key="panel23"):
        title("Clear current session")
        st.write(
            "Deletes transactions, tax inputs, goals and chat from this session. This cannot be undone."
        )
        sure = st.checkbox("I understand")
        if st.button("Clear session data", type="primary", disabled=not sure):
            S.clear()
            st.rerun()
