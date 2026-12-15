"""Telegram Bot API helper using only the standard library.

The bot token is read from the TELEGRAM_BOT_TOKEN environment variable or the
local .env file. It is never printed or logged.
"""
import html
import json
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


def format_job(job, owner_name=""):
    """HTML alert text. Scoring comes in Phase 5, so this is a PRELIMINARY alert."""
    head = f"🆕 <b>{_e(job.get('title'))}</b>"
    lines = [
        head,
        f"🏥 {_e(job.get('employer'))}",
        f"📍 {_e(job.get('location'))}  ({_e(job.get('nation'))})",
        f"💷 {_e(job.get('salary'))}   📄 {_e(job.get('contract_type'))}",
        f"⏳ Closes: {_e(job.get('closing_date'))}",
        f"🕒 Posted: {_e((job.get('pub_date') or '')[:16].replace('T', ' '))} UTC",
        f"🔖 Ref: {_e(job.get('external_ref'))}",
        f"🔗 {html.escape(job.get('url') or '')}",
        "<i>Preliminary alert (rule-based filter). Full eligibility score comes later.</i>",
    ]
    return "\n".join(lines)
