"""Telegram Bot API helper using only the standard library.

The bot token is read from the TELEGRAM_BOT_TOKEN environment variable or the
local .env file. It is never printed or logged.
"""
import html
import json
from datetime import datetime, timezone
import urllib.error
import urllib.parse
import urllib.request

from . import env

API = "https://api.telegram.org/bot{token}/{method}"


def configured():
    return bool(env.get("TELEGRAM_BOT_TOKEN") and env.get("TELEGRAM_CHAT_ID"))


def call(method, payload=None, timeout=20):
    token = env.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set (see .env.example)")
    data = json.dumps(payload or {}).encode()
    req = urllib.request.Request(
        API.format(token=token, method=method), data=data,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        # never echo the token: the URL is not included in this message
        raise RuntimeError(f"Telegram HTTP {e.code}: {body[:300]}") from None
    except Exception as e:
        raise RuntimeError(f"Telegram request failed: {type(e).__name__}") from None


def send(text, url_button=None, chat_id=None):
    payload = {
        "chat_id": chat_id or env.get("TELEGRAM_CHAT_ID"),
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if url_button:
        label, url = url_button
        payload["reply_markup"] = {"inline_keyboard": [[{"text": label, "url": url}]]}
    return call("sendMessage", payload)


def _e(x):
    return html.escape(str(x)) if x else "—"


def _zone(name):
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:
        return None


def _city(name):
    return name.split("/")[-1].replace("_", " ")


def posted_line(pub_iso, now=None):
    """Posting time shown in the owner's timezone (TIMEZONE env/secret) plus UK time and age.
    NHS Jobs postDate is UTC (checked against the RSS pubDate, which is GMT)."""
    if not pub_iso:
        return "🕒 Posted: —"
    try:
        dt = datetime.strptime(pub_iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return f"🕒 Posted: {html.escape(pub_iso)} UTC"
    now = now or datetime.now(timezone.utc)
    mine_name = env.get("TIMEZONE") or "UTC"
    mine, uk = _zone(mine_name), _zone("Europe/London")
    parts = []
    if mine is not None and mine_name != "UTC":
        parts.append(f"{dt.astimezone(mine):%a %d %b %H:%M} {_city(mine_name)}")
    else:
        parts.append(f"{dt:%a %d %b %H:%M} UTC")
    if uk is not None:
        parts.append(f"{dt.astimezone(uk):%H:%M} UK")
    mins = int((now - dt).total_seconds() // 60)
    if mins < 0:
        ago = "just now"
    elif mins < 60:
        ago = f"{mins} min ago"
    elif mins < 48 * 60:
        ago = f"{mins // 60} h {mins % 60} min ago"
    else:
        ago = f"{mins // 1440} days ago"
    return f"🕒 Posted: {parts[0]}" + (f" ({parts[1]})" if len(parts) > 1 else "") + f" - {ago}"


def _info_lines(info):
    if not info:
        return []
    st, name = info.get("spec_status"), info.get("spec_name")
    if st == "target":
        spec = f"🎯 Specialty: {_e(name)} (in your list)"
    elif st == "other":
        spec = f"⚪ Specialty: {_e(name)} (not in your list)"
    else:
        spec = "❔ Specialty: not clear from the title"
    lvl = "SHO-level" if info.get("level") == "SHO-level" else "not stated in title - check"
    return [spec, f"📊 Level: {lvl}"]


def format_job(job, owner_name="", info=None):
    """HTML alert text. Scoring comes in Phase 5, so this is a PRELIMINARY alert."""
    head = f"🆕 <b>{_e(job.get('title'))}</b>"
    lines = [
        head,
        f"🏥 {_e(job.get('employer'))}",
        f"📍 {_e(job.get('location'))}  ({_e(job.get('nation'))})",
        f"💷 {_e(job.get('salary'))}   📄 {_e(job.get('contract_type'))}",
        *_info_lines(info),
        f"⏳ Closes: {_e(job.get('closing_date'))}",
        posted_line(job.get("pub_date")),
        f"🔖 Ref: {_e(job.get('external_ref'))}",
        f"🔗 {html.escape(job.get('url') or '')}",
        "<i>Preliminary alert (rule-based filter). Full eligibility score comes later.</i>",
    ]
    return "\n".join(lines)
