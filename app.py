import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from research_pages.chart_components import render_progress_chart
from research_pages.guided_navigation import PAGES, page_position, adjacent_pages, render_journey_header, render_journey_footer

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Urban Company | AI Discovery Engine",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Initialize cloud configuration from Streamlit Secrets.
import os

try:
    for _secret_key in (
        "UC_DISCOVERY_AI_MODE",
        "UC_CLOUD_BUDGET_POOL",
        "OPENAI_API_KEY",
        "UPSTASH_REDIS_REST_URL",
        "UPSTASH_REDIS_REST_TOKEN",
    ):
        if _secret_key in st.secrets:
            _secret_value = st.secrets[_secret_key]
            if isinstance(_secret_value, str) and _secret_value.strip():
                os.environ[_secret_key] = _secret_value
except FileNotFoundError:
    # Local development without a secrets file.
    pass

TEAL = "#087E79"
SLATE = "#15323B"
BACKGROUND = "#F2F5F7"
WHITE = "#FFFFFF"

# ==================================================
# CUSTOM STYLING
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #F2F5F7;
}

[data-testid="stHeader"] {
    background-color: #F2F5F7;
}

/* Keep the workspace anchored to the left of the available main area. */
[data-testid="stMainBlockContainer"],
.block-container {
    padding-top: 4.5rem;
    padding-bottom: 2rem;
    max-width: none;
    width: 100%;
    box-sizing: border-box;
    margin-left: 0;
    margin-right: auto;
    padding-left: clamp(0.75rem, 1.5vw, 1.5rem);
    padding-right: clamp(0.75rem, 1.5vw, 1.5rem);
    text-align: left;
}

[data-testid="stSidebar"] {
    background-color: #15323B;
    /* Native Streamlit sizing allows the sidebar to collapse fully. */
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #FFFFFF;
}

[data-testid="stSidebar"] hr {
    border-color: #36535D;
    margin-top: 8px;
    margin-bottom: 8px;
}

.brand-company {
    color: #FFFFFF;
    font-size: 23px;
    font-weight: 750;
    line-height: 1.2;
}

.brand-product {
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 600;
    margin-top: 6px;
}

.brand-subtitle {
    color: #AAC7CE;
    font-size: 10px;
    letter-spacing: 1.2px;
    font-weight: 600;
    margin-top: 10px;
}

.sidebar-label {
    color: #AAC7CE;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
}

[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    min-height: 36px;
    border-radius: 7px;
    border: none;
    justify-content: flex-start;
    text-align: left;
    padding: 6px 10px;
    font-size: 13px;
    line-height: 1.3;
    box-shadow: none;
}

