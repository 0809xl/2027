"""Persistent live configuration store for the secret `adminedit` panel.

Stores editable portal lock/open times, quick override modes, wish slide texts,
personalized friend notes, and lock-screen notices.

Persistence layers (in priority order):
1. Local JSON file (``portal_config.json``, gitignored) for instant zero-latency
   reads across all sessions on the active server process.
2. Live Google Sheet ``Config`` tab via the existing ``gsheet_webhook_url``
   (Apps Script ``?action=get_config`` / ``action="save_config"``) or ``gspread``
   Service Account so edits survive Streamlit Community Cloud restarts & sleep.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib import parse as urlparse
from urllib import request as urlrequest

logger = logging.getLogger(__name__)

PORTAL_TZ = timezone(timedelta(hours=8))
LOCAL_CONFIG_PATH = Path(__file__).resolve().parent / "portal_config.json"
REMOTE_CACHE_TTL_SEC = 10.0

_cache_lock_ts: float = 0.0
_cached_config: dict[str, Any] | None = None


def get_default_config() -> dict[str, Any]:
    """Return a fresh deep copy of the built-in default portal configuration."""
    return {
        "updated_at": "",
        "schedule": {
            "use_auto_schedule": True,
            "newyear_locked": True,
            "cny_locked": True,
            "newyear_open_at": "2026-12-31 23:00",
            "newyear_close_at": "2027-01-20 23:59",
            "cny_open_at": "2027-02-05 20:00",
        },
        "wishes": {
            "newyear_en": [
                "With that / the 2026 / season ended",
                "Welcome to / 2027",
                "May We",
                "In the / New Year",
                "Have Zero / Worries",
                "Chase Our / Dreams",
                "Pure Joy",
                "Zero / Regrets",
                "Gain Lots / of Pleasant / Memories",
                "And May / Every Wish / Come True",
                "Happy / New Year",
            ],
            "newyear_en_finale": "Happy New Year / 2027",
            "newyear_zh": [
                "2026 / 就此落幕",
                "2027 / 即将登场",
                "愿我们",
                "新的一年",
                "烦恼清零",
                "追逐梦想",
                "纯粹快乐",
                "不留遗憾",
                "收获满满 / 美好回忆",
                "万事胜意",
                "新年快乐",
            ],
            "newyear_zh_finale": "2027 / 新年快乐",
            "cny_en": [
                "Farewell Old / Welcome New",
                "Year of / the Goat / 2027",
                "May You Have",
                "Abundant / Joy",
                "Good / Health",
                "Chase Your / Dreams",
                "Zero / Regrets",
                "Warm Family / Reunions",
                "Prosperity & / Good Fortune",
                "Happy Chinese / New Year",
            ],
            "cny_en_finale": "Happy CNY / 2027",
            "cny_zh": [
                "辞旧迎新",
                "2027 / 羊年大吉",
                "愿你",
                "喜气洋洋",
                "身体健康",
                "追逐梦想",
                "不留遗憾",
                "阖家团圆",
                "万事胜意",
                "恭喜发财",
                "新春快乐",
            ],
            "cny_zh_finale": "2027 / 新春快乐",
        },
        "notes": {
            "newyear_en_body": (
                "I hope you had a pleasant year so far, and had all your dreams come true. "
                "I hope you will have a great year ahead."
            ),
            "newyear_en_sig": "- Liangyu",
            "newyear_zh_body": (
                "希望你这一年过得愉快，所有的梦想都已成真。"
                "愿你在新的一年里一切顺遂、精彩纷呈。"
            ),
            "newyear_zh_sig": "- 亮宇",
            "cny_en_body": (
                "Wishing you a joyful and prosperous Chinese New Year! "
                "May the Year of the Goat bring you good health, heartwarming reunions, "
                "pleasant memories, and all your dreams coming true."
            ),
            "cny_en_sig": "- Liangyu",
            "cny_zh_body": (
                "祝你新春快乐、喜气洋洋！愿你在新的一年里身体健康、阖家团圆、"
                "所有梦想都成真，收获满满的福运与美好回忆。"
            ),
            "cny_zh_sig": "- 亮宇",
            "friends_names": "hilda, presly, presley, miron, alice, renjun, ching hsin, jing xin",
            "friends_en_body": (
                "It has been a great time being friends together, and being with you in a year "
                "full of ups and downs. I hope you have a pleasant year so far, and wish you "
                "a Happy New Year 2027."
            ),
            "friends_en_sig": "- Liangyu",
            "friends_zh_body": (
                "很开心能和你成为朋友，在这个起起伏伏的一年里彼此陪伴。"
                "希望你这一年过得愉快，祝你 2027 新年快乐！"
            ),
            "friends_zh_sig": "- 亮宇",
            "jareth_names": "jareth",
            "jareth_en_body": (
                "It has been a great time being friends together, and being with you in a year "
                "full of ups and downs. You are such a wonderful friend and being with you makes "
                "me feel happy. I hope you have a pleasant year so far, and wish you a Happy New Year 2027."
            ),
            "jareth_en_sig": "- Lots of love, Liangyu",
            "jareth_zh_body": (
                "很开心能和你成为朋友，在这个起起伏伏的一年里彼此陪伴。"
                "你真是一位很棒的朋友，和你在一起总是让我感到非常开心。"
                "希望你这一年过得愉快，祝你 2027 新年快乐！"
            ),
            "jareth_zh_sig": "- 满怀爱意，亮宇",
        },
        "gates": {
            "before_open_en": "This Portal only opens at Dec 31 2026 11PM.",
            "before_open_zh": "此传送门仅于 2026年12月31日 晚上11点 开放。",
            "cny_wait_en_primary": (
                "The New Year Portal has ended, and the Chinese New Year Portal "
                "is temporarily unavailable. Come back on 5 Feb 2027 8PM."
            ),
            "cny_wait_en_secondary": (
                "Wishing you an early Happy Chinese New Year! "
                "May the Year of the Goat bring you abundant joy, good health, "
                "prosperity, and heartwarming reunions with loved ones."
            ),
            "cny_wait_zh_primary": (
                "跨年传送门现已关闭，新春传送门暂未开放。请于 2027年2月5日 晚上8点 再次回来。"
            ),
            "cny_wait_zh_secondary": (
                "提前祝你新春快乐、喜气洋洋！"
                "愿新的一年身体健康、万事如意、阖家团圆、福运满堂。"
            ),
        },
    }


def _read_secret(key: str, default: Any = None) -> Any:
    """Read a key from Streamlit secrets safely."""
    try:
        import streamlit as st

        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.environ.get(key.upper(), default)


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge override onto base without mutating inputs."""
    merged = copy.deepcopy(base)
    if not isinstance(override, dict):
        return merged
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k] = _deep_merge(merged[k], v)
        elif v is not None:
            merged[k] = copy.deepcopy(v)
    return merged


