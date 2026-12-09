from pytest_bdd import then, when

from pages.business_auto_page import BusinessAutoPage
from utilities.excel_reader import ExcelReader


def _business_auto_records(scenario_id):
    with ExcelReader() as reader:
        sheet = reader.workbook["Business Auto"]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
        if not headers or headers[0] != "Test Scenario ID":
            raise ValueError("Business Auto must have 'Test Scenario ID' as its first Excel column.")
        records = reader.get_sheet_records("Business Auto", scenario_id)
    if not records:
        raise ValueError(f"No Business Auto records for Scenario ID '{scenario_id}'.")
    return records


@when("I navigate to Business Auto")
def navigate_to_business_auto(authenticated_page):
    BusinessAutoPage(authenticated_page).open_business_auto()


@when("I enter Business Auto details from Excel", target_fixture="business_auto_result")
def enter_business_auto(authenticated_page, scenario_id):
    return BusinessAutoPage(authenticated_page).add_business_auto(_business_auto_records(scenario_id))


@then("all Business Auto records should match Excel data")
def verify_business_auto(authenticated_page, business_auto_result):
    assert BusinessAutoPage(authenticated_page).matches_business_auto(business_auto_result)
