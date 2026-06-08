"""
Email Utilities — send emails using Flask-Mail.
"""

from flask_mail import Mail, Message
from config.settings import Config


mail = Mail()


def send_password_reset_email(app, user_email: str, user_name: str, reset_url: str) -> bool:
    """
    Send password reset email to user.

    Args:
        app: Flask application instance
        user_email: User's email address
        user_name: User's full name
        reset_url: Full URL for password reset link

    Returns:
        True if email sent successfully, False otherwise
    """
    try:
        subject = "Password Reset Request - Phishing Detection System"

        # Plain text version
        text_body = f"""Hello {user_name},

We received a request to reset your password for the Phishing Detection System.

If you requested this, please click the link below to reset your password:

{reset_url}

This link will expire in 1 hour.

If you did not request this, please ignore this email. Your account is secure.

Best regards,
Phishing Detection System Team
"""

        # HTML version
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9; border-radius: 8px; border-left: 4px solid #d9534f;">
                    <h2 style="color: #d9534f; margin-top: 0;">🔐 Password Reset Request</h2>
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p>We received a request to reset your password for the <strong>Phishing Detection System</strong>.</p>
                    <p>If you requested this, please click the button below to reset your password:</p>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{reset_url}" style="display: inline-block; padding: 12px 30px; background-color: #d9534f; color: white; text-decoration: none; border-radius: 5px; font-weight: bold; font-size: 16px;">Reset Password</a>
                    </div>

                    <p style="color: #999; font-size: 12px; word-break: break-all;">Or copy this link: <code>{reset_url}</code></p>

                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    
                    <p style="color: #666; font-size: 13px; margin: 15px 0;">
                        <strong>⏰ Expires:</strong> This link will expire in 1 hour for security reasons.
                    </p>

                    <p style="color: #666; font-size: 13px;">
                        <strong>⚠️ Didn't request this?</strong> If you didn't request this password reset, please ignore this email. Your account remains secure.
                    </p>
                    
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    
                    <p style="color: #999; font-size: 11px;">
                        Best regards,<br>
                        <strong>Phishing Detection System Team</strong><br>
                        <em>Protecting you from phishing threats</em>
                    </p>
                </div>
            </body>
        </html>
        """

        with app.app_context():
            msg = Message(
                subject=subject,
                recipients=[user_email],
                body=text_body,
                html=html_body,
                sender=Config.MAIL_DEFAULT_SENDER
            )
            mail.send(msg)

        return True

    except Exception as e:
        print(f"Error sending password reset email: {str(e)}")
        return False


def send_password_reset_confirmation_email(app, user_email: str, user_name: str) -> bool:
    """
    Send confirmation email after password has been reset.

    Args:
        app: Flask application instance
        user_email: User's email address
        user_name: User's full name

    Returns:
        True if email sent successfully, False otherwise
    """
    try:
        subject = "Your Password Has Been Reset - Phishing Detection System"

        text_body = f"""Hello {user_name},

Your password has been successfully reset.

You can now login with your new password.

If you did not perform this action, please contact our support team immediately.

Best regards,
Phishing Detection System Team
"""

        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9; border-radius: 8px; border-left: 4px solid #5cb85c;">
                    <h2 style="color: #5cb85c; margin-top: 0;">✅ Password Reset Successful</h2>
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p>Your password has been <strong>successfully reset</strong>.</p>
                    <p>You can now login with your new password.</p>
                    
                    <p style="color: #666; font-size: 13px; margin-top: 20px;">
                        <strong>⚠️ Didn't perform this action?</strong> If you didn't reset your password, please contact our support team immediately.
                    </p>
                    
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    
                    <p style="color: #999; font-size: 11px;">
                        Best regards,<br>
                        <strong>Phishing Detection System Team</strong><br>
                        <em>Protecting you from phishing threats</em>
                    </p>
                </div>
            </body>
        </html>
        """

        with app.app_context():
            msg = Message(
                subject=subject,
                recipients=[user_email],
                body=text_body,
                html=html_body,
                sender=Config.MAIL_DEFAULT_SENDER
            )
            mail.send(msg)

        return True

    except Exception as e:
        print(f"Error sending password reset confirmation email: {str(e)}")
        return False
