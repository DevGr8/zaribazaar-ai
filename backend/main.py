"""FastAPI server for ZariBazaar AI – Customer Review Insight & Reply Assistant."""

import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from io import BytesIO, StringIO
from pathlib import Path
from typing import Optional

import pandas as pd
from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from config import CONFIDENCE_THRESHOLD, LLM_API_KEY, LLM_MODEL, LLM_PROVIDER, ROOT_DIR
from excel_export import build_excel_workbook
from pipeline import anonymise_review, classify_and_extract, compute_analytics, generate_reply
from prompts import prompt_store

app = FastAPI(title="ZariBazaar AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = ROOT_DIR / "data" / "zaribazaar_synthetic_reviews.csv"
REVIEWS_DB: list[dict] = []

VALID_ROLES = {"Operations Lead", "QA Reviewer", "AI Solutions Engineer"}


def require_roles(allowed: set[str]):
    def _dep(
        x_user_role: Optional[str] = Header(default=None, alias="X-User-Role"),
        role: Optional[str] = Query(default=None),
    ) -> str:
        active_role = (x_user_role or role or "Operations Lead").strip()
        if active_role not in VALID_ROLES:
            raise HTTPException(status_code=403, detail=f"Unknown role: {active_role}")
        if active_role not in allowed:
            raise HTTPException(
                status_code=403,
                detail=f"Role '{active_role}' does not have permission for this action.",
            )
        return active_role

    return _dep


def _load_sample_csv() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    records = []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            records.append({
                "review_id": row["review_id"],
                "date": row["date"],
                "artisan_group": row["artisan_group"],
                "product": row["product"],
                "rating": int(row.get("rating") or 3),
                "raw_review": row["raw_review"],
                "expected_category": row.get("expected_category", ""),
                "stage1": None,
                "stage2": None,
                "stage4": None,
                "final_category": None,
                "final_artisan_group": None,
                "human_status": "Not Analyzed",
                "human_notes": "",
                "reply_status": "Pending",
            })
    return records


@app.on_event("startup")
def startup_event() -> None:
    global REVIEWS_DB
    REVIEWS_DB = _load_sample_csv()


class AnalyzeRequest(BaseModel):
    confidence_threshold: float = CONFIDENCE_THRESHOLD
    limit: Optional[int] = None


class HumanReviewDecision(BaseModel):
    final_category: str
    final_artisan_group: str
    action: str = "Approved"  # Approved or Overridden
    human_notes: str = ""


class ReplyUpdate(BaseModel):
    reply_draft: str
    reply_status: str = "Approved"


class PromptPatch(BaseModel):
    version: Optional[str] = None
    role: Optional[str] = None
    context: Optional[str] = None
    task: Optional[str] = None
    constraints: Optional[list[str]] = None
    format: Optional[str] = None


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "llm_provider": LLM_PROVIDER,
        "llm_model": LLM_MODEL,
        "api_key_configured": bool(LLM_API_KEY),
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "loaded_reviews": len(REVIEWS_DB),
    }


@app.get("/api/reviews")
def list_reviews() -> dict:
    return {"reviews": REVIEWS_DB, "total": len(REVIEWS_DB)}


@app.post("/api/reviews/load-sample")
def load_sample(_role: str = Depends(require_roles({"Operations Lead", "AI Solutions Engineer"}))) -> dict:
    global REVIEWS_DB
    REVIEWS_DB = _load_sample_csv()
    return {"message": f"Loaded {len(REVIEWS_DB)} synthetic reviews.", "total": len(REVIEWS_DB)}


class ManualReviewRequest(BaseModel):
    artisan_group: str = "Blue Pottery"
    product: str = "Handicraft Item"
    rating: int = 3
    raw_review: str


@app.post("/api/reviews/add")
def add_manual_review(
    item: ManualReviewRequest,
    _role: str = Depends(require_roles({"Operations Lead", "AI Solutions Engineer"})),
) -> dict:
    if not item.raw_review.strip():
        raise HTTPException(status_code=400, detail="Review text cannot be empty.")
    new_id = f"MAN-{len(REVIEWS_DB) + 1:03d}"
    record = {
        "review_id": new_id,
        "date": date.today().isoformat(),
        "artisan_group": item.artisan_group,
        "product": item.product.strip() or "Handicraft Item",
        "rating": max(1, min(5, item.rating)),
        "raw_review": item.raw_review.strip(),
        "expected_category": "",
        "stage1": None,
        "stage2": None,
        "stage4": None,
        "final_category": None,
        "final_artisan_group": None,
        "human_status": "Not Analyzed",
        "human_notes": "",
        "reply_status": "Pending",
    }
    REVIEWS_DB.insert(0, record)
    return {"message": f"Added manual review {new_id}.", "review": record, "total": len(REVIEWS_DB)}


@app.post("/api/reviews/upload")
async def upload_reviews(
    file: UploadFile = File(...),
    _role: str = Depends(require_roles({"Operations Lead", "AI Solutions Engineer"})),
) -> dict:
    global REVIEWS_DB
    content = await file.read()
    filename = (file.filename or "").lower()

    if filename.endswith(".csv"):
        df = pd.read_csv(StringIO(content.decode("utf-8")))
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(BytesIO(content))
    else:
        raise HTTPException(status_code=400, detail="Please upload a .csv or .xlsx file.")

    required_cols = {"raw_review"}
    if not required_cols.issubset(set(df.columns)):
        raise HTTPException(status_code=400, detail="File must include at least a 'raw_review' column.")

    new_records = []
    for idx, row in df.iterrows():
        new_records.append({
            "review_id": str(row.get("review_id", f"UP-{idx + 1:03d}")),
            "date": str(row.get("date", "")),
            "artisan_group": str(row.get("artisan_group", "Unknown")),
            "product": str(row.get("product", "Handicraft Item")),
            "rating": int(row.get("rating", 3)) if pd.notna(row.get("rating")) else 3,
            "raw_review": str(row["raw_review"]),
            "expected_category": str(row.get("expected_category", "")) if pd.notna(row.get("expected_category")) else "",
            "stage1": None,
            "stage2": None,
            "stage4": None,
            "final_category": None,
            "final_artisan_group": None,
            "human_status": "Not Analyzed",
            "human_notes": "",
            "reply_status": "Pending",
        })

    REVIEWS_DB = new_records
    return {"message": f"Uploaded {len(REVIEWS_DB)} reviews.", "total": len(REVIEWS_DB)}


