"""
Dashboard Routes — user stats, charts, recent activity.

SQLite tables:
    url_scans       → ScanRepository (counts, charts, recent scans)
    email_analyses  → EmailRepository (email analysis count)
"""

from flask import Blueprint, jsonify, render_template, session

from app.services.dashboard_service import DashboardService
from app.utils.decorators import login_required

dashboard_bp = Blueprint("dashboard", __name__)
dashboard_service = DashboardService()


@dashboard_bp.route("/")
@login_required
def home():
    """
    GET /dashboard/ — main dashboard with stats and charts from SQLite.
    """
    user_id = session.get("user_id")
    stats = dashboard_service.get_user_stats(user_id)
    recent = dashboard_service.get_recent_activity(user_id, limit=8)
    chart_data = dashboard_service.get_chart_data(user_id)

    return render_template(
        "dashboard/home.html",
        stats=stats,
        recent=recent,
        chart_data=chart_data,
        user_name=session.get("user_name"),
        active_page="dashboard",
    )


@dashboard_bp.route("/api/stats")
@login_required
def dashboard_stats_api():
    """
    JSON API — dashboard statistics from SQLite for the logged-in user.
    """
    user_id = session.get("user_id")
    stats = dashboard_service.get_user_stats(user_id)
    chart_data = dashboard_service.get_chart_data(user_id)

    return jsonify({
        "success": True,
        "stats": stats,
        "charts": chart_data,
    })
