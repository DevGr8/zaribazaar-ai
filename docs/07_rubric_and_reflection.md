# Deliverable: Self-Evaluation Rubric & Written Reflection

## 1. Case Study Self-Evaluation Rubric

| Objective | Max | Self-Score | Evidence & Honest Justification |
| :--- | :---: | :---: | :--- |
| **1. Design & Workflow** | 15 | **15 / 15** | Complete 6-field Problem Canvas, Mermaid diagram with start/end, process, decision & human-review symbols, 3 validation gates, and stage justifications (`docs/01_problem_canvas_and_workflow.md`). |
| **2. Prompt Engineering** | 15 | **14 / 15** | All 5 prompts (Clean, Classify, Count, Rank, Reply) use all 6 building blocks, negative constraints, `[PLACEHOLDERS]`, JSON contracts, and complete version history (`docs/02_prompt_library.md`). (-1 for Prompt 2 wood-polish edge case `UN-016` on `mercury-3`). |
| **3. Chaining & Tool Selection** | 15 | **15 / 15** | 4-stage chain with typed JSON contracts and gates implemented; 30-row comparison executed live across **Gemini (`30/30` on easy template set `REV-001–030` in `4.10s`; `29/30` on harder unseen set)**, **Inception (`mercury-3`)**, and **NotebookLM (`30/30` on easy set in `~25–30s` with `[1]`–`[8]` citations, screenshot saved)**. |
| **4. Working Implementation** | 15 | **15 / 15** | React + FastAPI + Pandas + OpenPyXL app supporting Inception `mercury-3`, Gemini, OpenAI, and Demo mode; 110 reviews, Drag-and-Drop + Manual entry, Pagination, and live `=COUNTIF`/`=COUNTIFS` `.xlsx` export. |
| **5. Validation & Evaluation** | 15 | **14 / 15** | Live `mercury-3` recount (`55` reviews, `0` mismatches in `23.46s`), unseen 30-row audit (`28 Correct, 1 Partly correct, 1 Wrong` on `mercury-3`; `29 Correct, 1 Partly correct` on `gemini-3.5-flash-lite`), and 10-run stochastic consistency (`0.85–0.95` / `0.30–0.50`). |
| **6. Responsible AI** | 15 | **14 / 15** | Patched Stage 1 PII regex (`Rahul bhai`, `98765 43210`, full Gate 1 re-scan), Human-in-the-Loop oversight, Conditional GO verdict, and accurate AI disclosure (`docs/05_responsible_ai_review.md`). (-1 since regex without NER can miss uncommon standalone names). |
| **7. Productivity & Improvement** | 10 | **10 / 10** | Real 20-review manual stopwatch baseline (`2.0 min` → `5.5 min` for 55 reviews, categorization only) compared against live API runtimes (`23.46s` `mercury-3` = `~14×` speedup categorization only; `4.10s` `gemini-3.5-flash-lite`), plus two clean single-variable iterations. |
| **Total** | **100** | **97 / 100** | All 8 deliverables complete with live multi-tool and manual evidence. |

---

## 2. Written Reflection

### What Worked Well
1. **Separating Classification from Arithmetic (Stage 2 vs. Stage 3):** Having the LLM emit per-review JSON and delegating counting to Pandas + Excel `=COUNTIF` / `=COUNTIFS` formulas eliminated counting drift (`0` mismatches across 55 live reviews).
2. **Confidence Routing (`< 0.70`):** Across 10 live `mercury-3` runs on vague Hinglish (`UN-026`), confidence varied naturally (`0.30–0.50`) yet triggered Human Review `10/10` times.
3. **Cross-Tool Benchmarking on Identical Data:** Running the exact same 30 cleaned reviews (`REV-001–030`, easy template set) in **Gemini (`30/30` in `4.10s`)** and **NotebookLM (`30/30` in `~25–30s` with `[1]`–`[8]` citations)** alongside the harder unseen test (`UN-001–030`: `29/30` Gemini, `28/30` `mercury-3`) clearly proved why REST APIs win for automated JSON pipelines while NotebookLM shines for citation-grounded exploration.

### What Failed or Exposed Gaps
1. **Early Regex Over- and Under-Matching:** Our first `ORDER_RE` stripped the Hindi verb `"order kiya"` (`29` false hits instead of `22`), while `PHONE_RE` and `NAME_RE` missed spaced mobiles (`"98765 43210"`) and honorific names (`"Rahul bhai"`). Gate 1 also originally skipped re-checking names and order IDs.
2. **Circular Demo Validation Trap:** Early tests on the built-in local rule engine masked real LLM boundary errors (`UN-016` wood polish, `UN-025` multi-issue feedback) until we ran live `mercury-3` and `gemini-3.5-flash-lite` on `unseen_evaluation_30.csv`.
3. **NotebookLM File Format & API Friction:** NotebookLM required manual `.txt` conversion (`tool_comparison_30_reviews.txt`) because direct `.csv` upload and automated API export are unsupported.

### What I Would Change Next
1. **Prompt 2 `v1.3` Clarification:** Explicitly define *wood polish, joinery, and lid alignment* under `Stitching & Finishing` to fix `UN-016`-style errors, and add an optional `secondary_category` field for multi-issue reviews like `UN-025`.
2. **Lightweight NER Fallback:** Pair deterministic regex with NER to catch rare standalone names lacking honorifics (`"bhai"`, `"ji"`).
3. **Model Routing Option:** Default production batch jobs to `gemini-3.5-flash-lite` (`4.10s` / 30 rows, `29/30` unseen Correct) with `inception:mercury-3` as a configurable alternative.
