from pytest_bdd import given, then, when

from pages.general_liability_information_page import GeneralLiabilityInformationPage
from utilities.excel_reader import ExcelReader
from utilities.logger import get_logger
from utilities.scenario_data import GENERAL_LIABILITY_INFORMATION


@given("General Liability Information records are loaded from Excel", target_fixture="general_liability_records")
def load_general_liability_records(scenario_id):
    with ExcelReader() as reader:
        records = reader.get_sheet_records("General Liablity Information", scenario_id)
    assert records, f"No General Liablity Information records were found for Scenario ID '{scenario_id}'."
    GeneralLiabilityInformationPage._scenario_values(records)
    # Module-local spelling reconciliation; preserve the central first-record convention.
    # The all-record fixture remains authoritative for repeatable tables.
    GENERAL_LIABILITY_INFORMATION.clear()
    GENERAL_LIABILITY_INFORMATION.update(records[0])
    get_logger().info(
        "AQ-008 loaded %s record(s) from General Liablity Information; module dictionary populated with %s columns.",
        len(records),
        len(GENERAL_LIABILITY_INFORMATION),
    )
    return records


@when("I navigate to General Liability Information")
def navigate_to_general_liability_information(authenticated_page):
    GeneralLiabilityInformationPage(authenticated_page).open_general_liability_information()


@when("I enter all General Liability Information records from Excel")
def enter_general_liability_information(authenticated_page, general_liability_records):
    GeneralLiabilityInformationPage(authenticated_page).enter_general_liability_information(general_liability_records)


@then("all General Liability Information answers and records should match Excel")
def verify_general_liability_information(authenticated_page, general_liability_records):
    assert GeneralLiabilityInformationPage(authenticated_page).matches_general_liability_information(
        general_liability_records
    ), "General Liability Information answers or table records did not match Excel."
