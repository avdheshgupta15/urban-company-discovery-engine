# Urban Company AI Discovery Engine
## Mentor Resource Package

Unofficial academic graduation project.

## Project Objective

Identify customer behaviour, unmet needs and product
opportunities that may influence repeat service bookings
within 90 days.

This project does not measure actual 90-day retention.

## Resource Structure

| Folder | Purpose |
|---|---|
| 01_n8n_workflows | Historical research workflow exports |
| 02_processing_scripts | Original Python processing logic |
| 03_sample_data | Fictional feedback and upload template |
| 04_extraction_schema_and_prompts | AI extraction instructions |
| 05_evaluation | Historical evaluation summaries |
| 06_documentation | Setup and methodology |
| 07_offline_demo | Tested standalone demonstration |

## Quick Start: Free Offline Demonstration

Open Terminal in this resource package and run:

```bash
cd 07_offline_demo
python3 test_demo.py
```

The demonstration uses five fictional baseline records
and mocked AI responses.

No OpenAI credentials, private research datasets
or live API requests are required.

The test covers duplicate detection, conflict detection,
privacy screening, preview, mocked extraction,
theme assignment, research synthesis,
incremental saving and duplicate reupload prevention.

## Original Research Workflows

The historical n8n workflows and Python scripts are
included for learning and adaptation.

They are not a fully standalone reproduction of the
original 3,505-record research pipeline.

They require appropriate input datasets, intermediate
research files, configuration and API credentials.

Do not execute them against private customer data
without obtaining appropriate permissions.

## Live Workflow Configuration

1. Install and configure n8n.
2. Import the relevant workflow JSON.
3. Replace REPLACE_WITH_N8N_DATA_DIRECTORY with
   your own permitted research data directory.
4. Configure your own OpenAI credentials.
5. Check input files and workflow dependencies.
6. Review privacy and source-use permissions.
7. Set an appropriate API budget before execution.

Python scripts that use spaCy require the library
and the en_core_web_sm language model.

The original scripts use the .n8n-files directory.
Review their configuration before execution.

## AI Evaluation

See 05_evaluation for historical development results
and limitations.

The offline demonstration verifies selected processing
behaviours with mocked responses.

It does not establish live AI accuracy or independently
validate historical research findings.

## Privacy and Data Governance

Original customer reviews, private research registries,
customer fingerprints, raw evaluation records,
API keys and private processing caches are excluded
from the intended public package.

Fictional sample feedback is clearly labelled.

Source-use permissions and independent semantic
validation remain incomplete.

## Public Dashboard

https://uc-discovery-engine-nextleap.streamlit.app

## Dashboard Source Code

https://github.com/avdheshgupta15/urban-company-discovery-engine

The deployed dashboard and chatbot are separate
from this offline research demonstration.
