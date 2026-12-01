"""
Agency AQ Test Automation Portal - UI Server.

A zero-dependency local web dashboard that allows testers and developers to:
1. Select execution mode: Headed (visible Chrome) vs Headless (background).
2. Select or enter Test Scenario IDs (dynamically loaded from Excel).
3. Select specific test suites or run the entire suite.
4. Watch live real-time test execution logs.
5. Trigger and view Allure reports.
"""

import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from utilities.artifact_manager import ALLURE_REPORT_DIR, generate_allure_report

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = PROJECT_ROOT / "tests"
EXCEL_PATH = PROJECT_ROOT / "testdata" / "Config.xlsx"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
INDEX_HTML_PATH = TEMPLATES_DIR / "index.html"


class ExecutionState:
    """Thread-safe state manager for the active test execution."""

    def __init__(self):
        self.lock = threading.Lock()
        self.process: subprocess.Popen | None = None
        self.status: str = "idle"  # idle, running, completed
        self.exit_code: int | None = None
        self.logs: list[str] = []
        self.start_time: float | None = None
        self.end_time: float | None = None
        self.scenario_id: str = ""
        self.mode: str = "headless"
        self.target: str = "all"

    def reset(self, scenario_id: str, mode: str, target: str):
        with self.lock:
            self.process = None
            self.status = "running"
            self.exit_code = None
            self.logs = []
            self.start_time = time.time()
            self.end_time = None
            self.scenario_id = scenario_id
            self.mode = mode
            self.target = target

    def append_log(self, line: str):
        with self.lock:
            self.logs.append(line)

    def finish(self, exit_code: int):
        with self.lock:
            self.exit_code = exit_code
            self.status = "completed"
            self.end_time = time.time()
            self.process = None

    def get_snapshot(self, since_index: int = 0) -> dict[str, Any]:
        with self.lock:
            elapsed = 0.0
            if self.start_time:
                end = self.end_time or time.time()
                elapsed = round(end - self.start_time, 1)

            new_logs = self.logs[since_index:]
            return {
                "status": self.status,
                "exit_code": self.exit_code,
                "elapsed_seconds": elapsed,
                "scenario_id": self.scenario_id,
                "mode": self.mode,
                "target": self.target,
                "logs": new_logs,
                "next_index": len(self.logs),
                "total_logs": len(self.logs),
            }

    def stop(self) -> bool:
        with self.lock:
            if self.process and self.process.poll() is None:
                try:
                    self.process.terminate()
                    self.append_log("\n[SYSTEM] Test execution stopped by user.\n")
                    self.status = "completed"
                    self.exit_code = -1
                    self.end_time = time.time()
                    return True
                except Exception as exc:
                    self.append_log(f"\n[ERROR] Failed to stop test: {exc}\n")
            return False


STATE = ExecutionState()


def get_available_scenarios() -> list[str]:
    """Dynamically load runnable scenario IDs from Excel Config workbook."""
    if not EXCEL_PATH.exists():
        return ["TestScenario_1"]

    try:
        from utilities.excel_reader import ExcelReader

        with ExcelReader(file_path=EXCEL_PATH) as reader:
            scenarios = reader.get_runnable_scenario_ids()
            return scenarios or ["TestScenario_1"]
    except Exception as exc:
        print(f"[WARN] Error reading scenarios from Excel: {exc}")

    return ["TestScenario_1"]


def get_available_tests() -> list[dict[str, str]]:
    """List available test modules in tests/ directory."""
    tests = [{"id": "all", "name": "All Tests (Entire Suite)"}]
    if TESTS_DIR.exists():
        for file in sorted(TESTS_DIR.glob("test_*.py")):
            name = file.stem.replace("test_", "").replace("_", " ").title()
            rel_path = str(file.relative_to(PROJECT_ROOT)).replace("\\", "/")
            tests.append({"id": rel_path, "name": f"{name} ({file.name})"})
    return tests


