# Deliverable 5 & Productivity: Tool Comparison & Before/After Measurement

## 1. General Chat / API Tools vs. Document-Grounded Tool (NotebookLM)

All tools were evaluated on the **identical 30-review cleaned benchmark** ([`data/tool_comparison_30_reviews.csv`](../data/tool_comparison_30_reviews.csv) / [`.txt`](../data/tool_comparison_30_reviews.txt), `REV-001`–`REV-030`, Stage 1 PII masked), plus an unseen 30-review stress test ([`data/unseen_evaluation_30.csv`](../data/unseen_evaluation_30.csv)).

> **Dataset Difficulty Note:** `REV-001–030` (`tool_comparison_30_reviews.csv`) is the **easy template-sampled set** drawn from clear generator patterns, whereas `UN-001–030` (`unseen_evaluation_30.csv`) is the **harder unseen test** containing multi-issue complaints (`UN-025`), wood-polish defects (`UN-016`), honorific/spaced PII, and ambiguous Hinglish items (`UN-026`–`UN-030`).

| Parameter | General Chat / API: Google Gemini (`gemini-3.5-flash-lite`) | Primary App API: Inception Labs (`mercury-3`) | Document-Grounded Tool: NotebookLM (Web UI) |
| :--- | :--- | :--- | :--- |
| **Accuracy — Easy Template Set (`REV-001–030`)** | **`30 / 30` Correct (100%)** | *(Evaluated on 55-row main set with `0` count mismatches; unseen accuracy below)* | **`30 / 30` Correct (100%)** (`REV-001`–`REV-030` + accurate per-artisan top complaints) |
| **Accuracy — Harder Unseen Set (`UN-001–030`)** | **`29 Correct, 1 Partly correct` (`96.7%` full / `100%` partial+)** | **`28 Correct, 1 Partly correct, 1 Wrong` (`93.3%` full)** | *(Not run on `UN-001–030`; tested on `REV-001–030`)* |
| **Output Grounding & Citations** | Emits strict typed JSON (`results[]`) with confidence scores | Emits strict typed JSON + `evidence_quote` + `confidence` | Emits Markdown table with **8 inline source citations** `[1]`–`[8]` linked to exact uploaded lines ([screenshot](notebooklm_30_row_evidence.png)) |
| **Context Window** | Single prompt handled all 30 rows at once cleanly | Per-review JSON prompts across 55- & 30-row parallel batches | Grounds directly over uploaded `.txt`/`.pdf`/Docs source |
| **Speed & Cost** | **`4.10 s`** (`REV-001–030`) / **`4.19 s`** (`UN-001–030`); free-tier API key | **`12.58 s`** (30 unseen rows); **`23.46 s`** (55 recount rows, 6 workers) | **~25–30 s** in browser UI (plus ~10s manual file upload/indexing); free web tier |
| **Privacy** | Stage 1 PII gate runs locally before API call (`x-goog-api-key` header) | Stage 1 PII gate runs locally before API call | Scoped to notebook source; still requires Stage 1 PII stripping before upload |
| **Integration** | REST API — directly integrates into FastAPI + `.xlsx` `COUNTIF` pipeline | REST API — directly powers FastAPI + React + `.xlsx` pipeline | No public REST API; requires manual `.txt` upload (`.csv` unsupported directly) and copy-paste |

### NotebookLM Live Evidence Screenshot
Saved in [`docs/notebooklm_30_row_evidence.png`](notebooklm_30_row_evidence.png) showing the live NotebookLM query, source count `(1)`, and cited classification table.

### Final Tool Selection Justification
- **Chosen for Working Software:** **REST LLM API (`inception:mercury-3` / `gemini-3.5-flash-lite`)** integrated with FastAPI + Pandas + Excel `COUNTIF` formulas. Both achieved `93.3%–96.7%` accuracy on the harder unseen set while outputting strict machine-parseable JSON in `4.1s–12.6s` per 30 reviews.
- **Role for NotebookLM:** Valuable as a **citation-backed audit & exploration workspace** (`30/30` on the easy set with inline `[1]`–`[8]` citations), but unsuitable for automated 1,200/month spreadsheet pipelines due to lack of a REST API and Markdown-only output.

---

## 2. Productivity Measurement (Before vs. After)

- **Manual Baseline (User Stopwatch — Categorization Only):** Reading and categorizing **20 reviews manually took `2.0 minutes` (`120 s`)** (`~6 s/review` for categorization alone, before tallying counts and writing full replies).
  - Extrapolated linearly to **30 reviews:** **`3.0 minutes` (`180 s`)**
  - Extrapolated linearly to **55 reviews:** **`5.5 minutes` (`330 s`)**
  - Extrapolated linearly to **110 reviews:** **`11.0 minutes` (`660 s`)**

| Metric | Manual Process (Before — Measured) | AI-Assisted Pipeline (After — Measured) | Measured Improvement |
| :--- | :--- | :--- | :--- |
| **30-Review Triage Time** | **180 s** (`3.0 min` extrapolated from 2-min/20-row stopwatch) | **`4.10 s`** (`gemini-3.5-flash-lite` batch) / **`12.58 s`** (`inception:mercury-3`) / **~28 s** (NotebookLM) | **93.0%–97.7% faster** (categorization only) |
| **55-Review Batch Time** | **330 s** (`5.5 min` extrapolated) | **`23.46 s`** (`inception:mercury-3`, 6 workers) | **92.9% faster** (`~14×` speedup, categorization only) |
| **PII Protection** | Human reader views raw customer names/phones | **22 / 110** PII rows automatically masked in Stage 1 (`Gate 1 passed = true`) | **100% pre-prompt redaction** |
| **Count Accuracy** | Manual tally prone to human slip | **0 mismatches** across 55 live reviews (`COUNTIF` / `COUNTIFS` verified) | **100% count parity** |
