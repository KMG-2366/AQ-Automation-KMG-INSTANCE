# Project Brief & Framework Status Update: Agency AQ Automation (`AQ_play`)

**Author / Framework Lead:** Aditya Garg  
**Date:** November 26, 2026  
**Subject:** Core Framework Architecture, Current Milestone Deliverables, and Team Onboarding  

---

## 1. Executive Summary

Over the past project phases, I took end-to-end ownership of architecting, implementing, stabilizing, and documenting the **Agency AQ Automation Framework (`AQ_play`)** from the ground up.

Because our application testing requires a reliable, production-grade, and maintainable foundation, I have completed:
- The core framework design and Page Object Model (POM) architecture.
- External Excel data-ingestion pipelines with automatic header normalization.
- Security and redaction layers with automatic password/secret masking.
- Microsoft Single Sign-On (SSO) authentication automation.
- Behavior-Driven Development (BDD) testing infrastructure.
- GitHub Actions CI/CD matrix pipeline supporting Python 3.12 and 3.13.
- Selective CI execution via `@skip_ci` tagging.
- An interactive Web Execution Portal (`ui_runner.py`) for headed/headless runs with live streaming logs.

This document serves as an official technical brief to walk the team through the architecture I have established, what has been delivered and verified, and how the team can begin contributing to upcoming test flows without compromising architectural consistency.

---

## 2. What Has Been Built & Delivered (Milestone Breakdown)

To ensure high performance, security, and scalability, I established the framework on **Python 3.12/3.13**, **Playwright**, **pytest-bdd**, and **`uv`**. Below is the breakdown of the foundation I have engineered:

### A. End-to-End Microsoft SSO Authentication
- **Implementation:** Automated the complete Microsoft OAuth/SSO login pipeline (`pages/login_page.py`, `steps/login_steps.py`).
- **State Handling:** Built session handling in `conftest.py` with authenticated fixtures (`authenticated_page`), ensuring tests only attempt interaction after login is verified.

### B. Excel-Driven Data Ingestion Engine
- **Implementation:** Created a centralized data engine (`utilities/excel_reader.py`, `utilities/scenario_data.py`) reading from `testdata/Config.xlsx`.
- **Dynamic Normalization:** The reader automatically normalizes Excel headers into clean Python keys, validates scenario existence in required sheets, and injects data across modules based on the `--ids` CLI flag.

### C. Behavior-Driven Development (BDD) & POM Architecture
- **Automatic Step Registration:** Configured `pytest_configure` to dynamically discover and register all BDD step modules in `steps/` at runtime—removing manual registration overhead.
- **Base Page & Auto-Logging:** Built `pages/base_page.py` using class metaprogramming (`__init_subclass__`) to automatically log every page action invoked by child Page Object Models.

### D. Enterprise Diagnostics, Security, & Reporting
- **Secret Redaction:** Custom logging engine (`utilities/logger.py`) that actively sanitizes and masks passwords, secrets, and credentials from log files.
- **Visual Failure Auditing:** Engineered automated screenshot hooks in `pytest_runtest_makereport` that capture and attach full-page screenshots to test runs upon failure or retry.
- **Allure Reporting Integration:** Configured Allure reporting pipelines with automated lifecycle cleanups and CLI generation utilities (`utilities/artifact_manager.py`).

### E. Business Flow: Quote Creation (Foundation)
- Built the feature specs and page objects for the **Create Quote** flow (`features/create_quote.feature`, `pages/quote_page.py`, `steps/create_quote_steps.py`).

### F. GitHub Actions CI/CD Pipeline
- **Implementation:** Configured `.github/workflows/tests.yml` with dual **Python 3.12 and 3.13** matrix execution.
- **Quality Gates:** Built-in Ruff lint and format verification before test execution.
- **Artifact Preservation:** Automated 14-day retention for test execution logs, screenshots, and Allure results.

### G. Selective CI Execution Standard (`@skip_ci`)
- **Implementation:** Registered custom marker `skip_ci` in `pyproject.toml`.
- **Functionality:** Scenarios tagged with `@skip_ci` in Gherkin are excluded on CI pipelines while remaining 100% executable in local environments.

### H. Interactive Web Execution Portal (`ui_runner.py`)
- **Implementation:** Built a zero-dependency local web dashboard in `ui/` powered by Python's standard library.
- **Capabilities:**
  - One-click toggle between **Headed** (visible Chrome) and **Headless** (background) modes.
  - Dynamically populates Scenario IDs from `testdata/Config.xlsx`.
  - Isolate specific test modules or run the complete suite.
  - Real-time live log streaming in a dark-themed terminal console.
  - One-click Allure report generation and launch.
  - Container-ready with `ui/Dockerfile` for future cloud hosting.

---

## 3. Framework Architecture Overview

