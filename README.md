# Urban Company | AI Discovery Engine

**Consumer Growth Intelligence — Graduation Project**

An unofficial academic product management project. This project is not affiliated with or endorsed by Urban Company.

## Live Project

[Explore the V9 AI Discovery Engine](https://uc-discovery-engine-v9-test.streamlit.app/)

**Current release:** V9 dashboard with the V8 cloud AI engine, deployed on 3 December 2026. The application is public so mentors can open it without an invitation. The V9 source repository is private.

The dashboard includes eight research pages and an interactive AI chatbot. Visitors can explore the research and ask questions without installing any software or providing their own API keys.

## 1. Problem Statement

The goal of this project is to understand why customers book Urban Company again and why some customers choose not to return.

The business objective is to increase the percentage of customers who complete another service booking within 90 days of a qualifying completed booking.

The starting point is the first completed core-category booking in a month, excluding Quick-service housekeeping and InstaHelp. A repeat is a later qualifying completed booking in any category within 90 days, excluding redos, warranty visits and refunds.

I wanted to understand customer behaviour beyond complaints and ratings. This included customer needs, previous experiences, booking decisions, alternative service providers and unmet needs.

## 2. Research Questions

The dashboard covers the eight original assignment questions:

1. What do customers expect once a booking is complete?
2. How do they decide that a home service is needed, and when?
3. Who or what do they turn to when they need the same kind of service again, or a different one?
4. How do customers describe why they did or did not book again, in their own words?
5. What do they do outside the app: local providers, neighbours, family, WhatsApp groups?
6. What separates customers who return from customers who do not, in their own accounts?
7. How do these patterns differ by service category, city, household type and how the customer first found Urban Company?
8. What unmet needs emerge consistently across conversations?

I organised these into 12 supporting research questions, including a separate question about research bias and silent non-returners. Some questions remain partly answered because there is not enough evidence. Individual customer quotations are not published in the dashboard.

## 3. Research Data

The historical research dataset contains 3,505 records.

| **Source**                    | **Records** |
| ----------------------------- | ----------- |
| Google Play Store             | 2,400       |
| Apple App Store               | 984         |
| Review and complaint websites | 20          |
| Reddit                        | 24          |
| Social media                  | 33          |
| YouTube                       | 24          |
| Other online communities      | 20          |
| Total                         | 3,505       |

The 121 secondary observations are summaries of public conversations, not direct customer quotations.

An additional 27 investor-disclosure observations were kept separately as business context.

Independent verification of all original sources and source-use permissions has not been completed.

## 4. How the Discovery Engine Works

Instead of asking AI to summarise thousands of reviews, I built a process that identifies useful information from each review and groups similar findings together.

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

Information is marked unknown when the review does not provide enough evidence.

## 5. Research Results

| **Measure**                          | **Result** |
| ------------------------------------ | ---------- |
| Historical research records          | 3,505      |
| Records processed by AI              | 3,485      |
| Records after privacy exclusions     | 3,484      |
| Themes containing findings           | 224        |
| Individual points assigned to themes | 8,464      |
| Screened groups                      | 6,807      |
| Groups assigned to themes            | 6,713      |
| Screened group assignment coverage   | 98.62%     |
| Themes used for research synthesis   | 169        |
| Original assignment questions        | 8          |
| Supporting research questions        | 12         |
| Records held for privacy              | 21         |
| Records cleared for formal research use | 0       |
| Research findings                    | 29         |
| Hypotheses                           | 7          |
| Product opportunities                | 8          |

Assignment coverage shows how much information was grouped. It is not a measure of AI accuracy.

The records have different levels of evidence quality and eligibility. The figures should not be interpreted as unique customers or confirmed repeat booking behaviour.

## 6. Product Opportunities

The research identified the following opportunities for further investigation and testing.

| **Opportunity**                                 | **Proposed priority score** |
| ----------------------------------------------- | --------------------------- |
| Improve customer support and resolution         | 28/30                       |
| Increase pricing transparency and fairness      | 28/30                       |
| Improve booking reliability and availability    | 28/30                       |
| Improve service quality and professionalism     | 28/30                       |
| Enable preferred professional rebooking         | 24/30                       |
| Provide more flexible booking options           | 22/30                       |
| Test targeted retention offers                  | 22/30                       |
| Research silent non-returners and non-reviewers | Research priority           |

The scores are proposed planning judgments, not measured retention improvements. The four opportunities scoring 28/30 are tied. The scoring weights are retention relevance (40%), customer impact (20%), evidence breadth (20%) and feasibility (20%).

These are the historical research opportunities. Professional training and targeted retention offers fall outside the current customer-side product scope. The V9 dashboard keeps the original scores visible and separates revised customer-side ideas from them. Researching silent non-returners is a research priority, not a ranked product experiment.

I recommend testing these opportunities using controlled experiments and authorised customer booking data.

## 7. Dashboard Features

I redesigned the dashboard in V9 to make it easier to explore the research before deciding which product opportunities to test. It has eight pages:

| Page | What it shows |
| --- | --- |
| Overview | 3,505 records, 224 themes, 29 findings and eight assignment questions. A source chart and selected recurring customer concerns. |
| Research Questions | Select one of the eight original questions to see findings, supporting figures and evidence gaps. |
| Customer Patterns | Explore eight groups of recurring customer needs and behaviours. |
| Customer Journey | Six stages: need arises, explore options, choose provider, attempt booking, receive service and evaluate experience. |
| Growth Opportunities | Eight historical opportunities, supporting review counts, scores and proposed experiments. Scope restrictions are explained separately. |
| Supporting Evidence | Explore 37 referenced themes, their support counts and related findings. |
| Research Reliability | Review the AI extraction tests, fictional benchmark, assignment coverage and privacy exclusions. |
| Research Gaps & Next Steps | Understand what the research cannot answer and what should be checked next. |

The customer journey is a research-based illustration, not a verified sequence of individual bookings. The supporting evidence page uses grouped research information, not original customer reviews. Theme counts can overlap.

The dashboard does not include a separate KPI Discovery page. I kept the research separate from the later KPI tree and product decisions.

## 8. Discovery AI Chatbot

I added a chatbot because a product manager may not want to search through eight dashboard pages to find an answer.

The chatbot is available through a floating Discovery AI button on every page.

Visitors can:

- Ask questions about the research.
- Explore customer needs and repeat booking barriers.
- Understand the proposed product opportunities.
- Ask for supporting research references.
- Ask follow-up questions.
- Explore research gaps and limitations.

### How I Built the Chatbot

I initially experimented with Ollama and locally hosted AI models.

I created a reference library containing research findings, product opportunities, checked figures and research limitations.

The chatbot searches this library before answering. This approach is known as Retrieval-Augmented Generation (RAG).

Early tests showed that the local chatbot struggled with unfamiliar questions and missing information.

I then used OpenAI to improve question understanding.

The V9 dashboard continues to use the V8 cloud AI engine. It uses:

- OpenAI for question understanding and answer generation.
- Search across the curated research documents.
- A separate list of checked numerical facts.
- Local backup answers when live AI is unavailable.

The cloud knowledge base contains 20 qualitative research documents and nine checked numerical facts. In V9 I added suggested questions for the current page, access to all eight original questions, follow-up suggestions, a compact Send button and a Reset conversation button. Resetting the conversation does not reset the session budget controls.

The earlier private V7.6 engine uses a different retrieval implementation. This repository contains the deployed cloud dashboard, not the full private research workflow.

## 9. AI Evaluation and Human Review

I used AI to speed up research but did not accept every AI-generated answer without checking it.

### Customer Review Extraction

A provisional comparison used 20 Apple reviews with 16 fields per review, giving 320 checks.

| **Measure**                 | **Reported result** |
| --------------------------- | ------------------- |
| Overall presence agreement  | 95.31%              |
| Precision                   | 68.42%              |
| Recall                      | 89.66%              |
| F1 score                    | 77.61%              |
| Correctly identified points | 26                  |
| Missed points               | 3                   |
| Extra unsupported points    | 12                  |
| Correctly unknown fields    | 279                 |

The high agreement is partly due to the large number of fields with no information.

The reference answers were AI-assisted and were not independently approved by a human. The full prediction-level comparison has not been recovered.

A separate fictional benchmark reported 97 out of 100 selected checks passed.

These results are not independently verified real-world accuracy scores.

The final manual Golden Set comparison remains pending.

### Chatbot Evaluation

| **V8 Cloud Test**            | **Result** |
| ---------------------------- | ---------- |
| Retrieval checks             | 8/8        |
| Controlled question routing  | 7/7        |
| Checked numerical facts      | 9/9        |
| Privacy screening checks     | 6/6        |
| Live development tests       | 6/6        |
| OpenAI synthesis tests       | 4/4        |
| Local functionality checks   | 6/6        |
| Dashboard integration checks | 5/5        |
| Final deployed chatbot test  | Passed     |

These are targeted development tests, not an independent measure of overall chatbot accuracy.

### V9 Dashboard and Chatbot Tests

| Check | Result |
| --- | ---: |
| File and data integrity | 21/21 |
| Simulated dashboard rendering | 75/75 |
| Evidence routing | 8/8 |
| Offline backup answer routing | 8/8 |
| Privacy and budget safeguards (simulated) | 12/12 |
| Browser integration | 9/9 |
| Local regression checks after configuration fix | 4/4 |
| Total functional checks passed after corrections | 137/137 |

I also tested three questions on the deployed V9 chatbot. It explained post-service expectations, refused to invent a 90-day retention percentage and explained why the research could not establish differences across service categories, cities, household types and acquisition channels. All three passed the targeted checks.

These are development and browser checks, including simulated tests, not 137 independently reviewed AI answers. The three live answers do not establish accuracy for every possible question.

### Examples of AI Mistakes

During development, I identified several issues:

- AI presented its own summary as a customer quotation.
- AI suggested findings without supporting evidence.
- AI assumed that a satisfied customer would book again.
- The chatbot struggled to admit when information was missing.
- The chatbot returned an incomplete list of product opportunities.

I corrected or rejected unsupported findings, improved the instructions, adjusted the chatbot and repeated relevant tests.

## 10. Reusable Research Workflow

I wanted the Discovery Engine to work with new customer feedback, not just the original dataset.

I tested it using 50 additional Apple reviews.

The recorded test processed 49 reviews and set aside one repeated-text review.

Uploading the same file again added no new records and made no additional AI requests.

The combined registry reached 3,554 records.

However, the main research remains based on the original 3,505 records because the new AI labels still need review.

The private extraction and incremental processing workflow is not executable from this deployment repository. Uploading new reviews is part of my separate research workflow, not a feature of the public dashboard.

## 11. Privacy and Cost Controls

The public application does not contain raw customer reviews, customer identities or private research files.

The chatbot asks visitors not to submit personal information or private records.

The application uses:

- Server-side credentials stored in Streamlit Secrets.
- Upstash Redis for persistent AI budget reservations.
- A limit of 20 questions per visitor session.
- A minimum five-second interval between questions.
- Local research backup answers when live AI is unavailable.

An additional cloud API allocation of USD 5 was authorised, split between development and public usage.

The development pool is $0.50 and the public pool is $4.50. V8 and V9 share the same persistent ledger. I did not reset it when upgrading. On 3 December 2026, the read-only ledger check showed $0.082536 remaining for development and $3.804859 remaining for public use. These are balances at the time of checking, not live balances.

Budget reservations are conservative estimates, not actual provider billing figures. The individual cost of the three V9 tests was not isolated.

These controls reduce cost and privacy risks but cannot guarantee complete protection. Session limits can be reset by starting a new session.

## 12. Technology Used

| **Tool**      | **Purpose**                           |
| ------------- | ------------------------------------- |
| n8n           | Research workflow                     |
| Python        | Data processing and application logic |
| GPT-4.1       | Research extraction and synthesis     |
| Ollama        | Early local chatbot experiments       |
| OpenAI        | Final cloud chatbot                   |
| Streamlit     | Interactive research dashboard        |
| Plotly        | Data visualisation                    |
| Upstash Redis | Persistent budget controls            |
| GitHub        | Version control and deployment        |

ChatGPT was used throughout the project to help with planning, code development, debugging, testing and documentation.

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

This project is a discovery and decision-support tool. It is not a measurement of Urban Company's actual retention rate.

## 14. Run Locally

After obtaining access to the private V9 repository, install the dashboard dependencies:

```
python -m pip install -r requirements.txt
```

Start the application:

```
python -m streamlit run app.py
```

The default mode displays the research dashboard without live AI synthesis.

Live cloud functionality in V9 requires a valid OpenAI API key, Upstash Redis configuration and an authorised budget ledger.

## 15. Cloud Deployment

The application is deployed through Streamlit Community Cloud.

The cloud configuration uses the following server-side environment variables:

- UC_DISCOVERY_AI_MODE
- UC_CLOUD_BUDGET_POOL
- OPENAI_API_KEY
- UPSTASH_REDIS_REST_URL
- UPSTASH_REDIS_REST_TOKEN

Actual credentials are not included in this repository.

The public application uses cloud_v8 mode and the public budget pool.

The original V8 release was published on 30 November 2026 in commit `49d92bf`. I deployed V9 separately and kept V8 unchanged.

The V9 repository is private, but the Streamlit application is public for mentor evaluation. The dashboard version is V9; the required AI mode is still `cloud_v8`, not `cloud_v9`.

During deployment, the chatbot initially stayed in demonstration mode. I added explicit Streamlit Secrets initialization, ran four local regression checks, and successfully tested three live answers after correcting the cloud mode configuration.

The last validated application-code commits were `b9e586f` locally and `470a568` in the private deployment repository. The final source backup is `UC_V9_Final_Validated_Release.zip` (28 files), created from the local application commit. It does not include actual Streamlit secrets or the private extraction workflow.

### Repository structure

| Path | Purpose |
| --- | --- |
| `app.py` | Main Streamlit application and navigation |
| `research_pages/` | Dashboard pages, charts and chatbot interface |
| `cloud_engine/` | Question planning, research retrieval, answers and budget controls |
| `data/aggregate_snapshot.json` | Grouped research results |
| `data/cloud_knowledge_v8.json` | Chatbot research documents and numerical facts |
| `requirements.txt` | Application dependencies |
| `.streamlit/config.toml` | Streamlit application settings |

For cloud deployment, configure the five named fields in Streamlit Secrets as top-level TOML entries. Set `UC_DISCOVERY_AI_MODE` to `cloud_v8` and `UC_CLOUD_BUDGET_POOL` to `public`. Use valid existing credentials and an authorised ledger. Do not reset the ledger or commit credentials.

## 16. Project Links

**Live Discovery Engine**

[https://uc-discovery-engine-v9-test.streamlit.app/](https://uc-discovery-engine-v9-test.streamlit.app/)

**V9 GitHub Repository (private; access required)**

[https://github.com/avdheshgupta15/urban-company-discovery-engine/tree/mentor-resources](https://github.com/avdheshgupta15/urban-company-discovery-engine/tree/mentor-resources)

**Earlier V8 Dashboard**

[https://uc-discovery-engine-nextleap.streamlit.app/](https://uc-discovery-engine-nextleap.streamlit.app/)

**Golden Set**

[https://docs.google.com/spreadsheets/d/1F9P8biS-vxjvXRqkj5-RHsuL9WL0TvmQ/edit](https://docs.google.com/spreadsheets/d/1F9P8biS-vxjvXRqkj5-RHsuL9WL0TvmQ/edit)


## Mentor Resources

I created this branch to help mentors understand how I built
the Discovery Engine and explore the research workflow.

| Resource | What it contains |
|---|---|
| [n8n Workflows](mentor_resources/01_n8n_workflows/) | 10 research workflow exports |
| [Python Scripts](mentor_resources/02_processing_scripts/) | Data processing and research scripts |
| [Sample Data](mentor_resources/03_sample_data/) | Upload template and fictional feedback |
| [Extraction Schema and Prompts](mentor_resources/04_extraction_schema_and_prompts/) | The 16 customer behaviour fields and AI instructions |
| [Evaluation](mentor_resources/05_evaluation/) | Recorded AI evaluation results |
| [Documentation](mentor_resources/06_documentation/) | Research workflow instructions |
| [Offline Demo](mentor_resources/07_offline_demo/) | A small demonstration using sample data |

The sample data is fictional and is provided for demonstration.
Original customer reviews and private credentials are not included.

The latest dashboard is V9, while the online chatbot continues
to use the V8 cloud AI engine.

The offline demo demonstrates the research process. It is not
the full live AI-powered research pipeline.

## Final Note

This project demonstrates how AI can help a product manager analyse customer feedback, identify patterns, explore unmet needs and develop product opportunities.

The objective is not to replace human judgment. It is to make customer research faster, more structured and easier to explore while recognising its limitations.