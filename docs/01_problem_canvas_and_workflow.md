# Deliverable 1: Problem Canvas & 4-Stage Workflow Map

## 1. Problem Canvas (Variant C)

| Dimension | Details |
| :--- | :--- |
| **User** | ZariBazaar Customer Support Lead, Quality Assurance Analyst, and Marketplace Operations Manager (Jaipur). |
| **Input** | ~1,200 monthly customer reviews & support messages in mixed Hindi-English (Hinglish) via CSV/Excel, including artisan group/product metadata and raw text that may contain PII (names, phone numbers, order IDs). |
| **Output** | 1) Anonymised reviews, 2) JSON-structured complaint classification + artisan extraction + confidence score (`0–100%`), 3) Spreadsheet-verified counts (`COUNTIF`/`COUNTIFS`), 4) Ranked complaints **by artisan group**, 5) Policy-safe draft customer replies. |
| **Pain Points** | Manual reading delays detection of recurring artisan defects; support replies vary wildly in tone/promises; management lacks reliable counts to answer *"What are the top quality complaints for each artisan group?"* |
| **Success Measures** | >=70% reduction in review triage time; 100% PII stripped before LLM prompting; 0% mismatch between AI counts and spreadsheet `COUNTIF` counts; >=85% audit accuracy across 30+ test cases; all low-confidence (`<70%`) items routed to a human. |
| **Risks** | PII leakage into external LLMs; LLM hallucinating causes not present in the review; wrong complaint counts due to LLM arithmetic errors; unfair bias against specific artisan groups or Hinglish phrasing; over-promising refunds in auto-drafted replies. |

---

## 2. Four-Stage Workflow Map

```mermaid
flowchart TD
    Start(["Start: Upload Synthetic Hinglish Reviews CSV/XLSX"]) --> S1["Stage 1: Clean and Anonymise Reviews"]
    S1 --> G1{"Gate 1: Any PII Left? (Names, Phones, Order IDs)"}
    G1 -- "Yes - Mask or Strip" --> S1
    G1 -- "No - Clean Text Verified" --> S2["Stage 2: LLM Classify, Extract and Score Confidence"]
    S2 --> G2{"Gate 2: Valid JSON Schema?"}
    G2 -- "No - Retry or Repair" --> S2
    G2 -- "Yes" --> D1{"Decision: Confidence >= 70%?"}
    D1 -- "No - Low Confidence" --> HR1[/"Human Review 1: Verify Category and Artisan Group"/]
    HR1 --> S3
    D1 -- "Yes - High Confidence" --> S3["Stage 3: Aggregate and Verify Counts"]
    S3 --> G3{"Gate 3: AI Count == Spreadsheet Formula COUNTIF?"}
    G3 -- "Mismatch - Audit Rows" --> HR2[/"Human Review 2: Resolve Count Mismatch"/]
    HR2 --> S3
    G3 -- "Match Verified" --> S4["Stage 4: Rank Top Complaints per Artisan Group and Draft Replies"]
    S4 --> D2{"Decision: Sensitive or Severe Complaint?"}
    D2 -- "Yes" --> HR3[/"Human Review 3: Approve or Edit Reply"/]
    HR3 --> End(["End: Export Verified XLSX, JSON and Analytics"])
    D2 -- "No - Standard Draft Ready" --> End
```

---

## 3. Stage & Human-Checkpoint Justifications

1. **Stage 1 – Clean & Anonymise + Gate 1 (PII Check):** Removes customer names, 10-digit phone numbers, emails, and order IDs (`ZB-xxxx` / numeric IDs) *before* sending text to an external LLM. Justified by Responsible AI privacy rules and PDF Page 3 requirements.
2. **Stage 2 – Classify & Extract + Gate 2 (JSON Contract) + Human Review 1 (`confidence < 0.70`):** Enforces strict JSON schema so downstream aggregation never crashes, and catches vague/sarcastic Hinglish reviews (e.g., *"It was not what I expected"*) before they corrupt analytics.
3. **Stage 3 – Verify Counts + Gate 3 (`COUNTIF` Reconciliation) + Human Review 2:** LLMs frequently miscount across batches. Independently recounting via Pandas and Excel `=COUNTIF` / `=COUNTIFS` formulas guarantees exact counts before reporting to management.
4. **Stage 4 – Rank by Artisan Group & Draft Replies + Human Review 3:** Directly answers Variant C's business question (*top quality complaints for each artisan group*) and keeps humans in the loop for severe/sensitive customer replies.
