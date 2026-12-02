
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

QUESTIONS = [
    ("Post-service expectations",
     "What do customers expect once a booking is complete?",
     ["RQ01"]),
    ("Need triggers and timing",
     "How do they decide that a home service is needed, and when?",
     ["RQ02", "RQ03"]),
    ("Next service and provider choice",
     "Who or what do they turn to when they need the same kind of service again, or a different one?",
     ["RQ04", "RQ07"]),
    ("Repeat and non-repeat reasons",
     "How do customers describe why they did or did not book again, in their own words?",
     ["RQ05", "RQ06"]),
    ("Off-app behaviour",
     "What do they do outside the app: local providers, neighbours, family, WhatsApp groups?",
     ["RQ07"]),
    ("Returners vs non-returners",
     "What separates customers who return from customers who do not, in their own accounts?",
     ["RQ08"]),
    ("Customer segments",
     "How do these patterns differ by service category, city, household type and how the customer first found Urban Company?",
     ["RQ09", "RQ10"]),
    ("Unmet customer needs",
     "What unmet needs emerge consistently across conversations?",
     ["RQ11"])
]

ANSWERS = [
    "Customers expect accessible support, timely service completion, clear communication, fair resolution and booking flexibility.",
    "Reported needs arise from appliance breakdowns, cleaning requirements, AC issues and special events. Timing can be urgent, scheduled or flexible.",
    "AC, appliance repair and cleaning appear as separate subsequent-service themes. Customers also mention local providers, competing platforms and authorized service centres. Actual category transitions are not established.",
    "Reported repeat motivations include satisfaction, convenience and familiar professionals. Reported barriers include support problems, unclear charges, booking difficulties and service quality.",
    "Reported alternatives include local professionals, competing platforms, authorized service centres and DIY. Separate behaviour involving neighbours, family and WhatsApp groups is not established by these findings.",
    "Satisfaction appears in 14 of 39 positive-repeat-intention reviews. Support issues and charges appear in 14 and 12 of 110 non-repeat-intention reviews respectively. These are reported intentions, not verified returner cohorts.",
    "Reliable comparisons by category, city, household type and acquisition channel cannot be established from the current research.",
    "Recurring unmet needs include accessible support, dependable booking, transparent pricing and reliable service quality."
]

