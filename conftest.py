import importlib
import pkgutil
import platform
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import allure
import pytest

import steps
from utilities.artifact_manager import (
    ALLURE_RESULTS_DIR,
    TRACES_DIR,
    clean_previous_artifacts,
    generate_allure_report,
)
from utilities.config import Config
from utilities.excel_reader import ExcelReader
from utilities.logger import (
    close_test_logger,
    configure_test_logger,
    get_logger,
    module_name_for,
    redact_secrets,
    safe_name,
)
from utilities.scenario_data import QUOTE_GENERATION, initialize

PROJECT_ROOT = Path(__file__).resolve().parent


# ============================================================
# TEST EXECUTION INITIALIZATION
# ============================================================


def pytest_runtest_setup(item):
    """Initialize test-specific state for every attempt."""

    item._aq_authenticated = getattr(item.session, "_aq_authenticated", False)
    item._aq_screenshot_page = getattr(item.session, "_aq_screenshot_page", None)
    item._aq_reports = {}
    item._aq_allure_inputs_added = False
    item._aq_trace_started = False
    item._aq_trace_context = None
    item._aq_step_count = 0

    configure_test_logger(item)


# ============================================================
# AUTOMATIC STEP MODULE REGISTRATION
# ============================================================


def pytest_configure(config):
    """Automatically register all pytest-BDD step modules."""

    step_modules = pkgutil.iter_modules(steps.__path__)

    for module_info in step_modules:
        module_name = module_info.name

        if module_name.endswith("_step") or module_name.endswith("_steps"):
            full_module_name = f"steps.{module_name}"

            module = importlib.import_module(full_module_name)

            config.pluginmanager.register(
                module,
                name=full_module_name,
            )

            print(f"\nRegistered step module: {full_module_name}")


# ============================================================
# CUSTOM CLI ARGUMENT
# ============================================================


def pytest_addoption(parser):
    parser.addoption(
        "--ids",
        action="store",
        default=None,
        help="Optional Scenario ID(s) to execute (defaults to all Execution=Yes rows in Excel)",
    )


def pytest_generate_tests(metafunc):
    """Dynamically parametrize tests with runnable Scenario IDs from Excel."""

    if "scenario_id" not in metafunc.fixturenames:
        return

    cli_ids = metafunc.config.getoption("--ids")
    if cli_ids and cli_ids.strip().lower() != "all":
        scenario_ids = [item.strip() for item in cli_ids.split(",") if item.strip()]
    else:
        with ExcelReader() as reader:
            scenario_ids = reader.get_runnable_scenario_ids()

    if not scenario_ids:
        raise pytest.UsageError(
            "No runnable Scenario IDs found in 'Quote Generation' sheet "
            "(ensure Execution=Yes) and no --ids argument was provided."
        )

    metafunc.parametrize("scenario_id", scenario_ids)


# ============================================================
# ARTIFACT CLEANUP AT EXECUTION START
# ============================================================


def pytest_sessionstart(session):
    """Clean previous execution artifacts once at the start of a new run."""

    session._aq_authenticated = False
    session._aq_screenshot_page = None

    clean_previous_artifacts()


# ============================================================
# LOAD SCENARIO DATA
# ============================================================


@pytest.fixture(autouse=True)
def load_scenario_data(request, scenario_id):
    with ExcelReader() as reader:
        scenario_data = reader.get_scenario_data(scenario_id)

    initialize(scenario_data)
    request.node._aq_scenario_id = scenario_id

    print(f"\nLoaded scenario data for: {scenario_id}")


# ============================================================
# BROWSER CONTEXT (SESSION-SCOPED: REUSED ACROSS SCENARIOS)
# ============================================================


