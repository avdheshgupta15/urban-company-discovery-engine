# Urban Company | AI Discovery Engine

**Consumer Growth Intelligence — Graduation Project**

An unofficial academic product management project.
This project is not affiliated with or endorsed by Urban Company.

## Live Project

[Explore the AI Discovery Engine](https://uc-discovery-engine-nextleap.streamlit.app)

The dashboard includes eight research pages and an interactive
AI chatbot. Visitors can explore the research and ask questions
without installing any software or providing their own API keys.

## 1. Problem Statement

The goal of this project is to understand why customers book
Urban Company again and why some customers choose not to return.

The business objective is to increase the percentage of customers
who complete another service booking within 90 days of a
qualifying completed booking.

I wanted to understand customer behaviour beyond complaints
and ratings. This included customer needs, previous experiences,
booking decisions, alternative service providers and unmet needs.

## 2. Research Questions

The Discovery Engine explores:

- Customer expectations after a service is completed.
- What triggers the need for another home service.
- When customers decide to book a service.
- Which services customers may need next.
- Reasons customers choose to book again.
- Reasons customers choose not to return.
- Alternatives such as local service providers.
- Differences between reported repeat and non-repeat intentions.
- Differences across service categories and cities.
- Differences across household types and acquisition channels.
- Common unmet customer needs.
- Research bias and customers who silently stop booking.

Some questions remain partly answered because the available
research does not contain enough evidence.

## 3. Research Data

The historical research dataset contains 3,505 records.

| Source | Records |
|---|---:|
| Google Play Store | 2,400 |
| Apple App Store | 984 |
| Review and complaint websites | 20 |
| Reddit | 24 |
| Social media | 33 |
| YouTube | 24 |
| Other online communities | 20 |
| Total | 3,505 |

The 121 secondary observations are summaries of public
conversations, not direct customer quotations.

An additional 27 investor-disclosure observations were kept
separately as business context.

Independent verification of all original sources and source-use
permissions has not been completed.

## 4. How the Discovery Engine Works

Instead of asking AI to summarise thousands of reviews,
I built a process that identifies useful information from
each review and groups similar findings together.

The process includes:

1. Upload customer feedback through CSV or JSON files.
2. Check the files for errors, repeated text and privacy concerns.
3. Use AI to identify customer behaviour information.
4. Group similar points into common themes.
5. Use the themes to answer the research questions.
6. Identify product opportunities and ideas to test.
7. Display the results through an interactive dashboard.

The original research workflow uses n8n, Python and GPT-4.1.

### Customer Behaviour Fields

The engine looks for 16 types of information:

- Repeat status
- Previous service
- Previous experience
- Post-service expectations
- Need trigger
- Need timing
- Next service
- Alternative provider
- Repeat reason
- Repeat barrier
- Off-app behaviour
- Household type
- Acquisition channel
- Unmet need
- Provider preference
- Advocacy

Information is marked unknown when the review does not
provide enough evidence.

## 5. Research Results

| Measure | Result |
|---|---:|
| Historical research records | 3,505 |
| Records processed by AI | 3,485 |
| Records after privacy exclusions | 3,484 |
| Themes containing findings | 224 |
| Individual points assigned to themes | 8,464 |
| Screened groups | 6,807 |
| Groups assigned to themes | 6,713 |
| Screened group assignment coverage | 98.62% |
| Themes used for research synthesis | 169 |
| Research questions | 12 |
| Research findings | 29 |
| Hypotheses | 7 |
| Product opportunities | 8 |

Assignment coverage shows how much information was grouped.
It is not a measure of AI accuracy.

The records have different levels of evidence quality and
eligibility. The figures should not be interpreted as
unique customers or confirmed repeat booking behaviour.

## 6. Product Opportunities

The research identified the following opportunities for
further investigation and testing.

| Opportunity | Proposed priority score |
|---|---:|
| Improve customer support and resolution | 28/30 |
| Increase pricing transparency and fairness | 28/30 |
| Improve booking reliability and availability | 28/30 |
| Improve service quality and professionalism | 28/30 |
| Enable preferred professional rebooking | 24/30 |
| Provide more flexible booking options | 22/30 |
| Test targeted retention offers | 22/30 |
| Research silent non-returners and non-reviewers | Research priority |

The scores are proposed planning judgments, not measured
retention improvements.

I recommend testing these opportunities using controlled
experiments and authorised customer booking data.

## 7. Dashboard Features

The dashboard contains eight research pages:

1. Overview
2. Behavioral Insights
3. Emerging Themes
4. Customer Segmentation
5. Opportunity Prioritization
6. Evidence Explorer
7. AI Evaluation
8. Research Gaps and Biases

The Evidence Explorer uses grouped research information.
It does not publish original customer reviews.
Fictional illustrations are clearly identified.

## 8. Discovery AI Chatbot

I added a chatbot because a product manager may not want
to search through eight dashboard pages to find an answer.

The chatbot is available through a floating Discovery AI
button on every page.

Visitors can:

- Ask questions about the research.
- Explore customer needs and repeat booking barriers.
- Understand the proposed product opportunities.
- Ask for supporting research references.
- Ask follow-up questions.
- Explore research gaps and limitations.

### How I Built the Chatbot

I initially experimented with Ollama and locally hosted
AI models.

I created a reference library containing research findings,
product opportunities, checked figures and research limitations.

The chatbot searches this library before answering.
This approach is known as Retrieval-Augmented Generation (RAG).

Early tests showed that the local chatbot struggled with
unfamiliar questions and missing information.

I then used OpenAI to improve question understanding.

The final public version, V8 Cloud, uses:

- OpenAI for question understanding and answer generation.
- Search across the approved research documents.
- A separate list of checked numerical facts.
- Local backup answers when live AI is unavailable.

The public version contains 20 qualitative research
documents and nine checked numerical facts.

The private V7.6 engine uses a different retrieval
implementation and is not included in this public repository.

## 9. AI Evaluation and Human Review

I used AI to speed up research but did not accept every
AI-generated answer without checking it.

### Customer Review Extraction

A provisional comparison used 20 Apple reviews with
16 fields per review, giving 320 checks.

| Measure | Reported result |
|---|---:|
| Overall presence agreement | 95.31% |
| Precision | 68.42% |
| Recall | 89.66% |
| F1 score | 77.61% |
| Correctly identified points | 26 |
| Missed points | 3 |
| Extra unsupported points | 12 |
| Correctly unknown fields | 279 |

The high agreement is partly due to the large number
of fields with no information.

The reference answers were AI-assisted and were not
independently approved by a human. The full prediction-level
comparison has not been recovered.

A separate fictional benchmark reported 97 out of
100 selected checks passed.

These results are not independently verified real-world
accuracy scores.

The final manual Golden Set comparison remains pending.

### Chatbot Evaluation

| V8 Cloud Test | Result |
|---|---:|
| Retrieval checks | 8/8 |
| Controlled question routing | 7/7 |
| Checked numerical facts | 9/9 |
| Privacy screening checks | 6/6 |
| Live development tests | 6/6 |
| OpenAI synthesis tests | 4/4 |
| Local functionality checks | 6/6 |
| Dashboard integration checks | 5/5 |
| Final deployed chatbot test | Passed |

These are targeted development tests, not an independent
measure of overall chatbot accuracy.

### Examples of AI Mistakes

During development, I identified several issues:

- AI presented its own summary as a customer quotation.
- AI suggested findings without supporting evidence.
- AI assumed that a satisfied customer would book again.
- The chatbot struggled to admit when information was missing.
- The chatbot returned an incomplete list of product opportunities.

I corrected or rejected unsupported findings, improved the
instructions, adjusted the chatbot and repeated relevant tests.

## 10. Reusable Research Workflow

I wanted the Discovery Engine to work with new customer
feedback, not just the original dataset.

I tested it using 50 additional Apple reviews.

The recorded test processed 49 reviews and set aside
one repeated-text review.

Uploading the same file again added no new records
and made no additional AI requests.

The combined registry reached 3,554 records.

However, the main research remains based on the original
3,505 records because the new AI labels still need review.

The private extraction and incremental processing workflow
is not executable from this public dashboard repository.

## 11. Privacy and Cost Controls

The public application does not contain raw customer
reviews, customer identities or private research files.

The chatbot asks visitors not to submit personal
information or private records.

The application uses:

- Server-side credentials stored in Streamlit Secrets.
- Upstash Redis for persistent AI budget reservations.
- A limit of 20 questions per visitor session.
- A minimum five-second interval between questions.
- Local research backup answers when live AI is unavailable.

An additional cloud API allocation of USD 5 was authorised,
split between development and public usage.

Budget reservations are conservative estimates, not actual
provider billing figures.

These controls reduce cost and privacy risks but cannot
guarantee complete protection. Session limits can be reset
by starting a new session.

## 12. Technology Used

| Tool | Purpose |
|---|---|
| n8n | Research workflow |
| Python | Data processing and application logic |
| GPT-4.1 | Research extraction and synthesis |
| Ollama | Early local chatbot experiments |
| OpenAI | Final cloud chatbot |
| Streamlit | Interactive research dashboard |
| Plotly | Data visualisation |
| Upstash Redis | Persistent budget controls |
| GitHub | Version control and deployment |

ChatGPT was used throughout the project to help with planning,
code development, debugging, testing and documentation.

## 13. Research Limitations

- Public feedback may overrepresent negative experiences.
- Silent non-returners are not directly represented.
- Customer reviews are not unique customer booking histories.
- Positive feedback does not establish repeat intention.
- Repeat intention does not establish an actual repeat booking.
- City, household and acquisition-channel comparisons are limited.
- Original source permissions remain independently unverified.
- AI interpretations can contain errors.
- Actual 90-day customer retention has not been measured.
- Proposed product opportunities require further testing.

This project is a discovery and decision-support tool.
It is not a measurement of Urban Company's actual retention rate.

## 14. Run Locally

Install the public dashboard dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the application:

```bash
python -m streamlit run app.py
```

The default mode displays the research dashboard without
live AI synthesis.

Live V8 Cloud functionality requires a valid OpenAI API key,
Upstash Redis configuration and an authorised budget ledger.

## 15. Cloud Deployment

The application is deployed through Streamlit Community Cloud.

The cloud configuration uses the following server-side
environment variables:

- UC_DISCOVERY_AI_MODE
- UC_CLOUD_BUDGET_POOL
- OPENAI_API_KEY
- UPSTASH_REDIS_REST_URL
- UPSTASH_REDIS_REST_TOKEN

Actual credentials are not included in this repository.

The public application uses cloud_v8 mode and the public
budget pool.

The original V8 release was published on 30 November 2026
in commit 49d92bf.

## 16. Project Links

**Live Discovery Engine**

https://uc-discovery-engine-nextleap.streamlit.app

**GitHub Repository**

https://github.com/avdheshgupta15/urban-company-discovery-engine

**Golden Set**

https://docs.google.com/spreadsheets/d/1F9P8biS-vxjvXRqkj5-RHsuL9WL0TvmQ/edit

## Final Note

This project demonstrates how AI can help a product manager
analyse customer feedback, identify patterns, explore unmet
needs and develop product opportunities.

The objective is not to replace human judgment.
It is to make customer research faster, more structured
and easier to explore while recognising its limitations.

