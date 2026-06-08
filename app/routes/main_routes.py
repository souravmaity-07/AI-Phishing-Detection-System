"""Home and public pages."""

from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing page."""
    return render_template("index.html")


@main_bp.route("/about")
def about():
    """About the project."""
    return render_template("about.html")


@main_bp.route("/how-it-works")
def how_it_works():
    """Explain detection workflow."""
    return render_template("how_it_works.html")
