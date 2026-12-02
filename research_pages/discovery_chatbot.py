import streamlit as st

import os




from research_pages.discovery_questions import (
    PROJECT_QUESTIONS,
    PAGE_PROMPTS,
    FOLLOW_UPS,
    friendly_question
)


from research_pages.guided_navigation import PAGES

PAGES = {
    **PAGES,
    "Overview": ("Overview", ""),
    "Behavioral Insights": ("Research Questions", ""),
    "Emerging Themes": ("Customer Patterns", ""),
    "Customer Segmentation": ("Customer Journey", ""),
    "Opportunity Prioritization": ("Growth Opportunities", ""),
    "Evidence Explorer": ("Supporting Evidence", ""),
    "AI Evaluation": ("Research Reliability", ""),
    "Research Gaps & Biases": ("Research Gaps & Next Steps", "")
}



def submit_question(question):

    question = question.strip()

    if not question:
        return

    st.session_state.discovery_messages.append({
        "role": "user",
        "content": question
    })

    try:

        mode = os.environ.get(
            "UC_DISCOVERY_AI_MODE",
            "public_demo"
        )

        if mode == "cloud_v8":

            from cloud_engine.runtime import cloud_respond

            answer = cloud_respond(
                question,
                history=st.session_state.discovery_messages[:-1],
                session=st.session_state
            )

            service = None

        elif mode == "local_v7":

            from ai_engine.final_discovery_v76 import (
                get_final_answer_service
            )

            service = get_final_answer_service()

        elif mode == "local_v5":

            from ai_engine.local_answer_service_v5 import (
                get_local_answer_service
            )

            service = get_local_answer_service()

        else:

            service = None

        if mode == "cloud_v8":

            pass

        elif service is None:

            answer = (
                "Chat is turned off in this demonstration. "
                "You can still explore the customer findings and AI tests on the dashboard."
            )

        else:

            answer = service.respond(
                question,
                history=st.session_state.discovery_messages[:-1]
            )

    except Exception:

        answer = (
            "I could not finish answering this question. "
            "You can still explore the dashboard. The project owner can check "
            "the AI service and remaining budget. An AI request may already have used budget."
        )

    st.session_state.discovery_messages.append({
        "role": "assistant",
        "content": answer
    })

    st.session_state.discovery_messages = (
        st.session_state.discovery_messages[-40:]
    )


