from collections import defaultdict
from datetime import date

from services.google_sheet import fetch_rows


WASTE_KEYS = ("organic", "recycle", "general", "other")


def _matches(row, selected_date=None, store=None):
    if selected_date and row["date"] != selected_date:
        return False
    if store and store.lower() not in row["store"].lower():
        return False
    return True


def list_records(selected_date=None, store=None):
    rows = [row for row in fetch_rows() if _matches(row, selected_date, store)]
    return sorted(rows, key=lambda item: (item["date"], item["time"], item["store"]))


def daily_report(selected_date=None, store=None):
    all_rows = fetch_rows()
    selected_date = selected_date or (max((row["date"] for row in all_rows), default=date.today().isoformat()))
    records = list_records(selected_date, store)
    return {
        "selected_date": selected_date,
        "records": records,
        "summary": summarize(records),
    }


def monthly_report(month=None):
    all_rows = fetch_rows()
    month = month or (max((row["date"][:7] for row in all_rows), default=date.today().strftime("%Y-%m")))
    rows = [row for row in all_rows if row["date"].startswith(month)]
    by_store = defaultdict(lambda: {key: 0 for key in WASTE_KEYS})
    store_names = {}
    for row in rows:
        store_key = row["store"].strip().casefold()
        store_names.setdefault(store_key, row["store"].strip())
        for key in WASTE_KEYS:
            by_store[store_key][key] += row[key]
    store_rows = []
    for store_key, totals in sorted(by_store.items()):
        total = sum(totals.values())
        store_rows.append({"store": store_names[store_key], **totals, "total": total})
    store_rows.sort(key=lambda item: item["total"], reverse=True)
    return {
        "selected_month": month,
        "records": store_rows,
        "raw_records": rows,
        "summary": summarize(rows),
        "chart_rows": store_rows,
        "store_rows": store_rows,
    }


def dashboard_report():
    rows = fetch_rows()
    monthly = monthly_report()
    return {
        "summary": summarize(rows),
        "latest_records": list(reversed(rows[-8:])),
        "monthly": monthly,
        "store_count": len({row["store"] for row in rows}),
    }


def summarize(rows):
    summary = {key: sum(row[key] for row in rows) for key in WASTE_KEYS}
    summary["total"] = sum(summary.values())
    summary["count"] = len(rows)
    return summary
