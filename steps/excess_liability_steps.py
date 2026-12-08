from pytest_bdd import then, when

from pages.excess_liability_page import ExcessLiabilityPage
from utilities.excel_reader import ExcelReader


@when("I navigate to Excess Liability")
def navigate_to_excess_liability(authenticated_page):
    ExcessLiabilityPage(authenticated_page).open_excess_liability()


@when("I save all Excess Liability records from Excel in the current quote")
def save_excess_liability(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Excess Liability", scenario_id)
    assert records, f"No Excess Liability records were found for Scenario ID '{scenario_id}'."

    ExcessLiabilityPage(authenticated_page).add_excess_liability(records)


@then("all Excess Liability records should match the Excel records")
def verify_excess_liability(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Excess Liability", scenario_id)

    assert ExcessLiabilityPage(authenticated_page).matches_excess_liability(records), (
        "Saved Excess Liability did not match Excel records."
    )
