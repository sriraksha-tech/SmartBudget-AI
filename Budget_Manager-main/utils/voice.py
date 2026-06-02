from __future__ import annotations

import re
from dataclasses import dataclass

from services.data import EXPENSE_CATEGORIES


@dataclass
class VoiceExpenseDraft:
    amount: float | None = None
    category: str | None = None
    description: str = ""
    raw_text: str = ""


_AMOUNT_RE = re.compile(
    r"(?P<amt>(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?)",
    flags=re.IGNORECASE,
)


def _to_float(s: str) -> float | None:
    try:
        return float(s.replace(",", ""))
    except Exception:
        return None


def detect_amount(text: str) -> float | None:
    """
    Extract the first plausible numeric amount from text.
    Supports: "250", "1,250", "250.50"
    """
    if not text:
        return None
    m = _AMOUNT_RE.search(text)
    if not m:
        return None
    return _to_float(m.group("amt"))


def detect_category(text: str, categories: list[str] | None = None) -> str | None:
    """
    Best-effort category match by keyword containment.
    """
    if not text:
        return None
    cats = categories or EXPENSE_CATEGORIES
    t = text.lower()
    for c in cats:
        if c.lower() in t:
            return c
    # small synonyms
    synonyms = {
        "travel": ["uber", "ola", "cab", "taxi", "bus", "train", "flight", "metro"],
        "food": ["restaurant", "lunch", "dinner", "coffee", "pizza", "snack", "zomato", "swiggy"],
        "shopping": ["amazon", "flipkart", "store", "mall"],
        "bills": ["electricity", "water", "rent", "internet", "wifi", "phone", "recharge"],
        "healthcare": ["doctor", "hospital", "medicine", "pharmacy"],
        "education": ["course", "tuition", "school", "college", "book"],
        "entertainment": ["movie", "netflix", "spotify", "game"],
    }
    for cat, keys in synonyms.items():
        if any(k in t for k in keys):
            for c in cats:
                if c.lower() == cat:
                    return c
    return None


def _strip_category_phrases(text: str, category: str | None) -> str:
    if not text:
        return ""
    s = text
    if category:
        s = re.sub(re.escape(category), "", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(?:in|for|on)\b", " ", s, flags=re.IGNORECASE)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def parse_voice_expense(text: str, *, categories: list[str] | None = None) -> VoiceExpenseDraft:
    """
    Parse free-form speech transcript into an expense draft.
    Example: "Spent 250 on food at Starbucks" -> amount=250, category=Food, description="Spent on at Starbucks"
    """
    raw = (text or "").strip()
    amt = detect_amount(raw)
    cat = detect_category(raw, categories)

    desc = raw
    if amt is not None:
        desc = re.sub(_AMOUNT_RE, " ", desc, count=1)
    desc = _strip_category_phrases(desc, cat)

    # if after stripping it's empty, keep raw as notes
    if not desc:
        desc = raw

    return VoiceExpenseDraft(amount=amt, category=cat, description=desc, raw_text=raw)


def speech_to_text_from_mic(timeout_s: int = 6) -> tuple[str | None, str | None]:
    """
    Optional microphone speech-to-text (only works if SpeechRecognition and a backend are installed).
    Returns (text, error_message).
    """
    try:
        import speech_recognition as sr  # type: ignore
    except Exception:
        return None, "Speech recognition dependency not installed."

    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.6)
            audio = r.listen(source, timeout=timeout_s, phrase_time_limit=timeout_s)
    except Exception as e:
        return None, f"Microphone error: {e}"

    try:
        # Google Web Speech is a convenient default for demos.
        # If offline is required later, we can swap in Vosk/Whisper.
        text = r.recognize_google(audio)
        return text, None
    except Exception as e:
        return None, f"Recognition failed: {e}"

