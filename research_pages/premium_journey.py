
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

STAGES = [
    ("Need arises", "Recognizing a service requirement",
     ["RQ02", "RQ03", "RQ04"],
     ["GT_06_T002", "GT_06_T004", "GT_05_T001"]),
    ("Explore options", "Finding possible service providers",
     ["RQ07"],
     ["GT_03_T004", "GT_03_T002", "GT_03_T001"]),
    ("Choose provider", "Deciding whom to trust",
     ["RQ05", "RQ06"],
     ["GT_14_T008", "GT_14_T002", "GT_13_T004"]),
    ("Attempt booking", "Arranging the required service",
     ["RQ06", "RQ11"],
     ["GT_13_T003", "GT_16_T004"]),
    ("Receive service", "Experiencing service delivery",
     ["RQ01", "RQ06"],
     ["GT_09_T017", "GT_13_T006"]),
    ("Evaluate experience", "Assessing satisfaction and future intentions",
     ["RQ01", "RQ05", "RQ08", "RQ11"],
     ["GT_09_T006", "GT_14_T008", "GT_13_T001"])
]

QUESTIONS = [
    "When and why does another service requirement arise?",
    "Which providers do customers consider?",
    "What influences the choice of provider?",
    "Can customers arrange the service conveniently?",
    "Does the delivered service meet expectations?",
    "Does the experience encourage customers to return?"
]

def render_premium_journey(d):
    questions = {q["id"]: q for q in d["questions"]}
    themes = {t["theme_id"]: t for t in d["themes"]}

    st.html(CSS + """
    <section class="uc-premium">
        <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
        <h1>Customer Journey</h1>
        <div class="sub">
            Six behavioural stages emerging from customer research.
        </div>
    </section>
    """)

    i = st.segmented_control(
        "Explore a journey stage",
        options=list(range(len(STAGES))),
        format_func=lambda i: STAGES[i][0],
        default=0,
        selection_mode="single",
        key="premium_journey_segment"
    )

    if i is None:
        i = 0

    name, description, refs, ids = STAGES[i]

    rows = [
        themes[t] for t in ids
        if t in themes and themes[t]["original"] is not None
    ]

    maximum = max([t["original"] for t in rows] + [1])

    bars = "".join(
        f'<details style="margin:10px 0">'
        f'<summary style="display:block;cursor:pointer">'
        f'<div class="bar-label">'
        f'<span>{escape(t["title"])}</span>'
        f'<b>{t["original"]:,} ⓘ</b></div>'
        f'<div class="bar-track"><div class="bar-fill" '
        f'style="width:{t["original"]/maximum*100}%">'
        f'</div></div></summary>'
        f'<div class="chart-detail">'
        f'Theme: {escape(t["theme_id"])}. '
        f'Original review count, not a journey conversion rate.'
        f'</div></details>'
        for t in rows
    )

    findings = [
        f for r in refs for f in questions[r]["findings"]
        if any(t in ids for t in f["theme_ids"])
    ]

    observations = "".join(
        f'<li style="margin-bottom:10px;font-size:13px">'
        f'{escape(f["statement"])}</li>'
        for f in findings
    )

    st.html(f"""
    <section class="uc-premium">
        <div class="card" style="margin-bottom:12px">
            <div style="text-align:center;color:#087E79;font-weight:700">Need → Explore → Choose → Book → Receive → Evaluate ↻</div>
            <div class="muted" style="text-align:center;margin-top:10px">
                Post-service experience may influence the next provider choice.
                Customers may exit or switch providers at any stage.
            </div>
        </div>
        <div class="ey">STAGE {i+1:02d} / 06</div>
        <h2 style="font-size:20px">{escape(name)}</h2>
        <div class="sub">{escape(description)}</div>
        <div class="grid2">
            <article class="card">
                <h2>What customers report</h2>
                <ul style="padding-left:18px">{observations}</ul>
                <div class="muted">
                    References: {escape(", ".join(refs))}
                </div>
                <hr style="border:0;border-top:1px solid #DFE7EA">
                <h2>Question emerging from research</h2>
                <p>{escape(QUESTIONS[i])}</p>
            </article>
            <article class="card">
                <h2>Supporting evidence</h2>
                <div class="muted">Selected original review counts</div>
                {bars}
                <div class="muted">
                    Counts may overlap. Click for theme references.
                </div>
            </article>
        </div>
    </section>
    """)

    with st.expander("Journey limitations and research gaps"):
        for r in refs:
            st.markdown(f"**{questions[r]['title']}**")
            st.write(questions[r]["gap"])

    st.caption(
        "Analyst-synthesized customer journey. Individual journey "
        "sequences, transition rates and actual R90 are not established."
    )
