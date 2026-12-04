from pytest_bdd import given, then, when

from pages.applicant_information_page import ApplicantInformationPage
from pages.property_insight_page import PropertyInsightPage
from pages.quote_page import QuotePage
from utilities.scenario_data import APPLICANT_INFORMATION, PROPERTY_INSIGHTS, QUOTE_GENERATION

# ============================================================
# AUTHENTICATION
# ============================================================


@given("I am logged into Agency AQ")
def logged_into_aq(authenticated_page):

    # The authenticated_page fixture handles login.
    # No additional action is required here.

    assert authenticated_page is not None


# ============================================================
# CREATE QUOTE
# ============================================================


@when("I create a new quote")
def create_new_quote(authenticated_page):

    quote_page = QuotePage(authenticated_page)
    # TODO:
    # Replace these dictionary keys with the exact
    # normalized Excel column names.
    value_1 = QUOTE_GENERATION["line_of_business"]
    value_2 = QUOTE_GENERATION["primary_state"]
    quote_page.create_quote(value_1=value_1, value_2=value_2)


# ============================================================
# NAVIGATE TO FULL QUOTE
# ============================================================


@when("I enter Applicant Information from Excel")
def enter_applicant_information(authenticated_page):
    applicant_page = ApplicantInformationPage(authenticated_page)
    applicant_page.open_applicant_information()
    applicant_data = dict(APPLICANT_INFORMATION)
    assert applicant_data, "No Applicant Information data was loaded for this Scenario ID."
    applicant_page.fill_applicant_information(applicant_data, expected_state=QUOTE_GENERATION.get("primary_state"))


@when("I enter Property Insights data from Excel")
def verify_property_insight_data(authenticated_page):
    property_page = PropertyInsightPage(authenticated_page)
    property_page.click_property_insight_btn()
    value = PROPERTY_INSIGHTS["location_number"]

    property_page.fill_property_insight_dropdown(value)


# ============================================================
# VERIFY FULL QUOTE PAGE
# ============================================================


@then("quote should be created")
def verify_full_quote_page(authenticated_page):

    pass
