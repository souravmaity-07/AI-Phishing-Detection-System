"""
Email Analyzer Routes — phishing keyword + URL analysis.
"""

from flask import Blueprint, render_template, request, jsonify, session

from app.services.email_service import EmailService
from app.utils.decorators import login_required

email_bp = Blueprint("email", __name__)
email_service = EmailService()


@email_bp.route("/", methods=["GET"])
@login_required
def email_page():
    """Email phishing analyzer page."""
    return render_template(
        "email/email_analyzer.html",
        active_page="email",
    )


@email_bp.route("/analyze", methods=["POST"])
@login_required
def analyze_email():
    """
    API: analyze email content.
    Accepts form fields: sender, subject, body
    """
    subject = request.form.get("subject", "")
    body = request.form.get("body", "")
    sender = request.form.get("sender", "")
    user_id = session.get("user_id")

    result = email_service.analyze(subject, body, sender, user_id=user_id)
    return jsonify(result)


@email_bp.route("/history")
@login_required
def email_history():
    """Past email analyses from SQLite."""
    user_id = session.get("user_id")
    history = email_service.get_user_history(user_id)
    return render_template(
        "email/history.html",
        history=history,
        active_page="email",
    )
