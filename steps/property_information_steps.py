from pytest_bdd import then, when

from pages.property_information_page import PropertyInformationPage
from utilities.excel_reader import ExcelReader


def _load_property_information_records(scenario_id: str) -> list[dict]:
    """Load Property Information rows while preserving distinct Building# and Building columns."""

    target_id = ExcelReader._normalize_scenario_id(scenario_id)
    with ExcelReader() as reader:
        sheet = reader.workbook["Property Information"]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
        if not headers:
            return []

        normalized_headers = []
        for header in headers:
            if header is not None and str(header).strip() == "Building#":
                normalized_headers.append("building_number")
            else:
                normalized_headers.append(ExcelReader._normalize_header(header))

        records = []
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if not row or ExcelReader._normalize_scenario_id(row[0]) != target_id:
                continue

            record = {}
            for index, key in enumerate(normalized_headers[1:], start=1):
                if key is not None:
                    record[key] = row[index] if index < len(row) else None
            records.append(record)

        return records


@when("I navigate to Property Information")
def navigate_to_property_information(authenticated_page):
    PropertyInformationPage(authenticated_page).open_property_information()


@when("I save all Property Information records from Excel in the current quote")
def save_property_information(authenticated_page, scenario_id):
    records = _load_property_information_records(scenario_id)
    assert records, f"No Property Information records were found for Scenario ID '{scenario_id}'."

    PropertyInformationPage(authenticated_page).add_property_information(records)


@then("all Property Information records should match the Excel records")
def verify_property_information(authenticated_page, scenario_id):
    records = _load_property_information_records(scenario_id)

    assert PropertyInformationPage(authenticated_page).matches_property_information(records), (
        "Saved Property Information did not match Excel records."
    )