@pytest.fixture(scope="session")
def aq_context(browser):
    if not Config.AQ_BASE_URL:
        raise pytest.UsageError("AQ_BASE_URL is missing from the .env file.")

    context = browser.new_context(base_url=Config.AQ_BASE_URL)
    target_host = urlsplit(Config.AQ_BASE_URL).hostname or "unknown"
    environment = {
        "Browser": f"{browser.browser_type.name} {browser.version}",
        "Operating System": platform.platform(),
        "Python": platform.python_version(),
        "Target Host": target_host,
        "Run Timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    environment_file = ALLURE_RESULTS_DIR / "environment.properties"
    environment_file.write_text(
        "".join(f"{key}={value}\n" for key, value in environment.items()),
        encoding="utf-8",
    )

    yield context

    context.close()


# ============================================================
# SHARED PAGE (SESSION-SCOPED: REUSED ACROSS SCENARIOS)
# ============================================================


@pytest.fixture(scope="session")
def aq_page(aq_context):
    page = aq_context.new_page()

    yield page

    page.close()


@pytest.fixture(autouse=True)
def finalize_playwright_trace(request):
    yield

    item = request.node
    context = getattr(item, "_aq_trace_context", None)
    if not getattr(item, "_aq_trace_started", False) or context is None:
        return

    attempt = getattr(item, "execution_count", 1)
    trace_directory = TRACES_DIR / module_name_for(item)
    scenario_id = getattr(item, "_aq_scenario_id", None)
    if scenario_id:
        trace_directory = trace_directory / safe_name(scenario_id)

    trace_directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    trace_path = trace_directory / f"{safe_name(item.name)}_attempt_{attempt}_{timestamp}.zip"
    context.tracing.stop(path=str(trace_path))
    item._aq_trace_path = trace_path


# ============================================================
# AUTHENTICATED PAGE (SESSION-SCOPED: LOGIN ONCE PER RUN)
# ============================================================


@pytest.fixture(scope="session")
def authenticated_page(aq_context, aq_page, request):
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    from pages.login_page import LoginPage

    request.session._aq_authenticated = False
    request.session._aq_screenshot_page = None

    if aq_page.is_closed():
        aq_page = aq_context.new_page()

    login_page = LoginPage(aq_page)

    if "agenciiq" not in aq_page.url.lower():
        login_page.open_login_page()

    # Wait briefly for the Microsoft login button to render on the SPA login page;
    # if it does not appear (e.g., already authenticated), skip login.
    try:
        login_page.ms_login_btn.wait_for(state="visible", timeout=15000)
        is_login_visible = True
    except PlaywrightTimeoutError:
        is_login_visible = False

    if is_login_visible:
        login_page.login_with_microsoft(
            email=Config.AQ_USERNAME,
            password=Config.AQ_PASSWORD,
        )

        # Do not enable screenshots until login has completed.
        login_page.ms_login_btn.wait_for(
            state="hidden",
            timeout=30000,
        )

    request.session._aq_authenticated = True
    request.session._aq_screenshot_page = aq_page

    get_logger().info("Authentication completed successfully.")

    return aq_page


# ============================================================
# BDD SCENARIO LOGGING
# ============================================================


def pytest_bdd_before_scenario(request, feature, scenario):
    get_logger().info(
        "SCENARIO STARTED | %s",
        scenario.name,
    )


def pytest_bdd_after_scenario(request, feature, scenario):
    get_logger().info(
        "SCENARIO EXECUTION FINISHED | %s",
        scenario.name,
    )


def pytest_bdd_before_step(
    request,
    feature,
    scenario,
    step,
    step_func,
):
    item = request.node
    if not item._aq_allure_inputs_added:
        for key, label in (
            ("line_of_business", "Line of Business"),
            ("primary_state", "Primary State"),
        ):
            value = QUOTE_GENERATION.get(key)
            if value is not None and value != "":
                allure.dynamic.parameter(label, str(value))

        item._aq_allure_inputs_added = True

    get_logger().info(
        "STEP STARTED | %s %s",
        step.keyword,
        step.name,
    )


def _is_authenticated(item):
    return bool(getattr(item, "_aq_authenticated", False) or getattr(item.session, "_aq_authenticated", False))


def _get_screenshot_page(item):
    return getattr(item, "_aq_screenshot_page", None) or getattr(item.session, "_aq_screenshot_page", None)


def _capture_screenshot(item, label: str, attach_to_allure: bool = False, allure_name: str = "Screenshot"):
    """Capture a full-page screenshot organized by module and Scenario ID."""

    if not _is_authenticated(item):
        return None

    page = _get_screenshot_page(item)
    if page is None or page.is_closed():
        return None

    logger = get_logger()

    try:
        screenshot_bytes = page.screenshot(full_page=True)

        module_name = module_name_for(item)
        scenario_id = getattr(item, "_aq_scenario_id", None)

        screenshot_directory = PROJECT_ROOT / "artifacts" / "screenshots" / module_name
        if scenario_id:
            screenshot_directory = screenshot_directory / safe_name(scenario_id)

        screenshot_directory.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        screenshot_path = screenshot_directory / f"{safe_name(label)}_{timestamp}.png"
        screenshot_path.write_bytes(screenshot_bytes)

        if attach_to_allure:
            allure.attach(
                screenshot_bytes,
                name=allure_name,
                attachment_type=allure.attachment_type.PNG,
            )

        return screenshot_path

    except Exception as exc:
        logger.error(
            "Could not capture screenshot (%s): %s",
            label,
            type(exc).__name__,
        )
        return None


def pytest_bdd_after_step(
    request,
    feature,
    scenario,
    step,
    step_func,
    step_func_args,
):
    get_logger().info(
        "STEP PASSED | %s %s",
        step.keyword,
        step.name,
    )

    item = request.node
    if not item._aq_trace_started and _is_authenticated(item):
        page = _get_screenshot_page(item)
        if page is not None and not page.is_closed():
            # Keep Microsoft SSO credentials out of Playwright traces.
            page.context.tracing.start(screenshots=True, snapshots=True, sources=True)
            item._aq_trace_context = page.context
            item._aq_trace_started = True

    item._aq_step_count = getattr(item, "_aq_step_count", 0) + 1
    screenshot_path = _capture_screenshot(
        item,
        label=f"step_{item._aq_step_count:02d}_{step.keyword}_{step.name}",
        attach_to_allure=True,
        allure_name=f"Step {item._aq_step_count:02d} - {step.keyword} {step.name}",
    )
    if screenshot_path:
        get_logger().info("Step screenshot saved locally and attached to Allure.")


def pytest_bdd_step_error(
    request,
    feature,
    scenario,
    step,
    step_func,
    step_func_args,
    exception,
):
    get_logger().error(
        "STEP FAILED | %s %s | %s",
        step.keyword,
        step.name,
        redact_secrets(f"{type(exception).__name__}: {exception}"),
    )


# ============================================================
# TEST REPORT HOOK
# ============================================================


@pytest.hookimpl(hookwrapper=True, trylast=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    logger = get_logger()

    logger.info(
        "TEST PHASE | %s | %s",
        report.when,
        report.outcome.upper(),
    )

    item._aq_reports[report.when] = report

    # --------------------------------------------------------
    # PASSING TEST SCREENSHOT
    # --------------------------------------------------------

    if report.when == "call" and report.passed and _is_authenticated(item):
        attempt = getattr(item, "execution_count", 1)
        if _capture_screenshot(
            item,
            label=f"{safe_name(item.name)}_attempt_{attempt}_passed",
            attach_to_allure=True,
            allure_name=f"Success Screenshot - Attempt {attempt}",
        ):
            logger.info("Success screenshot saved locally and attached to Allure.")

    # --------------------------------------------------------
    # ATTACH PER-ATTEMPT DETAILS AFTER TEARDOWN
    # --------------------------------------------------------

    if report.when == "teardown":
        failed_attempt = any(phase_report.outcome in {"failed", "rerun"} for phase_report in item._aq_reports.values())

        try:
            attach_execution_log(item)
            if failed_attempt:
                attach_failure_artifacts(item)
                attach_playwright_trace(item)
            else:
                discard_playwright_trace(item)
        except Exception as exc:
            logger.error(
                "Could not attach test artifacts: %s",
                type(exc).__name__,
            )
        finally:
            logger.info("TEST ATTEMPT FINISHED")
            close_test_logger()


# ============================================================
# ALLURE REPORT ATTACHMENTS
# ============================================================


def attach_execution_log(item):
    logger = get_logger()

    for handler in logger.handlers:
        handler.flush()

    log_file = getattr(
        item,
        "_aq_log_file",
        None,
    )

    if log_file and Path(log_file).is_file():
        allure.attach.file(
            str(log_file),
            name="Execution Log",
            attachment_type=allure.attachment_type.TEXT,
        )
    else:
        logger.warning("Execution log is unavailable for Allure attachment.")


def attach_failure_artifacts(item):
    logger = get_logger()

    if not _is_authenticated(item):
        logger.info("Allure screenshot skipped: authentication not verified.")
        return

    attempt = getattr(item, "execution_count", 1)
    if _capture_screenshot(
        item,
        label=f"{safe_name(item.name)}_attempt_{attempt}_failed",
        attach_to_allure=True,
        allure_name=f"Failure Screenshot - Attempt {attempt}",
    ):
        logger.info("Failure screenshot saved and attached to Allure.")

    page = _get_screenshot_page(item)
    if page is not None and not page.is_closed():
        parsed_url = urlsplit(page.url)
        safe_url = urlunsplit((parsed_url.scheme, parsed_url.netloc, parsed_url.path, "", ""))
        allure.attach(
            redact_secrets(f"Current URL: {safe_url}"),
            name="Failure Page Context",
            attachment_type=allure.attachment_type.TEXT,
        )


def attach_playwright_trace(item):
    trace_path = getattr(item, "_aq_trace_path", None)
    if trace_path and Path(trace_path).is_file():
        attempt = getattr(item, "execution_count", 1)
        allure.attach.file(
            str(trace_path),
            name=f"Playwright Trace - Attempt {attempt}",
            attachment_type=allure.attachment_type.ZIP,
        )
        get_logger().info("Playwright trace attached to Allure.")
    else:
        get_logger().info("Playwright trace is unavailable for this attempt.")


def discard_playwright_trace(item):
    trace_path = getattr(item, "_aq_trace_path", None)
    if trace_path:
        Path(trace_path).unlink(missing_ok=True)


# ============================================================
# ALLURE REPORT GENERATION
# ============================================================


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    """
    Generate the HTML report after every test run.
    """

    print("\nGenerating Allure report...")

    generate_allure_report()
