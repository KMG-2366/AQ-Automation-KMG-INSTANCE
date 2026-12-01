"""
Agency AQ Test Automation Portal - Launcher.

Usage:
    uv run python ui_runner.py
    # or
    python ui_runner.py

This starts the local web server and automatically opens your browser.
"""

import os
import threading
import time
import webbrowser

from ui.app import start_server


def open_browser(url: str, delay: float = 1.0):
    time.sleep(delay)
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main():
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8080"))
    url = f"http://localhost:{port}"

    # Auto-open browser in background thread
    t = threading.Thread(target=open_browser, args=(url, 1.2), daemon=True)
    t.start()

    start_server(host=host, port=port)


if __name__ == "__main__":
    main()
