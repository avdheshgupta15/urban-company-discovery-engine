"""V9 presentation-only guided navigation; preserve V8 internal page keys."""
from html import escape

PAGES = {
    "Overview": ("Executive Summary", "Start here: understand the customer problem and what we learned."),
    "Behavioral Insights": ("Understanding Our Customers", "Explore the questions we asked about customer needs and repeat bookings."),
    "Emerging Themes": ("Customer Pain Points", "Discover recurring patterns in feedback, including problems and positive experiences."),
    "Customer Segmentation": ("Customer Groups", "See what feedback tells us about different customers, and what remains unknown."),
    "Opportunity Prioritization": ("Growth Opportunities", "Explore possible improvements to investigate, not proven solutions."),
    "Evidence Explorer": ("Supporting Evidence", "Understand where findings come from without exposing private customer details."),
    "AI Evaluation": ("How Reliable Is Our AI?", "See what our tests checked and what they cannot establish."),
    "Research Gaps & Biases": ("What Should We Explore Next?", "Discover what is missing and what further research could validate."),
}


# Each page connects a plain-language question to the next research step.
JOURNEY = {
    "Overview": ("Why might someone choose a different provider next time?", "Start with the customer story, then see what we learned from public feedback."),
    "Behavioral Insights": ("What do customers tell us about their choices?", "Choose a stage of the customer journey and explore the research questions."),
    "Emerging Themes": ("Which problems or positive experiences appear repeatedly?", "Explore recurring topics and the number of supporting reviews."),
    "Customer Segmentation": ("Do we know which customers came back?", "Compare reported behaviour and see why unknown does not mean never returned."),
    "Opportunity Prioritization": ("What could Urban Company improve?", "Choose an opportunity to see the problem, evidence and proposed test."),
    "Evidence Explorer": ("How does a piece of feedback become a finding?", "Follow the fictional example, then explore the available supporting evidence."),
    "AI Evaluation": ("How did we check whether the AI was useful?", "Try the example quiz and learn what each test measures."),
    "Research Gaps & Biases": ("What should we learn before choosing a solution?", "Explore the research roadmap and identify what needs independent validation."),
}

GLOSSARY = {
    "R90 / repeat booking": "Of eligible customers who completed a starting booking, the share who complete another qualifying booking within 90 days. Public reviews cannot measure actual R90.",
    "Anchor booking": "The first completed core-category booking in a month, excluding InstaHelp / quick-service housekeeping as the starting booking. Redos, warranty and refunds do not count as repeat bookings.",
    "AI extraction": "The AI reads feedback and identifies reported information, such as a service experience or an unmet need. Missing details should stay unknown.",
    "Customer behaviour attributes": "The 16 types of information the engine looks for in feedback, such as previous service and reasons for returning.",
    "Theme": "A group of similar observations. One review can support more than one theme, so counts should not be added without checking overlap.",
    "Supporting reviews": "Feedback records linked to a finding. These are not necessarily unique customers, verified transactions or proof of a cause.",
    "Paraphrase": "A summary of an observation in different words, not a direct customer quotation.",
    "Unknown": "The available feedback does not tell us the answer. It does not mean the customer stopped booking.",
    "Opportunity score": "A historical prioritization score for ideas to investigate. It is not a measured increase in retention.",
    "Hypothesis": "A possible explanation or idea that needs to be tested before treating it as established.",
    "Precision": "Of the positive predictions made by AI, how many matched the reference labels?",
    "Recall": "Of the positive reference labels, how many did AI find?",
    "F1 score": "A measure that balances precision and recall. The recorded pilot used an AI-assisted reference, not independent real-customer ground truth.",
    "Assignment coverage": "How much of the identified feedback was assigned to themes. It does not measure whether those assignments are correct.",
    "Synthetic test": "A test using fictional reviews with expected results, rather than actual customer evidence.",
    "Research bias": "The feedback we have may differ from the experiences of customers who never posted reviews.",
    "Evidence-based chatbot": "The assistant uses existing research material to answer questions. It may not know the answer and should say so rather than invent it.",
}


def render_glossary():
    import streamlit as st
    with st.expander("What do these words mean? — quick glossary", expanded=False):
        term = st.selectbox("Choose a term", list(GLOSSARY), key="journey_glossary_term")
        st.write(GLOSSARY[term])
        st.caption("Definitions explain this academic prototype; they are not new research results.")


def page_position(page):
    return list(PAGES).index(page)


def adjacent_pages(page):
    keys = list(PAGES)
    i = page_position(page)
    return (keys[i - 1] if i else None, keys[i + 1] if i + 1 < len(keys) else None)


def render_journey_header(page):
    import streamlit as st
    i = page_position(page)
    title, intro = PAGES[page]
    st.markdown(f'<div class="uc-journey-label">STEP {i + 1} OF {len(PAGES)} · {escape(title.upper())}</div>', unsafe_allow_html=True)
    st.progress((i + 1) / len(PAGES), text=f"You are on step {i + 1} of {len(PAGES)}")
    st.markdown(f'<div class="uc-journey-intro">{escape(intro)}</div>', unsafe_allow_html=True)
    question, instruction = JOURNEY[page]
    st.markdown(f"**Question to explore:** {question}")
    st.caption(instruction)
    if i == 0:
        with st.expander("How to explore this engine — start here", expanded=True):
            st.write("You do not need to know AI or coding. Follow the eight pages like a story. Use Next at the bottom of each page, or jump directly using the sidebar.")
            for j, (name, _) in enumerate(PAGES.values(), 1):
                st.write(f"{j}. {name}")
            st.caption("Fictional examples explain the process. Historical feedback counts are exploratory and do not establish actual repeat rates.")
    render_glossary()


def render_journey_footer(page, navigate):
    import streamlit as st
    previous, following = adjacent_pages(page)
    st.divider()
    if following is not None:
        st.markdown(f"**Coming up:** {JOURNEY[following][0]}")
    else:
        st.success("Journey complete! You have reached the final step. Use the sidebar to revisit any page or return to the beginning.")
        st.caption("The next step is to validate these research clues with authorized customer research and booking data.")
    left, right = st.columns(2)
    with left:
        if previous is not None:
            st.button(f"← Previous: {PAGES[previous][0]}", key="journey_previous", on_click=navigate, args=(previous,), use_container_width=True)
    with right:
        target = following if following is not None else next(iter(PAGES))
        text = f"Next: {PAGES[target][0]} →" if following is not None else "Return to the beginning"
        st.button(text, key="journey_next", type="primary", on_click=navigate, args=(target,), use_container_width=True)
