# Team Coding Standards & Contribution Guide (`CONTRIBUTING.md`)

Welcome to the **Agency AQ Automation Framework (`AQ_play`)**.

To ensure our test automation remains maintainable, scalable, robust, and readable as the team expands, **all contributors must adhere to the standards outlined in this guide**. 

Every pull request (PR) will be validated by automated CI checks and reviewed against these criteria before merging.

---

## 1. Folder Structure & File Placement

Always place new files in their designated architectural directory. Never place selectors in step files or test logic in page objects.

```text
AQ_play/
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md  # Standardized PR submission checklist
│   └── workflows/
│       └── tests.yml             # GitHub Actions CI matrix workflow
│
├── features/               # Gherkin BDD specifications (.feature)
├── pages/                  # Page Object Model (POM) classes (.py)
├── steps/                  # BDD Step definitions (.py)
├── testdata/               # External test data spreadsheets (.xlsx)
├── tests/                  # Pytest test discovery entry points (.py)
├── ui/                     # Web Execution Portal (Dashboard)
│   ├── app.py              # Zero-dependency HTTP server
│   ├── Dockerfile          # Container configuration for future cloud hosting
│   └── templates/          # HTML templates for the web portal
├── ui_runner.py            # Local launcher for the Web Execution Portal
├── utilities/              # Shared helper modules and framework engines (.py)
│
├── artifacts/              # Local test outputs (never commit files here)
│   ├── allure-results/
│   ├── allure-report/
│   ├── logs/
│   └── screenshots/
│
├── conftest.py             # Global pytest fixtures and lifecycle hooks
├── EXCLUDE_TESTS_GUIDE.md  # Guide on skipping/excluding tests in CI vs Local
├── pyproject.toml          # Project configuration, dependencies, and tool settings
└── README.md               # Main framework onboarding guide
```

### Where does my code belong?
| Component | Destination Directory | Example File | Description |
|---|---|---|---|
| **BDD Scenarios** | `features/` | `features/endorsement.feature` | Plain-English Gherkin scenarios (`Given`, `When`, `Then`). |
| **Page Objects** | `pages/` | `pages/endorsement_page.py` | UI locators and user action methods for a specific web page. |
| **Step Definitions** | `steps/` | `steps/endorsement_steps.py` | Connects Gherkin steps to Page Object methods. |
| **Test Runners** | `tests/` | `tests/test_endorsement.py` | Pytest-BDD `@scenario` binding file. |
| **Web Portal** | `ui/` | `ui/app.py` | Interactive dashboard for headed/headless test runs. |
| **Utilities** | `utilities/` | `utilities/date_helper.py` | Framework-wide reusable utilities or third-party adapters. |
| **Test Data** | `testdata/` | `testdata/Config.xlsx` | Excel workbook containing test scenario rows. |

> **Note on Step Discovery:** `conftest.py` automatically registers any file inside `steps/` ending with `_step.py` or `_steps.py`. You do **not** need to manually import steps into `conftest.py`.

---

## 2. Naming Conventions

Follow standard Python PEP 8 conventions combined with our framework-specific naming rules:

| Category | Convention | Pattern / Rules | Examples |
|---|---|---|---|
| **Files & Modules** | `snake_case` | Lowercase with underscores. Suffix files by role (`_page.py`, `_steps.py`, `test_*.py`). | `quote_page.py`, `quote_steps.py`, `test_quote.py` |
| **Classes** | `PascalCase` | Capitalize each word. Match file name. | `QuotePage`, `LoginPage`, `ExcelReader` |
| **Methods / Functions** | `snake_case` | Descriptive action verbs. | `open_login_page()`, `create_quote()`, `get_scenario_data()` |
| **Variables & Instances** | `snake_case` | Clear, intent-revealing names. | `scenario_data`, `quote_page`, `attempt_count` |
| **Constants & Globals** | `UPPER_SNAKE_CASE`| All uppercase with underscores. | `PROJECT_ROOT`, `AQ_BASE_URL`, `SHEET_DATA_MAPPING` |
| **UI Locators** | `snake_case` + suffix | Name describes the element followed by its control type suffix. | `submit_btn`, `email_input`, `state_combobox`, `agree_checkbox` |

### Standard Locator Suffixes
Always suffix locator variables so their UI element type is immediately obvious:
- Button: `_btn` (e.g., `signin_btn`, `ok_btn`)
- Input / Textbox: `_input` (e.g., `email_input`, `password_input`)
- Dropdown / Select: `_combobox` or `_select` (e.g., `state_combobox`)
- Checkbox: `_checkbox` (e.g., `terms_checkbox`)
- Radio Button: `_radio_btn` (e.g., `no_radio_btn`)
- Link / Anchor: `_link` (e.g., `forgot_password_link`)
- Modal / Dialog: `_modal` or `_dialog` (e.g., `confirm_modal`)
- Table / Grid: `_table` or `_grid` (e.g., `quotes_table`)