def parse_portal_datetime(value: str, fallback: datetime) -> datetime:
    """Parse 'YYYY-MM-DD HH:MM' (or ISO string) into a UTC+8 timezone-aware datetime."""
    raw = (value or "").strip()
    if not raw:
        return fallback
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            dt = datetime.strptime(raw, fmt)
            return dt.replace(tzinfo=PORTAL_TZ)
        except ValueError:
            continue
    try:
        dt = datetime.fromisoformat(raw)
        return dt.astimezone(PORTAL_TZ) if dt.tzinfo else dt.replace(tzinfo=PORTAL_TZ)
    except ValueError:
        return fallback


def parse_name_list(csv_names: str) -> frozenset[str]:
    """Normalize a comma-separated list of names (adding space-stripped variants for multi-word names)."""
    result: set[str] = set()
    for raw in (csv_names or "").replace("，", ",").split(","):
        norm = " ".join(raw.strip().lower().split())
        if not norm:
            continue
        result.add(norm)
        compact = norm.replace(" ", "")
        if compact != norm:
            result.add(compact)
    return frozenset(result)


def format_slide_lines_for_display(raw_line: str) -> str:
    """Convert editable '/' line-break markers into real '\\n' breaks for Canvas rendering."""
    parts = [p.strip() for p in (raw_line or "").split("/") if p.strip()]
    return "\n".join(parts) if parts else (raw_line or "").strip()


def _read_local_config(path: Path = LOCAL_CONFIG_PATH) -> dict[str, Any] | None:
    try:
        if path.is_file() and path.stat().st_size > 0:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception as exc:
        logger.warning("Failed reading local portal config: %s", exc)
    return None


def _write_local_config(config: dict[str, Any], path: Path = LOCAL_CONFIG_PATH) -> bool:
    try:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
        return True
    except Exception as exc:
        logger.warning("Failed writing local portal config: %s", exc)
        return False


def _fetch_remote_config_via_webhook() -> dict[str, Any] | None:
    webhook_url = _read_secret("gsheet_webhook_url")
    if not webhook_url:
        return None
    clean_url = str(webhook_url).strip()
    sep = "&" if "?" in clean_url else "?"
    target_url = f"{clean_url}{sep}{urlparse.urlencode({'action': 'get_config'})}"

    try:
        try:
            import requests

            resp = requests.get(target_url, timeout=10, allow_redirects=True)
            if resp.status_code >= 400:
                return None
            raw = resp.text
        except ImportError:
            with urlrequest.urlopen(target_url, timeout=10) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")

        body = json.loads(raw)
        if isinstance(body, dict) and body.get("ok") and isinstance(body.get("config"), dict):
            return body["config"]
    except Exception:
        return None
    return None


