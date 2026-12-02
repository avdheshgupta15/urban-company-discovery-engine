
import streamlit as st
from html import escape
from research_pages.premium_overview import CSS

def render_premium_reliability(d):
    e = d["evaluation"]
    b = d["benchmark"]
    c = d["coverage_metrics"]

    metrics = [
        ("Precision", e["precision"], "Correct positive detections"),
        ("Recall", e["recall"], "Detected reference positives"),
        ("F1 Score", e["f1"], "Balance of precision and recall"),
        ("Presence Accuracy", e["presence_accuracy"],
         "Correct presence or absence decisions")
    ]

    cards = "".join(
        f'<div class="card">'
        f'<div class="k-label">{label}</div>'
        f'<div class="k-val">{value:.1%}</div>'
        f'<div class="muted">{description}</div></div>'
        for label,value,description in metrics
    )

    checks = [
        ("Selected benchmark checks",
         b["selected_checks_passed"], b["selected_checks_total"]),
        ("Regression checks",
         b["regression_passed"], b["regression_total"]),
        ("Unseen checks",
         b["unseen_passed"], b["unseen_total"]),
        ("Exact evidence checks",
         b["exact_evidence_fields"], b["known_fields_checked"])
    ]

    bars = "".join(
        f'<div style="margin:10px 0">'
        f'<div class="bar-label"><span>{label}</span>'
        f'<b>{passed}/{total}</b></div>'
        f'<div class="bar-track"><div class="bar-fill" '
        f'style="width:{passed/total*100}%"></div></div></div>'
        for label,passed,total in checks
    )

    coverage = [
        ("Overall signal assignment",
         c["overall_signal_assignment_coverage_pct"]),
        ("Screened signal assignment",
         c["screened_signal_assignment_coverage_pct"]),
        ("Screened group assignment",
         c["screened_group_assignment_coverage_pct"])
    ]

    coverage_bars = "".join(
        f'<div style="margin:10px 0">'
        f'<div class="bar-label"><span>{label}</span>'
        f'<b>{value:.2f}%</b></div>'
        f'<div class="bar-track"><div class="bar-fill" '
        f'style="width:{value}%"></div></div></div>'
        for label,value in coverage
    )

    st.html(CSS + f"""
    <section class="uc-premium">
        <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div>
        <h1>Research Reliability</h1>
        <div class="sub">
            AI performance, evidence coverage and research governance.
        </div>

        <div class="kpis">{cards}</div>

        <div class="muted" style="margin-bottom:12px">
            AI-assisted reference evaluation:
            {e["records"]} reviews and {e["fields"]} field decisions.
            Not an independent accuracy audit.
        </div>

        <div class="grid2">
            <article class="card">
                <h2>Benchmark testing</h2>
                <div class="muted">
                    Version {escape(b["version"])} · Selected checks
                </div>
                {bars}
                <div class="muted">
                    Benchmark results are not production accuracy.
                </div>
            </article>

            <article class="card">
                <h2>Theme assignment coverage</h2>
                <div class="muted">
                    {d["assigned_signals"]:,} of
                    {d["known_signals"]:,} known signals assigned
                </div>
                {coverage_bars}
                <div class="muted">
                    Assignment coverage does not establish semantic accuracy.
                </div>
            </article>
        </div>

        <article class="card" style="margin-top:10px">
            <h2>Data governance and research readiness</h2>
            <div class="kpis"
                 style="grid-template-columns:repeat(4,1fr);margin-top:10px">
                <div>
                    <div class="k-label">Collected records</div>
                    <div class="k-val">{d["collected"]:,}</div>
                </div>
                <div>
                    <div class="k-label">Exploratory records</div>
                    <div class="k-val">{d["exploratory"]:,}</div>
                </div>
                <div>
                    <div class="k-label">Privacy holds</div>
                    <div class="k-val">{d["privacy_hold"]}</div>
                </div>
                <div>
                    <div class="k-label">Formal research eligible</div>
                    <div class="k-val">{d["formal_eligible"]}</div>
                </div>
            </div>
            <div class="muted">
                Source permissions and formal research eligibility
                remain unverified.
            </div>
        </article>
    </section>
    """)

    with st.expander("Detailed AI extraction performance"):
        rows = []
        for item in e["by_dimension"]:
            row = {"Dimension": item["dimension"]}
            for key in ["precision", "recall", "f1", "presence_accuracy"]:
                value = item[key]
                row[key] = "N/A" if value is None else f"{value:.1%}"
            rows.append(row)

        st.dataframe(rows, hide_index=True, use_container_width=True)
        st.caption(
            "N/A indicates an undefined metric. Perfect absence "
            "detection does not demonstrate positive extraction accuracy."
        )

        st.write({
            "True positives": e["tp"],
            "False positives": e["fp"],
            "False negatives": e["fn"],
            "True negatives": e["tn"]
        })

    with st.expander("Remaining benchmark failures"):
        for item in b["remaining_failure_dimensions"]:
            st.write(item.replace("_", " ").title())

    with st.expander("Research limitations"):
        for item in d["limitations"]:
            st.write("- " + item)

    st.caption(
        "Exploratory academic research. Actual 90-day retention "
        "and causal impact are not established."
    )
