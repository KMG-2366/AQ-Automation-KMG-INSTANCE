from pytest_bdd import then, when

from pages.documents_page import DocumentsPage
from utilities.excel_reader import ExcelReader

DOCUMENTS_SHEET = "Documents"
DOCUMENTS_HEADERS = ("Test Scenario ID", "Form Name", "File")


def _load_documents_records(scenario_id: str) -> list[dict]:
    """Read and validate every Documents record for the Scenario ID from Excel."""

    with ExcelReader() as reader:
        assert DOCUMENTS_SHEET in reader.workbook.sheetnames, f"Sheet '{DOCUMENTS_SHEET}' not found in workbook."

        header_row = next(reader.workbook[DOCUMENTS_SHEET].iter_rows(min_row=1, max_row=1, values_only=True), ())
        headers = [str(header).strip() if header is not None else None for header in header_row]
        while headers and headers[-1] is None:
            headers.pop()
        assert tuple(headers) == DOCUMENTS_HEADERS, (
            f"Sheet '{DOCUMENTS_SHEET}' headers {headers} do not match expected {list(DOCUMENTS_HEADERS)}."
        )

        records = reader.get_sheet_records(DOCUMENTS_SHEET, scenario_id)

    assert records, f"No Documents records were found for Scenario ID '{scenario_id}'."

    for number, record in enumerate(records, start=1):
        for field in ("form_name", "file"):
            value = record.get(field)
            assert value is not None and str(value).strip(), (
                f"Documents record {number} for Scenario ID '{scenario_id}' has an empty '{field}' value."
            )

    return [{"form_name": str(r["form_name"]).strip(), "file": str(r["file"]).strip()} for r in records]


@when("I navigate to Documents")
def navigate_to_documents(authenticated_page):
    DocumentsPage(authenticated_page).open_documents()


@when("I upload Documents from Excel")
def upload_documents_from_excel(authenticated_page, scenario_id):
    records = _load_documents_records(scenario_id)

    stored_files = DocumentsPage(authenticated_page).add_documents(records)

    assert len(stored_files) == len(records), (
        f"Expected {len(records)} Documents uploads, but {len(stored_files)} were saved."
    )


@then("the Documents should match Excel data")
def verify_documents(authenticated_page, scenario_id):
    records = _load_documents_records(scenario_id)

    assert DocumentsPage(authenticated_page).matches_documents(records), (
        "Saved Additional Information Forms did not match the Documents Excel records."
    )
