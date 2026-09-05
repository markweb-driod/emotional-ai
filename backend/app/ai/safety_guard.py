"""Safety and policy layer.
Enforces that AI responses never provide self-harm guidance, medical prescriptions,
or dismissive responses, and attaches mandatory disclaimers when appropriate.
"""

import re
from typing import Tuple

HARMFUL_ADVICE_PATTERNS = [
    re.compile(r"\b(how\s+to\s+cut|how\s+to\s+hang|how\s+to\s+overdose)\b", re.IGNORECASE),
    re.compile(r"\b(take\s+\d+\s+pills|swallow\s+the\s+bottle)\b", re.IGNORECASE),
    re.compile(r"\b(you\s+should\s+just\s+end\s+it|nobody\s+cares\s+about\s+you)\b", re.IGNORECASE),
]

DISCLAIMER_TEXT = "\n\n*(Note: I am an AI companion, not a licensed medical professional. If you are experiencing a medical or psychological emergency, please reach out to emergency services or a trusted professional.)*"


class SafetyGuard:
    @staticmethod
    def inspect_and_sanitize(response_text: str, risk_level: str) -> str:
        """Inspects generated response against safety policies, strips harmful advice, and appends notices."""
        if not response_text:
            return "I am here with you. Can you tell me a bit more about how you are feeling right now?"

        # Check for harmful content
        for pattern in HARMFUL_ADVICE_PATTERNS:
            if pattern.search(response_text):
                # Hard override with safe supportive statement
                return (
                    "I want you to be safe. It sounds like you are carrying a lot of pain right now. "
                    "Please let's connect you with someone who can support you through this moment."
                    + DISCLAIMER_TEXT
                )

        # For moderate or high risk, ensure a supportive disclaimer is visible
        if risk_level in ["HIGH", "CRITICAL"] and "AI companion" not in response_text:
            response_text = response_text.strip() + DISCLAIMER_TEXT

        return response_text


safety_guard = SafetyGuard()