def render_discovery_chatbot(active_page):

    if "discovery_messages" not in st.session_state:

        st.session_state.discovery_messages = []

    st.markdown("""
    <style>

    .st-key-discovery_floating_chat {

        position: fixed !important;

        bottom: 24px !important;

        right: 24px !important;

        width: auto !important;

        z-index: 999990 !important;

    }

    .st-key-discovery_floating_chat
    [data-testid="stPopover"] button {

        background: #087E79 !important;

        color: #FFFFFF !important;

        border: none !important;

        border-radius: 28px !important;

        min-height: 56px !important;

        padding: 12px 20px !important;

        box-shadow: 0 5px 20px #15323B33 !important;

        font-weight: 650 !important;

    }

    .st-key-discovery_floating_chat
    [data-testid="stPopover"] button:hover {

        background: #09938D !important;

    }

    [data-testid="stPopoverBody"]:has(
        .st-key-discovery_chat_panel
    ) {

        width: min(440px, calc(100vw - 24px)) !important;

        max-width: calc(100vw - 24px) !important;

        max-height: 85vh !important;

        overflow-y: auto !important;

        border-radius: 16px !important;

        padding: 14px !important;

    }

    .discovery-chat-title {

        font-size: 22px;

        font-weight: 750;

        color: #15323B;

    }

    .discovery-chat-subtitle {

        font-size: 12px;

        color: #647C85;

        margin-bottom: 12px;

    }

    @media (max-width: 600px) {

        .st-key-discovery_floating_chat {

            right: 12px !important;

            bottom: 12px !important;

        }

    }


    .st-key-discovery_floating_chat
    [data-testid="stPopover"] button * {

        color: #FFFFFF !important;

    }

    .st-key-discovery_floating_chat
    [data-testid="stPopover"] button svg {

        fill: currentColor;

    }


    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] h1,

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] h2,

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] h3 {

        font-size: 18px !important;
        line-height: 1.4 !important;
        margin-bottom: 8px !important;
        color: #15323B !important;

    }

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] p,

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] li,

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] td,

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] th {

        font-size: 14px !important;
        line-height: 1.55 !important;

    }

    .st-key-discovery_chat_panel
    [data-testid="stChatMessageAvatarAssistant"] {

        background-color: #087E79 !important;
        color: white !important;

    }

    .st-key-discovery_chat_panel
    [data-testid="stChatMessageAvatarUser"] {

        background-color: #15323B !important;
        color: white !important;

    }

    .st-key-discovery_chat_panel
    [data-testid="stChatMessage"] {

        padding: 8px !important;

    }

    .st-key-discovery_chat_panel
    [data-testid="stExpander"] button {

        font-size: 13px !important;

    }

    .st-key-discovery_chat_panel table {

        font-size: 13px !important;

    }


.st-key-discovery_chat_panel
[data-testid="stVerticalBlock"] {
    gap: 0.5rem !important;
}
.st-key-discovery_chat_panel
[data-testid="stCaptionContainer"] {
    font-size: 11px !important;
}
.st-key-discovery_chat_panel
[data-testid="stForm"] {
    padding: 8px !important;
}
.st-key-discovery_chat_panel
[data-testid="stButton"] button {
    min-height: 32px !important;
}
</style>
    """, unsafe_allow_html=True)

    with st.container(key="discovery_floating_chat"):

        with st.popover(
            "Ask Discovery AI",
            icon=":material/smart_toy:"
        ):


            with st.container(key="discovery_chat_panel"):

                from html import escape

                st.markdown(f"""
                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:flex-start;
                    gap:12px;
                    margin-bottom:4px;
                ">
                    <div>
                        <div class="discovery-chat-title">
                            Discovery AI
                        </div>
                        <div class="discovery-chat-subtitle">
                            Research assistant
                        </div>
                    </div>
                    <div style="
                        background:#E5F1F0;
                        color:#087E79;
                        font-size:11px;
                        font-weight:600;
                        padding:7px 10px;
                        border-radius:8px;
                        text-align:right;
                        max-width:44%;
                        margin-top:3px;
                        overflow-wrap:anywhere;
                    ">
                        {escape(PAGES.get(active_page, (active_page, ""))[0])}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.container(
                    height=340,
                    border=False
                ):

                    st.caption("Research-based answers · Shared AI budget")

                    with st.expander(
                        "Suggested questions",
                        expanded=False
                    ):

                        for i, question in enumerate(
                            PAGE_PROMPTS.get(active_page, [])[:3]
                        ):

                            st.button(
                                friendly_question(question),
                                key=f"discovery_page_q_{i}",
                                use_container_width=True,
                                on_click=submit_question,
                                args=(question,)
                            )

                    with st.expander(
                        f"Explore all {len(PROJECT_QUESTIONS)} original project questions",
                        expanded=False
                    ):

                        for i, question in enumerate(
                            PROJECT_QUESTIONS
                        ):

                            st.button(
                                friendly_question(question),
                                key=f"discovery_project_q_{i}",
                                use_container_width=True,
                                on_click=submit_question,
                                args=(question,)
                            )

                    with st.container(

                        border=False
                    ):

                        if not st.session_state.discovery_messages:

                            st.markdown(
                                "**What would you like to discover?**"
                            )



                        for message in (
                            st.session_state.discovery_messages
                        ):

                            with st.chat_message(message["role"]):

                                st.markdown(
                                    message["content"]
                                )

                    if st.session_state.discovery_messages:

                        with st.expander(
                            "Keep exploring — follow-up questions",
                            expanded=False
                        ):

                            for i, question in enumerate(
                                FOLLOW_UPS.get(active_page, [])
                            ):

                                st.button(
                                    friendly_question(question),
                                    key=f"discovery_followup_q_{i}",
                                    use_container_width=True,
                                    on_click=submit_question,
                                    args=(question,)
                                )

                with st.form(
                    "discovery_question_form",
                    clear_on_submit=True
                ):
                    input_col, send_col = st.columns([6, 1])

                    with input_col:
                        question = st.text_input(
                            "Ask Discovery AI",
                            placeholder="Ask about customer research...",
                            label_visibility="collapsed",
                            max_chars=1000
                        )

                    with send_col:
                        submitted = st.form_submit_button(
                            ":material/send:",
                            type="primary",
                            help="Send question",
                            use_container_width=True
                        )

                    if submitted and question.strip():
                        submit_question(question)
                        st.rerun()

                notice_col, reset_col = st.columns([6, 1])

                with notice_col:
                    st.caption(
                        "Do not share personal data. "
                        "Questions may be processed by OpenAI."
                    )
                    st.caption(
                        "Exploratory research · R90 unverified"
                    )

                with reset_col:
                    if st.button(
                        ":material/refresh:",
                        help="Reset conversation",
                        key="discovery_clear",
                        use_container_width=True
                    ):
                        st.session_state.discovery_messages = []
                        st.rerun()