@app.post("/api/pipeline/clean")
def run_stage1_clean(_role: str = Depends(require_roles({"Operations Lead", "AI Solutions Engineer"}))) -> dict:
    pii_count = 0
    for r in REVIEWS_DB:
        s1 = anonymise_review(r["raw_review"])
        r["stage1"] = s1
        if s1["pii_detected"]:
            pii_count += 1
    return {
        "message": f"Stage 1 complete: cleaned {len(REVIEWS_DB)} reviews; PII stripped in {pii_count} reviews.",
        "cleaned_count": len(REVIEWS_DB),
        "pii_redacted_count": pii_count,
    }


@app.post("/api/pipeline/analyze")
def run_full_pipeline(
    req: AnalyzeRequest,
    _role: str = Depends(require_roles({"Operations Lead", "AI Solutions Engineer"})),
) -> dict:
    target = REVIEWS_DB[: req.limit] if req.limit else REVIEWS_DB

    def _process_row(r: dict) -> None:
        if not r.get("stage1"):
            r["stage1"] = anonymise_review(r["raw_review"])

        s2 = classify_and_extract(
            cleaned_text=r["stage1"]["cleaned_text"],
            artisan_hint=r.get("artisan_group", ""),
            product_hint=r.get("product", ""),
            threshold=req.confidence_threshold,
        )
        r["stage2"] = s2
        r["final_category"] = s2["category"]
        r["final_artisan_group"] = s2["artisan_group"]
        r["human_status"] = "Pending" if s2["needs_human_review"] else "Auto-Verified"

        s4 = generate_reply(
            cleaned_text=r["stage1"]["cleaned_text"],
            category=r["final_category"],
            artisan_group=r["final_artisan_group"],
            language=s2["language"],
        )
        r["stage4"] = s4
        r["reply_status"] = "Needs Approval" if s4["requires_approval"] else "Ready"

    workers = 6 if (LLM_PROVIDER != "demo" and LLM_API_KEY) else 1
    if workers > 1:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(_process_row, target))
    else:
        for row in target:
            _process_row(row)

    return {
        "message": f"Processed {len(target)} reviews through Stages 1–4.",
        "analytics": compute_analytics(REVIEWS_DB),
    }


@app.post("/api/human-review/{review_id}")
def submit_human_review(
    review_id: str,
    decision: HumanReviewDecision,
    _role: str = Depends(require_roles({"Operations Lead", "QA Reviewer"})),
) -> dict:
    for r in REVIEWS_DB:
        if r["review_id"] == review_id:
            r["final_category"] = decision.final_category
            r["final_artisan_group"] = decision.final_artisan_group
            r["human_status"] = decision.action
            r["human_notes"] = decision.human_notes
            if r.get("stage1") and r.get("stage2"):
                r["stage4"] = generate_reply(
                    cleaned_text=r["stage1"]["cleaned_text"],
                    category=decision.final_category,
                    artisan_group=decision.final_artisan_group,
                    language=r["stage2"]["language"],
                )
            return {"review": r, "analytics": compute_analytics(REVIEWS_DB)}
    raise HTTPException(status_code=404, detail="Review not found")


@app.post("/api/replies/{review_id}")
def update_reply(
    review_id: str,
    body: ReplyUpdate,
    _role: str = Depends(require_roles({"Operations Lead", "QA Reviewer"})),
) -> dict:
    for r in REVIEWS_DB:
        if r["review_id"] == review_id:
            if not r.get("stage4"):
                r["stage4"] = {"reply_draft": body.reply_draft, "tone": "empathetic", "requires_approval": False}
            else:
                r["stage4"]["reply_draft"] = body.reply_draft
            r["reply_status"] = body.reply_status
            return {"review": r}
    raise HTTPException(status_code=404, detail="Review not found")


@app.get("/api/analytics")
def get_analytics() -> dict:
    return compute_analytics(REVIEWS_DB)


@app.get("/api/validation")
def get_validation() -> dict:
    val_file = ROOT_DIR / "data" / "phase5_validation_results.json"
    if not val_file.exists():
        raise HTTPException(status_code=404, detail="Validation results not generated yet.")
    import json
    return json.loads(val_file.read_text(encoding="utf-8"))


@app.get("/api/prompts")
def get_prompts() -> dict:
    return {"prompts": prompt_store.list_all()}


@app.put("/api/prompts/{prompt_id}")
def edit_prompt(
    prompt_id: str,
    patch: PromptPatch,
    _role: str = Depends(require_roles({"AI Solutions Engineer"})),
) -> dict:
    updated = prompt_store.update(prompt_id, patch.model_dump())
    if not updated:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return {"prompt": updated}


@app.get("/api/export/xlsx")
def export_xlsx(_role: str = Depends(require_roles({"Operations Lead", "AI Solutions Engineer"}))) -> StreamingResponse:
    xlsx_bytes = build_excel_workbook(REVIEWS_DB)
    return StreamingResponse(
        BytesIO(xlsx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=ZariBazaar_Verified_Report.xlsx"},
    )
