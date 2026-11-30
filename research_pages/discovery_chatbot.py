import streamlit as st

import os




from research_pages.discovery_questions import (
    PROJECT_QUESTIONS,
    PAGE_PROMPTS,
    FOLLOW_UPS
)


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
                "Discovery AI is available in the private "
                "research environment. Research chat is "
                "disabled in this demonstration configuration. "
                "Explore the dashboard for aggregate findings "
                "and evaluation results."
            )

        else:

            answer = service.respond(
                question,
                history=st.session_state.discovery_messages[:-1]
            )

    except Exception:

        answer = (
            "Discovery AI could not complete this request. "
            "Please check the local backend, "
            "API configuration or remaining budget. "
            "An API request may already have occurred."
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

</style>
    """, unsafe_allow_html=True)

    with st.container(key="discovery_floating_chat"):

        with st.popover(
            "Discovery AI",
            icon=":material/smart_toy:"
        ):

            st.caption('Please do not enter personal information, credentials or private customer records. Research questions may be processed by OpenAI.')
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
                            Consumer Growth Intelligence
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
                        {escape(active_page)}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.container(
                    height=300,
                    border=False
                ):
                    st.markdown("**Quick Questions**")

                    with st.expander(
                        "Questions for this page",
                        expanded=False
                    ):

                        for i, question in enumerate(
                            PAGE_PROMPTS.get(active_page, [])
                        ):

                            st.button(
                                question,
                                key=f"discovery_page_q_{i}",
                                use_container_width=True,
                                on_click=submit_question,
                                args=(question,)
                            )

                    with st.expander(
                        "All Research Questions (13)",
                        expanded=False
                    ):

                        for i, question in enumerate(
                            PROJECT_QUESTIONS
                        ):

                            st.button(
                                question,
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
                                "Explore your research with Discovery AI."
                            )

                            st.caption(
                                "Select a quick question or ask your own."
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
                            "Suggested follow-up questions",
                            expanded=False
                        ):

                            for i, question in enumerate(
                                FOLLOW_UPS.get(active_page, [])
                            ):

                                st.button(
                                    question,
                                    key=f"discovery_followup_q_{i}",
                                    use_container_width=True,
                                    on_click=submit_question,
                                    args=(question,)
                                )

                with st.form(
                    "discovery_question_form",
                    clear_on_submit=True
                ):

                    question = st.text_input(

                        "Ask Discovery AI",

                        placeholder="Ask about your research...",

                        label_visibility="collapsed",

                        max_chars=1000
                    )

                    submitted = st.form_submit_button(

                        "Send",

                        icon=":material/send:",

                        type="primary",

                        use_container_width=True
                    )

                    if submitted and question.strip():

                        submit_question(question)

                        st.rerun()

                if st.button(

                    "Clear conversation",

                    icon=":material/delete:",

                    key="discovery_clear",

                    use_container_width=True
                ):

                    st.session_state.discovery_messages = []

                    st.rerun()

                st.caption(
                    "Exploratory research · Unofficial academic project"
                )
