"""Preliminary, editable title filter so alerts are not buried in GP/nursing noise.
This is NOT the suitability score (that is Phase 5). Everything is in config.json.
Words match as whole words, so 'led' does not match 'skilled'."""
import re


def _has(word, text):
    return re.search(r"(?<![a-z0-9])" + re.escape(word.lower()) + r"(?![a-z0-9])", text) is not None


def passes(job, cfg):
    f = cfg.get("alert_filter", {})
    if not f.get("enabled", True):
        return True, "filter off"
    text = (job.get("title") or "").lower()
    for bad in f.get("exclude_title_words", []):
        if _has(bad, text):
            return False, f"excluded word '{bad}'"
    inc = f.get("include_title_words", [])
    if not inc:
        return True, "no include list"
    for good in inc:
        if _has(good, text):
            return True, f"matched '{good}'"
    return False, "no include word in title"
