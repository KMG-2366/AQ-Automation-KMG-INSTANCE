from pytest_bdd import then, when

from pages.applicant_information_page import ApplicantInformationPage
from pages.contact_information_page import ContactInformationPage
from steps.applicant_information_steps import enter_applicant_information, navigate_to_applicant_information
from steps.locations_steps import navigate_to_locations, save_locations, verify_locations
from utilities.excel_reader import ExcelReader
from utilities.logger import get_logger
from utilities.scenario_data import APPLICANT_INFORMATION, QUOTE_GENERATION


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


@when("I complete Applicant Information from Excel")
def complete_applicant_information(authenticated_page):
    navigate_to_applicant_information(authenticated_page)
    enter_applicant_information(authenticated_page)
    applicant_data = dict(APPLICANT_INFORMATION)
    assert applicant_data, "No Applicant Information data was loaded for this Scenario ID."
    assert ApplicantInformationPage(authenticated_page).matches_applicant_information(
        applicant_data, expected_state=QUOTE_GENERATION.get("primary_state")
    )


@when("I save all Locations from Excel")
def save_locations_before_contact(authenticated_page, scenario_id):
    navigate_to_locations(authenticated_page)
    save_locations(authenticated_page, scenario_id)
    verify_locations(authenticated_page, scenario_id)


@when("I navigate to Contact Information")
def navigate_to_contact_information(authenticated_page):
    ContactInformationPage(authenticated_page).open_contact_information()


@when("I enter Contact Information from Excel", target_fixture="premises_result")
def enter_contact_information(authenticated_page, scenario_id):
    records = _contact_records(scenario_id)
    contact_page = ContactInformationPage(authenticated_page)
    contact_page.fill_contact_information(records[0])
    assert contact_page.matches_contact_information(records[0])
    result = contact_page.add_premises_information(records)
    sequence = " -> ".join(item["save_action"] for item in result["outcomes"])
    get_logger().info("Premises records saved and verified: %s; save sequence: %s", len(result["outcomes"]), sequence)
    return result


@then("the Contact Information should match Excel data")
def verify_contact_information(authenticated_page, scenario_id):
    assert ContactInformationPage(authenticated_page).matches_contact_information(_contact_record(scenario_id))


@then("the Premises result should match Excel on Contact Information")
def verify_premises_information(authenticated_page, scenario_id, premises_result):
    contact_page = ContactInformationPage(authenticated_page)
    assert contact_page.matches_premises_information(premises_result)
    assert contact_page.matches_contact_information(_contact_record(scenario_id))
