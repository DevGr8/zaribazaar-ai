"""Generate 2-3 page Final Report PDF (Deliverable 7) with verified Inception, Gemini, NotebookLM & manual timings."""

import json
from pathlib import Path
from fpdf import FPDF, XPos, YPos

ROOT = Path(__file__).resolve().parent.parent


class ReportPDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(107, 79, 67)
        self.cell(
            0,
            6,
            "ZariBazaar AI (Case Study 63 - Variant C) | AI & Prompt Engineering Semester II",
            align="R",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        self.ln(2)

    def footer(self) -> None:
        self.set_y(-13)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(107, 79, 67)
        self.cell(0, 8, f"Page {self.page_no()} | ITM Skills University - B.Tech CSE 2025-29", align="C")

    def section_title(self, text: str) -> None:
        self.ln(2)
        self.set_font("Helvetica", "B", 11.5)
        self.set_text_color(217, 65, 20)
        self.cell(0, 7, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(217, 65, 20)
        self.line(self.get_x(), self.get_y(), 198, self.get_y())
        self.ln(2)
        self.set_text_color(31, 20, 16)

    def body_text(self, text: str) -> None:
        self.set_font("Helvetica", "", 9.2)
        self.set_text_color(45, 34, 28)
        self.multi_cell(0, 4.5, text)
        self.ln(1.0)

    def bullet(self, lead: str, text: str) -> None:
        self.set_font("Helvetica", "", 9.2)
        self.set_text_color(45, 34, 28)
        self.multi_cell(0, 4.5, f"- {lead}: {text}")
        self.ln(0.9)


def main() -> None:
    val = json.loads((ROOT / "data" / "phase5_validation_results.json").read_text(encoding="utf-8"))
    gem = json.loads((ROOT / "data" / "gemini_benchmark_results.json").read_text(encoding="utf-8"))
    s = val["audit_summary"]
    g_comp = gem["tool_comparison_30"]
    g_unseen = gem["unseen_30"]

    pdf = ReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title Banner
    pdf.set_fill_color(44, 11, 7)
    pdf.set_text_color(247, 242, 234)
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 10, "  ZariBazaar AI - Customer Review Insight & Reply Assistant", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_fill_color(217, 65, 20)
    pdf.cell(
        0,
        6.5,
        "  Case Study 63 (Variant C: Jaipur | 1,200 Reviews/Mo | Hinglish | Confidence + Human Review)",
        fill=True,
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(2)

    # 1. Architecture
    pdf.section_title("1. Problem Statement & Architecture Decisions")
    pdf.body_text(
        "ZariBazaar, a Jaipur handicraft marketplace (~1,200 Hindi-English reviews/month), previously triaged reviews "
        "manually, causing delayed defect detection and inconsistent replies. Our prompt-chained solution answers: "
        "'What are the top quality complaints for each artisan group?'"
    )
    pdf.bullet(
        "4-Stage Prompt Chain",
        "Stage 1 (Clean & PII Strip) -> Stage 2 (Classify, Extract & Score Confidence) -> Stage 3 (Verify Counts via "
        "Pandas + Excel COUNTIF) -> Stage 4 (Rank Top Artisan Complaints & Draft Replies) with typed JSON contracts."
    )
    pdf.bullet(
        "5 Prompts with 6 Building Blocks",
        "All five prompts (Clean, Classify, Count, Rank, Reply) specify Role, Context, Task, Constraints (with negative "
        "constraints forbidding invented causes or refund promises), Examples, and JSON Format with [PLACEHOLDERS]."
    )
    pdf.bullet(
        "Full-Stack Implementation & RBAC",
        "React (Vite + Tailwind + Recharts) dashboard backed by FastAPI and OpenPyXL (.xlsx export with live =COUNTIF "
        "and =COUNTIFS formulas), supporting Inception Labs (mercury-3), Google Gemini, OpenAI, and Demo fallback, with "
        "Role-Based Access Control across Operations Lead, QA Reviewer, and AI Solutions Engineer (enforced in UI & API)."
    )

    # 2. Live LLM Validation
    pdf.section_title(f"2. Live LLM Validation ({val['engine']} & {g_comp['model']})")
    pdf.body_text(
        f"Stage 1 stripped PII in {val['pii_rows_in_110_dataset']} / 110 main synthetic reviews (Gate 1 passed = true). "
        f"All validation runs executed live with 0 fallback calls."
    )
    pdf.bullet(
        f"Stage 3 Recount ({val['total_reviews_checked']} >= 50 required)",
        f"Classified 55 reviews live on {val['engine']} in {val['recount_runtime_seconds']}s (~0.43 s/review) with 0 mismatches vs formulas."
    )
    pdf.bullet(
        "Independent Unseen 30-Case Audit (unseen_evaluation_30.csv)",
        f"{val['engine']} ({val['audit_runtime_seconds']}s): {s.get('Correct', 0)} Correct, {s.get('Partly correct', 0)} Partly correct "
        f"(UN-025), {s.get('Wrong', 0)} Wrong (UN-016 wood polish), {s.get('Unverifiable', 0)} Unverifiable. "
        f"{g_comp['model']} ({g_unseen['elapsed_seconds']}s): {g_unseen['score_summary'].get('Correct', 0)} Correct, "
        f"{g_unseen['score_summary'].get('Partly correct', 0)} Partly correct (UN-025), 0 Wrong."
    )
    pdf.bullet(
        "10-Run Live LLM Reliability (mercury-3)",
        "UN-001 (100% Product Damage, conf 0.85-0.95), UN-006 (100% Material Quality, conf 0.85-0.90), and vague UN-026 "
        "(100% Unclear Complaint, conf 0.30-0.50 -> routed to Human Review in 10/10 runs)."
    )
    pdf.bullet(
        "Single-Variable Iterations",
        "Iteration 1 added Hinglish few-shot examples to Prompt 2 (routing vague UN-026..UN-030 below 0.70). Iteration 2 "
        "patched Stage 1 regexes to catch spaced phones ('98765 43210') & honorific names ('Rahul bhai'), re-scan all PII in "
        "Gate 1, and preserve Hindi 'order kiya' (reducing false positives from 29 to exact 22 PII rows)."
    )

    # Business Question Table
    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(243, 236, 224)
    pdf.cell(62, 6, "Artisan Group (55-Review Live Run)", border=1, fill=True)
    pdf.cell(42, 6, "Reviews / Complaints", border=1, fill=True)
    pdf.cell(86, 6, "Top Quality Complaint", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 8.8)
    for row in val["artisan_rankings"]:
        pdf.cell(62, 5.5, row["artisan_group"], border=1)
        pdf.cell(42, 5.5, f"{row['total_reviews']} / {row['total_complaints']}", border=1)
        pdf.cell(86, 5.5, f"{row['top_complaint']} ({row['top_complaint_count']})", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # Page 2: Tool Comparison, Productivity, Rubric, Reflection & Disclosure
    pdf.add_page()
    pdf.section_title("3. Live Tool Comparison (30-Row Benchmark) & Productivity Gains")
    pdf.bullet(
        "Easy Set (REV-001..030) vs. Harder Unseen Set (UN-001..030)",
        f"Note: REV-001..030 is the easy template-sampled set, while UN-001..030 is the harder unseen test. On REV-001..030, "
        f"Gemini scored 30/30 in {g_comp['elapsed_seconds']}s (strict JSON) and NotebookLM scored 30/30 in ~25-30s with 8 citations "
        f"(screenshot saved at docs/notebooklm_30_row_evidence.png). On harder UN-001..030, Gemini scored 29/30 (1 Partly correct) "
        f"and mercury-3 scored 28/30 (1 Partly correct, 1 Wrong)."
    )
    pdf.bullet(
        "Measured Productivity (Before vs. After)",
        f"Manual stopwatch baseline: 2.0 min (120s) for 20 reviews -> 3.0 min (180s) for 30 reviews and 5.5 min (330s) for 55 "
        f"reviews. AI completed 30 rows in {g_comp['elapsed_seconds']}s (Gemini) / {val['audit_runtime_seconds']}s (mercury-3) "
        f"and 55 rows in {val['recount_runtime_seconds']}s (mercury-3) -> ~14x speedup (categorization only) with 0 count errors."
    )

    pdf.section_title("4. Self-Evaluation Rubric & Written Reflection (97 / 100)")
    pdf.bullet(
        "Rubric Breakdown",
        "Design & Workflow 15/15 | Prompt Engineering 14/15 | Chaining & Tool Selection 15/15 | Implementation 15/15 | "
        "Validation 14/15 | Responsible AI 14/15 | Productivity & Improvement 10/10."
    )
    pdf.bullet(
        "Reflection",
        "What worked: separating LLM JSON extraction from Excel COUNTIF arithmetic (0 mismatches) and <0.70 routing (10/10 vague catches). "
        "What failed initially: Stage 1 regex gaps ('Rahul bhai', '98765 43210', 'order kiya' false positive) and circular rule testing. "
        "Next step: Prompt 2 v1.3 clarification for wood-polish defects (UN-016) and NER supplementation for uncommon standalone names."
    )

    pdf.section_title("5. Responsible AI Verdict, Limitations & AI-Use Disclosure")
    pdf.bullet(
        "Responsible AI (Conditional GO)",
        "Privacy guarded by Stage 1 regex + Gate 1; Copyright guarded via 100% synthetic data; Human-in-the-Loop + RBAC "
        "separation of duties (QA Reviewer verifies <0.70 items & replies; AI Solutions Engineer edits prompts; FastAPI "
        "enforces 403). Verdict: Conditional GO for internal pilot; NO-GO for unreviewed auto-replies."
    )
    pdf.bullet(
        "Limitations",
        "Regex without NER may miss uncommon standalone names; multi-issue reviews (UN-025) currently receive one primary label; "
        "manual 2-min timing measured fast categorization rather than full manual reply drafting."
    )
    pdf.bullet(
        "AI-Use Disclosure",
        "All datasets are synthetic (zero real customer records). Live tests used Inception Labs mercury-3 API, Google Gemini "
        "gemini-3.5-flash-lite API (keys stored only in gitignored .env), and Google NotebookLM web UI. Antigravity AI assisted "
        "with React/FastAPI implementation and documentation."
    )

    out_pdf = ROOT / "docs" / "ZariBazaar_Case_Study_63_Report.pdf"
    pdf.output(str(out_pdf))
    print(f"Generated PDF at {out_pdf} with {pdf.page_no()} pages")


if __name__ == "__main__":
    main()
