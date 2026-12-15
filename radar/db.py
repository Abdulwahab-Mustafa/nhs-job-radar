"""SQLite storage for vacancies. No personal data lives here."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    source        TEXT NOT NULL,
    external_ref  TEXT NOT NULL,
    nhs_id        TEXT,
    title         TEXT,
    url           TEXT,
    description   TEXT,
    employer      TEXT,
    location      TEXT,
    nation        TEXT,
    salary        TEXT,
    contract_type TEXT,
    pub_date      TEXT,
    closing_date  TEXT,
    first_seen    TEXT NOT NULL,
    last_seen     TEXT NOT NULL,
    is_baseline   INTEGER NOT NULL DEFAULT 0,
    content_hash  TEXT,
    raw_json      TEXT,
    UNIQUE (source, external_ref)
);
CREATE INDEX IF NOT EXISTS idx_jobs_first_seen ON jobs(first_seen);
CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT);
"""

FIELDS = ["nhs_id", "title", "url", "description", "employer", "location",
          "nation", "salary", "contract_type", "pub_date", "closing_date"]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path=DB_PATH):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def get_state(conn, key, default=None):
    r = conn.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
    return r["value"] if r else default


def set_state(conn, key, value):
    conn.execute("INSERT INTO state(key,value) VALUES(?,?) "
                 "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
    conn.commit()


def count_jobs(conn):
    return conn.execute("SELECT COUNT(*) c FROM jobs").fetchone()["c"]


def upsert_job(conn, job, baseline=False):
    """Insert or update one job dict. Returns 'new', 'updated' or 'same'.
    A job is identified by (source, external_ref); a re-published advert with a
    new post date is an UPDATE, never a new job."""
    payload = {k: job.get(k) for k in FIELDS}
    h = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    row = conn.execute(
        "SELECT id, content_hash FROM jobs WHERE source=? AND external_ref=?",
        (job["source"], job["external_ref"])).fetchone()
    t = now()
    raw = json.dumps(job.get("raw", {}), ensure_ascii=False)
    if row is None:
        conn.execute(
            f"""INSERT INTO jobs (source, external_ref, {",".join(FIELDS)},
                first_seen, last_seen, is_baseline, content_hash, raw_json)
                VALUES (?,?,{",".join("?" * len(FIELDS))},?,?,?,?,?)""",
            (job["source"], job["external_ref"], *[payload[k] for k in FIELDS],
             t, t, 1 if baseline else 0, h, raw))
        conn.commit()
        return "new"
    if row["content_hash"] != h:
        sets = ",".join(f"{k}=?" for k in FIELDS)
        conn.execute(
            f"UPDATE jobs SET {sets}, last_seen=?, content_hash=?, raw_json=? WHERE id=?",
            (*[payload[k] for k in FIELDS], t, h, raw, row["id"]))
        conn.commit()
        return "updated"
    conn.execute("UPDATE jobs SET last_seen=? WHERE id=?", (t, row["id"]))
    conn.commit()
    return "same"
