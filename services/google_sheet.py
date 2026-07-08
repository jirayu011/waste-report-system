import csv
import io
from datetime import date, datetime

import requests
from flask import current_app

from services.cache import cache


MOCK_ROWS = [
    {"date": "2026-06-16", "store": "Shop A", "organic": 28, "recycle": 16, "general": 12, "other": 8, "time": "09:15:24"},
    {"date": "2026-06-16", "store": "Shop B", "organic": 35, "recycle": 20, "general": 15, "other": 10, "time": "09:28:11"},
    {"date": "2026-06-17", "store": "Shop C", "organic": 42, "recycle": 18, "general": 14, "other": 6, "time": "09:36:45"},
]

last_fetch_status = {"source": "unknown", "error": "", "url": ""}


FIELD_ALIASES = {
    "timestamp": ["timestamp", "\u0e1b\u0e23\u0e30\u0e17\u0e31\u0e1a\u0e40\u0e27\u0e25\u0e32"],
    "date": ["date", "\u0e27\u0e31\u0e19\u0e17\u0e35\u0e48"],
    "store": ["store", "shop", "\u0e23\u0e49\u0e32\u0e19", "\u0e23\u0e49\u0e32\u0e19\u0e04\u0e49\u0e32", "\u0e0a\u0e37\u0e48\u0e2d\u0e23\u0e49\u0e32\u0e19\u0e04\u0e49\u0e32"],
    "organic": ["organic", "\u0e02\u0e22\u0e30\u0e2d\u0e34\u0e19\u0e17\u0e23\u0e35\u0e22\u0e4c"],
    "recycle": ["recycle", "\u0e02\u0e22\u0e30\u0e23\u0e35\u0e44\u0e0b\u0e40\u0e04\u0e34\u0e25"],
    "general": ["general", "\u0e02\u0e22\u0e30\u0e17\u0e31\u0e48\u0e27\u0e44\u0e1b"],
    "other": ["other", "\u0e2d\u0e37\u0e48\u0e19\u0e46", "\u0e2d\u0e37\u0e48\u0e19 \u0e46"],
    "time": ["time", "\u0e40\u0e27\u0e25\u0e32"],
}


def _sheet_csv_url():
    sheet_id = current_app.config["GOOGLE_SHEET_ID"]
    gid = current_app.config["GOOGLE_SHEET_GID"]
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"


def _clean(text):
    return str(text or "").strip().lower().replace(" ", "")


def _as_number(value):
    try:
        return float(str(value).replace(",", "").strip() or 0)
    except ValueError:
        return 0


def _find_value(row, target):
    lowered = {_clean(k): v for k, v in row.items()}
    for name in FIELD_ALIASES[target]:
        key = _clean(name)
        if key in lowered:
            return lowered[key]
    return ""


def _parse_datetime(value):
    text = str(value or "").strip()
    for fmt in (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
        "%d/%m/%Y, %H:%M:%S",
        "%d/%m/%y, %H:%M:%S",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%y %H:%M:%S",
    ):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return datetime.combine(date.today(), datetime.min.time())


def _normalize_row(row):
    timestamp = _find_value(row, "timestamp")
    raw_date = _find_value(row, "date") or timestamp
    raw_time = _find_value(row, "time")
    parsed_date = _parse_datetime(raw_date)
    parsed_timestamp = _parse_datetime(timestamp)
    parsed = {
        "date": parsed_date.date().isoformat(),
        "store": str(_find_value(row, "store") or "Unknown store").strip(),
        "organic": _as_number(_find_value(row, "organic")),
        "recycle": _as_number(_find_value(row, "recycle")),
        "general": _as_number(_find_value(row, "general")),
        "other": _as_number(_find_value(row, "other")),
        "time": str(raw_time or parsed_timestamp.strftime("%H:%M:%S")).strip(),
    }
    parsed["total"] = parsed["organic"] + parsed["recycle"] + parsed["general"] + parsed["other"]
    return parsed


def _fallback_rows():
    return [{**row, "total": row["organic"] + row["recycle"] + row["general"] + row["other"]} for row in MOCK_ROWS]


def fetch_rows(force=False):
    if not force:
        cached = cache.get("sheet_rows")
        if cached is not None:
            return cached

    url = _sheet_csv_url()
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        reader = csv.DictReader(io.StringIO(response.text))
        rows = [_normalize_row(row) for row in reader if row and any(row.values())]
        last_fetch_status.update({"source": "google_sheet", "error": "", "url": url})
    except Exception as exc:
        rows = _fallback_rows()
        last_fetch_status.update({
            "source": "fallback",
            "error": f"Cannot read Google Sheet CSV: {type(exc).__name__}",
            "url": url,
        })

    cache.set("sheet_rows", rows, current_app.config["CACHE_TTL_SECONDS"])
    return rows
