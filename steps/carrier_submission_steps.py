from pytest_bdd import then, when

from pages.carrier_submission_page import CarrierSubmissionPage
from utilities.excel_reader import ExcelReader


@when("I navigate to Carrier Submission")
def navigate_to_carrier_submission(authenticated_page):
    CarrierSubmissionPage(authenticated_page).open_carrier_submission()


@when("I select all Carriers from Excel in the current quote")
def select_carriers_from_excel(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Carrier Submission", scenario_id)
    assert records, f"No Carrier Submission records were found for Scenario ID '{scenario_id}'."

    CarrierSubmissionPage(authenticated_page).select_carriers(records)


@then("all selected Carriers should match the Excel records")
def verify_selected_carriers(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Carrier Submission", scenario_id)

    assert CarrierSubmissionPage(authenticated_page).matches_carriers(records), (
        "Selected Carriers did not match Excel records."
    )
