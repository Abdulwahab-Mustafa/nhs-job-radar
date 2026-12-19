"""Cloud radar: runs on GitHub Actions every ~5 minutes.

* No database - only state/state.json (job references already seen).
* First run = baseline (no alerts).
* Alerts go to Telegram. Token/chat id come from GitHub Secrets.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from radar import classify, config, nhs_feed, telegram

ROOT = Path(__file__).parent
STATE = ROOT / "state" / "state.json"


def utcnow():
    return datetime.now(timezone.utc)


def delay_minutes(pub_iso, at):
    """Minutes between the advert's postDate (UTC) and the moment `at`. None if unknown."""
    if not pub_iso:
        return None
    try:
        dt = datetime.strptime(pub_iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return max(0.0, round((at - dt).total_seconds() / 60, 1))


def delay_summary(lat, since_iso):
    """One-line summary of alert delays recorded since `since_iso` (empty string if none)."""
    vals = sorted(v[1] for v in lat.values() if v[0] >= since_iso and v[1] is not None)
    if not vals:
        return ""
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    return (f"\n⏱ Alert delay (posted → alert), last 24h: median {med:.0f} min, "
            f"slowest {vals[-1]:.0f} min, from {n} alerts.")


def load_state(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def save_state(path, st):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(st, indent=1, sort_keys=True), encoding="utf-8")


def run(state_path=STATE, from_file=None, send=None, now=None):
    cfg = config.load()
    cc = cfg["cloud"]
    clock = (lambda: now) if now else utcnow      # injected time is only for tests
    now = now or utcnow()
    send = send or telegram.send
    st = load_state(state_path)
    baseline = st is None
    if baseline:
        st = {"seen": {}, "failures": 0, "heartbeat_date": "", "created": now.isoformat(timespec="seconds")}
    lat = st.setdefault("latency", {})            # ref -> [alert time, delay in minutes]

    params = dict(cfg["poll"])
    if not baseline:
        params["publishedFrom"] = (now - timedelta(hours=cc["window_hours"])).strftime("%Y-%m-%dT%H:%M:%S")

    # ---- fetch ----
    try:
        if from_file:
            _, _, jobs = nhs_feed.parse(Path(from_file).read_bytes())
        else:
            jobs = nhs_feed.fetch_all(params, max_pages=cc["baseline_pages"] if baseline else 5, delay=0.5)
    except Exception as e:
        st["failures"] = st.get("failures", 0) + 1
        print(f"! fetch failed ({st['failures']} in a row): {e}")
        if st["failures"] == cc["failure_alert_after"] and telegram.configured():
            try:
                send(f"⚠️ NHS job radar: the NHS Jobs feed has failed {st['failures']} times in a row. I keep retrying.")
            except Exception as e2:
                print(f"! could not send failure notice: {e2}")
        save_state(state_path, st)
        return {"ok": False}

    recovered = st.get("failures", 0) >= cc["failure_alert_after"]
    st["failures"] = 0

    # ---- process ----
    stats = {"fetched": len(jobs), "new": 0, "alerted": 0, "skipped": 0, "pending": 0}
    seen = st["seen"]
    stamp = now.isoformat(timespec="seconds")
    for j in jobs:
        ref = j["external_ref"]
        if ref in seen:
            continue
        stats["new"] += 1
        if baseline:
            seen[ref] = stamp + "|b"
            continue
        ok, why, info = classify.evaluate(j, cfg)
        if not ok:
            seen[ref] = stamp + "|s"
            stats["skipped"] += 1
            print(f" skip  {j['title']} | {why}")
            continue
        if not cc.get("alerts_enabled", True):          # mute switch: still polls, never writes to the group
            seen[ref] = stamp + "|s"
            stats["skipped"] += 1
            print(f" muted {j['title']} | cloud alerts are off")
            continue
        if stats["alerted"] >= cc["max_alerts_per_run"]:
            stats["pending"] += 1          # leave unseen; next run retries
            continue
        try:
            if not telegram.configured():
                raise RuntimeError("Telegram secrets are not set")
            send(telegram.format_job(j, info=info) + "\n<i>☁️ via cloud radar</i>",
                 ("View job", j["url"]) if j.get("url") else None)
            sent_at = clock()
            seen[ref] = stamp + "|a"
            stats["alerted"] += 1
            d = delay_minutes(j.get("pub_date"), sent_at)
            lat[ref] = [sent_at.isoformat(timespec="seconds"), d]
            print(f" ALERT {j['title']} | {j['employer']} | delay {d} min after posting")
        except Exception as e:
            stats["pending"] += 1
            print(f" ! send failed for {ref}: {e}")

    # ---- housekeeping ----
    cutoff = (now - timedelta(days=cc["keep_days"])).isoformat(timespec="seconds")
    st["seen"] = {k: v for k, v in seen.items() if v.split("|")[0] >= cutoff}
    st["latency"] = {k: v for k, v in lat.items() if v[0] >= cutoff}

    # daily heartbeat so you know the radar is alive
    today = now.strftime("%Y-%m-%d")
    if (not baseline and now.hour >= cc["heartbeat_utc_hour"]
            and st.get("heartbeat_date") != today and telegram.configured()):
        day_ago = (now - timedelta(hours=24)).isoformat(timespec="seconds")
        recent = [v for v in st["seen"].values() if v.split("|")[0] >= day_ago]
        n_alert = sum(1 for v in recent if v.endswith("|a"))
        try:
            send(f"✅ Radar alive. Last 24h: {len(recent)} new medical adverts seen, {n_alert} alerts sent."
                 + delay_summary(st["latency"], day_ago)
                 + ("\n(Feed had a problem earlier and has recovered.)" if recovered else ""))
            st["heartbeat_date"] = today
        except Exception as e:
            print(f"! heartbeat failed: {e}")

    save_state(state_path, st)
    mode = "BASELINE (no alerts)" if baseline else "poll"
    print(f"[{mode}] {stats}")
    return {"ok": True, **stats}


if __name__ == "__main__":
    ff = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--file" else None
    run(from_file=ff)
    sys.exit(0)
