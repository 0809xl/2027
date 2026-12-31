"""Live Google Sheets visitor logger with sequential numerical indexing.

Supports two live Google Sheets connection modes (checked in order):
1. Google Service Account via ``gspread`` (configured in ``.streamlit/secrets.toml``
   under ``[gcp_service_account]`` + ``gsheet_url`` / ``gsheet_id``).
2. Google Apps Script Web App Webhook (configured via ``gsheet_webhook_url`` in
   ``.streamlit/secrets.toml`` or ``GSHEET_WEBHOOK_URL`` env var).

If neither is configured yet, falls back gracefully to a local gitignored CSV
(``visitors_log.csv``) so the app never crashes while still tracking sequential
user indices locally.
"""

from __future__ import annotations

import csv
import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import request as urlrequest

from portal import LanguageCode, current_portal_time

logger = logging.getLogger(__name__)

HEADERS = [
    "Index",
    "Name",
    "Language",
    "Portal",
    "Timestamp (UTC+8)",
    "Device Type",
    "Brand",
    "Model",
    "OS",
]
LOCAL_CSV_PATH = Path(__file__).resolve().parent / "visitors_log.csv"


@dataclass(frozen=True)
class LogResult:
    """Outcome of recording a visitor entry."""

    backend: str
    index: int | None
    ok: bool
    detail: str = ""


def _read_secret(key: str, default: Any = None) -> Any:
    """Read a key from Streamlit secrets without failing outside Streamlit."""
    try:
        import streamlit as st

        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.environ.get(key.upper(), default)


def _next_numeric_index(col_values: list[str]) -> int:
    """Compute the next sequential integer index from column A values."""
    highest = 0
    for val in col_values[1:]:  # Skip header row
        try:
            num = int(str(val).strip())
            if num > highest:
                highest = num
        except ValueError:
            continue
    # Also respect non-empty rows in case older rows lacked numbers
    non_empty_data_rows = max(0, len([v for v in col_values[1:] if str(v).strip()]))
    return max(highest, non_empty_data_rows) + 1


def _append_via_gspread(
    name: str,
    language_label: str,
    portal_label: str,
    timestamp_str: str,
    device_type: str,
    brand: str,
    model: str,
    os_name: str,
) -> LogResult | None:
    """Append a sequentially indexed row via gspread + Service Account if configured."""
    sa_info = _read_secret("gcp_service_account")
    if not sa_info:
        sa_json_env = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
        if sa_json_env:
            sa_info = json.loads(sa_json_env)
    if not sa_info:
        return None

    sheet_url = _read_secret("gsheet_url")
    sheet_id = _read_secret("gsheet_id")
    worksheet_name = _read_secret("gsheet_worksheet")

    if not sheet_url and not sheet_id:
        return LogResult(
            backend="gspread",
            index=None,
            ok=False,
            detail="Missing gsheet_url or gsheet_id in secrets.",
        )

    try:
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        creds_dict = dict(sa_info)
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
        client = gspread.authorize(creds)

        spreadsheet = (
            client.open_by_url(str(sheet_url))
            if sheet_url
            else client.open_by_key(str(sheet_id))
        )
        worksheet = (
            spreadsheet.worksheet(str(worksheet_name))
            if worksheet_name
            else spreadsheet.sheet1
        )

        col_a = worksheet.col_values(1)
        if not col_a:
            worksheet.append_row(HEADERS, value_input_option="USER_ENTERED")
            col_a = [HEADERS[0]]
        else:
            row_1 = worksheet.row_values(1)
            if len(row_1) < len(HEADERS) or row_1[5:9] != HEADERS[5:9]:
                worksheet.update("F1:I1", [HEADERS[5:9]])

        next_idx = _next_numeric_index(col_a)
        worksheet.append_row(
            [
                next_idx,
                name,
                language_label,
                portal_label,
                timestamp_str,
                device_type,
                brand,
                model,
                os_name,
            ],
            value_input_option="USER_ENTERED",
        )
        return LogResult(backend="gspread", index=next_idx, ok=True)
    except Exception as exc:
        return LogResult(backend="gspread", index=None, ok=False, detail=str(exc))


