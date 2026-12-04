from pytest_bdd import then, when

from pages.prior_history_page import PriorHistoryPage
from utilities.excel_reader import ExcelReader


@when("I navigate to Prior History")
def navigate_to_prior_history(authenticated_page):
    PriorHistoryPage(authenticated_page).open_prior_history()


@when("I save all Prior History records from Excel in the current quote")
def save_prior_history(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Prior History", scenario_id)
    assert records, f"No Prior History records were found for Scenario ID '{scenario_id}'."

    PriorHistoryPage(authenticated_page).add_prior_history(records)


@then("all Prior History records should match the Excel records")
def verify_prior_history(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Prior History", scenario_id)

    assert PriorHistoryPage(authenticated_page).matches_prior_history(records), (
        "Saved Prior History did not match Excel records."
    )
