from pytest_bdd import then, when

from pages.commercial_liability_limits_page import CommercialLiabilityLimitsPage
from utilities.excel_reader import ExcelReader


def _commercial_liability_records(scenario_id):
    with ExcelReader() as reader:
        sheet = reader.workbook["Commercial Liability"]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
        if not headers or headers[0] != "Test Scenario ID":
            raise ValueError("Commercial Liability must have 'Test Scenario ID' as its first Excel column.")
        records = reader.get_sheet_records("Commercial Liability", scenario_id)
    if not records:
        raise ValueError(f"No Commercial Liability records for Scenario ID '{scenario_id}'.")
    return records


@when("I navigate to Commercial Liability Limits")
def navigate_to_commercial_liability_limits(authenticated_page):
    CommercialLiabilityLimitsPage(authenticated_page).open_commercial_liability_limits()


@when("I enter Commercial Liability Limits from Excel")
def enter_commercial_liability_limits(authenticated_page, scenario_id):
    CommercialLiabilityLimitsPage(authenticated_page).fill_limits(_commercial_liability_records(scenario_id)[0])


@then("the Commercial Liability Limits should match Excel data")
def verify_commercial_liability_limits(authenticated_page, scenario_id):
    assert CommercialLiabilityLimitsPage(authenticated_page).matches_limits(
        _commercial_liability_records(scenario_id)[0]
    )


@when("I enter the remaining Commercial Liability fields from Excel")
def enter_remaining_commercial_liability(authenticated_page, scenario_id):
    CommercialLiabilityLimitsPage(authenticated_page).fill_remaining_sections(
        _commercial_liability_records(scenario_id)[0]
    )


@then("the remaining Commercial Liability fields should match Excel data")
def verify_remaining_commercial_liability(authenticated_page, scenario_id):
    assert CommercialLiabilityLimitsPage(authenticated_page).matches_remaining_sections(
        _commercial_liability_records(scenario_id)[0]
    )


@when("I save Schedule of Hazards after Locations from Excel", target_fixture="hazards_result")
def save_schedule_of_hazards_after_locations(authenticated_page, scenario_id):
    return CommercialLiabilityLimitsPage(authenticated_page).add_schedule_of_hazards(
        _commercial_liability_records(scenario_id), require_saved_location=True
    )


@then("all Schedule of Hazards records should be saved from Excel")
def verify_saved_schedule_of_hazards(authenticated_page, hazards_result):
    assert hazards_result["status"] == "SAVED", hazards_result["reason"]
    assert CommercialLiabilityLimitsPage(authenticated_page).matches_schedule_of_hazards(hazards_result)
