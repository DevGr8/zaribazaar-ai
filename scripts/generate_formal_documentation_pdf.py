"""Generate formal Documentation PDF modeled on the ITM Skills University Case Study Template."""

import json
from pathlib import Path
from fpdf import FPDF, XPos, YPos

ROOT = Path(__file__).resolve().parent.parent


class AcademicDocPDF(FPDF):
    def footer(self) -> None:
        if self.page_no() == 1:
            return
        self.set_y(-14)
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(40, 40, 40)
        self.cell(0, 8, str(self.page_no()), align="C")

    def h1(self, text: str) -> None:
        if self.get_y() > 245:
            self.add_page()
        self.ln(3)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(17, 24, 39)
        self.cell(0, 8, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    def h2(self, text: str) -> None:
        self.ln(2)
        self.set_font("Helvetica", "B", 11.5)
        self.set_text_color(17, 24, 39)
        self.cell(0, 7, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(0.5)

    def p(self, text: str) -> None:
        self.set_font("Helvetica", "", 10.2)
        self.set_text_color(31, 41, 55)
        self.multi_cell(0, 5.2, text)
        self.ln(1.8)

    def bullet(self, text: str) -> None:
        self.set_font("Helvetica", "", 10)
        self.set_text_color(31, 41, 55)
        self.set_x(16)
        self.multi_cell(0, 5.0, f"-  {text}")
        self.ln(0.8)

    def code_block(self, lines: list[str]) -> None:
        self.set_fill_color(243, 244, 246)
        self.set_draw_color(209, 213, 219)
        self.set_font("Courier", "", 8.2)
        self.set_text_color(31, 41, 55)
        block_text = "\n".join(lines)
        self.multi_cell(0, 4.4, block_text, border=1, fill=True)
        self.ln(2.5)

    def caption(self, text: str) -> None:
        self.set_font("Helvetica", "I", 9.2)
        self.set_text_color(55, 65, 81)
        self.cell(0, 5.5, text, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)

    def render_table(self, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
        self.set_draw_color(148, 163, 184)
        self.set_line_width(0.25)

        # Header
        self.set_fill_color(217, 226, 236)
        self.set_font("Helvetica", "B", 9.0)
        self.set_text_color(15, 23, 42)
        h_line = 5.5
        for w, head in zip(widths, headers):
            self.cell(w, h_line + 1.5, head, border=1, fill=True)
        self.ln()

        # Body rows with dynamic height calculation
        self.set_font("Helvetica", "", 8.8)
        self.set_text_color(31, 41, 55)
        for idx, row in enumerate(rows):
            fill = idx % 2 == 1
            self.set_fill_color(245, 247, 250)
            line_counts = []
            for w, val in zip(widths, row):
                lines = self.multi_cell(w - 2, 4.5, val, split_only=True)
                line_counts.append(max(1, len(lines)))
            row_h = max(line_counts) * 4.5 + 2.5

            if self.get_y() + row_h > 275:
                self.add_page()
                self.set_fill_color(217, 226, 236)
                self.set_font("Helvetica", "B", 9.0)
                for w, head in zip(widths, headers):
                    self.cell(w, h_line + 1.5, head, border=1, fill=True)
                self.ln()
                self.set_font("Helvetica", "", 8.8)
                self.set_fill_color(245, 247, 250)

            x_start = self.get_x()
            y_start = self.get_y()
            for w, val in zip(widths, row):
                self.rect(x_start, y_start, w, row_h, style="DF" if fill else "D")
                self.set_xy(x_start + 1, y_start + 1.2)
                self.multi_cell(w - 2, 4.5, val, border=0)
                x_start += w
            self.set_xy(15, y_start + row_h)
        self.ln(1.5)


def main() -> None:
    val = json.loads((ROOT / "data" / "phase5_validation_results.json").read_text(encoding="utf-8"))
    gem = json.loads((ROOT / "data" / "gemini_benchmark_results.json").read_text(encoding="utf-8"))
    s = val["audit_summary"]
    g_comp = gem["tool_comparison_30"]
    g_unseen = gem["unseen_30"]

    pdf = AcademicDocPDF()
    pdf.set_margins(15, 16, 15)
    pdf.set_auto_page_break(auto=True, margin=18)

    # ---------------- PAGE 1: COVER PAGE ----------------
    pdf.add_page()
    pdf.ln(18)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(127, 29, 29)
    pdf.cell(0, 8, "ITM SKILLS UNIVERSITY", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(16)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(17, 24, 39)
    pdf.cell(0, 8, "School of Future Tech", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12.5)
    pdf.cell(0, 7, "Case Study Report", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, "on", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 20)
    pdf.multi_cell(0, 9.5, "ZariBazaar - Customer Review Insight\nand Reply Assistant", align="C")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11)
    pdf.multi_cell(
        0,
        5.8,
        "A 4-stage Hinglish prompt-chained workflow with PII anonymisation, confidence-gated\n"
        "human review, and Excel formula verification",
        align="C",
    )
    pdf.ln(8)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, "by", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "[Your Full Name] - [Your Enrollment / PRN No.]", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, "ITM Skills University", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 10.5)
    pdf.cell(
        0,
        7,
        "Course: AI and Prompt Engineering  |  Case Study No. 63 (Variant C)  |  Semester II",
        align="C",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(
        0,
        6.5,
        "Source code, datasets and results: provided in submission folder (backend/, frontend/, data/, docs/, scripts/)",
        align="C",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "GitHub Link: https://github.com/DevGr8/zaribazaar-ai", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ---------------- PAGE 2: INDEX ----------------
    pdf.add_page()
    pdf.ln(8)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(17, 24, 39)
    pdf.cell(0, 9, "Index", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    index_items = [
        "1. Introduction",
        "2. Problem Statement",
        "3. Design of the Solution",
        "4. Methods, Prompt Engineering and Technology Applied",
        "5. Implementation Details",
        "6. Results and Conclusion",
        "7. References",
    ]
    pdf.set_font("Helvetica", "", 11)
    for item in index_items:
        pdf.cell(0, 7.5, item, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ---------------- PAGE 3: 1. INTRODUCTION & 2. PROBLEM STATEMENT ----------------
    pdf.add_page()
    pdf.h1("1. Introduction")
    pdf.p(
        "ZariBazaar is an online handicraft marketplace based in Jaipur that receives approximately 1,200 customer reviews "
        "and support messages every month across Hindi and English (Hinglish). Reading every message manually delays the "
        "detection of recurring artisan defects, produces inconsistent customer replies, and leaves management without "
        "verified counts to answer a critical operational question: 'What are the top quality complaints for each artisan group?'"
    )
    pdf.p(
        "This project implements a full-stack prompt-engineered solution (React + Python FastAPI + OpenPyXL) decomposed into "
        "four verifiable stages: (1) PII anonymisation, (2) structured JSON classification and confidence scoring, "
        "(3) independent spreadsheet formula verification (=COUNTIF / =COUNTIFS), and (4) per-artisan ranking and reply "
        "drafting. Items below a 70% confidence threshold are routed automatically to a Human-in-the-Loop queue."
    )
    pdf.p(
        "Objectives: (1) design a Problem Canvas and 4-stage workflow with validation gates and human checkpoints; "
        "(2) build a 5-prompt library using all 6 building blocks, negative constraints, and [PLACEHOLDERS]; "
        "(3) implement the workflow in software with live LLM API integration and Excel formula verification on >= 50 reviews; "
        "(4) validate outputs via an unseen 30-case 4-label audit, a 10-run consistency test, and a live Gemini vs. "
        "NotebookLM comparison; and (5) complete Responsible AI, Productivity, Rubric, and Reflection reviews."
    )

    pdf.h1("2. Problem Statement")
    pdf.p(
        "Problem statement (Variant C). ZariBazaar needs an AI-assisted review triage workflow for Jaipur handicrafts "
        "(Blue Pottery, Block Print Textiles, Zari Embroidery, Wooden Handicrafts, and Brass & Metalwork) using synthetic "
        "Hindi-English reviews, confidence-gated human oversight, and verified defect counts per artisan group."
    )
    pdf.render_table(
        ["Canvas Item", "Specification"],
        [
            ["User", "ZariBazaar Support Lead, QA Reviewer, and Marketplace Operations Manager (Jaipur)"],
            ["Input", "Synthetic Hindi + English reviews (110 main CSV + 30 unseen + CSV/XLSX/manual entry)"],
            ["Output", "Anonymised text, typed Stage 2 JSON with confidence, Excel COUNTIF counts, per-artisan top complaints, and draft replies"],
            ["Pain Points", "Slow manual triage (~1,200/mo), late defect discovery, inconsistent replies, unverified counts"],
            ["Success Measures", "100% Gate 1 PII redaction; 0 formula recount mismatches; >=85% unseen audit accuracy; <0.70 human routing"],
            ["Risks", "PII leakage, LLM hallucinations on vague text, arithmetic drift, Hinglish/artisan bias, unapproved refund promises"],
        ],
        [40, 140],
    )
    pdf.caption("Table 1: ZariBazaar Problem Canvas (Case Study 63, Variant C)")

    pdf.h2("Requirements and assumptions")
    pdf.bullet("Strip customer names (including honorifics like 'Rahul bhai'), spaced/unspaced phones, emails, and order IDs before LLM calls.")
    pdf.bullet("Keep Hindi verbs such as 'order kiya' intact during Stage 1 cleaning.")
    pdf.bullet("Route classifications with confidence < 0.70 or category 'Unclear Complaint' to Human Review.")
    pdf.bullet("Never rely on LLM arithmetic for management counts; verify deterministically with =COUNTIF / =COUNTIFS.")
    pdf.bullet("Use synthetic/anonymised data only and keep API keys strictly in gitignored .env.")

    # ---------------- 3. DESIGN OF THE SOLUTION ----------------
    pdf.h1("3. Design of the Solution")
    pdf.h2("3.1 Main idea & 4-Stage Workflow")
    pdf.p(
        "Instead of a single monolithic prompt, the task is decomposed into a 4-stage prompt chain with explicit interface "
        "contracts and three validation gates: Stage 1 (Clean & Anonymise) -> Gate 1 (PII scan) -> Stage 2 (Classify, "
        "Extract & Score Confidence) -> Gate 2 (JSON schema & <0.70 Human Review 1) -> Stage 3 (Verify Counts via Pandas & "
        "Excel COUNTIF) -> Gate 3 (Count parity check / Human Review 2) -> Stage 4 (Rank by Artisan Group & Draft Replies "
        "with Human Review 3 for severe complaints)."
    )

    pdf.h2("3.2 Stage Interface Contracts and Validation Gates")
    pdf.render_table(
        ["Stage", "Input Contract", "Output Contract", "Validation Gate"],
        [
            ["1. Clean", "raw_review string", "{cleaned_text, pii_detected, pii_types, gate1_passed}", "Gate 1: Re-scans all 5 PII regexes"],
            ["2. Classify", "cleaned_text, hints", "{category, artisan_group, product, language, confidence, evidence_quote, needs_human_review}", "Gate 2: Enum/schema check + <0.70 Human Review"],
            ["3. Verify", "Stage 2 JSON array", "{ai_counts, formula_counts, difference, status}", "Gate 3: AI count == COUNTIF count (0 delta)"],
            ["4. Rank & Reply", "Verified counts + text", "{artisan_rankings[], reply_draft, tone, requires_approval}", "Negative constraint: zero refund promises"],
        ],
        [26, 36, 68, 50],
    )
    pdf.caption("Table 2: Stage-by-stage interface contracts and validation gates")

    pdf.h2("3.3 Step-by-step pipeline procedure")
    pdf.render_table(
        ["Step", "Action"],
        [
            ["1", "Load synthetic dataset or upload CSV/XLSX (drag-and-drop) or submit a single review manually."],
            ["2", "Run Stage 1 deterministic regex masking (EMAIL, PHONE, ORDER_ID, NAME, HONORIFIC_NAME) and verify Gate 1."],
            ["3", "Run Stage 2 prompt on configured LLM (Inception mercury-3, Gemini 3.5 Flash Lite, OpenAI, or Demo fallback)."],
            ["4", "Route items scoring confidence < 0.70 or 'Unclear Complaint' to the Human Review tab for override/approval."],
            ["5", "Aggregate verified counts per artisan group (excluding Positive Feedback from defects) and export multi-sheet XLSX."],
        ],
        [16, 164],
    )
    pdf.caption("Table 3: End-to-end execution procedure")

    pdf.h2("3.4 Human-in-the-Loop and RBAC separation of duties")
    pdf.p(
        "Human-in-the-Loop oversight was chosen over Human-out-of-the-Loop because vague Hinglish reviews (e.g., 'Theek hi hai, "
        "par jo ummeed thi woh baat nahi bani') show genuine confidence variance (0.30-0.50 across 10 LLM runs) and severe "
        "damage/wrong-item replies must not risk unauthorized refund commitments. Role-Based Access Control (frontend/src/roles.js "
        "and FastAPI require_roles via X-User-Role) enforces separation of duties: Operations Lead oversees operations with "
        "read-only Prompt Lab; QA Reviewer approves Human Review and Reply Studio (403 on pipeline/export/prompts); AI Solutions "
        "Engineer edits Prompt Lab and runs pipelines (403 on QA overrides and reply approvals)."
    )

    # ---------------- 4. METHODS, PROMPT ENGINEERING & TECH ----------------
    pdf.h1("4. Methods, Prompt Engineering and Technology Applied")
    pdf.p(
        "All five prompts in docs/02_prompt_library.md (Prompt 1: Clean, Prompt 2: Classify & Confidence, Prompt 3: Count "
        "Summary, Prompt 4: Artisan Ranking, Prompt 5: Reply Draft) implement the six required building blocks: Role, Context, "
        "Task, Constraints (including negative constraints forbidding invented shipping causes or refund promises), Few-Shot "
        "Examples, and strict JSON Format with reusable [PLACEHOLDERS]."
    )
    pdf.render_table(
        ["Area", "Technology / Model Applied"],
        [
            ["Frontend", "React 18, Vite 5, Tailwind CSS v4, Recharts, Lucide Icons (Editorial Jaipur UI + Pagination)"],
            ["Backend API", "Python 3.14, FastAPI, Pydantic, Uvicorn, ThreadPoolExecutor (6 concurrent workers)"],
            ["LLM Engines", "Inception Labs (mercury-3), Google Gemini (gemini-3.5-flash-lite), OpenAI/Groq, Demo Rule fallback"],
            ["Spreadsheet & Charts", "OpenPyXL (=COUNTIF and =COUNTIFS live formulas), Pandas, Matplotlib 3.11 (figures)"],
            ["Document-Grounded Tool", "Google NotebookLM Web UI (30-row citation benchmark)"],
        ],
        [45, 135],
    )
    pdf.caption("Table 4: Technology stack and AI tools applied")

    # ---------------- 5. IMPLEMENTATION DETAILS ----------------
    pdf.h1("5. Implementation Details")
    pdf.render_table(
        ["Path", "Purpose"],
        [
            ["backend/main.py, pipeline.py, prompts.py, excel_export.py", "FastAPI REST routes with X-User-Role RBAC, 4-stage pipeline, editable Prompt Lab, XLSX formula generator"],
            ["frontend/src/roles.js, pages/*, components/*", "RBAC policy, Landing Page (Hawa Mahal icon), Role Sign-In, 7-tab Workspace, Pagination, Drag-and-Drop & Manual add"],
            ["data/zaribazaar_synthetic_reviews.csv", "110 synthetic Hinglish reviews across 5 artisan groups (22 rows with synthetic PII)"],
            ["data/unseen_evaluation_30.csv", "30 independent unseen Hinglish/English stress-test reviews (UN-001..UN-030)"],
            ["data/tool_comparison_30_reviews.csv / .txt", "Cleaned 30-row benchmark (REV-001..REV-030) for Gemini vs. NotebookLM"],
            ["scripts/run_phase5_validation.py, run_tool_benchmark_gemini.py", "Live LLM validation, 10-run reliability, and Gemini 3.5 Flash Lite benchmarks"],
            ["docs/*", "Problem Canvas, Prompt Library, Validation, Tool Comparison, Responsible AI, Rubric, PDFs"],
        ],
        [68, 112],
    )
    pdf.caption("Table 5: Project structure")

    pdf.code_block([
        "cd backend && source .venv/bin/activate && uvicorn main:app --reload --port 8000",
        "cd frontend && npm run dev",
        "backend/.venv/bin/python scripts/run_phase5_validation.py",
        "backend/.venv/bin/python scripts/run_tool_benchmark_gemini.py",
    ])
    pdf.p(
        "The exported workbook ZariBazaar_Verified_Report.xlsx stores raw Stage 1 and Stage 2 JSON strings in Reviews_Pipeline "
        "alongside live =COUNTIF(Reviews_Pipeline!$J$2:$J$111, A2) and =COUNTIFS(...) formulas in Formula_Verification."
    )

    # ---------------- 6. RESULTS AND CONCLUSION ----------------
    pdf.h1("6. Results and Conclusion")
    pdf.h2("6.1 Stage 1 PII Audit and 55-Review Live Recount")
    pdf.p(
        f"Across all 110 main synthetic reviews, Stage 1 stripped PII in exactly {val['pii_rows_in_110_dataset']} rows "
        "(Gate 1 passed = true on all 110 rows; Hindi 'order kiya' preserved). Stage 3 verification on "
        f"{val['total_reviews_checked']} live {val['engine']} reviews completed in {val['recount_runtime_seconds']}s "
        "(~0.43 s/review) with 0 count mismatches. Table 6 and Figure 1 answer the Variant C business question."
    )
    pdf.render_table(
        ["Artisan Group (55-Review Live Run)", "Total Reviews", "Total Complaints", "Top Quality Complaint"],
        [
            [r["artisan_group"], str(r["total_reviews"]), str(r["total_complaints"]), f"{r['top_complaint']} ({r['top_complaint_count']})"]
            for r in val["artisan_rankings"]
        ],
        [60, 32, 34, 54],
    )
    pdf.caption("Table 6: Measured top quality complaints by artisan group (55-review live mercury-3 run)")

    fig1_path = ROOT / "docs" / "figures" / "fig1_artisan_complaints.png"
    pdf.image(str(fig1_path), x=18, w=174)
    pdf.caption("Figure 1: Top quality complaints vs. total complaints by artisan group")

    pdf.h2("6.2 Independent Unseen 30-Case Audit and 10-Run Reliability")
    pdf.p(
        f"To avoid circular evaluation against generator templates, both live LLMs were evaluated on 30 unseen reviews "
        f"(unseen_evaluation_30.csv). {val['engine']} ({val['audit_runtime_seconds']}s) scored {s.get('Correct', 0)} Correct, "
        f"{s.get('Partly correct', 0)} Partly correct (UN-025 multi-issue mug review), {s.get('Wrong', 0)} Wrong (UN-016 wood "
        f"polish/lid-fit mapped to Material Quality instead of Stitching & Finishing), and 0 Unverifiable. "
        f"{g_comp['model']} ({g_unseen['elapsed_seconds']}s) scored {g_unseen['score_summary'].get('Correct', 0)} Correct and "
        f"{g_unseen['score_summary'].get('Partly correct', 0)} Partly correct (UN-025), with 0 Wrong."
    )
    pdf.render_table(
        ["Review ID", "Runs", "Category Match", "Confidence Range", "Human Review Flag"],
        [
            [
                r["review_id"],
                str(r["runs"]),
                f"{r['consistency_pct']}% ({r['sample_output']['category']})",
                f"{int(r['confidence_min']*100)}% - {int(r['confidence_max']*100)}%",
                "true (10/10)" if r["sample_output"]["needs_human_review"] else "false (10/10)",
            ]
            for r in val["reliability_runs"]
        ],
        [24, 16, 62, 38, 40],
    )
    pdf.caption("Table 7: 10-run live LLM reliability results on inception:mercury-3")

    pdf.h2("6.3 Tool Comparison: General Chat / API vs. NotebookLM")
    pdf.p(
        "Dataset difficulty note: REV-001-030 (tool_comparison_30_reviews.csv / .txt) is the easy template-sampled set, "
        "whereas UN-001-030 (unseen_evaluation_30.csv) is the harder out-of-distribution test containing multi-issue "
        "complaints, wood-polish edge cases, honorific/spaced PII, and ambiguous Hinglish items."
    )
    pdf.render_table(
        ["Parameter", "Gemini 3.5 Flash Lite (API)", "Inception Mercury-3 (API)", "NotebookLM (Web UI)"],
        [
            ["Accuracy - Easy Set (REV-001-030)", "30 / 30 Correct (100%)", "55-row recount: 0 mismatch", "30 / 30 Correct (100%)"],
            ["Accuracy - Harder Unseen (UN-001-030)", "29 Correct, 1 Partly correct", "28 Correct, 1 Partly, 1 Wrong", "Not run on unseen set"],
            ["Speed (30 rows)", f"{g_comp['elapsed_seconds']} s (batch JSON)", f"{val['audit_runtime_seconds']} s (per-row)", "~25 - 30 s (+ manual upload)"],
            ["Integration & Output", "REST API, strict JSON", "REST API, strict JSON", "No API, Markdown + 8 citations"],
        ],
        [52, 42, 43, 43],
    )
    pdf.caption("Table 8: Tool comparison on identical cleaned 30-row and unseen 30-row benchmarks")

    fig2_path = ROOT / "docs" / "figures" / "fig2_tool_comparison.png"
    pdf.image(str(fig2_path), x=16, w=178)
    pdf.caption("Figure 2: Accuracy across easy vs. harder sets and 30-row triage speed (categorization only)")

    nlm_shot = ROOT / "docs" / "notebooklm_30_row_evidence.png"
    pdf.image(str(nlm_shot), x=38, w=134)
    pdf.caption("Figure 3: Live NotebookLM browser evidence showing cited classification of REV-001-030")

    pdf.h2("6.4 Productivity Gains and Single-Variable Iterations")
    pdf.p(
        f"Manual stopwatch baseline (categorization only): 2.0 minutes (120 s) for 20 reviews, extrapolated linearly to "
        f"3.0 min (180 s) for 30 reviews and 5.5 min (330 s) for 55 reviews. AI inference completed 30 rows in "
        f"{g_comp['elapsed_seconds']}s (Gemini) / {val['audit_runtime_seconds']}s (mercury-3) and 55 rows in "
        f"{val['recount_runtime_seconds']}s (mercury-3) -> ~14x speedup (categorization only) with 0 count errors."
    )
    pdf.p(
        "Single-variable iterations: Iteration 1 added Hinglish few-shot examples to Prompt 2, stabilizing <0.70 confidence "
        "routing on vague items (UN-026..UN-030). Iteration 2 patched Stage 1 regexes to catch spaced phones ('98765 43210') "
        "and honorific names ('Rahul bhai'), re-scan all PII in Gate 1, and preserve Hindi 'order kiya' (29 -> 22 PII rows)."
    )

    pdf.h2("6.5 Responsible AI, Self-Evaluation Rubric (97 / 100) and Limitations")
    pdf.p(
        "Responsible AI Verdict: Conditional GO for internal pilot (with Stage 1 PII gate, <0.70 Human-in-the-Loop review, "
        "and Stage 3 COUNTIF reconciliation); NO-GO for unreviewed auto-dispatch of customer replies. "
        "Rubric score: 97 / 100 (Design 15/15, Prompts 14/15, Tool Selection 15/15, Implementation 15/15, Validation 14/15, "
        "Responsible AI 14/15, Productivity 10/10)."
    )
    pdf.p(
        "Limitations: Regex without NER may miss uncommon standalone names; multi-issue reviews (UN-025) receive one primary "
        "category; the 2.0-minute manual baseline measured categorization speed rather than full manual reply drafting."
    )

    pdf.h2("6.6 Reflection and Conclusion")
    pdf.p(
        "Decoupling LLM JSON classification from deterministic Excel COUNTIF counting prevented arithmetic errors completely, "
        "while unseen testing revealed wood-polish prompt ambiguity (UN-016) and early PII regex blind spots. REST LLM APIs "
        "(gemini-3.5-flash-lite and inception:mercury-3) are recommended for production triage, with NotebookLM as a secondary "
        "citation-backed audit workspace."
    )

    # ---------------- 7. REFERENCES ----------------
    pdf.h1("7. References & AI-Use Disclosure")
    refs = [
        "1. Case Study No. 63 (Variant C), ZariBazaar - Customer Review Insight and Reply Assistant, AI and Prompt Engineering, ITM Skills University.",
        "2. Inception Labs API Documentation (mercury-3, OpenAI-compatible /v1/chat/completions): https://api.inceptionlabs.ai/v1",
        "3. Google Gemini Developer API (gemini-3.5-flash-lite): https://generativelanguage.googleapis.com/",
        "4. Google NotebookLM (Document-Grounded Evaluation): https://notebook.google.com/",
        "5. AI-Use Disclosure: All review datasets are 100% synthetic. Live LLM benchmarks ran on Inception Labs mercury-3, Google Gemini gemini-3.5-flash-lite (keys stored only in gitignored .env), and Google NotebookLM web UI. Antigravity AI assisted with FastAPI/React scaffolding and documentation.",
    ]
    for ref in refs:
        pdf.p(ref)

    out_pdf = ROOT / "docs" / "ZariBazaar_Case_Study_63_Documentation.pdf"
    pdf.output(str(out_pdf))
    print(f"Generated formal Documentation PDF at {out_pdf} with {pdf.page_no()} pages")


if __name__ == "__main__":
    main()
