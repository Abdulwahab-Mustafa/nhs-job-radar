"""Loads config.json, then overlays config.local.json (git-ignored, personal settings)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            _merge(a[k], v)
        else:
            a[k] = v
    return a


def load():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    local = ROOT / "config.local.json"
    if local.exists():
        _merge(cfg, json.loads(local.read_text(encoding="utf-8-sig")))
    return cfg
