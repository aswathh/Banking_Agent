import re

PATTERNS = [
    ("EMAIL", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    ("CARD", r"\b\d(?:[ -]?\d){12,15}\b"),
    ("PHONE", r"(?<!\w)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)"),
    ("AADHAAR", r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b"),
    ("PAN", r"\b[A-Za-z]{5}\d{4}[A-Za-z]\b"),
]


def redact(text: str) -> str:
    for label, pattern in PATTERNS:
        text = re.sub(pattern, f"[{label}]", text)
    return text