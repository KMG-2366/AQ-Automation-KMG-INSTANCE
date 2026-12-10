from pytest_bdd import then, when

from pages.contact_information_page import ContactInformationPage
from pages.inland_marine_page import InlandMarinePage
from pages.locations_page import LocationsPage
from utilities.excel_reader import ExcelReader


def _inland_marine_records(scenario_id):
    with ExcelReader() as reader:
        sheet = reader.workbook["Inland Marine"]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
        if not headers or headers[0] != "Test Scenario ID":
            raise ValueError("Inland Marine must have 'Test Scenario ID' as its first Excel column.")
        records = reader.get_sheet_records("Inland Marine", scenario_id)
    if not records:
        raise ValueError(f"No Inland Marine records for Scenario ID '{scenario_id}'.")
    return records


@when("I navigate through Locations without entering data")
def navigate_through_locations(authenticated_page):
    LocationsPage(authenticated_page).open_locations()


@when("I navigate through Contact Information without entering data")
def navigate_through_contact_information(authenticated_page):
    ContactInformationPage(authenticated_page).open_contact_information()


@when("I navigate to Inland Marine")
def navigate_to_inland_marine(authenticated_page):
    InlandMarinePage(authenticated_page).open_inland_marine()


@when("I enter Inland Marine details from Excel", target_fixture="inland_marine_result")
def enter_inland_marine(authenticated_page, scenario_id):
    return InlandMarinePage(authenticated_page).add_inland_marine(_inland_marine_records(scenario_id))


@then("all Inland Marine records should match Excel data")
def verify_inland_marine(authenticated_page, inland_marine_result):
    assert InlandMarinePage(authenticated_page).matches_inland_marine(inland_marine_result)
