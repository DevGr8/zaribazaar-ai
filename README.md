# ZariBazaar AI – Customer Review Insight & Reply Assistant

**Case Study 63 (Variant C):** Jaipur handicraft marketplace (~1,200 reviews/month), Hindi + English (Hinglish) reviews, confidence-scored classification with human-in-the-loop review, and per-artisan-group top quality complaint ranking.

## Project Structure

- `docs/` – Problem Canvas & Workflow Map, Prompt Library, Phase 5 Validation Evidence, Tool Comparison & Productivity (with NotebookLM screenshot `notebooklm_30_row_evidence.png`), Responsible AI Review, Rubric & Reflection, 2-page PDF Report (`ZariBazaar_Case_Study_63_Report.pdf`), and 9-page Documentation PDF (`ZariBazaar_Case_Study_63_Documentation.pdf`)
- `data/` – 110 synthetic Hinglish reviews (`zaribazaar_synthetic_reviews.csv`), 25-row upload check CSV (`zaribazaar_upload_check_25.csv`), 30-row tool comparison CSV (`tool_comparison_30_reviews.csv`), and Phase 5 validation JSON (`phase5_validation_results.json`)
- `backend/` – FastAPI server (4-stage pipeline, Demo Mode + Inception Labs / Gemini / OpenAI / Groq API support, `X-User-Role` RBAC enforcement, `.xlsx` export with live `=COUNTIF` and `=COUNTIFS` formulas)
- `frontend/` – React (Vite + Tailwind + Recharts) editorial UI featuring the Landing Showcase (with Hawa Mahal emblem), Role-Based Staff Sign-In (`Operations Lead`, `QA Reviewer`, `AI Solutions Engineer`), 7-tab Workspace (`Overview`, `Reviews` with Drag-and-Drop + Manual Entry + Pagination, `AI Analysis`, `Human Review`, `Artisan Insights`, `Reply Studio`, `Validation`), and live `Prompt Lab`

## Quick Start

### 1. Start the Backend (Python + FastAPI)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. Start the Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Configuring Your LLM API Key
By default `.env.example` uses `LLM_PROVIDER=demo` (runs a local rule engine with zero API key needed). To use a live LLM API, copy `.env.example` to `.env` (never commit `.env` to Git):

- **Inception Labs (`mercury-3`):**
  ```env
  LLM_PROVIDER=inception
  LLM_BASE_URL=https://api.inceptionlabs.ai/v1
  LLM_MODEL=mercury-3
  LLM_API_KEY=your_key_here
  ```
- **Google Gemini:** set `LLM_PROVIDER=gemini`, `LLM_MODEL=gemini-2.5-flash`, and `LLM_API_KEY=your_key_here`.
- **OpenAI / Groq:** set `LLM_PROVIDER=openai` (or `groq`), `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_API_KEY`.

Restart the backend (`uvicorn main:app --reload --port 8000`) after updating `.env`.
