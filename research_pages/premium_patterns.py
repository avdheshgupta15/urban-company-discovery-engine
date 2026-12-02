
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

PATTERNS = [
    ("Service requirements", ["RQ02", "RQ03"]),
    ("Subsequent service needs", ["RQ04"]),
    ("Repeat motivations", ["RQ05"]),
    ("Repeat barriers", ["RQ06"]),
    ("Pricing concerns", ["RQ06", "RQ11"]),
    ("Post-service expectations", ["RQ01"]),
    ("Alternative providers", ["RQ07"]),
    ("Unmet customer needs", ["RQ11"])
]

def render_premium_patterns(d):
    questions = {q["id"]: q for q in d["questions"]}
    themes = {t["theme_id"]: t for t in d["themes"]}

    st.html(CSS + """
    <section class="uc-premium">
        <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
        <h1>Customer Patterns</h1>
        <div class="sub">
            Explore recurring behaviours emerging from customer research.
        </div>
    </section>
    """)

    i = st.selectbox(
        "Explore a customer behaviour",
        range(len(PATTERNS)),
        format_func=lambda i: PATTERNS[i][0]
    )

    name, refs = PATTERNS[i]
    selected = [questions[r] for r in refs]
    findings = [f for q in selected for f in q["findings"]]

    if i == 4:
        findings = [
            f for f in findings
            if any(t in ["GT_13_T004", "GT_16_T013"]
                   for t in f["theme_ids"])
        ]

    ids = list(dict.fromkeys(
        t for f in findings for t in f["theme_ids"]
    ))

    rows = sorted(
        [themes[t] for t in ids
         if t in themes and themes[t]["original"] is not None],
        key=lambda t: t["original"],
        reverse=True
    )

    maximum = max([t["original"] for t in rows] + [1])

    bars = "".join(
        f'<details style="margin:10px 0">'
        f'<summary style="cursor:pointer;list-style:none">'
        f'<div class="bar-label">'
        f'<span>{escape(t["title"])}</span>'
        f'<b>{t["original"]:,} ⓘ</b></div>'
        f'<div class="bar-track"><div class="bar-fill" '
        f'style="width:{t["original"]/maximum*100}%">'
        f'</div></div></summary>'
        f'<div class="chart-detail">'
        f'Theme reference: {escape(t["theme_id"])}. '
        f'{t["original"]:,} original reviews.'
        f'</div></details>'
        for t in rows
    )

    observations = "".join(
        f'<li style="margin-bottom:10px;font-size:13px">'
        f'{escape(f["statement"])}</li>'
        for f in findings
    )

    st.html(f"""
    <section class="uc-premium">
        <div class="ey">DISCOVERED PATTERN {i+1:02d} / 08</div>
        <h2 style="font-size:20px;margin-bottom:12px">
            {escape(name)}
        </h2>
        <div class="grid2">
            <article class="card">
                <h2>What customers report</h2>
                <ul style="padding-left:18px">{observations}</ul>
                <div class="muted">
                    References: {escape(", ".join(refs))}
                </div>
            </article>
            <article class="card">
                <h2>Supporting evidence</h2>
                <div class="muted">
                    Original review counts · Click for details
                </div>
                {bars}
                <div class="muted">
                    Counts may overlap. Not measured retention rates.
                </div>
            </article>
        </div>
    </section>
    """)

    with st.expander("Research limitations and validation"):
        for q in selected:
            st.markdown(f"**{q['title']}**")
            st.write(q["gap"])
            st.caption(q["next_research"])

    st.caption(
        "Exploratory research based on reported customer experiences."
    )
