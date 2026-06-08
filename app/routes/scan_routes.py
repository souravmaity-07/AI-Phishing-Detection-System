"""
Scan Routes — URL scanner and scan history.

SQLite table: url_scans (via ScanRepository / ScanService)

Endpoints:
    GET  /scan/              → URL scanner page
    POST /scan/              → form submit scan (saves to SQLite)
    POST /scan/check         → JSON API (AJAX scanner)
    GET  /scan/history       → scan history page (SQLite)
    GET  /scan/history/api   → JSON scan history (SQLite)
    GET  /scan/result/<id>   → single scan detail (SQLite)
"""

from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.services.scan_service import ScanService
from app.utils.decorators import login_required

scan_bp = Blueprint("scan", __name__)
scan_service = ScanService()


@scan_bp.route("/", methods=["GET", "POST"])
@login_required
def scan_page():
    """
    URL scanner — ML prediction + save to url_scans when logged in.

    GET  → scanner form
    POST → run scan, render result on same page
    """
    result = None

    if request.method == "POST":
        url = request.form.get("url", "").strip()
        user_id = session.get("user_id")
        result = scan_service.scan_url(url, user_id=user_id)

        if not result.get("success"):
            flash(result.get("message", "Scan failed."), "warning")

    return render_template(
        "scan/url_scanner.html",
        result=result,
        active_page="scan",
    )


@scan_bp.route("/check", methods=["POST"])
@login_required
def check_url_api():
    """
    JSON API for URL scanning (used by url_scanner.js and dashboard_scanner.js).

    Request:  {"url": "https://..."}  or  form field url=
    Response: label, confidence, risk_score, scan_id (from SQLite)
    """
    if request.is_json:
        url = (request.json or {}).get("url", "")
    else:
        url = request.form.get("url", "")

    user_id = session.get("user_id")
    result = scan_service.scan_url(url.strip(), user_id=user_id)
    return jsonify(result)


@scan_bp.route("/history")
@login_required
def scan_history():
    """
    Scan history page — loads past scans from SQLite url_scans table.
    """
    user_id = session.get("user_id")
    history = scan_service.get_user_history(user_id)

    total = len(history)
    phishing_count = sum(1 for row in history if row.get("label") == "phishing")

    return render_template(
        "scan/history.html",
        history=history,
        total=total,
        phishing_count=phishing_count,
        safe_count=total - phishing_count,
        active_page="history",
    )


@scan_bp.route("/history/api")
@login_required
def scan_history_api():
    """
    JSON API — scan history from SQLite for the logged-in user.
    """
    user_id = session.get("user_id")
    limit = request.args.get("limit", 50, type=int)
    history = scan_service.get_user_history(user_id, limit=min(limit, 100))

    return jsonify({
        "success": True,
        "count": len(history),
        "history": history,
    })


@scan_bp.route("/result/<int:scan_id>")
@login_required
def scan_result_detail(scan_id):
    """
    View one scan record from SQLite (must belong to current user).
    """
    user_id = session.get("user_id")
    result = scan_service.get_scan_detail(scan_id, user_id)

    if not result:
        flash("Scan record not found.", "danger")
        return redirect(url_for("scan.scan_history"))

    return render_template(
        "scan/result_detail.html",
        result=result,
        active_page="history",
    )
