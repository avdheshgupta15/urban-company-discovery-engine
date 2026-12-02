
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

def render_premium_evidence(d):
    themes = {t["theme_id"]: t for t in d["themes"]}

    st.html(CSS + f"""
    <section class="uc-premium">
        <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
        <h1>Supporting Evidence</h1>
        <div class="sub">
            Explore the evidence behind our customer discoveries.
        </div>
        <div class="kpis" style="grid-template-columns:repeat(3,1fr)">
            <div class="card">
                <div class="k-label">Feedback records</div>
                <div class="k-val">{d["collected"]:,}</div>
            </div>
            <div class="card">
                <div class="k-label">Populated themes</div>
                <div class="k-val">{d["populated_themes"]}</div>
            </div>
            <div class="card">
                <div class="k-label">Themes available here</div>
                <div class="k-val">{len(themes)}</div>
            </div>
        </div>
    </section>
    """)

    tid = st.selectbox(
        "Search or select a research theme",
        list(themes),
        format_func=lambda t: themes[t]["title"],
        key="premium_evidence_selector"
    )

    theme = themes[tid]
    original = theme["original"]

    count = (
        f"{original:,}" if original is not None
        else "Withheld"
    )

    linked = [
        (q, f)
        for q in d["questions"]
        for f in q["findings"]
        if tid in f["theme_ids"]
    ]

    findings = "".join(
        f'<div style="padding:10px 0;'
        f'border-bottom:1px solid #DFE7EA">'
        f'<b>{escape(q["title"])}</b>'
        f'<p style="font-size:13px">'
        f'{escape(f["statement"])}</p>'
        f'<div class="muted">{escape(q["id"])}</div>'
        f'</div>'
        for q,f in linked
    )

    if not findings:
        findings = "<p>No linked research finding in this snapshot.</p>"

    st.html(f"""
    <section class="uc-premium">
        <div class="ey">{escape(tid)}</div>
        <h2 style="font-size:20px;margin-bottom:12px">
            {escape(theme["title"])}
        </h2>
        <div class="grid2">
            <article class="card">
                <h2>Theme evidence</h2>
                <div class="k-val">{count}</div>
                <div class="muted">Supporting original reviews</div>
                <hr style="border:0;border-top:1px solid #DFE7EA">
                <h2>Linked research findings</h2>
                <div class="k-val">{len(linked)}</div>
                <div class="muted">
                    Findings referencing this theme
                </div>
            </article>
            <article class="card">
                <h2>What this evidence tells us</h2>
                {findings}
            </article>
        </div>
    </section>
    """)

    with st.expander("Evidence limitations"):
        for q,f in linked:
            st.markdown(f"**{q['id']}**")
            st.write(f["limit"])

    with st.expander("How feedback becomes research evidence"):
        st.write("1. Screen and classify customer feedback.")
        st.write("2. Extract behavioural signals.")
        st.write("3. Group related signals into themes.")
        st.write("4. Associate themes with research findings.")
        st.write("5. Review evidence and interpretation limits.")

    st.caption(
        "Theme counts may overlap. Raw customer quotations "
        "are withheld pending privacy and reuse clearance. "
        "Actual retention outcomes are not established."
    )
