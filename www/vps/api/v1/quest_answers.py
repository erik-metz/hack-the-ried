"""Answer normalization and keyed hashing for the HackTheRied Quest.

Solutions are stored only as HMAC-SHA256(QUEST_ANSWER_SECRET, normalize(answer)).
The seed script sends plain answers once; the server normalizes and hashes them.
"""

import hashlib
import hmac
import os
import re
import unicodedata
from collections.abc import Iterable
from decimal import Decimal, InvalidOperation

ANSWER_KINDS = ("text", "number")
SECRET_ENV = "QUEST_ANSWER_SECRET"
QUOTES = "\"'`´„“”‚‘’«»‹›"
_WHITESPACE = re.compile(r"\s+")
# Numbers with absurd exponents ("1e999999") would expand to huge strings.
_MAX_EXPONENT = 100


def answer_secret() -> str | None:
    """Return the configured HMAC secret, or None when it is missing."""
    secret = os.getenv(SECRET_ENV, "").strip()
    return secret or None


def normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFKC", value).strip().lower()
    text = _WHITESPACE.sub(" ", text)
    while len(text) >= 2 and text[0] in QUOTES and text[-1] in QUOTES:
        text = text[1:-1].strip()
    return text


def normalize_number(value: str) -> str:
    text = normalize_text(value)
    compact = text.replace(",", ".")
    for removable in (" ", "'", "’"):
        compact = compact.replace(removable, "")
    try:
        number = Decimal(compact)
    except (InvalidOperation, ValueError):
        return text
    if not number.is_finite() or abs(number.adjusted()) > _MAX_EXPONENT:
        return text
    if number.is_zero():
        return "0"
    canonical = format(number.normalize(), "f")
    if "." in canonical:
        canonical = canonical.rstrip("0").rstrip(".")
    return canonical


def normalize(value: str, kind: str) -> str:
    if kind == "number":
        return normalize_number(value)
    if kind == "text":
        return normalize_text(value)
    raise ValueError(f"Unknown answer kind: {kind}")


def answer_hash(secret: str, normalized: str) -> str:
    return hmac.new(secret.encode(), normalized.encode(), hashlib.sha256).hexdigest()


def matches(secret: str, normalized: str, hashes: Iterable[str]) -> bool:
    """Compare against every stored hash without short-circuiting."""
    candidate = answer_hash(secret, normalized)
    result = False
    for stored in hashes:
        result |= hmac.compare_digest(candidate, stored)
    return result
