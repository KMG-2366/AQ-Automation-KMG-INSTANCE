from pytest_bdd import then, when

from pages.locations_page import LocationsPage
from pages.replacement_cost_page import ReplacementCostPage
from utilities.excel_reader import ExcelReader


def _load_first_location_record(scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Locations", scenario_id)
    if not records:
        raise ValueError(f"No Locations records were found for Scenario ID '{scenario_id}'.")
    return records[0]


def _load_replacement_cost_records(scenario_id):
    # The shared scenario loader contains the first record only, as it does for Crime.
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Replacement Cost", scenario_id)
    if not records:
        raise ValueError(f"No Replacement Cost records were found for Scenario ID '{scenario_id}'.")
    ReplacementCostPage._validate_records(records)
    return records


@when("I save the first Location from Excel for Replacement Cost")
def save_first_location_for_replacement_cost(authenticated_page, scenario_id):
    LocationsPage(authenticated_page).add_locations([_load_first_location_record(scenario_id)])


@then("the first Location for Replacement Cost should match Excel")
def verify_first_location_for_replacement_cost(authenticated_page, scenario_id):
    assert LocationsPage(authenticated_page).matches_locations([_load_first_location_record(scenario_id)]), (
        "The first saved Location for Replacement Cost did not match Excel."
    )


@when("I navigate to Replacement Cost")
def navigate_to_replacement_cost(authenticated_page):
    ReplacementCostPage(authenticated_page).open_replacement_cost()


@when("I save all Replacement Cost records from Excel in the current quote")
def save_replacement_cost(authenticated_page, scenario_id):
    ReplacementCostPage(authenticated_page).add_replacement_cost(_load_replacement_cost_records(scenario_id))


@then("all Replacement Cost records should match the Excel records")
def verify_replacement_cost(authenticated_page, scenario_id):
    assert ReplacementCostPage(authenticated_page).matches_replacement_cost(
        _load_replacement_cost_records(scenario_id)
    ), "Saved Replacement Cost records did not match Excel."
