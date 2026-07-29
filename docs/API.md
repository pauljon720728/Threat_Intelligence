# API Documentation

The backend is built using FastAPI, which automatically generates a rich, interactive Swagger UI documentation for all endpoints.

## Accessing the Documentation
When running the server in `development` mode, you can view the fully interactive API specs at:
`http://localhost:8000/docs`

*Note: In `production` mode, `/docs` is explicitly disabled in `main.py` to prevent unauthorized exploration of the API surface.*

## Core AI Endpoints
- `POST /ai/analyze`: Run sentiment and severity analysis on raw text.
- `POST /nlp/extract`: Run Regex and NER to extract structured cyber entities from text.
- `POST /ai/summarize`: Run Flan-T5 generative AI to extract Key Findings and Executive summaries.
- `POST /ai/recommend`: Generate context-aware mitigation and firewall strategies.
- `POST /ai/explain`: Run mathematical token attribution (XAI) to generate an HTML heatmap of why a prediction was made.

All core AI endpoints support an `/article/{id}` variant, allowing you to pass a database ID instead of raw text, offloading the data-fetching entirely to the backend.
