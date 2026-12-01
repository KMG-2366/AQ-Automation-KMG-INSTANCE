# Guide: How to Exclude a Page or Test Flow in CI/CD and Local Environments

In UI automation, a **"Page"** represents a specific user journey or application module (such as the **Login Page**, **Quote Creation Page**, or **Policy Endorsement Page**), backed by its feature file (`features/*.feature`) and test runner (`tests/test_*.py`).

There are common situations where you need to exclude a specific page or flow from running:
- **Work In Progress (WIP):** The page or its locators are still being developed.
- **Environment Discrepancies:** A page requires manual MFA or behaves differently in CI vs. local environments.
- **Known Bugs / Quarantine:** A page has an open defect and you want to prevent pipeline failures while the bug is being fixed.
- **Execution Speed:** Running a quick local test on only one module without running all other pages.

---

## ⭐️ Project Standard: BDD Tagging (`@skip_ci`)

Our framework adopts **BDD Tagging (`@skip_ci`)** as the official, standard approach for excluding tests from CI/CD while keeping them fully runnable locally.

### 1. How It Works
- Scenarios or Features marked with `@skip_ci` in their `.feature` file are **automatically skipped in GitHub Actions CI**.
- The same scenarios **run normally in your local environment** when executing `uv run pytest --ids <ScenarioID>`.
- The marker is registered in `pyproject.toml`, and the CI runner automatically passes `-m "not skip_ci"`.

### 2. How to Exclude a Page/Scenario
Add `@skip_ci` directly above the `Scenario:` or `Feature:` in the feature file:

```gherkin
# features/create_quote.feature
Feature: Create Quote

  @skip_ci
  Scenario: Create a new quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to the full quote page
    Then the full quote page should be displayed
```

### 3. Framework Configuration (Already in Place)
- **`pyproject.toml`** defines the custom marker:
  ```toml
  [tool.pytest.ini_options]
  addopts = "-s -v --browser-channel chrome --reruns=1 --reruns-delay=2 --alluredir=artifacts/allure-results --clean-alluredir"
  markers = [
      "skip_ci: tests excluded from running in CI/CD pipeline",
  ]
  ```
- **`.github/workflows/tests.yml`** filters out the tag automatically:
  ```yaml
  - name: Run Pytest BDD Test Suite
    run: |
      SCENARIO="${{ github.event.inputs.scenario_id || 'TestScenario_1' }}"
      uv run pytest -m "not skip_ci" --ids "$SCENARIO"
  ```

### 4. Running Locally & via Web Portal
- **Via Web Execution Portal:**
  Launch `uv run python ui_runner.py`. In the portal, you can select whether to execute all tests or isolate a specific module (e.g. `test_login.py`) directly from the UI dropdown.
- **To run all tests including excluded ones (CLI default):**
  ```powershell
  uv run pytest --ids TestScenario_1
  ```
- **To simulate CI locally (excluding `@skip_ci`):**
  ```powershell
  uv run pytest -m "not skip_ci" --ids TestScenario_1
  ```
- **To run ONLY the excluded `@skip_ci` tests:**
  ```powershell
  uv run pytest -m "skip_ci" --ids TestScenario_1
  ```

---

## Alternative Approaches (For Specific Needs)

### Alternative A: Unconditional Skip Everywhere (`@pytest.mark.skip`)
Use this when a page has an active regression or bug and must **not** run anywhere (neither local nor CI).

In the test runner (e.g. `tests/test_create_quote.py`):
```python
import pytest
from pytest_bdd import scenario


@pytest.mark.skip(reason="Quote Page locators undergoing UI revamp. Bug #AQ-1042.")
@scenario("../features/create_quote.feature", "Create a new quote")
def test_create_quote():
    pass
```

### Alternative B: CLI Flags (Exclude Without Code Changes)
To bypass a file or scenario during an ad-hoc local run:
```powershell
# Ignore by file path
uv run pytest --ignore=tests/test_create_quote.py --ids TestScenario_1

# Ignore by test keyword expression
uv run pytest -k "not quote" --ids TestScenario_1
```
