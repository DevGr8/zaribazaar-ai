"""4-stage ZariBazaar AI review pipeline with Demo Mode + pluggable Gemini LLM Mode."""

import json
import re
import time
from collections import Counter, defaultdict
import httpx

from config import (
    ALLOWED_ARTISAN_GROUPS,
    ALLOWED_CATEGORIES,
    CONFIDENCE_THRESHOLD,
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    LLM_PROVIDER,
)
from prompts import prompt_store

# Regex patterns for Stage 1 PII stripping (runs deterministically before any LLM call)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?91[-\s]?)?\b[6-9]\d{4}[-\s]?\d{5}\b")
ORDER_RE = re.compile(r"(?:\bZB-\d{3,6}\b|#\s*ZB-\d{3,6}|\border\s*(?:id|no|#)?\s*[:#-]?\s*(?=[A-Za-z0-9-]*\d)[A-Za-z0-9-]{3,12}\b)", re.IGNORECASE)
NAME_RE = re.compile(r"\b(?i:my name is|i am|this is|call me|regards,?|from)\s+([A-Z][a-z]{1,20}(?:\s+[A-Z][a-z]{1,20})?)")
HONORIFIC_NAME_RE = re.compile(r"\b([A-Z][a-z]{1,20})\s+(?i:bhai|bhaiya|ji|sir|madam|ma'am|didi)\b")
NON_NAME_WORDS = {"Dear", "Hello", "Hi", "Thank", "Thanks", "Respected", "Please", "Order", "Jaipur", "Maine"}


