import os
import sys

# Add project root and event_ticketing directory to sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
SUB_DIR = os.path.join(PROJECT_ROOT, "event_ticketing")

for path in [PROJECT_ROOT, SUB_DIR]:
    if path not in sys.path:
        sys.path.insert(0, path)

from web_app import app

# Vercel Serverless Function entrypoint
if __name__ == "__main__":
    app.run()
