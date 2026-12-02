# Agency AQ Automation Framework (`AQ_play`)

> An end-to-end (E2E) UI test automation framework for the Agency AQ web portal, powered by **Playwright**, **pytest-bdd**, **Excel-driven test data**, and an interactive **Web Execution Portal**.

---

## 1. Project Title & One-Line Summary

**Agency AQ Automation Framework (`AQ_play`)** is an enterprise-grade test automation suite that simulates real user interactions—including Microsoft Single Sign-On (SSO) authentication and creating insurance quotes—ensuring the Agency AQ web application runs reliably, securely, and without regressions across all environments.

---

## 2. Key Framework Features

- 🎭 **Playwright Sync Engine:** Fast, deterministic browser automation controlling Google Chrome directly.
- 🥒 **Behavior-Driven Development (BDD):** Human-readable test scenarios written in Gherkin syntax (`Given`, `When`, `Then`).
- 📊 **Excel-Driven Data Matrix:** Dynamic test input loading from `testdata/Config.xlsx` with automatic header normalization.
- 🖥️ **Interactive Web Execution Portal:** Built-in web UI (`ui_runner.py`) to launch tests in **Headed** or **Headless** mode, select scenarios, and view live streaming execution logs.
- ⚡ **Dual Python Compatibility:** Tested and validated on both **Python 3.12** and **Python 3.13**.
- 🚀 **Automated GitHub Actions CI/CD:** Parallel matrix testing on Pull Requests and pushes to `main` with 14-day artifact retention.
- 🏷️ **Selective CI Execution (`@skip_ci`):** Granular BDD tagging allowing specific scenarios to run locally while being safely excluded from CI pipelines.
- 🔒 **Enterprise Security & Redaction:** Automatic credential and secret masking across all generated execution log files.
- 📈 **Allure Reporting:** Interactive HTML dashboards with per-step screenshots, execution logs, environment metadata, and failure-only Playwright traces.

---

## 3. How It Works (The Big Picture)

```mermaid
flowchart TD
    subgraph Inputs ["1. Configuration & Test Data"]
        CLI["CLI / Web Portal (ui_runner.py)"]
        ENV[".env / GitHub Secrets (Credentials & URLs)"]
        EXCEL["Excel Workbook (testdata/Config.xlsx)"]
    end

    subgraph Framework ["2. Test Framework Orchestration"]
        CONFTEST["conftest.py (Fixtures, Step Discovery & Hooks)"]
        READER["ExcelReader (Data Normalization)"]
        DATA["ScenarioData (Global Module Dictionaries)"]
        BDD["pytest-bdd (Features & Step Definitions)"]
        POM["Page Object Models (Login & Quote Pages)"]
    end

    subgraph Browser ["3. Browser Automation Engine"]
        PLAYWRIGHT["Playwright Automation (Google Chrome Channel)"]
        APP["Agency AQ Portal (Microsoft SSO Authentication)"]
    end

    subgraph Outputs ["4. Artifacts & Reporting"]
        LOGS["artifacts/logs/ (Masked Execution Logs)"]
        SHOTS["artifacts/screenshots/ (Per-step & Final Images)"]
        TRACES["artifacts/traces/ (Failure-only Playwright Traces)"]
        ALLURE["Allure Dashboard (artifacts/allure-report)"]
    end

    CLI --> CONFTEST
    ENV --> CONFTEST
    EXCEL --> READER
    CONFTEST --> READER
    READER --> DATA
    DATA --> BDD
    CONFTEST --> BDD
    BDD --> POM
    POM --> PLAYWRIGHT
    PLAYWRIGHT --> APP
    APP --> PLAYWRIGHT
    PLAYWRIGHT --> LOGS
    PLAYWRIGHT --> SHOTS
    PLAYWRIGHT --> TRACES
    CONFTEST --> ALLURE
```

