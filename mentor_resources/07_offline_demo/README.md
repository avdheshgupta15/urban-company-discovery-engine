# Fictional offline demonstration

Run `python test_demo.py` using Python 3.9 or later. No third-party dependencies, API keys or n8n required. Do not run with Python optimization enabled (the test uses assertions).

This is a newly adapted copy of the recovered V5.2 master engine, not the original historical test. It creates five fictional baseline records and a fictional theme in temporary storage. One additional fictional review is processed using mocked AI responses. Live API calls and the HTTP service have been disabled, the accepted source is synthetic_demo, and baseline totals are calculated dynamically. The original extraction prompt is retained. The test checks core integration logic, not live AI, spaCy privacy screening, n8n integration, or semantic accuracy. The original production scripts and historical workflows elsewhere in the package require authorised baseline data and separate setup; they are not standalone. Nothing here measures real retention.
