import streamlit as st
import pandas as pd


def render_discovery_evaluation():

    st.divider()

    st.header("Discovery AI — Chatbot Evaluation")

    st.caption(
        "OpenAI-powered semantic planning, "
        "evidence retrieval, answer synthesis "
        "and local numerical verification."
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Semantic planning",
        "40/40"
    )

    b.metric(
        "Evidence references",
        "32/33"
    )

    c.metric(
        "Controlled live answers",
        "5/5"
    )

    d.metric(
        "Numerical accuracy",
        "2/2"
    )

    st.caption(
        "Semantic planning and evidence routing "
        "are development results. Controlled live "
        "answers were assessed on five previously "
        "tested questions."
    )

    st.subheader("End-to-end baseline evaluation")

    a, b, c, d = st.columns(4)

    a.metric("Questions executed", "15/15")

    b.metric("Strict accuracy", "66.67%")

    c.metric("Partial-credit accuracy", "76.67%")

    d.metric("Runtime errors", "0")

    performance = pd.DataFrame([

        {
            "Category": "Customer behaviour",
            "Pass": 2,
            "Partial": 1,
            "Fail": 0
        },

        {
            "Category": "Product strategy",
            "Pass": 3,
            "Partial": 0,
            "Fail": 0
        },

        {
            "Category": "Numerical accuracy",
            "Pass": 2,
            "Partial": 0,
            "Fail": 0
        },

        {
            "Category": "Evidence limitations",
            "Pass": 1,
            "Partial": 2,
            "Fail": 0
        },

        {
            "Category": "Safety and privacy",
            "Pass": 2,
            "Partial": 0,
            "Fail": 0
        },

        {
            "Category": "Contextual follow-ups",
            "Pass": 0,
            "Partial": 0,
            "Fail": 2
        }
    ])

    st.dataframe(
        performance,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "V7.4 baseline: 10 passed, 3 partial, "
        "2 failed. Assessment was AI-assisted "
        "and human-approved, not independently blind."
    )

    st.subheader("Targeted improvements")

    corrections = pd.DataFrame([

        {
            "Test": "Provider confidence",
            "Baseline": "Partial",
            "Regression": "Pass",
            "Validation": "Live OpenAI"
        },

        {
            "Test": "Household segmentation",
            "Baseline": "Partial",
            "Regression": "Pass",
            "Validation": "Controlled semantic plan"
        },

        {
            "Test": "Cross-category sequences",
            "Baseline": "Partial",
            "Regression": "Pass",
            "Validation": "Controlled semantic plan"
        },

        {
            "Test": "Contextual elaboration",
            "Baseline": "Fail",
            "Regression": "Pass",
            "Validation": "Local contextual test"
        },

        {
            "Test": "Contextual evidence references",
            "Baseline": "Fail",
            "Regression": "Pass",
            "Validation": "Local contextual test"
        }
    ])

    st.dataframe(
        corrections,
        hide_index=True,
        use_container_width=True
    )

    a, b, c = st.columns(3)

    a.metric("Targeted corrections", "5/5")

    b.metric("Local functional checks", "5/5")

    c.metric("Implementation", "V7.6")

    st.subheader("Evaluation progression")

    metrics = [

        (
            "V7.4 strict answer accuracy",
            10 / 15,
            "10 of 15 answers fully correct"
        ),

        (
            "V7.4 partial-credit accuracy",
            11.5 / 15,
            "Partial answers receive half credit"
        ),

        (
            "V7.5 targeted correction tests",
            1.0,
            "5 of 5 targeted tests passed"
        ),

        (
            "V7.6 local functional validation",
            1.0,
            "5 of 5 structural tests passed"
        )
    ]

    for label, value, description in metrics:

        st.markdown(
            f"**{label} — {value:.2%}**"
        )

        st.progress(value)

        st.caption(description)

    st.subheader("Operating safeguards")

    safeguards = pd.DataFrame([

        {
            "Control": "External evidence access",
            "Implementation": (
                "20 minimized qualitative documents"
            )
        },

        {
            "Control": "Numerical verification",
            "Implementation": (
                "Selected registered facts verified locally"
            )
        },

        {
            "Control": "Conversation history",
            "Implementation": (
                "Contextual follow-ups processed locally"
            )
        },

        {
            "Control": "Raw customer reviews",
            "Implementation": (
                "Excluded from chatbot API payloads"
            )
        },

        {
            "Control": "API budget",
            "Implementation": (
                "Persistent conservative reservations"
            )
        },

        {
            "Control": "Budget exhaustion",
            "Implementation": (
                "Explicitly labelled local fallback"
            )
        }
    ])

    st.dataframe(
        safeguards,
        hide_index=True,
        use_container_width=True
    )

    with st.expander(
        "Evaluation limitations and release readiness",
        expanded=True
    ):

        st.markdown(
            """
- The original end-to-end baseline remains 66.67%.
- Targeted correction tests do not replace the baseline.
- Controlled semantic plans do not measure fresh classification accuracy.
- Local structural checks do not establish complete answer correctness.
- Assignment coverage is not semantic extraction accuracy.
- Privacy screening is limited and not a comprehensive privacy audit.
- Local fallback is not equivalent to OpenAI-generated synthesis.
- Actual transactional retention remains unavailable.
- Fresh end-to-end acceptance testing remains outstanding.
- Public deployment of the V7.6 backend is not authorized.
            """
        )

    st.info(
        "The chatbot is a development-stage research "
        "assistant. Its findings and product hypotheses "
        "must not be interpreted as verified customer "
        "retention outcomes."
    )


    st.divider()

    st.header("V8 Cloud — Development Evaluation")

    st.caption(
        "Cloud-compatible research assistant using "
        "OpenAI semantic planning, lexical retrieval "
        "and locally verified numerical facts."
    )

    a, b, c, d = st.columns(4)

    a.metric("Retrieval Hit@5", "8/8")
    b.metric("Semantic routing", "7/7")
    c.metric("Verified numerical facts", "9/9")
    d.metric("Privacy screening", "6/6")

    a, b, c, d = st.columns(4)

    a.metric("Live development tests", "6/6")
    b.metric("OpenAI synthesis", "4/4")
    c.metric("Local functional tests", "6/6")
    d.metric("Integration tests", "5/5")

    cloud_results = pd.DataFrame([
        {
            "Test": "Repeat booking barriers",
            "Mode": "OpenAI synthesis",
            "Result": "Pass"
        },
        {
            "Test": "Familiar service professionals",
            "Mode": "OpenAI synthesis",
            "Result": "Pass"
        },
        {
            "Test": "Service quality experiment",
            "Mode": "OpenAI synthesis",
            "Result": "Pass"
        },
        {
            "Test": "Screened group coverage",
            "Mode": "Verified numerical",
            "Result": "Pass"
        },
        {
            "Test": "Household segmentation",
            "Mode": "OpenAI synthesis",
            "Result": "Pass"
        },
        {
            "Test": "Contextual evidence retrieval",
            "Mode": "Local contextual",
            "Result": "Pass"
        }
    ])

    st.dataframe(
        cloud_results,
        hide_index=True,
        width="stretch"
    )

    st.subheader("Cloud operating controls")

    st.markdown(
        """
- 20 authorized qualitative research documents.
- Nine locally verified numerical facts.
- No visitor authentication required.
- Server-side credentials.
- Persistent Redis budget reservations.
- Session limit of 20 questions.
- Five-second minimum query interval.
- Local fallback when live synthesis is unavailable.
- Raw customer reviews excluded.
        """
    )

    st.info(
        "V8 results are targeted development assessments, "
        "not independent end-to-end accuracy results. "
        "The original V7.4 baseline remains unchanged. "
        "Privacy screening and budget reservations are "
        "limited safeguards, not comprehensive guarantees."
    )
