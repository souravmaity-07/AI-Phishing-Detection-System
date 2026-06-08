"""Input validation helpers."""

import validators


def is_valid_url(url: str) -> bool:
    """Check if string is a valid HTTP/HTTPS URL."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return validators.url(url) is True


def is_valid_email(email: str) -> bool:
    return validators.email(email) is True
