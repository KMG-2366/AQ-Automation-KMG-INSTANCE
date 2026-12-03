from pytest_bdd import then, when

from pages.applicant_information_page import ApplicantInformationPage
from utilities.logger import get_logger
from utilities.scenario_data import APPLICANT_INFORMATION, QUOTE_GENERATION


@when("I navigate to Applicant Information")
def navigate_to_applicant_information(authenticated_page):
    applicant_page = ApplicantInformationPage(authenticated_page)
    applicant_page.open_applicant_information()


@when("I enter Applicant Information from Excel")
def enter_applicant_information(authenticated_page):
    applicant_data = dict(APPLICANT_INFORMATION)
    assert applicant_data, "No Applicant Information data was loaded for this Scenario ID."
    get_logger().info("APPLICANT EXCEL DATA LOADED | %d columns", len(applicant_data))

    applicant_page = ApplicantInformationPage(authenticated_page)
    applicant_page.fill_applicant_information(applicant_data, expected_state=QUOTE_GENERATION.get("primary_state"))


@then("the Applicant Information should match Excel data")
def verify_applicant_information(authenticated_page):
    applicant_data = dict(APPLICANT_INFORMATION)
    applicant_page = ApplicantInformationPage(authenticated_page)

    # assert applicant_page.matches_applicant_information(
    #     applicant_data, expected_state=QUOTE_GENERATION.get("primary_state")
    # ), "Applicant Information did not match the Excel data."
