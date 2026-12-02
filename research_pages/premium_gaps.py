
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

GAPS = [
    (
        "Silent non-returners",
        ["RQ06", "RQ08", "RQ12"],
        "Public reviews do not adequately represent customers who silently stop using UC.",
        "Targeted customer surveys and interviews",
        "Identify customers with no qualifying repeat booking and investigate their reasons."
    ),
    (
        "Subsequent service needs",
        ["RQ02", "RQ03", "RQ04"],
        "Reported service requirements do not establish actual subsequent booking sequences.",
        "Longitudinal customer research",
        "Study when new requirements arise and whether customers need the same or different services."
    ),
    (
        "Off-app behaviour",
        ["RQ07"],
        "Alternative providers are reported, but actual switching rates remain unknown.",
        "Customer interviews",
        "Investigate local providers, neighbours, family, WhatsApp groups and competing platforms."
    ),
    (
        "Customer segmentation",
        ["RQ09", "RQ10"],
        "Reliable comparisons by city, category, household type and acquisition channel are unavailable.",
        "Structured customer surveys",
        "Collect sufficient observations across relevant customer segments."
    ),
    (
        "Actual repeat behaviour",
        ["RQ04", "RQ08", "RQ12"],
        "Reported intentions do not establish qualifying repeat bookings within 90 days.",
        "Transaction and behavioural analytics",
        "Analyze eligible completed-booking cohorts and their subsequent qualifying bookings."
    ),
    (
        "Evidence quality and permissions",
        ["RQ12"],
        "Source permissions, semantic accuracy and population representativeness remain unverified.",
        "Independent research and governance review",
        "Validate source provenance, review extraction accuracy and complete privacy clearance."
    )
]

def render_premium_gaps(d):
    questions = {q["id"]:q for q in d["questions"]}

    st.html(CSS + f"""
    <section class="uc-premium">
        <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
        <h1>Research Gaps &amp; Next Steps</h1>
        <div class="sub">
            What remains unknown and how to investigate it.
        </div>
        <div class="kpis" style="grid-template-columns:repeat(3,1fr)">
            <div class="card">
                <div class="k-label">Research gap areas</div>
                <div class="k-val">{len(GAPS)}</div>
            </div>
            <div class="card">
                <div class="k-label">Formal research eligible</div>
                <div class="k-val">{d["formal_eligible"]}</div>
            </div>
            <div class="card">
                <div class="k-label">Actual 90-day retention</div>
                <h2 style="margin-top:10px">Not established</h2>
            </div>
        </div>
    </section>
    """)

    i = st.selectbox(
        "Explore a research gap",
        range(len(GAPS)),
        format_func=lambda i:GAPS[i][0],
        key="premium_gap_selector"
    )

    name, refs, gap, method, action = GAPS[i]

    st.html(f"""
    <section class="uc-premium">
        <div class="ey">RESEARCH GAP {i+1:02d} / 06</div>
        <h2 style="font-size:20px;margin-bottom:12px">
            {escape(name)}
        </h2>

        <div class="grid2">
            <article class="card">
                <h2>What we do not know</h2>
                <p>{escape(gap)}</p>
                <div class="muted">
                    Research references: {escape(", ".join(refs))}
                </div>
            </article>

            <article class="card">
                <h2>Recommended research method</h2>
                <p><b>{escape(method)}</b></p>
                <h2>Proposed next action</h2>
                <p>{escape(action)}</p>
            </article>
        </div>

        <article class="card" style="margin-top:12px">
            <h2>Proposed validation roadmap</h2>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">
                {''.join(
                    f'<div style="flex:1;min-width:130px;'
                    f'background:#E5F1EF;border-radius:8px;padding:12px">'
                    f'<div class="muted">PHASE {j+1}</div>'
                    f'<b>{label}</b></div>'
                    for j,label in enumerate([
                        "Validate evidence",
                        "Interview customers",
                        "Analyze booking behaviour",
                        "Test product hypotheses"
                    ])
                )}
            </div>
            <div class="muted" style="margin-top:10px">
                Proposed future research, not completed activities.
            </div>
        </article>
    </section>
    """)

    with st.expander("Supporting research limitations"):
        for r in refs:
            q = questions[r]
            st.markdown(f"**{r} - {q['title']}**")
            st.write(q["gap"])
            st.caption(q["next_research"])

    with st.expander("Complete research limitations"):
        for item in d["limitations"]:
            st.write("- " + item)

    st.caption(
        "Exploratory academic research. Proposed research activities "
        "require appropriate permissions and customer consent."
    )
