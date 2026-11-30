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
