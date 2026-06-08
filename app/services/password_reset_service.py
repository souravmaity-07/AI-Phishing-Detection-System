"""
Password Reset Service — handles password reset email functionality.

Uses:
    - JWT for secure token generation and verification
    - Flask-Mail for SMTP
"""

from datetime import datetime, timedelta
import jwt

from config.settings import Config
from database.repositories.user_repository import UserRepository


class PasswordResetService:
    """Handles password reset token generation and verification."""

    def __init__(self):
        self.repo = UserRepository()
        self.config = Config()

    def generate_password_reset_token(self, user_id: int) -> str:
        """
        Generate a secure password reset token using JWT.

        Args:
            user_id: ID of the user requesting password reset

        Returns:
            JWT token as string
        """
        payload = {
            "user_id": user_id,
            "exp": datetime.utcnow() + timedelta(seconds=self.config.PASSWORD_RESET_TOKEN_EXPIRY),
            "iat": datetime.utcnow(),
            "type": "password_reset"
        }
        token = jwt.encode(
            payload,
            self.config.SECRET_KEY,
            algorithm="HS256"
        )
        return token

    def verify_password_reset_token(self, token: str) -> int | None:
        """
        Verify and decode a password reset token.

        Args:
            token: JWT token to verify

        Returns:
            user_id if token is valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                self.config.SECRET_KEY,
                algorithms=["HS256"]
            )
            if payload.get("type") != "password_reset":
                return None
            return payload.get("user_id")
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None

    def request_password_reset(self, email: str) -> tuple[bool, str, dict | None]:
        """
        Request a password reset for user email.

        Args:
            email: User's email address

        Returns:
            (success: bool, message: str, user_data: dict or None)
        """
        email = (email or "").strip().lower()

        if not email:
            return False, "Please enter your email address.", None

        user = self.repo.find_by_email(email)

        if not user:
            # Don't reveal if email exists (security)
            return True, "If an account exists with this email, you will receive a password reset link shortly.", None

        reset_token = self.generate_password_reset_token(user["id"])

        user_data = {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "reset_token": reset_token,
        }

        return True, "Password reset email has been sent.", user_data

    def reset_password_with_token(self, token: str, new_password: str) -> tuple[bool, str]:
        """
        Reset password using a valid reset token.

        Args:
            token: Password reset token
            new_password: New password to set

        Returns:
            (success: bool, message: str)
        """
        user_id = self.verify_password_reset_token(token)

        if not user_id:
            return False, "Invalid or expired reset link. Please request a new one."

        if not new_password or len(new_password) < 6:
            return False, "Password must be at least 6 characters."

        # Update password
        from werkzeug.security import generate_password_hash
        password_hash = generate_password_hash(new_password)

        try:
            self.repo.update_password(user_id, password_hash)
            self.repo.log_activity(user_id, "password_reset", f"User reset password")
            return True, "Password has been reset successfully. Please login with your new password."
        except Exception as e:
            return False, f"Error resetting password: {str(e)}"