### Execution Lifecycle:
1. **Trigger:** A developer, QA engineer, or CI pipeline triggers the suite via CLI (`pytest --ids <ID>`) or through the **Web Execution Portal** (`python ui_runner.py`).
2. **Data Ingestion:** `utilities/excel_reader.py` opens `testdata/Config.xlsx`, normalizes column headers into clean Python keys, and loads scenario data into `utilities/scenario_data.py`. To run a module once per matching row (including duplicate Scenario IDs), mark its test with `@pytest.mark.excel_sheet("Locations")` and include `excel_record_index` in the test function arguments. Each test run loads that matching row into the module dictionary.
3. **Test Isolation:** Every pytest scenario runs in a newly launched browser and context, with a fresh login; browser state is not reused between scenarios.
4. **Step Resolution:** `pytest-bdd` pairs Gherkin steps from `features/*.feature` with implementations in `steps/*_steps.py`.
5. **Browser Actions:** Steps invoke methods on Page Object Model classes (`pages/*_page.py`), which inherit from `BasePage` for automatic action logging and Playwright Chrome automation.
6. **Security & Diagnostics:** Execution logs are sanitized via `utilities/logger.py` to mask credentials. Full-page screenshots are captured after each successful BDD step and at test completion. Authenticated failed attempts also capture a Playwright trace; tracing starts after login to keep SSO credentials out of trace files.
7. **Reporting:** Allure results include BDD steps, selected non-sensitive Excel inputs, browser/host/runtime metadata, screenshots, and per-attempt logs. Results are compiled into an HTML report after every run.

---

## 4. Project Structure

```text
AQ_play/
├── .env.example            # Template for environment variables and credentials
├── .env                    # Local secrets (URLs, credentials; git-ignored)
├── .gitignore              # Standard git exclusions (artifacts, cache, virtualenvs)
├── .python-version         # Pinned Python version (3.13)
├── allurerc.json           # Allure report directory and metadata configuration
├── conftest.py             # Root pytest configuration, step discovery, fixtures & hooks
├── CONTRIBUTING.md         # Team coding standards, POM patterns, and Git conventions
├── EXCLUDE_TESTS_GUIDE.md  # Detailed guide on skipping/excluding tests in CI vs Local
├── pyproject.toml          # Project configuration, dependencies, pytest & Ruff settings
├── README.md               # Main project documentation and onboarding guide
├── requirements.txt        # Frozen dependency lock export for pip installs
├── team_overview.md        # Technical ownership, architecture brief, and status report
├── ui_runner.py            # Single-command launcher for the Web Execution Portal
├── uv.lock                 # Strict dependency lockfile used by the uv package manager
│
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md  # Standardized PR checklist and review template
│   └── workflows/
│       └── tests.yml             # GitHub Actions CI/CD matrix pipeline
│
├── features/               # Gherkin BDD specifications written in plain English
│   ├── login.feature       # Scenarios for Microsoft SSO authentication
│   └── create_quote.feature# Scenarios for creating commercial insurance quotes
│
├── pages/                  # Page Object Model (POM) layer for UI locators and interactions
│   ├── base_page.py        # Base class providing common browser actions and auto-logging
│   ├── login_page.py       # Locators and workflows for Microsoft SSO login
│   └── quote_page.py       # Locators and workflows for the Quote creation form
│
├── steps/                  # Python glue code linking Gherkin steps to Page Objects
│   ├── login_steps.py      # Step definitions for login actions and assertions
│   └── create_quote_steps.py# Step definitions for quote creation actions
│
├── testdata/               # External test data spreadsheets
│   └── Config.xlsx         # Multi-sheet Excel workbook containing scenario test inputs
│
├── tests/                  # Pytest test discovery entry points
│   ├── test_login.py       # Pytest-BDD scenario binder for login tests
│   └── test_create_quote.py# Pytest-BDD scenario binder for quote creation tests
│
├── ui/                     # Web Execution Portal (Dashboard)
│   ├── app.py              # Zero-dependency multi-threaded HTTP server and REST API
│   ├── Dockerfile          # Production Docker container configuration for future hosting
│   ├── README.md           # Documentation for the UI portal and cloud deployment
│   └── templates/
│       └── index.html      # Responsive dashboard interface (Tailwind CSS)
│
├── utilities/              # Reusable support libraries and framework engines
│   ├── artifact_manager.py # Utilities to clean and generate Allure HTML reports
│   ├── config.py           # Centralized configuration loader for .env settings
│   ├── excel_reader.py     # Parses and normalizes scenario rows from Config.xlsx
│   ├── logger.py           # Configures per-test log files with password masking
│   └── scenario_data.py    # Global data structures holding active scenario values
│
└── artifacts/              # Automatically generated test output files (git-ignored)
    ├── allure-results/     # Raw test results, metadata, and attachment files
    ├── allure-report/      # Compiled static HTML dashboard generated by Allure
    ├── logs/               # Detailed execution text logs organized by test module
    ├── screenshots/        # Full-page per-step and final screenshots
    └── traces/             # Playwright traces retained for failed attempts
```