def render_premium_questions(d):
    questions = {q["id"]: q for q in d["questions"]}
    themes = {t["theme_id"]: t for t in d["themes"]}
    total = sum(len(q["findings"]) for q in questions.values())

    st.html(CSS + f"""
    <section class="uc-premium">
    <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
    <h1>Research Questions</h1>
    <div class="sub">Explore the eight original project questions and their supporting evidence.</div>
    <div class="kpis" style="grid-template-columns:repeat(3,1fr)">
        <div class="card">
            <div class="k-label">Project questions</div>
            <div class="k-val">{len(QUESTIONS)}</div>
        </div>
        <div class="card">
            <div class="k-label">Research findings</div>
            <div class="k-val">{total}</div>
        </div>
        <div class="card">
            <div class="k-label">Feedback records</div>
            <div class="k-val">{d["collected"]:,}</div>
        </div>
    </div>
    </section>
    """)

    index = st.selectbox(
        "Select a research question",
        range(len(QUESTIONS)),
        format_func=lambda i: f"{i+1}. {QUESTIONS[i][0]}",
        key="premium_research_question"
    )

    name, full, refs = QUESTIONS[index]
    selected = [questions[r] for r in refs]
    findings = [f for q in selected for f in q["findings"]]
    statuses = {q["status"] for q in selected}

    if "INSUFFICIENT" in statuses:
        status = "Insufficient evidence"
    elif "PARTIAL" in statuses:
        status = "Partially supported"
    else:
        status = "Exploratory evidence"

    ids = list(dict.fromkeys(
        t for f in findings for t in f["theme_ids"]
    ))

    rows = sorted(
        [themes[t] for t in ids if t in themes
         and themes[t]["original"] is not None],
        key=lambda t: t["original"],
        reverse=True
    )

    maximum = max(
        [t["original"] for t in rows] + [1]
    )


    bars = "".join(
        f'<details style="margin:8px 0">'
        f'<summary style="cursor:pointer;list-style:none">'
        f'<div class="bar-label">'
        f'<span>{escape(t["title"])}</span>'
        f'<b>{t["original"]:,} ⓘ</b></div>'
        f'<div class="bar-track"><div class="bar-fill" '
        f'style="width:{t["original"]/maximum*100}%">'
        f'</div></div></summary>'
        f'<div class="chart-detail">'
        f'Theme reference: {escape(t["theme_id"])}. '
        f'{t["original"]:,} original reviews assigned to this theme. '
        f'Not a verified retention outcome.</div></details>'
        for t in rows
    )

    if index == 5:
        bars = """
        <h2>Positive repeat intention</h2>
        <div class="bar-label">
        <span>Service satisfaction</span><b>14 / 39</b></div>
        <div class="bar-track"><div class="bar-fill"
        style="width:35.897%"></div></div>
        <div class="muted">35.9% of positive-intention reviews</div>
        <h2 style="margin-top:15px">Non-repeat intention</h2>
        <div class="bar-label">
        <span>Support issues</span><b>14 / 110</b></div>
        <div class="bar-track"><div class="bar-fill"
        style="width:12.727%"></div></div>
        <div class="muted">12.7% of non-repeat-intention reviews</div>
        <div class="bar-label" style="margin-top:8px">
        <span>Charging concerns</span><b>12 / 110</b></div>
        <div class="bar-track"><div class="bar-fill"
        style="width:10.909%"></div></div>
        <div class="muted">10.9% of non-repeat-intention reviews</div>
        <p class="muted">Different themes and denominators.
        No comparative retention inference.</p>
        """

    elif index == 6:
        bars = "".join(
            f'<div style="padding:10px 0;border-bottom:1px solid #DFE7EA">'
            f'<div class="bar-label"><b>{label}</b>'
            f'<span style="color:#98631A">Insufficient evidence</span>'
            f'</div></div>'
            for label in [
                "Service category",
                "City",
                "Household type",
                "Acquisition channel"
            ]
        )

    elif not rows:
        bars = "<p>Insufficient quantitative evidence.</p>"

    gaps = " ".join(
        dict.fromkeys(q["gap"] for q in selected)
    )

    st.html(f"""
    <section class="uc-premium">
        <div class="ey">QUESTION {index+1:02d} / 08</div>
        <h2 style="font-size:20px;margin-bottom:12px">
            {escape(full)}
        </h2>
        <div class="grid2">
            <article class="card">
                <div class="muted">{escape(status)}</div>
                <h2 style="margin-top:12px">What we discovered</h2>
                <p style="font-size:14px;line-height:1.6">
                    {escape(ANSWERS[index])}
                </p>
                <div style="border-top:1px solid #DFE7EA;
                margin-top:16px;padding-top:12px">
                    <h2>Research limitation</h2>
                    <p style="font-size:12px;color:#526B73">
                        {escape(gaps)}
                    </p>
                </div>
            </article>
            <article class="card">
                <h2>Supporting customer evidence</h2>
                <div class="muted">
                    {("Reported intention groups" if index == 5
                    else "Research coverage" if index == 6
                    else "Original review counts · Click a bar for details")}
                </div>
                {bars}
                <div class="muted" style="margin-top:10px">
                    Exploratory evidence, not measured retention.
                </div>
            </article>
        </div>
    </section>
    """)

    with st.expander("Research findings and evidence references"):
        for q in selected:
            st.markdown(f"**{q['id']} — {q['title']}**")
            for f in q["findings"]:
                st.write(f["statement"])
                st.caption("Themes: " + ", ".join(f["theme_ids"]))
                st.caption(f["limit"])

    with st.expander("Research gaps and next steps"):
        for q in selected:
            st.markdown(f"**{q['title']}**")
            st.write(q["gap"])
            st.caption(q["next_research"])
        st.write(questions["RQ12"]["gap"])

    st.caption(
        "Customer voice is summarized from research themes. "
        "Verbatim quotations are withheld pending clearance. "
        "Actual 90-day retention is not established."
    )
