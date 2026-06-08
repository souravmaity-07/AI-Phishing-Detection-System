-- =============================================================================
-- AI Phishing URL Detection & Email Security System
-- SQLite Database Schema
-- =============================================================================
--
-- Tables (logical names → SQL names):
--   users          → users
--   scan history   → url_scans
--   email analysis → email_analyses
--   admin logs     → activity_logs
--
-- Initialize: python scripts/init_db.py
-- =============================================================================

PRAGMA foreign_keys = ON;

-- -----------------------------------------------------------------------------
-- users — registered accounts (authentication & role-based access)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'user'
                          CHECK (role IN ('user', 'admin')),
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);
CREATE INDEX IF NOT EXISTS idx_users_role  ON users (role);

-- -----------------------------------------------------------------------------
-- url_scans — scan history (URL phishing detection results per user)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS url_scans (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id              INTEGER,
    url                  TEXT    NOT NULL,
    label                TEXT    NOT NULL
                                 CHECK (label IN ('phishing', 'safe')),
    confidence           REAL    NOT NULL
                                 CHECK (confidence >= 0 AND confidence <= 1),
    risk_score           REAL    NOT NULL DEFAULT 0
                                 CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level           TEXT    NOT NULL DEFAULT 'low'
                                 CHECK (risk_level IN ('low', 'medium', 'high')),
    phishing_probability REAL    NOT NULL DEFAULT 0
                                 CHECK (phishing_probability >= 0 AND phishing_probability <= 1),
    features_json        TEXT,
    scanned_at           TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_url_scans_user_id    ON url_scans (user_id);
CREATE INDEX IF NOT EXISTS idx_url_scans_scanned_at ON url_scans (scanned_at DESC);
CREATE INDEX IF NOT EXISTS idx_url_scans_label      ON url_scans (label);

-- -----------------------------------------------------------------------------
-- email_analyses — email analysis history (phishing risk per message)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS email_analyses (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id           INTEGER,
    subject           TEXT,
    sender            TEXT,
    risk_score        REAL    NOT NULL
                              CHECK (risk_score >= 0 AND risk_score <= 100),
    link_count        INTEGER NOT NULL DEFAULT 0
                              CHECK (link_count >= 0),
    suspicious_count  INTEGER NOT NULL DEFAULT 0
                              CHECK (suspicious_count >= 0),
    analyzed_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_email_analyses_user_id     ON email_analyses (user_id);
CREATE INDEX IF NOT EXISTS idx_email_analyses_analyzed_at ON email_analyses (analyzed_at DESC);

-- -----------------------------------------------------------------------------
-- activity_logs — admin logs (audit trail: login, register, logout, admin actions)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS activity_logs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    action     TEXT    NOT NULL,
    details    TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id    ON activity_logs (user_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_created_at ON activity_logs (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_activity_logs_action     ON activity_logs (action);
