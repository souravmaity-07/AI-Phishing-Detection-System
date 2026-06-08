"""
Authentication Service — register, login, logout logic.

Uses:
    - SQLite (users table) via UserRepository
    - Werkzeug password hashing (never store plain text passwords)
"""

from werkzeug.security import generate_password_hash, check_password_hash

from database.repositories.user_repository import UserRepository
from app.utils.validators import is_valid_email


class AuthService:
    """Business logic for user registration and login."""

    MIN_PASSWORD_LENGTH = 6
    MIN_NAME_LENGTH = 2

    def __init__(self):
        self.repo = UserRepository()

    def register(self, name: str, email: str, password: str, confirm_password: str = "") -> tuple[bool, str]:
        """
        Register a new user in SQLite.

        Returns:
            (success: bool, message: str)
        """
        name = (name or "").strip()
        email = (email or "").strip().lower()
        password = password or ""

        if len(name) < self.MIN_NAME_LENGTH:
            return False, f"Name must be at least {self.MIN_NAME_LENGTH} characters."

        if not is_valid_email(email):
            return False, "Please enter a valid email address."

        if len(password) < self.MIN_PASSWORD_LENGTH:
            return False, f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters."

        if confirm_password and password != confirm_password:
            return False, "Passwords do not match."

        if self.repo.email_exists(email):
            return False, "An account with this email already exists."

        password_hash = generate_password_hash(password)
        user_id = self.repo.create_user(name, email, password_hash, role="user")

        if user_id is None:
            return False, "Registration failed. Email may already be in use."

        self.repo.log_activity(user_id, "register", f"New user: {email}")
        return True, "Account created successfully! Please login."

    def login(self, email: str, password: str) -> tuple[dict | None, str]:
        """
        Verify credentials against SQLite users table.

        Returns:
            (user_dict or None, message)
        """
        email = (email or "").strip().lower()
        password = password or ""

        if not email or not password:
            return None, "Email and password are required."

        user = self.repo.find_by_email(email)
        if not user:
            return None, "Invalid email or password."

        if not check_password_hash(user["password_hash"], password):
            return None, "Invalid email or password."

        # Successful login — return safe user data (no password hash)
        user_data = {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
        }

        self.repo.log_activity(user["id"], "login", f"User logged in: {email}")
        return user_data, "Login successful."

    def logout(self, user_id: int | None, email: str = "") -> None:
        """Log logout event to SQLite."""
        self.repo.log_activity(user_id, "logout", f"User logged out: {email}")

    def get_user_profile(self, user_id: int) -> dict | None:
        """Get user info for profile display."""
        return self.repo.find_by_id(user_id)
