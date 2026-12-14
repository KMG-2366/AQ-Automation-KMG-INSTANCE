from pytest_bdd import then, when

from pages.property_insight_page import PropertyInsightPage
from utilities.scenario_data import PROPERTY_INSIGHTS


@when("I navigate to the Property Insight")
def navigate_to_property_insight(authenticated_page):
    PropertyInsightPage(authenticated_page).click_property_insight_btn()


@then("the data should be added")
def verify_property_insight_data(authenticated_page):
    property_page = PropertyInsightPage(authenticated_page)
    value = PROPERTY_INSIGHTS["location_number"]
    property_page.fill_property_insight_dropdown(value)
    assert property_page.matches_property_insight_dropdown(value), (
        f"Property Insight dropdown did not select '{value}'."
    )
