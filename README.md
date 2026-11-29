# Urban Company | AI Discovery Engine

Unofficial academic graduation project, not affiliated with or endorsed by Urban Company.

This is a standalone, aggregate-only snapshot of an exploratory n8n + GPT-4.1 discovery-engine prototype. The historical pilot processed 87 of 3,505 collected records; 86 contribute to exploratory aggregates. It does not provide live extraction, raw reviews, individual record IDs, customer-level metadata, credentials or API calls. Source-use clearance for the underlying reviews remains unverified; this package does not grant permission to reuse those source records. Confirm that sharing the aggregate project summary is permitted by your institution before public release.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy on Streamlit Community Cloud

Upload the extracted package contents to the root of the repository (including the `.streamlit` directory), not the ZIP itself. Deploy `app.py` from the default branch at https://share.streamlit.io/. No secrets or environment variables are needed.

All eight pages use the bundled `data/aggregate_snapshot.json`. The evidence explorer displays aggregate citation coverage and clearly labeled fictional illustrations, not original customer text. Opportunity scores are proposed planning judgments. The synthetic benchmark and AI-assisted reference agreement are separate; neither is a verified real-world semantic accuracy estimate. Actual 90-day retention is not measured.