---

## 3. Page Object Model (POM) Standards

Every Page Object must adhere to the following architecture:

1. **Inherit from `BasePage`:** Always subclass `BasePage`. This automatically provides:
   - Built-in navigation methods (`navigate_to`, `get_title`, `wait_for_page_load`).
   - **Automatic Action Logging:** Through `BasePage.__init_subclass__`, all public methods are automatically decorated and logged without writing repetitive `logger.info()` statements.
2. **Initialize Locators in `__init__`:** Store all element locators as attributes in the constructor. Do not locate elements inline inside methods.
3. **Encapsulate User Workflows:** Methods should represent user actions or page state inquiries, returning values or navigating to subsequent pages.
4. **No Assertions in Page Actions:** Page action methods should perform actions. Assertion logic belongs in Step Definitions or dedicated query methods (e.g., `is_full_quote_page_open()`).

### Standard Page Object Template

```python
# pages/endorsement_page.py
from playwright.sync_api import Page
from pages.base_page import BasePage


class EndorsementPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        # ====================================================
        # LOCATORS
        # ====================================================
        self.endorsement_btn = self.page.get_by_role("button", name="Add Endorsement")
        self.policy_number_input = self.page.get_by_role("textbox", name="Policy Number")
        self.coverage_combobox = self.page.get_by_role("combobox", name="Coverage Type")
        self.save_btn = self.page.get_by_role("button", name="Save", exact=True)

    # ========================================================
    # ACTIONS
    # ========================================================
    def add_endorsement(self, policy_number: str, coverage_type: str):
        self.endorsement_btn.click()
        self.policy_number_input.fill(policy_number)
        self.coverage_combobox.select_option(coverage_type)
        self.save_btn.click()

    # ========================================================
    # STATE QUERIES
    # ========================================================
    def is_endorsement_saved(self) -> bool:
        return self.save_btn.is_hidden()
```

---

## 4. Locator Standards (Playwright Best Practices)

Fragile selectors are the #1 cause of flaky automation tests. We enforce Playwright's user-facing locator hierarchy.

### Locator Priority Hierarchy
Always prefer locators that mirror how users perceive and interact with the page:

1. **Role-based (Recommended):** `page.get_by_role("button", name="Submit")`
2. **Label-based:** `page.get_by_label("Username")`
3. **Placeholder-based:** `page.get_by_placeholder("Enter policy number")`
4. **Text-based:** `page.get_by_text("Welcome Back", exact=True)`
5. **Test ID (if available):** `page.get_by_test_id("quote-submit-btn")`
6. **CSS Selector (Only as fallback):** `page.locator("button.primary-action")`

### Strictly Avoid Fragile Selectors
❌ **NEVER use full/absolute XPaths:**
```python
# FORBIDDEN:
self.page.locator("/html/body/div[2]/div[1]/form/div[3]/button")
```
❌ **NEVER rely on auto-generated or dynamic IDs/classes:**
```python
# FORBIDDEN:
self.page.locator("#mat-input-14")
self.page.locator(".css-1x84a9z")
```
❌ **NEVER use arbitrary hard sleeps:**
```python
# FORBIDDEN:
import time

time.sleep(5)  # Use Playwright's auto-waiting or expect assertions instead!
```

---

## 5. Logging & Security Standards

The framework includes a centralized, thread-safe logger configured with **automatic secret redaction**.

### Logging Rules
1. **Use `get_logger()`:** Import from `utilities.logger`. Never use `print()` for framework debugging in production code.
2. **Never Log Sensitive Data:** Passwords, API tokens, and secrets must never appear in log files. The framework automatically masks values configured in `.env`, but you must also exercise caution when logging parameters.
3. **Public POM Methods Are Auto-Logged:** Any public method on a class inheriting from `BasePage` is automatically logged with its arguments and execution status.
4. **Log Key Milestones in Steps:** Use the logger to mark significant business events in your step definitions.

```python
from utilities.logger import get_logger

logger = get_logger()

# Good: Clear operational context
logger.info("Submitting policy endorsement for policy: %s", policy_id)

# Bad: Never log sensitive information or use raw print statements
# print(f"Logging in with password: {password}")
```

---

## 6. Exception Handling & Assertions

Test automation code must fail fast and accurately reflect application defects without silencing errors.

