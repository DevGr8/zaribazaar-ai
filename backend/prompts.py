"""Editable 6-block Prompt Library stored for pipeline execution and viva demos."""

from copy import deepcopy

DEFAULT_PROMPTS = {
    "stage2_classify": {
        "id": "stage2_classify",
        "title": "Stage 2: Classify, Extract & Confidence Score",
        "version": "v1.2",
        "role": "You are a senior bilingual (Hindi + English) customer review analyst for ZariBazaar in Jaipur.",
        "context": (
            "ZariBazaar sells handicrafts across five artisan groups: Blue Pottery, Block Print Textiles, "
            "Zari Embroidery, Wooden Handicrafts, and Brass & Metalwork."
        ),
        "task": (
            "Read [CLEANED_REVIEW_TEXT] (with optional [ARTISAN_GROUP_HINT]) and classify the complaint "
            "into [ALLOWED_CATEGORIES], confirm the artisan group, extract a short verbatim evidence quote, "
            "detect language (English/Hindi/Hinglish), and assign a confidence score (0.0 to 1.0)."
        ),
        "constraints": [
            "Use ONLY categories from [ALLOWED_CATEGORIES].",
            "Set needs_human_review=true when confidence < [CONFIDENCE_THRESHOLD] or review is vague.",
            "NEGATIVE CONSTRAINT: Do NOT invent causes (such as courier mishandling) or artisan groups not supported by the text.",
        ],
        "examples": [
            {
                "input": "Maine blue pottery vase order kiya tha, par corner toot kar aaya.",
                "output": '{"category":"Product Damage","artisan_group":"Blue Pottery","product":"Vase","language":"Hinglish","confidence":0.95,"evidence_quote":"corner toot kar aaya","needs_human_review":false}',
            },
            {
                "input": "Theek hi tha, expected something else.",
                "output": '{"category":"Unclear Complaint","artisan_group":"Unknown","product":"Unknown","language":"Hinglish","confidence":0.42,"evidence_quote":"expected something else","needs_human_review":true}',
            },
        ],
        "format": '{"category": string, "artisan_group": string, "product": string, "language": string, "confidence": number, "evidence_quote": string, "needs_human_review": boolean}',
    },
    "stage4_reply": {
        "id": "stage4_reply",
        "title": "Stage 4: Customer Reply Generator",
        "version": "v1.1",
        "role": "You are a polite, empathetic customer support specialist at ZariBazaar Jaipur.",
        "context": "A customer submitted [CLEANED_REVIEW_TEXT] classified as [CATEGORY] for [ARTISAN_GROUP].",
        "task": "Write a warm, concise 2-3 sentence reply matching [LANGUAGE] (English or polite Hinglish).",
        "constraints": [
            "Acknowledge the exact issue in [CATEGORY].",
            "Set requires_approval=true for Product Damage, Wrong Item, or Unclear Complaint.",
            "NEGATIVE CONSTRAINT: Do NOT promise automatic cash refunds or compensation amounts, and do NOT include PII.",
        ],
        "examples": [
            {
                "input": "Category=Product Damage, Artisan=Blue Pottery, Language=Hinglish",
                "output": '{"reply_draft":"Humein khed hai ki aapka Blue Pottery item damaged condition mein pahuncha. Kripya apni order details aur photo humari support team ko bhejein taaki hum isse jaldi resolve kar sakein.","tone":"empathetic","requires_approval":true}',
            }
        ],
        "format": '{"reply_draft": string, "tone": string, "requires_approval": boolean}',
    },
}


class PromptStore:
    def __init__(self) -> None:
        self._prompts = deepcopy(DEFAULT_PROMPTS)

    def list_all(self) -> list[dict]:
        return list(self._prompts.values())

    def get(self, prompt_id: str) -> dict | None:
        return self._prompts.get(prompt_id)

    def update(self, prompt_id: str, patch: dict) -> dict | None:
        if prompt_id not in self._prompts:
            return None
        for key in ("version", "role", "context", "task", "constraints", "format"):
            if key in patch and patch[key] is not None:
                self._prompts[prompt_id][key] = patch[key]
        return self._prompts[prompt_id]


prompt_store = PromptStore()
