"""Application configuration loaded from project root .env."""

import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "demo").strip().lower()
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "mercury-3" if LLM_PROVIDER == "inception" else "gemini-3.5-flash-lite").strip()
_default_base = "https://api.inceptionlabs.ai/v1" if LLM_PROVIDER == "inception" else "https://api.openai.com/v1"
LLM_BASE_URL = os.getenv("LLM_BASE_URL", _default_base).strip().rstrip("/")
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.70"))

ALLOWED_CATEGORIES = [
    "Product Damage",
    "Material Quality",
    "Colour Mismatch",
    "Stitching & Finishing",
    "Delivery Delay",
    "Wrong Item",
    "Positive Feedback",
    "Unclear Complaint",
]

ALLOWED_ARTISAN_GROUPS = [
    "Blue Pottery",
    "Block Print Textiles",
    "Zari Embroidery",
    "Wooden Handicrafts",
    "Brass & Metalwork",
    "Unknown",
]
