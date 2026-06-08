"""Admin panel — users, logs, system overview."""

from flask import Blueprint, render_template, session

from app.services.admin_service import AdminService
from app.utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__)
admin_service = AdminService()


@admin_bp.route("/")
@admin_required
def admin_home():
    overview = admin_service.get_system_overview()
    return render_template(
        "admin/index.html",
        overview=overview,
        active_page="admin",
    )


@admin_bp.route("/users")
@admin_required
def manage_users():
    users = admin_service.list_users()
    return render_template(
        "admin/users.html",
        users=users,
        active_page="admin",
    )


@admin_bp.route("/logs")
@admin_required
def view_logs():
    logs = admin_service.get_activity_logs(limit=100)
    return render_template(
        "admin/logs.html",
        logs=logs,
        active_page="admin",
    )