def run_pytest_process(scenario_id: str, mode: str, target: str):
    """Background thread to run pytest and stream output."""
    cmd = [sys.executable, "-u", "-m", "pytest"]

    if target and target != "all":
        cmd.append(target)

    if scenario_id and scenario_id.strip().lower() != "all":
        cmd.extend(["--ids", scenario_id])

    if mode == "headed":
        cmd.append("--headed")

    STATE.append_log(f"[INFO] Working Directory: {PROJECT_ROOT}\n")
    STATE.append_log(f"[COMMAND] {' '.join(cmd)}\n")
    STATE.append_log("-" * 75 + "\n")

    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"

    try:
        process = subprocess.Popen(
            cmd,
            cwd=str(PROJECT_ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=env,
        )

        with STATE.lock:
            STATE.process = process

        if process.stdout:
            for line in iter(process.stdout.readline, ""):
                STATE.append_log(line)
            process.stdout.close()

        process.wait()
        exit_code = process.returncode

        STATE.append_log("-" * 75 + "\n")
        if exit_code == 0:
            STATE.append_log(f"[SUCCESS] Test run passed successfully (Code {exit_code}).\n")
        else:
            STATE.append_log(f"[FAILURE] Test run completed with errors (Exit Code {exit_code}).\n")

        STATE.finish(exit_code)

    except Exception as exc:
        STATE.append_log(f"\n[FATAL ERROR] Could not execute process: {exc}\n")
        STATE.finish(1)


class RequestHandler(BaseHTTPRequestHandler):
    """Handles HTTP requests for the test runner UI."""

    def log_message(self, format_spec, *args):
        # Silence default HTTP server access logs to keep terminal clean
        pass

    def _send_json(self, status: int, data: dict[str, Any]):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path
        query = parse_qs(url.query)

        if path in ("/", "/index.html"):
            if INDEX_HTML_PATH.exists():
                content = INDEX_HTML_PATH.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(content)
            else:
                self.send_response(HTTPStatus.NOT_FOUND)
                self.end_headers()

        elif path == "/api/scenarios":
            scenarios = get_available_scenarios()
            self._send_json(HTTPStatus.OK, {"scenarios": scenarios})

        elif path == "/api/tests":
            tests = get_available_tests()
            self._send_json(HTTPStatus.OK, {"tests": tests})

        elif path == "/api/status":
            since = 0
            if "since" in query:
                try:
                    since = int(query["since"][0])
                except ValueError:
                    since = 0
            snapshot = STATE.get_snapshot(since_index=since)
            self._send_json(HTTPStatus.OK, snapshot)

        else:
            self.send_response(HTTPStatus.NOT_FOUND)
            self.end_headers()

    def do_POST(self):
        url = urlparse(self.path)
        path = url.path

        if path == "/api/run":
            if STATE.status == "running":
                self._send_json(
                    HTTPStatus.CONFLICT,
                    {"error": "A test execution is already running."},
                )
                return

            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                data = {}

            scenario_id = data.get("scenario_id", "TestScenario_1")
            mode = data.get("mode", "headless")
            target = data.get("target", "all")

            STATE.reset(scenario_id=scenario_id, mode=mode, target=target)

            t = threading.Thread(
                target=run_pytest_process,
                args=(scenario_id, mode, target),
                daemon=True,
            )
            t.start()

            self._send_json(
                HTTPStatus.ACCEPTED,
                {
                    "message": "Execution started",
                    "scenario_id": scenario_id,
                    "mode": mode,
                },
            )

        elif path == "/api/stop":
            stopped = STATE.stop()
            self._send_json(HTTPStatus.OK, {"stopped": stopped})

        elif path == "/api/allure":
            allure_bin = shutil.which("allure")
            if not allure_bin:
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": False,
                        "error": (
                            "Allure CLI is not installed or not in PATH. "
                            "Install it using 'npm install -g allure-commandline'."
                        ),
                    },
                )
                return

            if not generate_allure_report():
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": False, "error": "Allure report generation failed. Check the execution logs."},
                )
                return

            try:
                subprocess.Popen(
                    [allure_bin, "open", str(ALLURE_REPORT_DIR)],
                    cwd=str(PROJECT_ROOT),
                )
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "message": ("Allure report generated and opened in browser."),
                    },
                )
            except Exception as exc:
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": False,
                        "error": f"Failed to generate Allure report: {exc}",
                    },
                )

        else:
            self.send_response(HTTPStatus.NOT_FOUND)
            self.end_headers()


class ThreadedHTTPServer(socketserver.ThreadingMixIn, HTTPServer):
    daemon_threads = True


def start_server(host: str = "0.0.0.0", port: int = 8080):
    server_address = (host, port)
    httpd = ThreadedHTTPServer(server_address, RequestHandler)
    display_host = "localhost" if host in ("0.0.0.0", "127.0.0.1") else host
    print("=" * 70)
    print("  🚀 Agency AQ Test Automation Portal is running!")
    print(f"  👉 Open URL in browser: http://{display_host}:{port}")
    print("=" * 70)
    print("  Press Ctrl+C to stop the server.\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[PORTAL] Server shutting down...")
        httpd.server_close()


if __name__ == "__main__":
    host_env = os.getenv("HOST", "0.0.0.0")
    port_env = int(os.getenv("PORT", "8080"))
    start_server(host=host_env, port=port_env)
