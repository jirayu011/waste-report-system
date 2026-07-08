from datetime import date

from flask import Blueprint, render_template
from flask import request

from services.report_service import monthly_report

monthly_bp = Blueprint("monthly", __name__, url_prefix="/monthly")


@monthly_bp.route("/")
def index():
    selected_month = request.args.get("month") or date.today().strftime("%Y-%m")
    return render_template("monthly.html", report=monthly_report(selected_month), active_page="monthly")
