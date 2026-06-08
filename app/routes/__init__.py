"""
Flask route blueprints.

| Blueprint        | Prefix      | File               |
|------------------|-------------|--------------------|
| main_bp          | /           | main_routes.py     |
| auth_bp          | /auth       | auth_routes.py     |
| scan_bp          | /scan       | scan_routes.py     |
| dashboard_bp     | /dashboard  | dashboard_routes.py|
| email_bp         | /email      | email_routes.py    |
| admin_bp         | /admin      | admin_routes.py    |
"""

from app.routes.main_routes import main_bp
from app.routes.auth_routes import auth_bp
from app.routes.scan_routes import scan_bp
from app.routes.dashboard_routes import dashboard_bp

__all__ = ["main_bp", "auth_bp", "scan_bp", "dashboard_bp"]