/* Align both the native button and Streamlit's nested icon/label row. */
[data-testid="stSidebar"] .stButton > button {
    justify-content: flex-start !important;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton > button > div {
    width: 100%;
    min-width: 0;
    justify-content: flex-start !important;
    text-align: left !important;
    gap: 10px;
}
[data-testid="stSidebar"] .stButton > button [data-testid="stMarkdownContainer"] {
    flex: 1 1 auto;
    min-width: 0;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton > button [data-testid="stMarkdownContainer"] p {
    text-align: left !important;
    margin: 0;
    white-space: normal;
}
[data-testid="stSidebar"] .stButton > button [data-testid="stIconMaterial"],
[data-testid="stSidebar"] .stButton > button [data-testid="stMarkdownContainer"] + span {
    flex: 0 0 auto;
}

[data-testid="stSidebar"]
button[kind="secondary"] {
    background-color: transparent;
    color: #FFFFFF;
}

[data-testid="stSidebar"]
button[kind="secondary"]:hover {
    background-color: #254650;
    color: #FFFFFF;
}

[data-testid="stSidebar"]
button[kind="primary"] {
    background-color: #087E79;
    color: #FFFFFF;
    border: none;
}

[data-testid="stSidebar"]
button[kind="primary"]:hover {
    background-color: #09938D;
    color: #FFFFFF;
}

[data-testid="stSidebar"]
button[kind="primary"] p {
    font-weight: 650;
}

[data-testid="stSidebar"]
[data-testid="stDownloadButton"] button {
    border: 1px solid #547079;
    background-color: transparent;
    color: #FFFFFF;
    border-radius: 7px;
}

[data-testid="stSidebar"]
[data-testid="stDownloadButton"] button:hover {
    background-color: #254650;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DFE7EA;
    padding: 20px;
    border-radius: 12px;
    min-height: 110px;
}

[data-testid="stMetricValue"] {
    color: #087E79;
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #526B73;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stVerticalBlockBorderWrapper"] > div,
[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 12px;
    background-color: #FFFFFF;
}

[data-testid="stVerticalBlock"] > div[data-testid="stContainer"] {
    border-radius: 12px;
}

h1, h2, h3 {
    color: #15323B;
}

.eyebrow {
    color: #087E79;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 10px;
}

.page-heading {
    color: #15323B;
    font-size: clamp(1.8rem, 3vw, 2.5rem);
    font-weight: 750;
    letter-spacing: -1px;
    line-height: 1.2;
    margin-bottom: 12px;
}

.page-description {
    color: #647C85;
    font-size: 15px;
    margin-bottom: 22px;
}

.research-notice {
    background-color: #E5F1F0;
    border-left: 4px solid #087E79;
    border-radius: 5px;
    padding: 16px 20px;
    color: #254D53;
    font-size: 14px;
    margin-bottom: 24px;
    line-height: 1.6;
}

/* Responsive KPI cards: reflow according to available main-content width. */
.uc-metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 185px), 1fr));
    gap: 1rem;
    width: 100%;
}
.uc-metric-card {
    background: #FFFFFF;
    border: 1px solid #DFE7EA;
    border-radius: 12px;
    padding: 18px;
    min-height: 110px;
    min-width: 0;
    box-sizing: border-box;
}
.uc-metric-label {
    color: #526B73;
    font-size: 14px;
    line-height: 1.4;
    overflow-wrap: anywhere;
}
.uc-metric-value {
    color: #087E79;
    font-size: 32px;
    font-weight: 700;
    line-height: 1.2;
    margin-top: 10px;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
}

