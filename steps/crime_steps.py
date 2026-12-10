from pytest_bdd import then, when

from pages.crime_page import CrimePage
from utilities.excel_reader import ExcelReader


def _load_crime_records(scenario_id):
    # CRIME in the shared scenario loader contains the first record only.
    # Re-read the same mapped worksheet to retain every location, as existing modules do.
    with ExcelReader() as reader:
        records = reader.get_sheet_records("Crime", scenario_id)
    if not records:
        raise ValueError(f"No Crime records were found for Scenario ID '{scenario_id}'.")
    CrimePage._validate_records(records)
    return records


@when("I navigate to Crime")
def navigate_to_crime(authenticated_page):
    CrimePage(authenticated_page).open_crime()


@when("I save all Crime records from Excel in the current quote")
def save_crime(authenticated_page, scenario_id):
    CrimePage(authenticated_page).add_crime(_load_crime_records(scenario_id))


@then("all Crime records should match the Excel records")
def verify_crime(authenticated_page, scenario_id):
    assert CrimePage(authenticated_page).matches_crime(_load_crime_records(scenario_id)), (
        "Saved Crime values did not match Excel records."
    )
