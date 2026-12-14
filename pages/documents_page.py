import re
from pathlib import Path

from playwright.sync_api import Locator, Page, Response, expect

from pages.base_page import BasePage


class DocumentsPage(BasePage):
    """Documents workbook section: Additional Information Forms upload and verification."""

    _UPLOAD_ENDPOINT = "/aqform/UploadFileToCloud"

    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._documents_tab = self.page.locator("#Sidebar").get_by_text("Documents", exact=True)

        section_heading = self.page.locator("h4.fb-section_heading", has_text=re.compile(r"^\s*Documents\s*$"))
        self._section = self.page.locator("[id^='PageScrollContent-']").filter(has=section_heading)
        self._section_heading = self._section.locator("h4.fb-section_heading")

        # Additional Information Forms widget (separate from the read-only Quote Documents table).
        self._forms = self._section.locator("aq-additional-forms")
        self._forms_label = self._forms.locator("label", has_text=re.compile(r"^\s*Additional Information Forms\s*$"))
        self._add_new_btn = self._forms.get_by_role("button", name="Add New", exact=True)

        # Inline editor row rendered by Add New; Save/Cancel here are row-level, not the quote toolbar.
        self._editor = self._forms.locator("div.locationContainerAddNew")
        self._form_name_input = self._editor.get_by_placeholder("Form Name", exact=True)
        self._file_input = self._editor.locator("input[type='file']")
        self._selected_file_name = self._editor.locator("#uploadMyFile")
        self._row_save_btn = self._editor.get_by_role("button", name="Save", exact=True)

        table_body = self._forms.locator("div.fb-div-table div.table-body")
        self._header_row = table_body.locator("div.row").filter(
            has=self.page.locator("div.cell", has_text=re.compile(r"^\s*Action\s*$"))
        )
        # Saved form rows: data rows (not the empty '.outercell' placeholder) that carry row action buttons.
        self._saved_rows = table_body.locator("div.row:not(.outercell)").filter(has=self.page.locator("button"))

    # ========================================================
    # HELPERS
    # ========================================================

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _form_name_column(self) -> int:
        """1-based position of the 'Form Name' column, read from the table header."""

        expect(self._header_row).to_have_count(1, timeout=15000)
        headers = [text.strip() for text in self._header_row.locator("div.cell").all_inner_texts()]
        if "Form Name" not in headers:
            raise AssertionError(f"'Form Name' column not found in Additional Information Forms header: {headers}")
        return headers.index("Form Name") + 1

    def _saved_rows_named(self, form_name: str) -> Locator:
        column = self._form_name_column()
        name_cell = self.page.locator(
            f"div.cell:nth-child({column})",
            has_text=re.compile(rf"^\s*{re.escape(form_name)}\s*$"),
        )
        return self._saved_rows.filter(has=name_cell)

    @staticmethod
    def _stored_name_pattern(source: Path) -> re.Pattern:
        # The application stores the upload as '<original stem>-<id>-<timestamp><original suffix>'.
        return re.compile(rf"^{re.escape(source.stem)}.*{re.escape(source.suffix)}$", re.IGNORECASE)

    @staticmethod
    def _source_file(file_path: str) -> Path:
        source = Path(str(file_path).strip())
        if not source.is_file():
            raise FileNotFoundError(f"Documents upload file from Excel does not exist: {source}")
        return source

    def _is_upload_response(self, response: Response) -> bool:
        return response.request.method == "POST" and self._UPLOAD_ENDPOINT in response.url

    # ========================================================
    # NAVIGATION
    # ========================================================

    def open_documents(self) -> None:
        """Open the Documents section from the left workbook sidebar."""

        self._wait_for_loading()
        expect(self._documents_tab).to_be_visible(timeout=30000)
        self._documents_tab.click()
        self._wait_for_loading()
        expect(self._section_heading).to_be_visible(timeout=30000)
        expect(self._forms_label).to_be_visible(timeout=30000)
        expect(self._add_new_btn).to_be_visible(timeout=30000)

    # ========================================================
    # ADDITIONAL INFORMATION FORMS
    # ========================================================

    def add_document(self, form_name: str, file_path: str) -> str:
        """Add one Additional Information Form, click row-level Save and verify the saved row.

        Returns the stored file name the application reported for the upload.
        """

        form_name = str(form_name).strip()
        source = self._source_file(file_path)

        self._wait_for_loading()
        expect(self._editor).to_have_count(0)
        saved_before = self._saved_rows.count()
        named_before = self._saved_rows_named(form_name).count()

        self._add_new_btn.click()
        expect(self._editor).to_have_count(1, timeout=15000)
        expect(self._form_name_input).to_be_visible()

        self._form_name_input.fill(form_name)
        expect(self._form_name_input).to_have_value(form_name)

        expect(self._file_input).to_have_count(1)
        self._file_input.set_input_files(source)
        expect(self._selected_file_name).to_have_value(source.name)

        with self.page.expect_response(self._is_upload_response, timeout=60000) as upload_info:
            self._row_save_btn.click()
        upload = upload_info.value
        if not upload.ok:
            raise AssertionError(f"Form upload failed with HTTP {upload.status} for '{form_name}'.")

        stored_name = upload.text().strip().strip('"')
        if not self._stored_name_pattern(source).fullmatch(stored_name):
            raise AssertionError(
                f"Upload response for '{form_name}' returned unexpected stored file name '{stored_name}' "
                f"(expected it to derive from '{source.name}')."
            )

        self._wait_for_loading()
        expect(self._editor).to_have_count(0, timeout=30000)
        expect(self._saved_rows).to_have_count(saved_before + 1, timeout=30000)
        expect(self._saved_rows_named(form_name)).to_have_count(named_before + 1, timeout=30000)

        return stored_name

    def add_documents(self, records: list[dict]) -> list[str]:
        """Add every Excel record as an Additional Information Form; returns stored file names."""

        if not records:
            raise ValueError("No Documents records were loaded for this Scenario ID.")

        return [self.add_document(record["form_name"], record["file"]) for record in records]

    def matches_documents(self, records: list[dict]) -> bool:
        """Verify every Excel record is saved as its own row in the Additional Information Forms table."""

        if not records:
            raise ValueError("No Documents records were loaded for this Scenario ID.")

        self._wait_for_loading()
        expect(self._editor).to_have_count(0)
        expect(self._saved_rows).to_have_count(len(records), timeout=30000)

        column = self._form_name_column()
        saved_names = [
            text.strip() for text in self._saved_rows.locator(f"div.cell:nth-child({column})").all_inner_texts()
        ]
        expected_names = [str(record["form_name"]).strip() for record in records]
        if sorted(saved_names) != sorted(expected_names):
            raise AssertionError(f"Saved form names {saved_names} do not match Excel form names {expected_names}.")

        return True