def anonymise_review(raw_text: str) -> dict:
    """Stage 1: Remove PII (emails, phones, order IDs, names) and verify Gate 1."""
    cleaned = raw_text.strip()
    pii_types = []

    def _sub(pattern: re.Pattern, label: str, text: str) -> str:
        if pattern.search(text):
            pii_types.append(label)
        return pattern.sub(f"[{label}_REDACTED]", text)

    cleaned = _sub(EMAIL_RE, "EMAIL", cleaned)
    cleaned = _sub(PHONE_RE, "PHONE", cleaned)
    cleaned = _sub(ORDER_RE, "ORDER_ID", cleaned)

    if NAME_RE.search(cleaned):
        pii_types.append("NAME")
        cleaned = NAME_RE.sub(lambda m: m.group(0).replace(m.group(1), "[NAME_REDACTED]"), cleaned)

    def _replace_honorific(match: re.Match) -> str:
        candidate = match.group(1)
        if candidate in NON_NAME_WORDS:
            return match.group(0)
        pii_types.append("NAME")
        return match.group(0).replace(candidate, "[NAME_REDACTED]", 1)

    cleaned = HONORIFIC_NAME_RE.sub(_replace_honorific, cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    # Gate 1 verification: re-scan cleaned text across all PII patterns
    leftover_honorific = any(
        m.group(1) not in NON_NAME_WORDS for m in HONORIFIC_NAME_RE.finditer(cleaned)
    )
    gate1_passed = not (
        EMAIL_RE.search(cleaned)
        or PHONE_RE.search(cleaned)
        or ORDER_RE.search(cleaned)
        or NAME_RE.search(cleaned)
        or leftover_honorific
    )
    stage1_json = {
        "cleaned_text": cleaned,
        "pii_detected": len(pii_types) > 0,
        "pii_types": sorted(set(pii_types)),
        "gate1_passed": gate1_passed,
    }
    return stage1_json


def _detect_language(text: str) -> str:
    hindi_markers = {
        "hai", "hain", "tha", "thi", "the", "nahi", "bahut", "lekin", "par",
        "aaya", "gaya", "gayi", "kar", "kiya", "mera", "maine", "kapda",
        "toot", "rang", "dhage", "silai", "samajh", "kholte", "bilkul",
    }
    words = set(re.findall(r"[a-zA-Z]+", text.lower()))
    if words & hindi_markers:
        return "Hinglish"
    return "English"


def _demo_classify(cleaned_text: str, artisan_hint: str, product_hint: str, threshold: float) -> dict:
    """Simple transparent bilingual classifier used when LLM_PROVIDER=demo (no API key yet)."""
    t = cleaned_text.lower()
    language = _detect_language(cleaned_text)

    negative_qualifiers = ["nahi", "poor", "lekin", "par ", "crack", "damage", "toot", "late", "wrong", "sasta", "loose"]
    positive_markers = ["khoobsurat", "awesome", "authentic", "pasand aaya", "royal", "classy", "shine kar raha", "beautiful"]

    rules = [
        ("Product Damage", 0.94, ["toot", "broken", "damaged", "damage", "crack", "cracked", "chipped", "scratch", "toota"]),
        ("Wrong Item", 0.93, ["wrong item", "bhej diya", "select kiya tha", "ordered something", "galat item"]),
        ("Delivery Delay", 0.91, ["late", "delay", "din late", "mahine", "pahuncha nahi"]),
        ("Stitching & Finishing", 0.90, ["dhage", "silai", "loose", "ukhda", "polish", "splinters", "varnish", "finishing", "embroidery"]),
        ("Material Quality", 0.91, ["rang nikal", "fabric quality", "colour fade", "kapda", "fabric", "quality", "patla", "stiff", "rough", "shrink", "tarnish", "spots", "weight", "sasta"]),
        ("Colour Mismatch", 0.89, ["colour", "color", "shade", "photo se", "website picture", "rang"]),
    ]

    matched_cat = "Unclear Complaint"
    confidence = 0.48
    evidence = cleaned_text[:48]

    pos_hits = [kw for kw in positive_markers if kw in t]
    if pos_hits and not any(nq in t for nq in negative_qualifiers):
        matched_cat = "Positive Feedback"
        confidence = 0.95
        evidence = pos_hits[0]
    else:
        for category, conf, keywords in rules:
            hits = [kw for kw in keywords if kw in t]
            if hits:
                matched_cat = category
                # Slightly higher confidence when multiple signal words appear
                confidence = min(0.98, conf + 0.02 * (len(hits) - 1))
                idx = t.find(hits[0])
                start = max(0, idx - 12)
                end = min(len(cleaned_text), idx + len(hits[0]) + 18)
                evidence = cleaned_text[start:end].strip()
                break

    # Explicitly catch vague/ambiguous phrases even if a positive word like "theek" appears
    vague_markers = ["expected something else", "samajh nahi", "average experience", "okayish", "mixed feelings", "not what i expected", "unsure"]
    if any(vm in t for vm in vague_markers):
        matched_cat = "Unclear Complaint"
        confidence = 0.44

    artisan = artisan_hint if artisan_hint in ALLOWED_ARTISAN_GROUPS else "Unknown"
    if artisan == "Unknown":
        if "pottery" in t or "mug" in t or "bowl" in t or "vase" in t:
            artisan = "Blue Pottery"
        elif "bedsheet" in t or "kurta" in t or "dupatta" in t or "kapda" in t:
            artisan = "Block Print Textiles"
        elif "zari" in t or "gota" in t or "clutch" in t:
            artisan = "Zari Embroidery"
        elif "wood" in t or "sheesham" in t or "carved" in t:
            artisan = "Wooden Handicrafts"
        elif "brass" in t or "diya" in t or "thali" in t:
            artisan = "Brass & Metalwork"

    return {
        "category": matched_cat,
        "artisan_group": artisan,
        "product": product_hint or "Handicraft Item",
        "language": language,
        "confidence": round(confidence, 2),
        "evidence_quote": evidence,
        "needs_human_review": confidence < threshold or matched_cat == "Unclear Complaint",
    }


def _parse_json_safe(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()
    return json.loads(text)


def _call_llm_json(prompt_text: str) -> dict:
    """Call Gemini or OpenAI-compatible (Inception Labs, OpenAI, Groq) REST API with 1 retry."""
    if LLM_PROVIDER in {"openai", "inception", "groq"}:
        url = f"{LLM_BASE_URL}/chat/completions"
        headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
        payload = {
            "model": LLM_MODEL,
            "messages": [{"role": "user", "content": prompt_text}],
            "response_format": {"type": "json_object"},
            "temperature": 0.1,
        }
        with httpx.Client(timeout=45.0) as client:
            for attempt in range(2):
                resp = client.post(url, headers=headers, json=payload)
                if resp.status_code == 400:
                    payload.pop("response_format", None)
                    resp = client.post(url, headers=headers, json=payload)
                if resp.status_code >= 500 and attempt == 0:
                    time.sleep(0.5)
                    continue
                resp.raise_for_status()
                data = resp.json()
                return _parse_json_safe(data["choices"][0]["message"]["content"])

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{LLM_MODEL}:generateContent"
    headers = {"x-goog-api-key": LLM_API_KEY, "Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
    }
    with httpx.Client(timeout=45.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
    return _parse_json_safe(raw_text)


def classify_and_extract(cleaned_text: str, artisan_hint: str = "", product_hint: str = "", threshold: float = CONFIDENCE_THRESHOLD) -> dict:
    """Stage 2: Classify complaint, extract metadata, assign confidence, and run Gate 2."""
    engine_source = "demo"
    if LLM_PROVIDER in {"gemini", "openai", "inception", "groq"} and LLM_API_KEY:
        tmpl = prompt_store.get("stage2_classify")
        prompt_text = (
            f"Role: {tmpl['role']}\n"
            f"Context: {tmpl['context']}\n"
            f"Task: {tmpl['task']}\n"
            f"Constraints:\n- " + "\n- ".join(tmpl["constraints"]) + "\n"
            f"Allowed Categories: {ALLOWED_CATEGORIES}\n"
            f"Allowed Artisan Groups: {ALLOWED_ARTISAN_GROUPS}\n"
            f"Confidence Threshold: {threshold}\n"
            f"Format: {tmpl['format']}\n\n"
            f"CLEANED_REVIEW_TEXT: {cleaned_text}\n"
            f"ARTISAN_GROUP_HINT: {artisan_hint or 'None'}\n"
            f"PRODUCT_HINT: {product_hint or 'None'}"
        )
        try:
            result = _call_llm_json(prompt_text)
            engine_source = f"{LLM_PROVIDER}:{LLM_MODEL}"
        except Exception:
            # Safe fallback so demo never crashes on network/quota error
            result = _demo_classify(cleaned_text, artisan_hint, product_hint, threshold)
            engine_source = "demo-fallback"
    else:
        result = _demo_classify(cleaned_text, artisan_hint, product_hint, threshold)

    # Gate 2 validation: enforce schema + category enum + confidence bounds
    cat = result.get("category", "Unclear Complaint")
    if cat not in ALLOWED_CATEGORIES:
        cat = "Unclear Complaint"
    conf = float(result.get("confidence", 0.5))
    conf = max(0.0, min(1.0, round(conf, 2)))
    needs_hr = bool(result.get("needs_human_review", False)) or conf < threshold or cat == "Unclear Complaint"

    return {
        "category": cat,
        "artisan_group": result.get("artisan_group") if result.get("artisan_group") in ALLOWED_ARTISAN_GROUPS else (artisan_hint or "Unknown"),
        "product": result.get("product") or product_hint or "Handicraft Item",
        "language": result.get("language", "Hinglish"),
        "confidence": conf,
        "evidence_quote": result.get("evidence_quote", "")[:120],
        "needs_human_review": needs_hr,
        "gate2_valid_json": True,
        "engine_source": engine_source,
    }


def generate_reply(cleaned_text: str, category: str, artisan_group: str, language: str) -> dict:
    """Stage 4: Draft polite, policy-safe reply matching customer's language."""
    requires_approval = category in {"Product Damage", "Wrong Item", "Unclear Complaint"}

    if LLM_PROVIDER in {"gemini", "openai", "inception", "groq"} and LLM_API_KEY:
        tmpl = prompt_store.get("stage4_reply")
        prompt_text = (
            f"Role: {tmpl['role']}\n"
            f"Context: {tmpl['context']}\n"
            f"Task: {tmpl['task']}\n"
            f"Constraints:\n- " + "\n- ".join(tmpl["constraints"]) + "\n"
            f"Format: {tmpl['format']}\n\n"
            f"CLEANED_REVIEW_TEXT: {cleaned_text}\n"
            f"CATEGORY: {category}\n"
            f"ARTISAN_GROUP: {artisan_group}\n"
            f"LANGUAGE: {language}"
        )
        try:
            res = _call_llm_json(prompt_text)
            return {
                "reply_draft": res.get("reply_draft", ""),
                "tone": res.get("tone", "empathetic"),
                "requires_approval": bool(res.get("requires_approval", requires_approval)),
            }
        except Exception:
            pass

    if category == "Positive Feedback":
        reply = (
            f"Aapke pyaare feedback ke liye shukriya! Humein khushi hai ki aapko hamara {artisan_group} product pasand aaya. "
            "ZariBazaar ke artisans ka support karne ke liye dhanyavaad."
            if language == "Hinglish"
            else f"Thank you so much for your wonderful feedback! We are delighted you loved our {artisan_group} craft."
        )
        return {"reply_draft": reply, "tone": "appreciative", "requires_approval": False}

    hinglish_templates = {
        "Product Damage": f"Humein behad khed hai ki aapka {artisan_group} item damaged condition mein pahuncha. Kripya apni order details aur photo humari support team ko bhejein taaki hum isse jaldi check aur resolve kar sakein.",
        "Material Quality": f"Aapke feedback ke liye dhanyavaad. Hum {artisan_group} ke material quality par aayi dikkat ke liye maafi chahte hain aur isse apni quality team ke saath share kar rahe hain—kripya support team se connect karein.",
        "Colour Mismatch": f"Humein afsos hai ki {artisan_group} product ka colour aapki expectation se alag tha. Kripya humari support team ko product photo share karein taaki hum aage ki sahayata kar sakein.",
        "Stitching & Finishing": f"Finishing aur stitching ko lekar hui asuvidha ke liye hum maafi chahte hain. Humne yeh feedback apne {artisan_group} team ko bhej diya hai; kripya support par sampark karein.",
        "Delivery Delay": f"Aapka {artisan_group} order samay par na pahunchane ke liye hum maafi chahte hain. Hum apne courier partner ke saath delivery timeline improve karne par kaam kar rahe hain.",
        "Wrong Item": f"Galat {artisan_group} item bheje jaane ke liye humein behad khed hai. Kripya received item ki photo humari support team ke saath share karein taaki hum sahi resolution de sakein.",
        "Unclear Complaint": f"Aapke feedback ke liye dhanyavaad. Hum samajhna chahte hain ki aapke {artisan_group} order mein kya dikkat rahi—kripya thodi aur detail humari support team ko share karein.",
    }
    english_templates = {
        "Product Damage": f"We sincerely apologize that your {artisan_group} item arrived damaged. Please share photos and your order details with our support team so we can review and assist promptly.",
        "Unclear Complaint": f"Thank you for sharing your review. Could you please tell our support team a bit more about what felt off with your {artisan_group} item so we can help?",
    }

    reply = (
        english_templates.get(category)
        if language == "English" and category in english_templates
        else hinglish_templates.get(category, hinglish_templates["Unclear Complaint"])
    )
    return {"reply_draft": reply, "tone": "empathetic", "requires_approval": requires_approval}


def compute_analytics(records: list[dict]) -> dict:
    """Stage 3 & 4: Compute counts, verification checks, and top complaints per artisan group."""
    total = len(records)
    analyzed = [r for r in records if r.get("stage2")]

    ai_counts = Counter(r["stage2"]["category"] for r in analyzed)
    final_counts = Counter(r.get("final_category") or r["stage2"]["category"] for r in analyzed)

    verification_table = []
    mismatches = 0
    for cat in ALLOWED_CATEGORIES:
        ai_c = ai_counts.get(cat, 0)
        formula_c = final_counts.get(cat, 0)
        diff = ai_c - formula_c
        if diff != 0:
            mismatches += 1
        verification_table.append({
            "category": cat,
            "ai_count": ai_c,
            "formula_count": formula_c,
            "difference": diff,
            "status": "Verified Match" if diff == 0 else "Human Adjusted",
        })

    # Answer Business Question: "What are the top quality complaints for each artisan group?"
    artisan_complaints: dict[str, Counter] = defaultdict(Counter)
    artisan_totals: Counter = Counter()
    for r in analyzed:
        ag = r.get("final_artisan_group") or r["stage2"]["artisan_group"]
        cat = r.get("final_category") or r["stage2"]["category"]
        artisan_totals[ag] += 1
        if cat != "Positive Feedback":
            artisan_complaints[ag][cat] += 1

    artisan_rankings = []
    for ag in ALLOWED_ARTISAN_GROUPS:
        if ag == "Unknown" and artisan_totals[ag] == 0:
            continue
        counts = artisan_complaints.get(ag, Counter())
        ranked = [{"category": c, "count": n} for c, n in counts.most_common()]
        top_complaint = ranked[0]["category"] if ranked else "None"
        top_count = ranked[0]["count"] if ranked else 0
        artisan_rankings.append({
            "artisan_group": ag,
            "total_reviews": artisan_totals[ag],
            "total_complaints": sum(counts.values()),
            "top_complaint": top_complaint,
            "top_complaint_count": top_count,
            "breakdown": ranked,
        })

    human_queue = [r for r in analyzed if r["stage2"]["needs_human_review"] and r.get("human_status") == "Pending"]
    human_resolved = [r for r in analyzed if r.get("human_status") in {"Approved", "Overridden"}]
    pii_cleaned_count = sum(1 for r in records if r.get("stage1") and r["stage1"].get("pii_detected"))

    return {
        "kpis": {
            "total_reviews": total,
            "cleaned_reviews": sum(1 for r in records if r.get("stage1")),
            "pii_redacted_reviews": pii_cleaned_count,
            "analyzed_reviews": len(analyzed),
            "pending_human_review": len(human_queue),
            "resolved_human_review": len(human_resolved),
            "count_mismatches": mismatches,
        },
        "verification_table": verification_table,
        "artisan_rankings": artisan_rankings,
    }
