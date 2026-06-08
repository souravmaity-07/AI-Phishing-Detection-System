"""
Email Phishing Analyzer Module
------------------------------
Detects phishing patterns in email text using rule-based analysis.

Features:
    1. Suspicious keyword detection (urgent, prize, account suspended, etc.)
    2. Fake login keyword analysis (verify password, sign in, etc.)
    3. Sender/domain checks
    4. Combined phishing risk score (0-100)

This module does NOT require machine learning — easy to explain in viva.

Usage:
    from app.analyzers.email_phishing_analyzer import EmailPhishingAnalyzer

    analyzer = EmailPhishingAnalyzer()
    result = analyzer.analyze(subject="...", body="...", sender="...")
"""

import re


class EmailPhishingAnalyzer:
    """
    Analyzes email content for common phishing indicators.
    Each category adds points to the final risk score.
    """

    # --- Category 1: General suspicious words ---
    # Often used to create urgency or fear
    SUSPICIOUS_KEYWORDS = [
        "urgent",
        "immediately",
        "act now",
        "limited time",
        "winner",
        "congratulations",
        "free gift",
        "claim now",
        "account suspended",
        "unusual activity",
        "verify now",
        "click here",
        "act fast",
        "expire",
        "final notice",
        "security alert",
        "unauthorized",
        "confirm now",
    ]

    # --- Category 2: Fake login / credential theft phrases ---
    # Attackers try to steal passwords or login details
    FAKE_LOGIN_KEYWORDS = [
        "verify your account",
        "verify account",
        "confirm password",
        "reset password",
        "update password",
        "login now",
        "sign in",
        "re-enter password",
        "validate account",
        "restore access",
        "unlock account",
        "banking details",
        "credit card",
        "paypal",
        "netflix",
        "amazon",
        "microsoft account",
        "apple id",
        "gmail security",
    ]

    # --- Category 3: Suspicious sender patterns ---
    SUSPICIOUS_SENDER_PATTERNS = [
        r"no-reply@",           # generic no-reply (weak signal alone)
        r"support\d+@",         # support123@...
        r"@.*\.tk$",            # cheap TLD often abused
        r"@.*\.xyz$",
        r"@.*\.ru$",
    ]

    # Maximum points from text analysis (before adding URL score)
    MAX_TEXT_SCORE = 60
    MAX_LOGIN_SCORE = 35
    MAX_SENDER_SCORE = 15

    def analyze(self, subject: str = "", body: str = "", sender: str = "") -> dict:
        """
        Run full email text analysis.

        Args:
            subject: Email subject line
            body: Email body text
            sender: Sender email address

        Returns:
            Dictionary with risk score, matched keywords, and explanations
        """
        subject = subject or ""
        body = body or ""
        sender = (sender or "").strip().lower()

        # Combine subject + body for keyword search
        full_text = f"{subject} {body}".lower()

        # Step 1: Find suspicious keywords
        suspicious_matches = self._find_keywords(full_text, self.SUSPICIOUS_KEYWORDS)

        # Step 2: Find fake login phrases
        login_matches = self._find_keywords(full_text, self.FAKE_LOGIN_KEYWORDS)

        # Step 3: Check sender address
        sender_issues = self._check_sender(sender)

        # Step 4: Calculate score from each category
        suspicious_score = self._score_keyword_matches(
            suspicious_matches, self.SUSPICIOUS_KEYWORDS, max_points=self.MAX_TEXT_SCORE
        )
        login_score = self._score_keyword_matches(
            login_matches, self.FAKE_LOGIN_KEYWORDS, max_points=self.MAX_LOGIN_SCORE
        )
        sender_score = min(self.MAX_SENDER_SCORE, len(sender_issues) * 8)

        text_risk_score = min(100.0, suspicious_score + login_score + sender_score)

        return {
            "suspicious_keywords": suspicious_matches,
            "fake_login_keywords": login_matches,
            "sender_issues": sender_issues,
            "scores": {
                "suspicious_keyword_score": round(suspicious_score, 1),
                "fake_login_score": round(login_score, 1),
                "sender_score": round(sender_score, 1),
                "text_risk_score": round(text_risk_score, 1),
            },
            "risk_level": self._risk_level(text_risk_score),
            "details": self._build_details(
                suspicious_matches, login_matches, sender_issues
            ),
        }

    def _find_keywords(self, text: str, keyword_list: list) -> list:
        """
        Search text for keywords/phrases from a list.
        Returns list of matched words (no duplicates).
        """
        found = []
        for keyword in keyword_list:
            if keyword.lower() in text:
                found.append(keyword)
        return found

    def _score_keyword_matches(
        self, matches: list, all_keywords: list, max_points: float
    ) -> float:
        """
        More matches = higher score, capped at max_points.

        Example: 3 suspicious keywords out of many -> partial score
        """
        if not matches:
            return 0.0

        # Each match adds points; more matches = higher risk
        points_per_match = max_points / 5  # ~5 strong hits = max score
        score = len(matches) * points_per_match
        return min(max_points, score)

    def _check_sender(self, sender: str) -> list:
        """
        Check sender email for suspicious patterns.
        """
        issues = []

        if not sender:
            issues.append("No sender email provided")
            return issues

        if "@" not in sender:
            issues.append("Sender is not a valid email format")
            return issues

        # Display name spoofing: "PayPal <fake@evil.com>" stored as full string
        if "<" in sender and ">" in sender:
            issues.append("Sender uses display name format (possible spoofing)")

        for pattern in self.SUSPICIOUS_SENDER_PATTERNS:
            if re.search(pattern, sender, re.IGNORECASE):
                issues.append(f"Suspicious sender pattern: {pattern}")

        # Free email pretending to be a company
        free_domains = ["@gmail.com", "yahoo.com", "hotmail.com", "outlook.com"]
        company_words = ["paypal", "amazon", "bank", "microsoft", "apple", "google"]
        if any(d in sender for d in free_domains):
            if any(word in sender for word in company_words):
                issues.append("Free email domain with company-related name")

        return issues

    def combine_with_url_risk(
        self, text_analysis: dict, suspicious_link_count: int, total_links: int
    ) -> dict:
        """
        Merge text analysis score with URL scan results into final risk score.

        URL phishing links are weighted heavily (up to 40 points).
        """
        text_score = text_analysis["scores"]["text_risk_score"]

        # URL contribution: each phishing link adds 20 points, max 40
        url_score = min(40.0, suspicious_link_count * 20)

        final_score = min(100.0, text_score + url_score)

        return {
            "risk_score": round(final_score, 1),
            "risk_level": self._risk_level(final_score),
            "breakdown": {
                "text_score": round(text_score, 1),
                "url_score": round(url_score, 1),
                "suspicious_keyword_score": text_analysis["scores"]["suspicious_keyword_score"],
                "fake_login_score": text_analysis["scores"]["fake_login_score"],
                "sender_score": text_analysis["scores"]["sender_score"],
            },
            "suspicious_keywords": text_analysis["suspicious_keywords"],
            "fake_login_keywords": text_analysis["fake_login_keywords"],
            "sender_issues": text_analysis["sender_issues"],
            "details": text_analysis["details"],
            "url_contribution": {
                "total_links": total_links,
                "suspicious_links": suspicious_link_count,
            },
        }

    def _risk_level(self, score: float) -> str:
        """Convert numeric score to low / medium / high."""
        if score >= 70:
            return "high"
        if score >= 40:
            return "medium"
        return "low"

    def _build_details(
        self, suspicious: list, login: list, sender_issues: list
    ) -> list:
        """Human-readable reasons for the UI and project report."""
        details = []

        if suspicious:
            details.append(
                f"Suspicious keywords found: {', '.join(suspicious[:5])}"
                + ("..." if len(suspicious) > 5 else "")
            )
        if login:
            details.append(
                f"Fake login phrases detected: {', '.join(login[:5])}"
                + ("..." if len(login) > 5 else "")
            )
        if sender_issues:
            details.append(f"Sender issues: {sender_issues[0]}")

        if not details:
            details.append("No strong phishing keywords detected in email text.")

        return details


# ---------------------------------------------------------------------------
# Quick test: python -m app.analyzers.email_phishing_analyzer
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    analyzer = EmailPhishingAnalyzer()

    sample = analyzer.analyze(
        subject="URGENT: Verify your PayPal account now",
        body="Your account will be suspended. Click here to login and confirm password.",
        sender="security@paypal-verify.xyz",
    )

    combined = analyzer.combine_with_url_risk(sample, suspicious_link_count=1, total_links=1)

    print("=== Email Phishing Analysis Demo ===")
    print(f"Risk Score: {combined['risk_score']}% ({combined['risk_level']})")
    print(f"Suspicious keywords: {combined['suspicious_keywords']}")
    print(f"Fake login keywords: {combined['fake_login_keywords']}")
    print(f"Score breakdown: {combined['breakdown']}")
