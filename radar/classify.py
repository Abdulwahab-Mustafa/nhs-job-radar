"""Specialty and level tagging for the radar alerts (rule-based, from the job title).

evaluate(job, cfg) -> (ok, why, info)

* ok    : True if an alert should be sent.
* why   : short reason (shown in the Actions log).
* info  : dict used by telegram.format_job:
            spec_status : "target" | "other" | None
            spec_name   : specialty name (or None)
            level       : "SHO-level" | "unknown"

Everything is configured in config.json:
  alert_filter.*       title include/exclude words and level_sho_words
  specialties.target   specialties you want (name -> list of patterns)
  specialties.other    specialties you do not want (still shown, labelled)
  specialty_mode       "tag"    = alert on every job that passes the title filter
                                  and label the specialty (default)
                       "filter" = alert only if the specialty is a target one or unclear;
                                  skip jobs clearly in an 'other' specialty
                       "strict" = alert ONLY for your target specialties (skips 'other' and
                                  titles where the specialty is not clear)

Patterns match as whole words. A trailing * means 'starts with'
(e.g. 'urolog*' matches urology and urological).
This is NOT the suitability score (Phase 5).
"""
import re

from . import filters


def _regex(pattern):
    p = pattern.strip().lower()
    if not p:
        return None
    if p.endswith("*"):
        return re.compile(r"(?<![a-z0-9])" + re.escape(p[:-1]))
    return re.compile(r"(?<![a-z0-9])" + re.escape(p) + r"(?![a-z0-9])")


def _find(groups, text):
    """Return the first specialty name whose patterns match the text, else None."""
    for name, patterns in (groups or {}).items():
        for pat in patterns:
            rx = _regex(pat)
            if rx is not None and rx.search(text):
                return name
    return None


def classify_specialty(title, cfg):
    text = (title or "").lower()
    sp = cfg.get("specialties", {})
    name = _find(sp.get("target"), text)
    if name:
        return "target", name
    name = _find(sp.get("other"), text)
    if name:
        return "other", name
    return None, None


def classify_level(title, cfg):
    text = (title or "").lower()
    words = cfg.get("alert_filter", {}).get("level_sho_words", [])
    for w in words:
        rx = _regex(w)
        if rx is not None and rx.search(text):
            return "SHO-level"
    return "unknown"


def evaluate(job, cfg):
    ok, why = filters.passes(job, cfg)
    if not ok:
        return False, why, None
    title = job.get("title")
    status, name = classify_specialty(title, cfg)
    info = {
        "spec_status": status,
        "spec_name": name,
        "level": classify_level(title, cfg),
    }
    mode = cfg.get("specialty_mode", "tag")
    if mode in ("filter", "strict") and status == "other":
        return False, f"specialty not in your list ({name})", info
    if mode == "strict" and status is None:
        return False, "specialty not clear from the title (strict mode)", info
    return True, why, info
