"""
Application entry point.
Run: python run.py
"""

import sys
from app import create_app

# Ensure output is unbuffered so messages appear immediately
sys.stdout.flush()
sys.stderr.flush()

app = create_app()

if __name__ == "__main__":
    print("\n✓ Starting Phishing Detection System...", flush=True)
    print("📍 Navigate to: http://127.0.0.1:5000", flush=True)
    print("Press CTRL+C to stop the server\n", flush=True)
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
