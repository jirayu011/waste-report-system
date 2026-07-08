from flask import Blueprint, render_template

from services.report_service import dashboard_report

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
def index():
    return render_template("dashboard.html", report=dashboard_report(), active_page="dashboard")
