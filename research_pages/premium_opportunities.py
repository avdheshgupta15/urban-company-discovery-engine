
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

LABELS = {
    "OP01": "Customer support and resolution",
    "OP02": "Pricing transparency",
    "OP03": "Booking reliability",
    "OP04": "Service quality",
    "OP05": "Preferred professional rebooking",
    "OP06": "Flexible booking",
    "OP07": "Silent non-returner research",
    "OP08": "Alternative provider behaviour"
}

SCOPE = {
    "OP01": ("Customer-side candidate",
             "Test improved in-app support access."),
    "OP02": ("Customer-side candidate",
             "Test clearer price breakdowns without changing prices."),
    "OP03": ("Requires scope refinement",
             "Test accurate slot visibility without changing provider supply."),
    "OP04": ("Original intervention outside scope",
             "Investigate customer-side service expectation clarity instead."),
    "OP05": ("Customer-side candidate",
             "Test easier access to preferred professional rebooking."),
    "OP06": ("Requires scope refinement",
             "Investigate flexible scheduling using existing availability."),
    "OP07": ("Research requirement",
             "Survey silent non-returners and satisfied non-reviewers."),
    "OP08": ("Original intervention outside scope",
             "Investigate switching reasons without discounts or offers.")
}

def render_premium_opportunities(d):
    ops = {o["id"]: o for o in d["opportunities"]}
    themes = {t["theme_id"]: t for t in d["themes"]}

    st.html(CSS + """
    <style>
    .uc-premium summary::-webkit-details-marker {
        display:none;
    }
    .uc-premium summary {
        display:block;
        list-style:none;
        cursor:pointer;
    }
    </style>
    <section class="uc-premium">
        <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
        <h1>Growth Opportunities</h1>
        <div class="sub">
            From discovered customer problems to improvement hypotheses.
        </div>
    </section>
    """)

    oid = st.selectbox(
        "Explore an opportunity",
        list(LABELS),
        format_func=lambda k: LABELS[k],
        key="premium_opportunity_selector"
    )

    o = ops[oid]
    status, proposal = SCOPE[oid]
    score = o["priority_score"]
    union = o["original_union"]

    score_text = "Not scored" if score is None else f"{score}/30"
    union_text = "Not applicable" if union is None else f"{union:,}"

    rows = sorted(
        [themes[t] for t in o["theme_ids"]
         if t in themes and themes[t]["original"] is not None],
        key=lambda t:t["original"],
        reverse=True
    )

    maximum = max([t["original"] for t in rows] + [1])

    bars = "".join(
        f'<details style="margin:8px 0">'
        f'<summary>'
        f'<div class="bar-label">'
        f'<span>{escape(t["title"])}</span>'
        f'<b>{t["original"]:,} ⓘ</b></div>'
        f'<div class="bar-track"><div class="bar-fill" '
        f'style="width:{t["original"]/maximum*100}%">'
        f'</div></div></summary>'
        f'<div class="chart-detail">'
        f'Theme reference: {escape(t["theme_id"])}'
        f'</div></details>'
        for t in rows
    )

    if not rows:
        bars = "<p>Methodological research gap, not a scored intervention.</p>"

    criteria = [
        ("Repeat relevance", "relevance", 4, 12),
        ("Customer impact", "customer_impact", 2, 6),
        ("Evidence breadth", "evidence_breadth", 2, 6),
        ("Feasibility", "feasibility", 2, 6)
    ]

    breakdown = "".join(
        f'<div class="bar-label" style="margin:6px 0">'
        f'<span>{label}</span>'
        f'<b>{o[key]*weight}/{cap}</b></div>'
        for label,key,weight,cap in criteria
    ) if score is not None else "Research track: no retention priority score."

    st.html(f"""
    <section class="uc-premium">
        <h2 style="font-size:20px;margin-bottom:12px">
            {escape(LABELS[oid])}
        </h2>
        <div class="kpis" style="grid-template-columns:1fr 1fr 1.5fr">
            <div class="card">
                <div class="k-label">Supporting original reviews</div>
                <div class="k-val">{union_text}</div>
            </div>
            <div class="card">
                <div class="k-label">Historical priority score</div>
                <div class="k-val">{score_text}</div>
            </div>
            <div class="card">
                <div class="k-label">Project scope assessment</div>
                <h2 style="margin-top:8px">{escape(status)}</h2>
            </div>
        </div>

        <div class="grid2">
            <article class="card">
                <h2>Customer evidence</h2>
                <div class="muted">Original review theme counts</div>
                {bars}
                <div class="muted">
                    Themes may overlap. Total support is deduplicated.
                </div>
            </article>
            <article class="card">
                <h2>Improvement hypothesis to investigate</h2>
                <p>{escape(proposal)}</p>
                <hr style="border:0;border-top:1px solid #DFE7EA">
                <h2>Historical prioritization rationale</h2>
                <p style="font-size:13px">
                    {escape(o["score_rationale"])}
                </p>
                <details>
                    <summary><b>Score breakdown ⓘ</b></summary>
                    <div class="chart-detail">{breakdown}</div>
                </details>
            </article>
        </div>
    </section>
    """)

    with st.expander("Original research proposal and experiment"):
        st.write(o["intervention"])
        st.write(o["experiment"])
        for guardrail in o["guardrails"]:
            st.write("Guardrail: " + guardrail)
        st.caption(
            "Historical proposal retained for traceability. "
            "Not automatically approved for implementation."
        )

    with st.expander("Limitations and validation requirements"):
        st.write(o["limitations"])
        st.write(
            "Revised customer-side hypotheses require separate "
            "validation and prioritization before implementation."
        )

    st.caption(
        "Historical scores are research priorities, "
        "not measured impact on R90."
    )
