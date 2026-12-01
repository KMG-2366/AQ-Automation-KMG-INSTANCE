# Agency AQ Test Automation Portal (UI)

A lightweight, zero-dependency web interface designed to configure, launch, and monitor AQ Playwright tests with real-time log streaming.

---

## Features

- **Browser Mode Selection:** Switch between **Headed** (visible Google Chrome window) and **Headless** (invisible background execution) with a single click.
- **Dynamic Scenario Selector:** Automatically reads scenario IDs from `testdata/Config.xlsx` (`Applicant Information` sheet) or allows entering a custom ID.
- **Target Suite Selector:** Choose to run the entire test suite or isolate a specific module (e.g. `test_login.py`, `test_create_quote.py`).
- **Real-Time Live Console:** Streams `pytest` terminal output line-by-line in a dark-themed terminal viewer with auto-scroll.
- **Direct Allure Integration:** Button to compile and launch the interactive Allure HTML report.
- **100% Decoupled:** Requires **no changes** to your test code, page objects, fixtures, or `pyproject.toml`.

---

## 1. Running Locally

From your terminal in the project root:

```powershell
uv run python ui_runner.py
# or
python ui_runner.py
```

1. The portal will start on port `8080`.
2. Your default web browser will automatically open to `http://localhost:8080`.
3. Select your options and click **Start Execution**.

To run on a custom port:
```powershell
$env:PORT="9000"; uv run python ui_runner.py
```

---

## 2. Future Deployment Guide

Because the portal is built as a standard HTTP web application listening on `HOST` and `PORT`, it can easily be deployed anywhere in the future without modifying any framework code.

### Option A: Docker Deployment (Recommended)
Build and run the containerized portal:

```bash
# 1. Build the Docker image
docker build -t aq-automation-portal -f ui/Dockerfile .

# 2. Run the container on port 8080
docker run -d -p 8080:8080 \
  -e AQ_BASE_URL="https://aqnext.azurewebsites.net/" \
  -e AQ_USERNAME="your-email@example.com" \
  -e AQ_PASSWORD="your-password" \
  --name aq-portal aq-automation-portal
```
Open `http://localhost:8080` in your browser.

### Option B: Cloud Hosting (Azure App Service / AWS ECS / GCP Cloud Run)
1. Point your cloud deployment to `ui/Dockerfile`.
2. Configure the environment variables (`AQ_BASE_URL`, `AQ_USERNAME`, `AQ_PASSWORD`, `PORT=8080`).
3. Deploy as a Web App / Container Service.

---

## Architecture Overview

```text
[ Browser UI: http://localhost:8080 ]
               │
       (HTTP REST / Polling)
               ▼
      [ ui/app.py (Server) ]
               │
      (Subprocess Popen)
               ▼
[ pytest --ids <ID> (--headed) ]
               │
       (Real-Time Pipe)
               ▼
[ Terminal Output Buffer ──> Streamed to Web Dashboard ]
```
