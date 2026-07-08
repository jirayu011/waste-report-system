from datetime import date

from flask import Blueprint, render_template, request

from services.report_service import daily_report

daily_bp = Blueprint("daily", __name__, url_prefix="/daily")


@daily_bp.route("/")
def index():
    selected_date = request.args.get("date")
    store = request.args.get("store", "")
    return render_template("daily.html", report=daily_report(selected_date, store), store=store, today=date.today().isoformat(), active_page="daily")
