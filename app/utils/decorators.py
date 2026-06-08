"""
Route decorators for authentication.
- login_required: must be logged in
- admin_required: must be admin
- guest_only: only for visitors (not logged in)
"""

from functools import wraps
from flask import session, redirect, url_for, flash, request


def login_required(f):
    """Redirect to login if user is not authenticated."""

    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to access the dashboard.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    """Require admin role."""

    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        if session.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("dashboard.home"))
        return f(*args, **kwargs)

    return decorated


def guest_only(f):
    """If already logged in, redirect to dashboard (for login/register pages)."""

    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" in session:
            return redirect(url_for("dashboard.home"))
        return f(*args, **kwargs)

    return decorated