---

## 5. Tech Stack

| Technology | Version / Requirement | Why It Is Used |
|---|---|---|
| **Python** | `>=3.12, <3.14` | Modern, clean programming language powering the test framework. |
| **Playwright** | `>=1.65.2` | Reliable, fast browser automation engine controlling Google Chrome. |
| **pytest** | `>=9.2.0` | Test runner providing command-line execution, fixtures, test discovery, and assertions. |
| **pytest-bdd** | `>=9.0.1` | Enables Behavior-Driven Development (BDD), writing scenarios in human-readable Gherkin. |
| **openpyxl** | `>=3.1.5` | Reads test input tables from the external Excel workbook (`Config.xlsx`). |
| **python-dotenv**| `>=1.2.4` | Loads sensitive credentials from `.env` securely into Python without hardcoding. |
| **pytest-rerunfailures**| `>=16.7` | Automatically retries failed tests once to prevent false alarms from temporary network blips. |
| **Ruff** | `>=0.17.5` | Blazing-fast linter and code formatter ensuring consistent code standards. |
| **Allure Report**| `>=2.16.2` (plugin) | Generates visually rich, interactive HTML reports with attached logs and screenshots. |
| **uv** | Modern package manager | High-speed dependency resolver and virtual environment manager. |

---

## 6. Prerequisites

1. **Python 3.12 or 3.13**
   - Check version:
     ```bash
     python --version
     ```
2. **`uv` Package Manager (Recommended)** or standard `pip`
   - Install `uv` on Windows (PowerShell):
     ```powershell
     powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
     ```
3. **Google Chrome Browser**
   - The test runner is configured with `--browser-channel chrome` in `pyproject.toml`. Ensure Google Chrome is installed.
4. **Allure CLI & Java (Optional, for viewing HTML reports)**
   - Requires Java runtime (JRE/JDK 11+).
   - Install Allure CLI via npm: `npm install -g allure-commandline`.

---

## 7. Step-by-Step Setup & Installation

### Step 1: Open the Project Directory
```powershell
cd "C:\Users\Aditya Garg\Desktop\AQ_play"
```

### Step 2: Install Dependencies via `uv`
```powershell
uv sync --locked --all-groups
```
*(Alternative using standard pip: `python -m venv .venv; .venv\Scripts\Activate.ps1; pip install -r requirements.txt`)*

### Step 3: Install Playwright Chrome Support
```powershell
uv run playwright install chrome
```

### Step 4: Configure Environment Variables
Copy `.env.example` to create your local `.env`:
```powershell
Copy-Item .env.example .env
```
Edit `.env` and fill in your credentials:
```ini
AQ_BASE_URL="https://aqnext.azurewebsites.net/"
AQ_USERNAME="your_email@example.com"
AQ_PASSWORD="your_password_here"
EXCEL_FILE="testdata/Config.xlsx"
```

---

## 8. Ways to Run the Framework

### Option A: Interactive Web Execution Portal (Recommended for Beginners & QA)

We have built a dedicated **Web Execution Portal** so you can run tests visually without memorizing CLI parameters:

```powershell
uv run python ui_runner.py
# or
python ui_runner.py
```

- Automatically starts the server at `http://localhost:8080` and opens your default web browser.
- **Toggle Headed / Headless:** Switch between watching the Chrome browser live or running quietly in the background.
- **Select Scenario:** Choose any scenario loaded automatically from `testdata/Config.xlsx`.
- **Select Target Suite:** Run all tests or isolate specific modules (`test_login.py`, `test_create_quote.py`).
- **Live Console:** Watch real-time test execution output line-by-line.
- **Allure Action:** Generate and open Allure HTML reports with one click.

---

### Option B: Command-Line Interface (CLI)

Run tests directly from PowerShell or terminal:

#### 1. Run Login Test (Headless)
```powershell
uv run pytest tests/test_login.py --ids TestScenario_1
```

#### 2. Run Login Test in Headed Mode (Watch Browser Live)
```powershell
uv run pytest tests/test_login.py --ids TestScenario_1 --headed
```

#### 3. Run Create Quote Test
```powershell
uv run pytest tests/test_create_quote.py --ids TestScenario_1
```

