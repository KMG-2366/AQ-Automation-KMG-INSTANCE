import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class CarrierSubmissionPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._carrier_tab = self.page.locator("#Sidebar").get_by_text("Carrier Submission", exact=True)
        self._carrier_section = self.page.locator("#PageScrollContent-17")
        self._carrier_heading = self._carrier_section.locator("h4.fb-section_heading")
        self._carrier_table = self._carrier_section.locator("aq-carrier-submission div.table-body_carrier")
        self._carrier_rows = self._carrier_table.locator("div.row.header")

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _carrier_checkbox(self, carrier_name: str) -> Locator:
        """Locate the selection checkbox for a carrier row by exact Carrier Name."""

        name_cell = self.page.locator(
            "div.cell.col",
            has_text=re.compile(rf"^\s*{re.escape(carrier_name.strip())}\s*$", re.IGNORECASE),
        )
        row = self._carrier_rows.filter(has=name_cell)
        expect(row).to_have_count(1, timeout=15000)
        return row.locator("input[type='checkbox']")

    def open_carrier_submission(self) -> None:
        """Open the Carrier Submission tab from the left workbook sidebar."""

        self._wait_for_loading()
        expect(self._carrier_tab).to_be_visible(timeout=30000)
        self._carrier_tab.click()
        self._wait_for_loading()
        expect(self._carrier_heading).to_be_visible(timeout=30000)
        expect(self._carrier_table).to_be_visible(timeout=30000)

    def select_carriers(self, records: list[dict]) -> None:
        """Check every carrier listed across Excel rows for the active Scenario ID."""

        if not records:
            raise ValueError("No Carrier Submission records were loaded for this Scenario ID.")

        for record in records:
            carrier_name = record.get("carrier_name")
            if carrier_name is None or not str(carrier_name).strip():
                continue
            checkbox = self._carrier_checkbox(str(carrier_name))
            expect(checkbox).to_be_visible(timeout=15000)
            if not checkbox.is_checked():
                checkbox.check()
            expect(checkbox).to_be_checked()

    def matches_carriers(self, records: list[dict]) -> bool:
        """Verify every carrier from Excel is checked in the Carrier Submission table."""

        carrier_names = [
            str(r["carrier_name"]).strip()
            for r in records
            if r.get("carrier_name") is not None and str(r["carrier_name"]).strip()
        ]
        if not carrier_names:
            return False

        for carrier_name in carrier_names:
            expect(self._carrier_checkbox(carrier_name)).to_be_checked()

        return True