```text
                  [ User Interface / Trigger Layer ]
             CLI (pytest)  │  Web Portal (ui_runner.py)  │  CI (GitHub Actions)
                           │
        ┌──────────────────┴──────────────────┐
        ▼                                     ▼
[ .env / Secrets ]                      [ testdata/Config.xlsx ]
(Credentials & Base URLs)               (Excel Data Matrix)
        │                                     │
        └──────────────────┬──────────────────┘
                           ▼
             [ Root conftest.py & Fixtures ]
             • Session Lifecycle & Cleanups
             • Dynamic BDD Step Discovery
             • Excel Data Injection & Normalization
                           │
                           ▼
             [ pytest-bdd Engine ]
        (features/*.feature ──> steps/*_steps.py)
        (Filters @skip_ci on CI environments)
                           │
                           ▼
             [ Page Object Models (POM) ]
        (BasePage with Automated Action Logging)
                           │
                           ▼
             [ Playwright Engine ]
          (Target: Google Chrome Channel)
                           │
        ┌──────────────────┴──────────────────┐
        ▼                                     ▼
[ artifacts/logs/ ]                    [ artifacts/allure-results/ ]
(Masked Execution Logs)                (JSON, Attachments & Screenshots)
                                              │
                                              ▼
                                    [ Allure HTML Dashboard ]
```

---

## 4. Current Verification & Stability Status

| Module / Component | Status | Owner / Accountability | Notes |
|---|---|---|---|
| **Core Architecture & Hooks** | **Complete & Verified** | Aditya Garg | Fixtures, retry policies, logging, and reporting lifecycle established. |
| **Authentication Flow (SSO)** | **Complete & Verified** | Aditya Garg | Successfully logs into Agency AQ via Microsoft credentials. |
| **Data Reader (`Config.xlsx`)** | **Complete & Verified** | Aditya Garg | Multi-sheet parsing and `--ids` parameter binding operational. |
| **Create Quote Flow** | **Complete & Verified** | Aditya Garg | Base POM created; tagged with `@skip_ci` for safe CI isolation. |
| **GitHub Actions CI/CD** | **Complete & Verified** | Aditya Garg | Python 3.12 & 3.13 matrix execution with Ruff quality checks. |
| **Web Execution Portal** | **Complete & Verified** | Aditya Garg | Standalone UI runner with live log streaming and Headed toggle. |
| **Documentation & Standards** | **Complete & Verified** | Aditya Garg | Comprehensive README, CONTRIBUTING, PR template, and exclusion guides. |

---

## 5. Team Onboarding & How to Run the Project

Before making any additions, please synchronize your local environment with the framework standards I have set up:

### 1. Environment Setup:
- Ensure **Python 3.12 or 3.13** and **Google Chrome** are installed.
- Synchronize dependencies using `uv`:
  ```powershell
  uv sync --locked --all-groups
  uv run playwright install chrome
  ```
- Copy `.env.example` to `.env` and configure your credentials.

### 2. Running via Web Portal (Recommended for Visual Execution):
```powershell
uv run python ui_runner.py
# or
python ui_runner.py
```
Open `http://localhost:8080`, select your mode (Headed or Headless), select your Scenario ID, and click **Start Execution**.

### 3. Running via CLI:
```powershell
# Run Login Test (Headless)
uv run pytest tests/test_login.py --ids TestScenario_1

# Run Login Test (Headed - Visual Browser)
uv run pytest tests/test_login.py --ids TestScenario_1 --headed

# Run all tests excluding @skip_ci (simulating CI)
uv run pytest -m "not skip_ci" --ids TestScenario_1
```

### 4. Generating Reports:
```powershell
allure generate artifacts/allure-results --output artifacts/allure-report --clean
allure open artifacts/allure-report
```

---

## 6. Development Rules for Team Contributions

To keep the codebase modular, robust, and clean as others begin working on it, please adhere to these core rules:

1. **Do Not Hardcode Data or Selectors:**
   - All test data must come from `testdata/Config.xlsx` via `scenario_data.py`.
   - All locators belong strictly in `pages/` (Page Object Model). Never place selectors or direct Playwright calls inside step definitions or feature files.
2. **Follow the Established BDD Separation:**
   - `features/`: Plain-English Gherkin statements only (`Given`, `When`, `Then`).
   - `steps/`: Glue code delegating directly to Page Object methods.
   - `pages/`: UI actions, element interactions, and assertions.
3. **Use `@skip_ci` for WIP or Local-Only Scenarios:**
   - If a new flow is under active development or should not run on GitHub Actions, tag it with `@skip_ci` in the `.feature` file.
4. **Preserve Logging & Security Conventions:**
   - Methods extending `BasePage` automatically inherit action logging.
   - Do not print credentials, tokens, or raw secrets to stdout; let `utilities/logger.py` handle sanitization.
5. **Run Ruff Before Committing:**
   - Run `uv run ruff check . --fix` and `uv run ruff format .` prior to opening a PR.

---
*For a detailed walkthrough of the codebase, folder structure, and troubleshooting tips, refer to [README.md](README.md) and [CONTRIBUTING.md](CONTRIBUTING.md).*
