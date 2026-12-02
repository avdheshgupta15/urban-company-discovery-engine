PROJECT_QUESTIONS = [

    "What do customers expect after service?",

    "What triggers a service need?",

    "When do customers need a service?",

    "What do customers do next time?",

    "Why do customers return?",

    "Why don't customers return?",

    "What off-app alternatives do customers use?",

    "How do returners and non-returners differ?",

    "How does behaviour vary by category and city?",

    "How does behaviour vary by household and acquisition channel?",

    "What unmet needs keep emerging?",

    "How does negative-review bias affect findings?",

    "What do we know about silent non-returners?"
]


PAGE_PROMPTS = {

    "Overview": [

        "What is our research objective?",

        "How large is our dataset?",

        "What are our key findings?"
    ],

    "Behavioral Insights": PROJECT_QUESTIONS[:7],

    "Emerging Themes": [

        "What unmet needs keep emerging?",

        "What are the strongest emerging themes?",

        "Explain theme assignment coverage."
    ],

    "Customer Segmentation": PROJECT_QUESTIONS[7:10],

    "Opportunity Prioritization": [

        "Which opportunities should we prioritize?",

        "Why are these opportunities prioritized?",

        "What experiments should we run?",

        "How should we measure experiment success?"
    ],

    "Evidence Explorer": [

        "What evidence supports our findings?",

        "How reliable is our evidence?"
    ],

    "AI Evaluation": [

        "How accurate is our AI engine?",

        "How were AI outputs evaluated?",

        "Where does the AI engine struggle?"
    ],

    "Research Gaps & Biases": [

        "How does negative-review bias affect findings?",

        "What do we know about silent non-returners?",

        "Can we verify 90-day retention?",

        "What additional research is needed?"
    ]
}


FOLLOW_UPS = {

    "Overview": [

        "What are our key findings?",

        "Which opportunities should we prioritize?"
    ],

    "Behavioral Insights": [

        "What unmet needs keep emerging?",

        "What off-app alternatives do customers use?"
    ],

    "Emerging Themes": [

        "Why don't customers return?",

        "Which opportunities should we prioritize?"
    ],

    "Customer Segmentation": [

        "What do we know about silent non-returners?",

        "What additional research is needed?"
    ],

    "Opportunity Prioritization": [

        "What experiments should we run?",

        "How should we measure experiment success?"
    ],

    "Evidence Explorer": [

        "How reliable is our evidence?",

        "What additional research is needed?"
    ],

    "AI Evaluation": [

        "Where does the AI engine struggle?",

        "Explain theme assignment coverage."
    ],

    "Research Gaps & Biases": [

        "What additional research is needed?",

        "Which opportunities should we prioritize?"
    ]
}


# Friendly display labels; submit original questions to preserve routing.
FRIENDLY_QUESTIONS = {
    "What do customers expect after service?": "What do customers want after a service?",
    "What triggers a service need?": "What makes someone need a service?",
    "When do customers need a service?": "When might someone need another service?",
    "What do customers do next time?": "What do customers choose next time?",
    "Why do customers return?": "Why do customers book again?",
    "Why don't customers return?": "Why might customers not book again?",
    "What off-app alternatives do customers use?": "Where else do customers look for help?",
    "How do returners and non-returners differ?": "What differences do we see in reported repeat behaviour?",
    "How does behaviour vary by category and city?": "Do choices differ by service or city?",
    "How does behaviour vary by household and acquisition channel?": "Do choices differ by household or how people found Urban Company?",
    "What unmet needs keep emerging?": "What do customers need but struggle to get?",
    "How does negative-review bias affect findings?": "Could unhappy reviewers give us only part of the story?",
    "What do we know about silent non-returners?": "What about customers who leave without posting feedback?",
    "What is our research objective?": "What are we trying to learn?",
    "How large is our dataset?": "How much feedback did we collect?",
    "What are our key findings?": "What did we learn?",
    "What are the strongest emerging themes?": "Which topics come up repeatedly?",
    "Explain theme assignment coverage.": "How much feedback could we group into topics?",
    "Which opportunities should we prioritize?": "What should we investigate first?",
    "Why are these opportunities prioritized?": "Why are these ideas worth investigating?",
    "What experiments should we run?": "How could we test these ideas?",
    "How should we measure experiment success?": "How would we know if an idea works?",
    "What evidence supports our findings?": "Where did these findings come from?",
    "How reliable is our evidence?": "How much can we trust the evidence?",
    "How accurate is our AI engine?": "How well did the AI perform in tests?",
    "How were AI outputs evaluated?": "How did we check the AI's work?",
    "Where does the AI engine struggle?": "What does the AI still struggle with?",
    "Can we verify 90-day retention?": "Do we know how many customers book again within 90 days?",
    "What additional research is needed?": "What should we learn next?",
}

def friendly_question(question):
    return FRIENDLY_QUESTIONS.get(question, question)


# V9 research-led dashboard questions.
PROJECT_QUESTIONS = [
    "What do customers expect once a booking is complete?",
    "How do they decide that a home service is needed, and when?",
    "Who or what do they turn to when they need the same kind of service again, or a different one?",
    "How do customers describe why they did or did not book again, in their own words?",
    "What do they do outside the app: local providers, neighbours, family, WhatsApp groups?",
    "What separates customers who return from customers who do not, in their own accounts?",
    "How do these patterns differ by service category, city, household type and how the customer first found Urban Company?",
    "What unmet needs emerge consistently across conversations?"
]

PAGE_PROMPTS.update({
    "Behavioral Insights": PROJECT_QUESTIONS,
    "Emerging Themes": [
        "Why do customers return?",
        "Why don't customers return?",
        "What unmet needs keep emerging?",
        "What triggers a service need?"
    ],
    "Customer Segmentation": [
        "What triggers a service need?",
        "What off-app alternatives do customers use?",
        "Why do customers return?",
        "What do customers expect after service?"
    ]
})

FOLLOW_UPS["Customer Segmentation"] = [
    "What do customers do next time?",
    "Why don't customers return?",
    "What additional research is needed?"
]
