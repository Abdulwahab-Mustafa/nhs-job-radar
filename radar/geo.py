"""Rough UK nation guess from a postcode area. Marked as 'inferred' - not authoritative."""
import re

WALES = {"CF", "NP", "SA", "LL", "LD"}
SCOTLAND = {"AB", "DD", "DG", "EH", "FK", "G", "HS", "IV", "KA", "KW", "KY",
            "ML", "PA", "PH", "ZE"}
NI = {"BT"}
AMBIGUOUS = {"SY", "CH", "HR", "TD", "CA", "LD"}  # straddle borders

_PC = re.compile(r"\b([A-Z]{1,2})\d[A-Z\d]?\s*\d[A-Z]{2}\b", re.I)


def postcode_area(text):
    m = _PC.search(text or "")
    return m.group(1).upper() if m else None


def guess_nation(location_text):
    area = postcode_area(location_text)
    if not area:
        return "Unknown"
    if area in NI:
        return "Northern Ireland"
    if area in SCOTLAND:
        return "Scotland"
    if area in WALES:
        return "Wales"
    if area in AMBIGUOUS:
        return "England/Wales border (check)"
    return "England"
