"""NHS Jobs public search XML endpoint (documented by NHSBSA, API spec v1.07).

Uses /api/v1/search_xml because it carries location, salary, contract type and
job reference, which the RSS version does not.
"""
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from . import geo

BASE = "https://www.jobs.nhs.uk/api/v1/search_xml"
USER_AGENT = "personal-nhs-job-alert/0.2 (personal non-commercial use)"


def build_url(params):
    return BASE + ("?" + urllib.parse.urlencode(params, safe=",") if params else "")


def fetch(url, timeout=30, retries=2):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except Exception as e:
            last = e
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Could not fetch {url}: {last}")


def _text(el, tag):
    c = el.find(tag)
    return (c.text or "").strip() if c is not None and c.text else None


def parse(xml_bytes):
    """Return (total_pages, total_results, [job dicts])."""
    root = ET.fromstring(xml_bytes)
    if root.tag != "nhsJobs":
        raise ValueError(f"Unexpected root tag <{root.tag}> - not an NHS Jobs feed?")
    total_pages = int(_text(root, "totalPages") or 0)
    total_results = int(_text(root, "totalResults") or 0)
    jobs = []
    for v in root.findall("vacancyDetails"):
        # Live feed uses <locations><location>; the PDF spec shows <locations><locations>.
        loc_nodes = v.findall("./locations/location") or v.findall("./locations/locations")
        locs = [(l.text or "").strip() for l in loc_nodes]
        ref = _text(v, "reference") or _text(v, "id")
        if not ref:
            continue
        location = " | ".join(x for x in locs if x) or None
        raw = {c.tag: (c.text or "").strip() for c in v if c.tag != "locations"}
        raw["locations"] = locs
        jobs.append({
            "source": "nhs_jobs",
            "external_ref": ref,
            "nhs_id": _text(v, "id"),
            "title": _text(v, "title"),
            "url": _text(v, "url"),
            "description": _text(v, "description"),
            "employer": _text(v, "employer"),
            "location": location,
            "nation": geo.guess_nation(location),
            "salary": _text(v, "salary"),
            "contract_type": _text(v, "type"),
            "pub_date": _text(v, "postDate"),
            "closing_date": _text(v, "closeDate"),
            "raw": raw,
        })
    return total_pages, total_results, jobs


def fetch_all(params, max_pages=10, delay=1.0):
    """Fetch every page for a query (limit=100 per page). Returns list of jobs."""
    out, page = [], 1
    while page <= max_pages:
        q = dict(params, page=page)
        _, body = fetch(build_url(q))
        pages, _, jobs = parse(body)
        out.extend(jobs)
        if page >= pages or not jobs:
            break
        page += 1
        time.sleep(delay)
    return out