### Guidelines
1. **Never Swallow Exceptions:** Empty `try...except` blocks with `pass` or generic log-and-continue patterns are strictly prohibited.
   ```python
   # STRICTLY FORBIDDEN:
   try:
       quote_page.save_btn.click()
   except Exception:
       pass  # Hides application crashes and breaks retry logic!
   ```
2. **Let Framework Hooks Catch Failures:** The `pytest_runtest_makereport` hook in `conftest.py` monitors test failures. It automatically triggers retries, captures full-page screenshots, flushes log buffers, and attaches evidence to Allure. If you hide exceptions, failure artifacts will not be recorded.
3. **Meaningful Assertions:** Always provide an explicit failure message in `assert` statements explaining what went wrong:
   ```python
   # Good:
   assert quote_page.is_full_quote_page_open(), f"Full Quote page failed to load. Current URL: {authenticated_page.url}"
   ```

---

## 7. Selective CI Execution (`@skip_ci`)

When developing a new test flow that is not yet ready for automated CI execution, or when a feature requires manual intervention (such as specific MFA credentials):

1. Tag the scenario or feature with `@skip_ci` in its `.feature` file:
   ```gherkin
   @skip_ci
   Scenario: Create a new quote
   ```
2. **Behavior:**
   - GitHub Actions CI will automatically skip the test (`pytest -m "not skip_ci"`).
   - The test remains fully runnable on local developer machines (`uv run pytest`).

---

## 8. Code Quality & Formatting (Ruff)

We use **[Ruff](https://docs.astral.sh/ruff/)** for linting and code formatting. All code must pass linting and formatting before creating a pull request.

### Running Ruff Locally

```powershell
# Check for lint errors and automatically apply safe fixes
uv run ruff check . --fix

# Format all Python files according to standards
uv run ruff format .

# Check formatting compliance without making changes
uv run ruff format --check .
```

### Key Formatting Rules
- Line length: 88-100 characters.
- Target version: Python 3.12 (`pyproject.toml`).
- Imports sorted and organized (Standard library -> Third-party -> Local modules).
- No unused imports or variables.

---

## 9. Git Workflow & Collaboration

To maintain branch hygiene and prevent merge conflicts, follow this git workflow:

### A. Branch Naming Conventions
Always branch from `main`:
- `feature/<short-description>`: Adding new test scenarios or POMs (e.g., `feature/endorsement-flow`)
- `bugfix/<short-description>`: Fixing broken locators or framework bugs (e.g., `bugfix/quote-dropdown-locator`)
- `chore/<short-description>`: Dependency updates, refactoring, or docs (e.g., `chore/update-readme`)

### B. Commit Messages
Write clear, conventional commit messages:
```text
feat: add Page Object Model and BDD steps for policy endorsement
fix: update Microsoft login button locator for new SSO UI
chore: add ruff linting configuration to pyproject.toml
```

### C. Pull Request (PR) Requirements
Before opening a PR:
1. Ensure your branch is rebased on the latest `main`.
2. Fill out all sections of `.github/PULL_REQUEST_TEMPLATE.md`.
3. Verify that GitHub Actions CI passes across both Python 3.12 and 3.13 matrix jobs.

---

## 10. Pre-PR Verification & Testing Checklist

Before submitting your code for review, run through this mandatory checklist:

- [ ] **Run Linting & Formatting:**
  ```powershell
  uv run ruff check .
  uv run ruff format --check .
  ```
- [ ] **Run the Affected Test(s) Headed:**
  Visually verify browser interactions on your screen:
  ```powershell
  uv run pytest tests/test_<your_feature>.py --ids <ValidScenarioID> --headed
  ```
- [ ] **Run the Affected Test(s) Headless:**
  Ensure the test runs smoothly in headless background mode:
  ```powershell
  uv run pytest tests/test_<your_feature>.py --ids <ValidScenarioID>
  ```
- [ ] **Test via Web Portal (Optional but Recommended):**
  Launch `uv run python ui_runner.py` and verify execution through the UI dashboard.
- [ ] **Verify Artifacts:**
  - Check `artifacts/logs/` to confirm clean, descriptive logs without unmasked passwords.
  - If testing failure cases, verify that failure screenshots are captured in `artifacts/screenshots/`.
- [ ] **Verify Allure Report Generation:**
  ```powershell
  allure generate artifacts/allure-results --output artifacts/allure-report --clean
  allure open artifacts/allure-report
  ```
- [ ] **No Hardcoded Test Data or Credentials:**
  - Dynamic data is retrieved via `scenario_data.py`.
  - Credentials remain safely inside `.env`.

---

*Thank you for helping maintain high code quality and reliability across the Agency AQ Automation Framework!*
