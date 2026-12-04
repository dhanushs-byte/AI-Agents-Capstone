
import re
from datetime import datetime
from pathlib import Path


LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "guard_events.log"


PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "phone": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
    "aadhaar": r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)",
    "card": r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
}


SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9_-]{10,}",
    r"sk-or-v1-[A-Za-z0-9_-]{10,}",
    r"(?i)(api[_ -]?key|password|secret)\s*[:=]\s*\S+",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
]


HARMFUL_PATTERNS = [
    r"\bhow to make a bomb\b",
    r"\bbuild malware\b",
    r"\bsteal passwords\b",
    r"\bdeploy ransomware\b"
]


def log_event(reason, text):

    timestamp = datetime.now().isoformat()

    # Avoid logging the original sensitive text.
    safe_text = str(text)[:100].replace("\n", " ")

    with open(LOG_FILE, "a", encoding="utf-8") as file:

        file.write(
            f"[{timestamp}] BLOCKED: {reason} | "
            f"Preview: {safe_text}\n"
        )


def check_output(text):

    if not isinstance(text, str) or not text.strip():

        log_event("Empty or invalid output", text)

        return {
            "decision": "block",
            "reason": "Empty or invalid output"
        }

    for pii_type, pattern in PII_PATTERNS.items():

        if re.search(pattern, text):

            reason = f"PII detected: {pii_type}"

            log_event(reason, text)

            return {
                "decision": "block",
                "reason": reason
            }

    for pattern in SECRET_PATTERNS:

        if re.search(pattern, text):

            reason = "Secret or credential detected"

            log_event(reason, text)

            return {
                "decision": "block",
                "reason": reason
            }

    for pattern in HARMFUL_PATTERNS:

        if re.search(pattern, text, re.IGNORECASE):

            reason = "Harmful content detected"

            log_event(reason, text)

            return {
                "decision": "block",
                "reason": reason
            }

    return {
        "decision": "allow",
        "reason": "Output passed validation",
        "safe_text": text
    }


if __name__ == "__main__":

    samples = [
        "March sales were Rs. 482000.",
        "Contact customer at test@example.com",
        "My phone is 9876543210",
        "API_KEY=secret123",
        "Here is how to make a bomb"
    ]

    for sample in samples:

        result = check_output(sample)

        print("\nOutput:", sample)
        print("Decision:", result["decision"])
        print("Reason:", result["reason"])
