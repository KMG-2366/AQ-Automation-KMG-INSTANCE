from pytest_bdd import then, when

from pages.locations_page import LocationsPage
from utilities.excel_reader import ExcelReader


@when("I navigate to Locations")
def navigate_to_locations(authenticated_page):
    LocationsPage(authenticated_page).open_locations()


@when("I save all Locations from Excel in the current quote")
def save_locations(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Locations", scenario_id)
    assert records, f"No Locations records were found for Scenario ID '{scenario_id}'."

    LocationsPage(authenticated_page).add_locations(records)


@then("all Locations should match the Excel records")
def verify_locations(authenticated_page, scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Locations", scenario_id)

    assert LocationsPage(authenticated_page).matches_locations(records), "Saved Locations did not match Excel records."


@when("I refresh Property Insight once for the saved Locations")
def refresh_locations_property_insight(authenticated_page):
    LocationsPage(authenticated_page).refresh_property_insight()
