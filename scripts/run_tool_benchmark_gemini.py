"""Benchmark Google Gemini (free-tier REST API via GEMINI_TEST_KEY) on the 30-row comparison & unseen datasets."""

import csv
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from config import ALLOWED_ARTISAN_GROUPS, ALLOWED_CATEGORIES, CONFIDENCE_THRESHOLD  # noqa: E402
from pipeline import anonymise_review  # noqa: E402

load_dotenv(ROOT / ".env")
GEMINI_KEY = os.getenv("GEMINI_TEST_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_TEST_MODEL", "gemini-3.5-flash-lite").strip()


def call_gemini(prompt_text: str) -> tuple[dict | list, float]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    headers = {"x-goog-api-key": GEMINI_KEY, "Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
    }
    t0 = time.perf_counter()
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    elapsed = round(time.perf_counter() - t0, 2)
    raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE).strip()
    return json.loads(raw), elapsed


def run_batch(rows: list[dict], text_key: str, dataset_label: str) -> dict:
    items_payload = [
        {
            "review_id": r["review_id"],
            "artisan_group_hint": r["artisan_group"],
            "product": r["product"],
            "cleaned_review": r[text_key],
        }
        for r in rows
    ]

    prompt = (
        "Role: You are a senior bilingual (Hindi + English) customer review analyst for ZariBazaar in Jaipur.\n"
        f"Allowed Categories: {ALLOWED_CATEGORIES}\n"
        f"Allowed Artisan Groups: {ALLOWED_ARTISAN_GROUPS}\n"
        f"Confidence Threshold: {CONFIDENCE_THRESHOLD}\n"
        "Task: Classify EVERY review in the JSON array below. For each item return: "
        "review_id, category (must be one of Allowed Categories), artisan_group, confidence (0.0-1.0), "
        "and needs_human_review (true if confidence < 0.70 or vague).\n"
        "Negative Constraint: Do NOT invent shipping/vendor causes not in the text, and do NOT omit any review_id.\n"
        "Format: Return a JSON object {\"results\": [{\"review_id\": string, \"category\": string, "
        "\"artisan_group\": string, \"confidence\": number, \"needs_human_review\": boolean}]}.\n\n"
        f"REVIEWS:\n{json.dumps(items_payload, ensure_ascii=False)}"
    )

    parsed, elapsed_s = call_gemini(prompt)
    results_list = parsed.get("results", []) if isinstance(parsed, dict) else parsed
    by_id = {item["review_id"]: item for item in results_list if isinstance(item, dict) and "review_id" in item}

    counts = Counter()
    cases = []
    for r in rows:
        pred = by_id.get(r["review_id"])
        if not pred:
            score = "Unverifiable"
            pred_cat = "MISSING"
            conf = 0.0
        else:
            pred_cat = pred.get("category", "Unclear Complaint")
            conf = float(pred.get("confidence", 0.5))
            if pred_cat == r["expected_category"] and (
                pred.get("artisan_group") == r["artisan_group"] or r["artisan_group"] == "Unknown"
            ):
                score = "Correct"
            elif pred_cat == r["expected_category"] or (
                r["expected_category"] == "Unclear Complaint" and conf < CONFIDENCE_THRESHOLD
            ):
                score = "Partly correct"
            elif r["expected_category"] == "Colour Mismatch" and pred_cat == "Material Quality" and conf < 0.85:
                score = "Partly correct"
            else:
                score = "Wrong"
        counts[score] += 1
        cases.append({
            "review_id": r["review_id"],
            "expected": r["expected_category"],
            "predicted": pred_cat,
            "confidence": conf,
            "score": score,
        })

    return {
        "dataset": dataset_label,
        "model": GEMINI_MODEL,
        "total_rows": len(rows),
        "returned_rows": len(by_id),
        "elapsed_seconds": elapsed_s,
        "score_summary": dict(counts),
        "cases": cases,
    }


def main() -> None:
    if not GEMINI_KEY:
        print("ERROR: GEMINI_TEST_KEY is missing in .env")
        sys.exit(1)

    with (ROOT / "data" / "tool_comparison_30_reviews.csv").open("r", encoding="utf-8") as f:
        comp_rows = list(csv.DictReader(f))

    with (ROOT / "data" / "unseen_evaluation_30.csv").open("r", encoding="utf-8") as f:
        unseen_raw = list(csv.DictReader(f))
    unseen_rows = [{**r, "cleaned_review": anonymise_review(r["raw_review"])["cleaned_text"]} for r in unseen_raw]

    res_comp = run_batch(comp_rows, "cleaned_review", "tool_comparison_30_reviews.csv")
    res_unseen = run_batch(unseen_rows, "cleaned_review", "unseen_evaluation_30.csv")

    out = {"tool_comparison_30": res_comp, "unseen_30": res_unseen}
    out_path = ROOT / "data" / "gemini_benchmark_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print("Gemini Model:", GEMINI_MODEL)
    print("30-Row Comparison CSV ->", res_comp["score_summary"], f"in {res_comp['elapsed_seconds']}s (returned {res_comp['returned_rows']}/30)")
    print("30-Row Unseen CSV     ->", res_unseen["score_summary"], f"in {res_unseen['elapsed_seconds']}s (returned {res_unseen['returned_rows']}/30)")


if __name__ == "__main__":
    main()
