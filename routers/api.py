from flask import Blueprint, jsonify, request

from services.cache import cache
from services.google_sheet import fetch_rows, last_fetch_status
from services.report_service import daily_report, dashboard_report, monthly_report

api_bp = Blueprint("api", __name__)


@api_bp.get("/health")
def health():
    rows = fetch_rows()
    return jsonify({"status": "ok", "records": len(rows), "data_source": last_fetch_status})


@api_bp.get("/dashboard")
def dashboard():
    return jsonify(dashboard_report())


@api_bp.get("/daily")
def daily():
    return jsonify(daily_report(request.args.get("date"), request.args.get("store", "")))


@api_bp.get("/monthly")
def monthly():
    return jsonify(monthly_report(request.args.get("month")))


@api_bp.post("/refresh")
def refresh():
    cache.clear()
    return jsonify({"status": "refreshed", "records": len(fetch_rows(force=True))})
