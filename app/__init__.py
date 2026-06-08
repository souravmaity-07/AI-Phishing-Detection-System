"""
Flask application factory.
Creates and configures the app instance.
"""

import os
from flask import Flask
from dotenv import load_dotenv

load_dotenv()


def create_app():
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )

    # Load configuration
    app.config.from_object("config.settings.Config")

    # Session secret required for login/register
    if not app.config.get("SECRET_KEY") or app.config["SECRET_KEY"] == "dev-secret-key-change-in-production":
        import warnings
        warnings.warn("Set a strong SECRET_KEY in .env for production.", stacklevel=1)

    # Register blueprints (routes)
    from app.routes.main_routes import main_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.scan_routes import scan_bp
    from app.routes.email_routes import email_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.admin_routes import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(scan_bp, url_prefix="/scan")
    app.register_blueprint(email_bp, url_prefix="/email")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    return app
