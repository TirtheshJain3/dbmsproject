import os
import sys

# Ensure event_ticketing directory is in path
current_dir = os.path.dirname(os.path.abspath(__file__))
sub_dir = os.path.join(current_dir, "event_ticketing")
if sub_dir not in sys.path:
    sys.path.insert(0, sub_dir)

from web_app import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting EventHub on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
