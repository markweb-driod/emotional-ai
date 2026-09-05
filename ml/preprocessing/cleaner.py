"""Text preprocessing and safety cleaning module.
Handles text normalization, contraction expansion, and privacy/PII masking.
"""

import re
import html

CONTRACTIONS = {
    "can't": "cannot",
    "won't": "will not",
    "n't": " not",
    "'re": " are",
    "'s": " is",
    "'d": " would",
    "'ll": " will",
    "'t": " not",
    "'ve": " have",
    "'m": " am",
}

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(r"(\+?\d{1,4}?[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?[\d.-]{7,13}")
IP_REGEX = re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")


def expand_contractions(text: str) -> str:
    """Expands common English contractions."""
    lower_text = text
    for contraction, expansion in CONTRACTIONS.items():
        lower_text = re.sub(re.escape(contraction), expansion, lower_text, flags=re.IGNORECASE)
    return lower_text


def mask_pii(text: str) -> str:
    """Masks sensitive personally identifiable information (emails, phone numbers, IPs)."""
    text = EMAIL_REGEX.sub("[REDACTED_EMAIL]", text)
    text = PHONE_REGEX.sub("[REDACTED_PHONE]", text)
    text = IP_REGEX.sub("[REDACTED_IP]", text)
    return text


def clean_text_for_ml(text: str, mask_sensitive: bool = True) -> str:
    """Cleans and standardizes raw text for model inference and training."""
    if not text:
        return ""
    text = html.unescape(text)
    if mask_sensitive:
        text = mask_pii(text)
    text = expand_contractions(text)
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s.,!?'\"]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
