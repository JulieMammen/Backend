# Emergency Care Navigation API

A minimal FastAPI backend that provides non-diagnostic emergency navigation content, payer prioritization, and privacy-first insurance eligibility checklists. It is designed for U.S. emergency scenarios and keeps flows anonymous by default.

## Endpoints
- `GET /health` – Health check.
- `GET /emergency/resources` – Crisis lines, disclaimer, and pre-arrival checklist.
- `GET /payers/prioritized` – Ordered list of payers to support first for eligibility/network integrations.
- `POST /insurance/eligibility-check` – Generates guidance based on insurance card details or uninsured status (no live eligibility lookup).
- `GET /facilities/search?location=City` – Returns consent-aware notes and crisis resources for a location query (no live directory lookup).

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open the interactive docs at http://localhost:8000/docs.

## Safety and privacy
- The API provides educational guidance only; it does not diagnose, treat, or verify eligibility or network status.
- Keep flows anonymous when possible and avoid persisting PHI/PII. Encrypt traffic (TLS) and purge transient identifiers.
