"""Extraction du montant et du libellé depuis une phrase libre."""
import re

_AMOUNT = re.compile(r"(\d+(?:[.,]\d+)?)")
_UNITS = re.compile(r"\b(dinars?|dt|tnd|d)\b", re.IGNORECASE)


def parse_expense(text):
    """'taxi 6 dinars' -> (6.0, 'taxi'). Retourne None si aucun montant valide."""
    if not text or not text.strip():
        return None
    match = _AMOUNT.search(text)
    if not match:
        return None
    amount = float(match.group(1).replace(",", "."))
    if amount <= 0:
        return None
    label = text[: match.start()] + " " + text[match.end():]
    label = _UNITS.sub(" ", label)
    label = re.sub(r"\s+", " ", label).strip()
    return amount, (label or "divers")