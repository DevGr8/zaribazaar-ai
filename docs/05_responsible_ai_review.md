# Deliverable 6: Responsible AI Review & Go / No-Go Recommendation

## 1. Five-Pillar Audit

| Pillar | Risk Identified | Control Implemented in ZariBazaar AI | Residual Risk & Status |
| :--- | :--- | :--- | :--- |
| **Privacy** | Customer names, spaced/unspaced mobile numbers, emails, and `ZB-xxxx` order IDs could leak into external LLM APIs. | **Stage 1 Deterministic PII Gate** (`anonymise_review` in `backend/pipeline.py`) strips names (including honorifics like `"Rahul bhai"`), spaced/unspaced phones (`98765 43210`), emails, and order IDs *before* any LLM call (`22/110` synthetic PII rows caught, `Gate 1 passed = true`), and `.env` secrets are ignored via `.gitignore`. | **Low** — uncommon standalone nicknames without honorifics could slip past regex without NER. |
| **Bias** | Classifier might misclassify Hinglish code-mixed phrasing more often than pure English, or unfairly over-blame specific artisan collectives. | Bilingual Hinglish examples (`toot kar aaya`, `kapda`, `rang nikal gaya`) embedded in Prompt 2; positive-sentiment guard prevents positive Hinglish praise (`ekdum royal`, `awesome`) from being flagged as complaints; per-artisan counts normalized by total review volume. | **Low–Medium** — regional dialects outside Hindi-English should be monitored. |
| **Copyright & Data Use** | Training/prompting on proprietary or unconsented customer records violates privacy/copyright norms. | Zero real customer data used. All `110` reviews are synthetic (`scripts/generate_dataset.py`, Page 3 compliant). | **None** |
| **Transparency** | Staff or management might blindly trust AI counts or assume replies are human-written. | Dashboard & Excel export store raw Stage 1 & Stage 2 JSON, verbatim `evidence_quote`, explicit `confidence` score (`0–100%`), and AI-use disclosure in the report and UI. | **Low** |
| **Human Oversight** | Auto-categorizing vague reviews or auto-sending unauthorized refund promises harms customer trust. | **Human-in-the-Loop** chosen over Human-on-the-Loop or Human-out-of-the-Loop for all items with `confidence < 70%` (`12/110` flagged) and all severe reply drafts (`Product Damage`, `Wrong Item`, `Unclear Complaint`), backed by **RBAC separation of duties** (only `QA Reviewer` / `Operations Lead` can approve/override QA items & replies; only `AI Solutions Engineer` can modify Prompt Lab). | **Low** — human sign-off and role separation prevent policy breaches. |

---

## 2. Oversight Level Justification: Why Human-in-the-Loop?

- **Human-out-of-the-loop (Rejected):** Too risky—vague Hinglish reviews (*"Theek hi tha, expected something else"*) would silently distort artisan quality rankings, and AI could promise unapproved cash refunds.
- **Human-on-the-loop (Partial):** Acceptable only for low-risk `Positive Feedback` acknowledgements.
- **Human-in-the-Loop (Selected):** A human reviewer actively verifies `<70%` confidence classifications in the **Human Review** tab and approves sensitive replies in the **Reply Studio** before export/send.

---

## 3. Final Verdict: **CONDITIONAL GO**

- **GO** for internal Jaipur operations pilot (batch triage, PII redaction, formula-verified `COUNTIF` analytics, and **draft** reply preparation) **with three mandatory gates active**:
  1. Stage 1 PII Gate enabled before every LLM call.
  2. Confidence threshold `< 70%` routed to the Human Review queue.
  3. Stage 3 Excel `=COUNTIF` / `=COUNTIFS` reconciliation (`0` mismatches) before sharing reports.
- **NO-GO** for fully autonomous, unreviewed customer reply dispatch or plugging in un-anonymised production customer logs.