.uc-journey-label { color: #087E79; font-weight: 700; font-size: 0.85rem; letter-spacing: .04em; }
.uc-journey-intro { color: #15323B; background: #E5F1F0; border-left: 4px solid #087E79; padding: 14px 18px; border-radius: 8px; margin-bottom: 12px; line-height: 1.6; }
@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"], .block-container { padding-left: .8rem; padding-right: .8rem; }
    [data-testid="stMetric"] { min-height: 90px; padding: 14px; }
}
</style>
""", unsafe_allow_html=True)


from research_pages.public_workspace import load_snapshot, render_page
reports = load_snapshot(Path(__file__).resolve().parent / "data" / "aggregate_snapshot.json")

NAVIGATION = {
    "Overview": "dashboard",
    "Behavioral Insights": "psychology",
    "Emerging Themes": "layers",
    "Customer Segmentation": "groups",
    "Opportunity Prioritization": "track_changes",
    "Evidence Explorer": "search",
    "AI Evaluation": "verified_user",
    "Research Gaps & Biases": "assignment"
}

if "active_page" not in st.session_state:
    st.session_state.active_page = "Overview"

if st.session_state.active_page not in NAVIGATION:
    st.session_state.active_page = "Overview"


def navigate_to(destination):
    st.session_state.active_page = destination


with st.sidebar:

    st.markdown(
        """
        <div class="brand-company">
            Urban Company
        </div>
        <div class="brand-product">
            AI Discovery Engine
        </div>
        <div class="brand-subtitle">
            CONSUMER GROWTH RESEARCH
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-label">'
        'RESEARCH WORKSPACE'
        '</div>',
        unsafe_allow_html=True
    )

    for destination, icon in NAVIGATION.items():

        is_active = (
            st.session_state.active_page
            == destination
        )

        st.button(
            {'Overview': 'Overview', 'Behavioral Insights': 'Research Questions', 'Emerging Themes': 'Customer Patterns', 'Customer Segmentation': 'Customer Journey', 'Opportunity Prioritization': 'Growth Opportunities', 'Evidence Explorer': 'Supporting Evidence', 'AI Evaluation': 'Research Reliability', 'Research Gaps & Biases': 'Research Gaps & Next Steps'}[destination],
            key=f"nav_{icon}",
            icon=f":material/{icon}:",
            type=(
                "primary"
                if is_active
                else "secondary"
            ),
            use_container_width=True,
            on_click=navigate_to,
            args=(destination,)
        )

    st.divider()

    with st.expander("How the AI works", expanded=False):
        st.markdown(
            '<div class="sidebar-label">'
            'ENGINE CONFIGURATION'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown("**Extraction model:** GPT-4.1")
        st.markdown("**Discovery AI:** OpenAI · Research RAG")
        st.markdown("**Backend:** n8n + Python")
        st.markdown("**Frontend:** Streamlit")

        st.caption("Research pipeline: V5.2")
        st.caption("Extraction benchmark: V5.1")

        import os as _engine_os

        if _engine_os.environ.get("UC_DISCOVERY_AI_MODE") == "cloud_v8":

            st.caption("Discovery chatbot: V8.0 Cloud")
            st.caption("Retrieval: Semantic planning + lexical search")
            st.caption("Access: Public research assistant")
            st.caption("20 questions per session")

            if (
                _engine_os.environ.get("OPENAI_API_KEY")
                and _engine_os.environ.get("UPSTASH_REDIS_REST_URL")
                and _engine_os.environ.get("UPSTASH_REDIS_REST_TOKEN")
            ):

                st.caption("OpenAI configured · Subject to budget and availability")

            else:

                st.caption("Current mode: Local research fallback")

        elif _engine_os.environ.get("UC_DISCOVERY_AI_MODE") == "local_v7":

            st.caption("Discovery chatbot: V7.6")

            try:

                from ai_engine.flexible_discovery_v7 import (
                    PersistentBudget
                )

                from decimal import Decimal

                _balance = PersistentBudget().remaining()

                if _balance < Decimal("0.013"):

                    st.caption("Current mode: Local research fallback")

                elif not _engine_os.environ.get("OPENAI_API_KEY"):

                    st.caption("Current mode: Local research fallback")

                else:

                    st.caption("Current mode: OpenAI available, subject to screening and budget")

            except Exception:

                st.caption("Live engine status unavailable")

        elif _engine_os.environ.get("UC_DISCOVERY_AI_MODE") == "local_v5":

            st.caption("Discovery chatbot: V5")
            st.caption("Current mode: Private local research")

        else:

            st.caption("Discovery chatbot: Demonstration interface")
            st.caption("Current mode: Dashboard demonstration")
            st.caption("Private research chat disabled")
    st.caption("Unofficial student project; not affiliated with Urban Company.")
    if st.button("Refresh snapshot", icon=":material/refresh:", use_container_width=True):
        st.rerun()

if st.session_state.active_page == "Overview":
    from research_pages.premium_overview import render_premium_overview
    render_premium_overview(reports, navigate_to)
elif st.session_state.active_page == "Behavioral Insights":
    from research_pages.premium_questions import render_premium_questions
    render_premium_questions(reports)
elif st.session_state.active_page == "Emerging Themes":
    from research_pages.premium_patterns import render_premium_patterns
    render_premium_patterns(reports)
elif st.session_state.active_page == "Customer Segmentation":
    from research_pages.premium_journey import render_premium_journey
    render_premium_journey(reports)
elif st.session_state.active_page == "Opportunity Prioritization":
    from research_pages.premium_opportunities import render_premium_opportunities
    render_premium_opportunities(reports)
elif st.session_state.active_page == "Evidence Explorer":
    from research_pages.premium_evidence import render_premium_evidence
    render_premium_evidence(reports)
elif st.session_state.active_page == "AI Evaluation":
    from research_pages.premium_reliability import render_premium_reliability
    render_premium_reliability(reports)
elif st.session_state.active_page == "Research Gaps & Biases":
    from research_pages.premium_gaps import render_premium_gaps
    render_premium_gaps(reports)
else:
    render_journey_header(st.session_state.active_page)
    render_page(st.session_state.active_page, reports)
    render_journey_footer(st.session_state.active_page, navigate_to)
    st.download_button("Download aggregate research summary", json.dumps(reports, indent=2), file_name="UC_Public_Aggregate_Summary.json", mime="application/json")
    st.divider()
    st.caption("Urban Company | AI Discovery Engine · Graduation Project · Unofficial academic prototype · Exploratory Research · n8n + Streamlit")


# ==================================================
# SHARED DISCOVERY AI CHATBOT
# ==================================================

from research_pages.discovery_chatbot import (
    render_discovery_chatbot
)

render_discovery_chatbot(
    st.session_state.active_page
)