def _save_remote_config_via_webhook(config: dict[str, Any]) -> tuple[bool, str]:
    webhook_url = _read_secret("gsheet_webhook_url")
    if not webhook_url:
        return (False, "No Google Sheets webhook configured.")
    clean_url = str(webhook_url).strip()
    payload = {
        "action": "save_config",
        "config": config,
        "updated_at": config.get("updated_at", ""),
    }

    try:
        try:
            import requests

            resp = requests.post(clean_url, json=payload, timeout=12, allow_redirects=True)
            status_code = resp.status_code
            raw = resp.text
        except ImportError:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            req = urlrequest.Request(
                clean_url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlrequest.urlopen(req, timeout=12) as resp:
                status_code = getattr(resp, "status", 200)
                raw = resp.read().decode("utf-8", errors="ignore")

        if status_code >= 400:
            return (False, f"HTTP {status_code}")

        body = json.loads(raw)
        if isinstance(body, dict) and body.get("ok") and body.get("saved"):
            return (True, "Synced permanently to Google Sheets (Config tab).")
        return (
            False,
            "Webhook responded without config save support — update Apps Script to New version to persist across cloud restarts.",
        )
    except Exception as exc:
        return (False, f"Cloud sync skipped ({exc})")


def invalidate_config_cache() -> None:
    """Clear the in-memory config cache so the next read loads fresh values."""
    global _cache_lock_ts, _cached_config
    _cache_lock_ts = 0.0
    _cached_config = None


def load_live_config(
    force_refresh: bool = False,
    local_path: Path = LOCAL_CONFIG_PATH,
    allow_remote: bool = True,
) -> dict[str, Any]:
    """Return the active merged portal configuration (defaults + local/cloud overrides)."""
    global _cache_lock_ts, _cached_config

    now_mono = time.monotonic()
    if (
        not force_refresh
        and local_path == LOCAL_CONFIG_PATH
        and _cached_config is not None
        and (now_mono - _cache_lock_ts) < REMOTE_CACHE_TTL_SEC
    ):
        return copy.deepcopy(_cached_config)

    defaults = get_default_config()
    local_cfg = _read_local_config(local_path)
    remote_cfg = _fetch_remote_config_via_webhook() if allow_remote else None

    chosen_override: dict[str, Any] | None = None
    if local_cfg and remote_cfg:
        local_ts = str(local_cfg.get("updated_at") or "")
        remote_ts = str(remote_cfg.get("updated_at") or "")
        chosen_override = remote_cfg if remote_ts >= local_ts else local_cfg
    elif remote_cfg:
        chosen_override = remote_cfg
        _write_local_config(_deep_merge(defaults, remote_cfg), local_path)
    elif local_cfg:
        chosen_override = local_cfg

    merged = _deep_merge(defaults, chosen_override) if chosen_override else defaults
    if local_path == LOCAL_CONFIG_PATH:
        _cached_config = copy.deepcopy(merged)
        # If remote fetch failed while a webhook is configured and no local override exists,
        # retry soon (after 2s) instead of caching defaults for the full TTL.
        if chosen_override is None and allow_remote and _read_secret("gsheet_webhook_url"):
            _cache_lock_ts = now_mono - max(0.0, REMOTE_CACHE_TTL_SEC - 2.0)
        else:
            _cache_lock_ts = now_mono
    return merged


def save_live_config(
    config: dict[str, Any],
    local_path: Path = LOCAL_CONFIG_PATH,
    sync_remote: bool = True,
) -> tuple[bool, str]:
    """Persist edited portal config locally (instant) and to Google Sheets (permanent)."""
    merged = _deep_merge(get_default_config(), config)
    merged["updated_at"] = datetime.now(PORTAL_TZ).strftime("%Y-%m-%d %H:%M:%S")

    local_ok = _write_local_config(merged, local_path)
    invalidate_config_cache()
    if local_path == LOCAL_CONFIG_PATH:
        global _cached_config, _cache_lock_ts
        _cached_config = copy.deepcopy(merged)
        _cache_lock_ts = time.monotonic()

    if sync_remote:
        remote_ok, remote_msg = _save_remote_config_via_webhook(merged)
        if remote_ok:
            return (True, "Saved live & synced permanently to Google Sheets!")
        if local_ok:
            return (
                True,
                f"Saved live right now! (Note: {remote_msg})",
            )
        return (False, remote_msg)

    return (local_ok, "Saved locally." if local_ok else "Failed to write local config.")


def reset_live_config(
    local_path: Path = LOCAL_CONFIG_PATH,
    sync_remote: bool = True,
) -> tuple[bool, str]:
    """Reset all schedule and text overrides back to built-in defaults."""
    return save_live_config(get_default_config(), local_path=local_path, sync_remote=sync_remote)
