# AI-Based Phishing URL Detection and Email Security System

**Final Year Project** | BCA (Cloud and Security)

A web application that detects phishing URLs using machine learning and helps users analyze email security risks.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Flask |
| ML | Scikit-learn |
| Database | SQLite |
| Frontend | HTML, CSS, Bootstrap, JavaScript |

---

## Project Structure

```
phishing-email-security/
├── app/                    # Flask application package
├── config/                 # Configuration settings
├── ml/                     # Machine learning pipeline
├── database/               # SQLite schema and helpers
├── static/                 # CSS, JS, images
├── templates/              # HTML pages (Jinja2)
├── data/                   # Datasets and trained models
├── tests/                  # Unit tests
├── docs/                   # Project documentation
├── scripts/                # Setup and utility scripts
├── requirements.txt
├── run.py                  # Application entry point
└── .env.example
```

---

## Quick Start

### 1. Create virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
copy .env.example .env
```

Edit `.env` with your settings.

### 4. Initialize database

```bash
python scripts/init_db.py
```

### 5. Train the ML model (first time)

```bash
python scripts/train_model.py
```

### 6. Run the application

```bash
python run.py
```

Open: **http://127.0.0.1:5000**

---

## Default Login (Development)

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@project.local | admin123 |

> Change credentials before deployment.

---

## Modules Overview

| Module | Purpose |
|--------|---------|
| **URL Scanner** | Check if a URL is phishing or safe |
| **Email Analyzer** | Inspect email content and links for threats |
| **Dashboard** | View scan history and statistics |
| **Admin Panel** | Manage users and view system logs |
| **ML Engine** | Feature extraction, training, prediction |

---

## For Viva / Documentation

See `docs/` folder:

- `docs/PROJECT_REPORT_OUTLINE.md` — Report structure
- `docs/ARCHITECTURE.md` — System design
- `docs/ML_MODEL.md` — Algorithm and features explained

---

## Author

BCA Final Year Project — Cloud and Security
