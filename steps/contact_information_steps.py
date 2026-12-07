from pytest_bdd import then, when

from pages.contact_information_page import ContactInformationPage
from utilities.excel_reader import ExcelReader
from utilities.logger import get_logger


def _contact_records(scenario_id):
    with ExcelReader() as reader:
        sheet = reader.workbook["Contact Information"]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
        if not headers or headers[0] != "Test Scenario ID":
            raise ValueError("Contact Information must have 'Test Scenario ID' as its first Excel column.")
        records = reader.get_sheet_records("Contact Information", scenario_id)
    assert records, f"No Contact Information records for Scenario ID '{scenario_id}'."
    return records


def _contact_record(scenario_id):
    return _contact_records(scenario_id)[0]


@when("I navigate to Contact Information")
def navigate_to_contact_information(authenticated_page):
    ContactInformationPage(authenticated_page).open_contact_information()


@when("I enter Contact Information from Excel")
def enter_contact_information(authenticated_page, scenario_id):
    ContactInformationPage(authenticated_page).fill_contact_information(_contact_record(scenario_id))


@then("the Contact Information should match Excel data")
def verify_contact_information(authenticated_page, scenario_id):
    assert ContactInformationPage(authenticated_page).matches_contact_information(_contact_record(scenario_id))


@when("I process Premises Information from Excel", target_fixture="premises_result")
def add_premises_information(authenticated_page, scenario_id):
    result = ContactInformationPage(authenticated_page).add_premises_information(_contact_records(scenario_id))
    saved = sum(item["status"] == "SAVED" for item in result["outcomes"])
    skipped = len(result["outcomes"]) - saved
    get_logger().info("Premises result: %s; saved=%s; skipped=%s", result["status"], saved, skipped)
    return result


@then("the Premises result should match Excel on Contact Information")
def verify_premises_information(authenticated_page, scenario_id, premises_result):
    contact_page = ContactInformationPage(authenticated_page)
    assert contact_page.matches_premises_information(premises_result)
    assert contact_page.matches_contact_information(_contact_record(scenario_id))
