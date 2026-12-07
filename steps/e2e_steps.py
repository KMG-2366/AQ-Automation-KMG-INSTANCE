from pytest_bdd import then, when

from pages.property_insight_page import PropertyInsightPage
from utilities.scenario_data import PROPERTY_INSIGHTS


@when("I enter Property Insights data from Excel")
def enter_property_insight_data(authenticated_page):
    property_page = PropertyInsightPage(authenticated_page)
    property_page.click_property_insight_btn()
    value = PROPERTY_INSIGHTS["location_number"]
    property_page.fill_property_insight_dropdown(value)
    assert property_page.matches_property_insight_dropdown(value), (
        f"Property Insight dropdown did not select '{value}'."
    )


@then("quote should be created")
def verify_full_quote_page(authenticated_page):
    pass
