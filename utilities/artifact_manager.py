import json
import shutil
import subprocess
import tempfile

from utilities.config import PROJECT_ROOT

ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

ALLURE_RESULTS_DIR = ARTIFACTS_DIR / "allure-results"
ALLURE_REPORT_DIR = ARTIFACTS_DIR / "allure-report"
LOGS_DIR = ARTIFACTS_DIR / "logs"
SCREENSHOTS_DIR = ARTIFACTS_DIR / "screenshots"
TRACES_DIR = ARTIFACTS_DIR / "traces"
ALLURE_HIERARCHY_LABELS = {"parentSuite", "suite", "feature", "story"}


def clean_allure_results():
    """Remove previous execution results before a new test run."""

    shutil.rmtree(ALLURE_RESULTS_DIR, ignore_errors=True)
    ALLURE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def clean_allure_report():
    """Remove the previous HTML report."""

    shutil.rmtree(ALLURE_REPORT_DIR, ignore_errors=True)


def clean_previous_artifacts():
    """Keep only artifacts from the latest execution."""

    clean_allure_results()
    clean_allure_report()

    for directory in (LOGS_DIR, SCREENSHOTS_DIR, TRACES_DIR):
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir(parents=True, exist_ok=True)

    print("\nPrevious execution artifacts cleaned.")


def remove_allure_hierarchy_labels():
    """Remove suite and BDD hierarchy labels from raw test results."""

    for result_file in ALLURE_RESULTS_DIR.glob("*-result.json"):
        result = json.loads(result_file.read_text(encoding="utf-8"))
        labels = result.get("labels", [])
        if not isinstance(labels, list) or any(not isinstance(label, dict) for label in labels):
            raise ValueError(f"Invalid Allure labels in result file: {result_file}")

        filtered_labels = [label for label in labels if label.get("name") not in ALLURE_HIERARCHY_LABELS]
        if len(filtered_labels) != len(labels):
            result["labels"] = filtered_labels
            result_file.write_text(
                json.dumps(result, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )


def generate_allure_report() -> bool:
    """Generate the Allure HTML report."""

    result_files = list(ALLURE_RESULTS_DIR.glob("*-result.json"))

    if not result_files:
        print("\nNo Allure test result files found.")
        return False

    remove_allure_hierarchy_labels()

    allure_binary = shutil.which("allure") or "allure"

    try:
        with tempfile.TemporaryDirectory(prefix="aq-allure-report-") as temp_dir:
            result = subprocess.run(
                [
                    allure_binary,
                    "generate",
                    str(ALLURE_RESULTS_DIR.resolve()),
                    "--output",
                    temp_dir,
                    "--clean",
                ],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            if result.returncode != 0:
                print("\nAllure report generation failed.")
                print(result.stderr or result.stdout)
                return False

            if ALLURE_REPORT_DIR.exists():
                shutil.rmtree(ALLURE_REPORT_DIR)
            shutil.copytree(temp_dir, ALLURE_REPORT_DIR)
    except FileNotFoundError:
        print("\nAllure CLI was not found. Please verify that Allure is installed and available in PATH.")
        return False
    except OSError as exc:
        print(f"\nCould not publish the Allure report: {exc}")
        return False

    print("\nAllure HTML report generated successfully!")
    print(f"Report location: {ALLURE_REPORT_DIR}")
    print("Open it using: allure open artifacts/allure-report")
    return True
