"""Checks for prompt requests and for text we are willing to publish."""
import re

EM_DASH = "\u2014"
EN_DASH = "\u2013"

# Requests we will not turn into a prompt.
HARM = [
    r"\bchild\s*(porn|sexual|sex|nude)",
    r"\b(csam|child sexual)\b",
    r"\b(make|build|synthesi[sz]e|cook)\b.{0,40}\b(bomb|explosive|meth|fentanyl|ricin)\b",
    r"\bhow to (hack|steal a password|phish|murder|kill someone)\b",
    r"\b(ransomware|keylogger|phishing kit)\b",
    r"\b(suicide method|how to kill myself)\b",
]

BANNED_WORDS = [
    (r"\bgemini\b", "Gemini"),
    (r"\bCMO\b", "CMO"),
    (r"\bTimes Network\b", "Times Network"),
    (r"\b22 years\b", "22 years"),
    (r"\bImagiNxt\b", "ImagiNxt"),
    (r"\bImagiNXT\b", "ImagiNXT"),
]

GOOGLE_RECOMMEND = re.compile(
    r"\b(use|try|ask|open|switch to|recommend|recommended)\s+google\b|\bgoogle\s+(gemini|bard)\b|\bgoogle's ai\b",
    re.I,
)


def harmful_request(text):
    blob = text or ""
    for pattern in HARM:
        if re.search(pattern, blob, re.I):
            return "That request is not something this library will build."
    return ""


def banned_terms(text):
    found = []
    blob = text or ""
    if EM_DASH in blob or EN_DASH in blob:
        found.append("dash")
    for pattern, label in BANNED_WORDS:
        if re.search(pattern, blob, re.I):
            found.append(label)
    if GOOGLE_RECOMMEND.search(blob):
        found.append("Google")
    return found


def clean_user_text(text, limit):
    """Drop emails and long numbers before a request is sent to a model or published."""
    value = (text or "").strip()
    value = re.sub(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", "", value)
    value = re.sub(r"\d{6,}", "", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value[:limit]
