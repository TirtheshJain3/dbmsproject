# EventHub Runner
import os
from web_app import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting EventHub on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