#### 4. Run Entire Test Suite (Default Local Run)
```powershell
uv run pytest --ids TestScenario_1
```

#### 5. Simulate CI Execution Locally (Excluding `@skip_ci`)
```powershell
uv run pytest -m "not skip_ci" --ids TestScenario_1
```

---

## 9. Selective CI Execution (`@skip_ci`)

Our framework adopts **BDD Tagging (`@skip_ci`)** as the standard mechanism to control execution environments:

- **Scenarios tagged with `@skip_ci`** in their `.feature` file (e.g. `features/create_quote.feature`) are **automatically excluded in GitHub Actions CI**.
- **In Local Environments**, running `uv run pytest --ids <ScenarioID>` executes **all** tests by default.

For full details, patterns, and alternatives, see [EXCLUDE_TESTS_GUIDE.md](EXCLUDE_TESTS_GUIDE.md).

---

## 10. Viewing Test Reports & Artifacts

### 1. Execution Logs
Check `artifacts/logs/<module>/` to view detailed step-by-step logs with timestamps. Each test attempt's log is also attached to its Allure result.

### 2. Screenshots
Check `artifacts/screenshots/<module>/<scenario-id>/` for full-page screenshots captured after each successful BDD step and at test completion. These screenshots are attached to the Allure result as well.

### 3. Failure Diagnostics
Authenticated failed attempts include a final screenshot, a sanitized current-page URL, and a Playwright trace. Traces are attached to Allure and retained under `artifacts/traces/`; passing attempts do not retain trace files.

### 4. Allure HTML Dashboard
The report is generated after every test run, including failed runs. To rebuild it manually, use the project helper, which stages the report in the system temporary directory before publishing it:
```powershell
# 1. Compile the HTML report
uv run python -c "from utilities.artifact_manager import generate_allure_report; raise SystemExit(not generate_allure_report())"

# 2. Open dashboard in browser
allure open artifacts/allure-report
```

---

## 11. Code Quality & Formatting (Ruff)

Before submitting any code, verify formatting and linting:

```powershell
# Check for lint errors and apply safe fixes
uv run ruff check . --fix

# Verify code formatting
uv run ruff format --check .

# Auto-format all files
uv run ruff format .
```

---

## 12. CI/CD Pipeline (GitHub Actions)

The repository includes an enterprise CI/CD workflow at `.github/workflows/tests.yml`:

- **Triggers:** Automatically on Pull Requests and pushes targeting `main`, as well as manual triggers (`workflow_dispatch`).
- **Matrix Testing:** Runs concurrently on **Python 3.12** and **Python 3.13** on `ubuntu-latest`.
- **Quality Gates:** Executes Ruff linting and formatting checks before running tests.
- **Browser Setup:** Automatically installs Google Chrome and system dependencies via Playwright.
- **Artifact Upload:** Preserves `artifacts/` (logs, screenshots, failure traces, and Allure results) as downloadable build artifacts for 14 days.

For local CI simulation using `act`, refer to the testing guide.

---

## 13. Common Issues & Troubleshooting

### 1. `UsageError: Please provide a Scenario ID using --ids TestScenario-1`
- **Cause:** Pytest was executed without specifying which row to load from Excel.
- **Fix:** Append `--ids <Scenario_Name>` (e.g. `uv run pytest --ids TestScenario_1`).

### 2. `ValueError: Scenario ID '...' not found in 'Applicant Information' sheet`
- **Cause:** The ID provided does not match any entry in Column A of `testdata/Config.xlsx`.
- **Fix:** Open `testdata/Config.xlsx` and verify the exact casing and spelling.

### 3. `BrowserType.launch: Executable doesn't exist at ...` (Chrome Not Found)
- **Cause:** Playwright cannot locate standard Google Chrome on the operating system.
- **Fix:** Ensure Chrome is installed and run `uv run playwright install chrome`.

### 4. `Allure CLI was not found` / Report directory is empty
- **Cause:** Allure command-line tool is not installed or Java is missing.
- **Fix:** Install Allure (`npm install -g allure-commandline`), verify Java (`java -version`), and compile using `allure generate artifacts/allure-results --output artifacts/allure-report --clean`.

---

*For contribution guidelines, Page Object design patterns, and Git workflows, read [CONTRIBUTING.md](CONTRIBUTING.md).*
