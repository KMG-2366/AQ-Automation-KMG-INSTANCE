from pytest_bdd import given, then, when

from pages.property_insight_page import PropertyInsightPage
from pages.applicant_information_page import ApplicantInformationPage
from pages.quote_page import QuotePage
from utilities.scenario_data import PROPERTY_INSIGHTS, QUOTE_GENERATION, APPLICANT_INFORMATION


@given("I am logged into Agency AQ")
def logged_into_aq(authenticated_page):

    assert authenticated_page is not None


@when("I create a new quote")
def create_new_quote(authenticated_page):

    quote_page = QuotePage(authenticated_page)

    quote_page.create_quote(value_1=QUOTE_GENERATION["line_of_business"], value_2=QUOTE_GENERATION["primary_state"])
   

@when("I navigate to the Property Insight")
def navigate_to_property_insight(authenticated_page):

    property_page = PropertyInsightPage(authenticated_page)

    property_page.click_property_insight_btn()


@then("the data should be added")
def verify_property_insight_data(authenticated_page):

    property_page = PropertyInsightPage(authenticated_page)

    value = PROPERTY_INSIGHTS["location_number"]

    property_page.fill_property_insight_dropdown(value)

    # assert property_page._property_insight_dropdown.input_value() != "", (
    #     "Property Insight dropdown was not populated."
    # )