def _append_via_webhook(
    name: str,
    language_label: str,
    portal_label: str,
    timestamp_str: str,
    device_type: str,
    brand: str,
    model: str,
    os_name: str,
) -> LogResult | None:
    """Append a row via a Google Apps Script Web App webhook if configured."""
    webhook_url = _read_secret("gsheet_webhook_url")
    if not webhook_url:
        return None

    clean_url = str(webhook_url).strip()
    summary_parts = [p for p in (brand, model, os_name) if p and p != "Unknown"]
    fallback_summary = (
        f"{device_type} ({' · '.join(summary_parts)})"
        if summary_parts
        else device_type
    )
    payload_dict = {
        "name": name,
        "language": language_label,
        "portal": portal_label,
        "timestamp": timestamp_str,
        "device_type": device_type,
        "brand": brand,
        "model": model,
        "os": os_name,
        "device": fallback_summary,
    }

    try:
        try:
            import requests

            resp = requests.post(
                clean_url,
                json=payload_dict,
                timeout=15,
                allow_redirects=True,
            )
            status_code = resp.status_code
            raw = resp.text
        except ImportError:
            payload_bytes = json.dumps(payload_dict, ensure_ascii=False).encode("utf-8")
            req = urlrequest.Request(
                clean_url,
                data=payload_bytes,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlrequest.urlopen(req, timeout=15) as resp:
                status_code = getattr(resp, "status", 200)
                raw = resp.read().decode("utf-8", errors="ignore")

        if status_code >= 400:
            detail = f"HTTP {status_code}: {raw[:200]}"
            logger.warning("Google Sheets webhook failed: %s", detail)
            return LogResult(backend="webhook", index=None, ok=False, detail=detail)

        # Apps Script errors still return HTTP 200 HTML; require valid JSON with ok=True
        try:
            body = json.loads(raw)
        except Exception:
            detail = f"Non-JSON webhook response (check Apps Script deployment): {raw[:200]}"
            logger.warning("Google Sheets webhook error: %s", detail)
            return LogResult(backend="webhook", index=None, ok=False, detail=detail)

        if not isinstance(body, dict) or not body.get("ok"):
            detail = str(body.get("error") if isinstance(body, dict) else body)
            logger.warning("Google Sheets webhook rejected write: %s", detail)
            return LogResult(backend="webhook", index=None, ok=False, detail=detail)

        parsed_index = int(body["index"]) if "index" in body else None
        return LogResult(backend="webhook", index=parsed_index, ok=True)
    except Exception as exc:
        logger.warning("Google Sheets webhook exception: %s", exc)
        return LogResult(backend="webhook", index=None, ok=False, detail=str(exc))


def _append_local_csv(
    name: str,
    language_label: str,
    portal_label: str,
    timestamp_str: str,
    device_type: str,
    brand: str,
    model: str,
    os_name: str,
    csv_path: Path = LOCAL_CSV_PATH,
) -> LogResult:
    """Fallback local CSV logger keeping sequential numerical order."""
    try:
        col_a: list[str] = []
        file_exists = csv_path.exists() and csv_path.stat().st_size > 0
        if file_exists:
            with csv_path.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.reader(fh)
                for row in reader:
                    col_a.append(row[0] if row else "")

        next_idx = _next_numeric_index(col_a) if col_a else 1
        with csv_path.open("a", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            if not file_exists:
                writer.writerow(HEADERS)
            writer.writerow(
                [
                    next_idx,
                    name,
                    language_label,
                    portal_label,
                    timestamp_str,
                    device_type,
                    brand,
                    model,
                    os_name,
                ]
            )

        return LogResult(backend="local_csv", index=next_idx, ok=True)
    except Exception as exc:
        return LogResult(backend="local_csv", index=None, ok=False, detail=str(exc))


def log_visitor(
    name: str,
    language: LanguageCode,
    portal_status: str,
    device_type: str = "Unknown",
    brand: str = "Unknown",
    model: str = "Unknown",
    os_name: str = "Unknown",
    csv_path: Path = LOCAL_CSV_PATH,
) -> LogResult:
    """Record a visitor's name and device details with the next sequential index.

    Tries live Google Sheets (gspread Service Account, then Apps Script Webhook),
    and always falls back safely to local CSV if Google Sheets is not configured.
    """
    cleaned_name = name.strip()
    if not cleaned_name:
        return LogResult(backend="none", index=None, ok=False, detail="Empty name")

    language_label = "中文" if language == "zh" else "English"
    portal_map = {
        "newyear_open": "New Year 2027",
        "cny_open": "CNY 2027",
        "before_open": "Before Opening",
        "cny_unavailable": "CNY Waiting",
    }
    portal_label = portal_map.get(portal_status, portal_status)
    timestamp_str = current_portal_time().strftime("%Y-%m-%d %H:%M:%S")
    dt_clean = (device_type or "Unknown").strip() or "Unknown"
    brand_clean = (brand or "Unknown").strip() or "Unknown"
    model_clean = (model or "Unknown").strip() or "Unknown"
    os_clean = (os_name or "Unknown").strip() or "Unknown"

    gspread_res = _append_via_gspread(
        cleaned_name,
        language_label,
        portal_label,
        timestamp_str,
        dt_clean,
        brand_clean,
        model_clean,
        os_clean,
    )
    if gspread_res is not None and gspread_res.ok:
        return gspread_res

    webhook_res = _append_via_webhook(
        cleaned_name,
        language_label,
        portal_label,
        timestamp_str,
        dt_clean,
        brand_clean,
        model_clean,
        os_clean,
    )
    if webhook_res is not None and webhook_res.ok:
        return webhook_res

    return _append_local_csv(
        cleaned_name,
        language_label,
        portal_label,
        timestamp_str,
        dt_clean,
        brand_clean,
        model_clean,
        os_clean,
        csv_path=csv_path,
    )
