"""
Authentication Routes — login, registration, logout.

SQLite tables:
    users         → UserRepository (create, find by email)
    activity_logs → UserRepository.log_activity (login, register, logout)
"""

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.services.auth_service import AuthService
from app.utils.decorators import guest_only, login_required

auth_bp = Blueprint("auth", __name__)
auth_service = AuthService()


def _set_session(user: dict) -> None:
    """Persist logged-in user in Flask session."""
    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    session["user_email"] = user["email"]
    session["role"] = user["role"]
    session.permanent = True


@auth_bp.route("/login", methods=["GET", "POST"])
@guest_only
def login():
    """
    GET  /auth/login  → login form
    POST /auth/login  → verify credentials in SQLite, create session
    """
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user, message = auth_service.login(email, password)

        if user:
            _set_session(user)
            flash(message, "success")

            next_page = request.args.get("next") or request.form.get("next")
            if next_page and next_page.startswith("/"):
                return redirect(next_page)
            return redirect(url_for("dashboard.home"))

        flash(message, "danger")

    return render_template(
        "auth/login.html",
        next=request.args.get("next", ""),
    )


@auth_bp.route("/register", methods=["GET", "POST"])
@guest_only
def register():
    """
    GET  /auth/register  → registration form
    POST /auth/register  → insert user into SQLite (hashed password)
    """
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        success, message = auth_service.register(name, email, password, confirm)

        if success:
            flash(message, "success")
            return redirect(url_for("auth.login"))

        flash(message, "danger")

    return render_template("auth/register.html")


@auth_bp.route("/logout")
def logout():
    """GET /auth/logout — clear session, log event to SQLite activity_logs."""
    user_id = session.get("user_id")
    email = session.get("user_email", "")
    auth_service.logout(user_id, email)
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile")
@login_required
def profile():
    """GET /auth/profile — show user profile from SQLite."""
    user = auth_service.get_user_profile(session["user_id"])
    return render_template(
        "auth/profile.html",
        user=user,
        active_page="profile",
    )
