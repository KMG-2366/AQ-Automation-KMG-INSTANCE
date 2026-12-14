import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class LocationsPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self._locations_btn = self.page.locator("#Sidebar").get_by_text("Locations", exact=True)
        self._locations_section = self.page.locator("aq-location-new")
        self._loader = self.page.locator("app-loader .loader")
        self._listing_table = self._locations_section.locator(".fb-div-table")
        self._listing_rows = self._listing_table.locator(".location-row")
        self._listing_columns = {
            field: self._listing_rows.locator(f":scope > .cell:nth-child({column})")
            for field, column in {
                "zipcode": 2,
                "state": 3,
                "city": 4,
                "location_address": 5,
                "sic": 6,
                "naics": 7,
            }.items()
        }
        self._add_new_btn = self._locations_section.get_by_role("button", name="Add New", exact=True)
        self._refresh_btn = self._locations_section.get_by_role("button", name="Refresh Property Insight", exact=True)
        self._zip_input = self._locations_section.get_by_placeholder("99999", exact=True)
        self._state_input = self._locations_section.locator('input[name="stateitems"]')
        self._city_input = (
            self._locations_section.locator("label")
            .filter(has_text=re.compile(r"^\s*City\s*\*?\s*$"))
            .locator("xpath=following-sibling::input[1]")
        )
        self._address_input = (
            self._locations_section.locator("label")
            .filter(has_text=re.compile(r"^\s*Location Address\s*\*?\s*$"))
            .locator("xpath=following-sibling::input[1]")
        )
        self._sic_input = self._locations_section.locator('input[name="sicitems"]')
        self._naics_input = self._locations_section.locator('input[name="naicsitems"]')
        self._autocomplete_options = self._locations_section.locator("ul.fb-autocomplete-list li:visible")
        self._save_btn = self._locations_section.get_by_role("button", name="Save", exact=True)
        self._save_add_new_btn = self._locations_section.get_by_role("button", name="Save & Add New", exact=True)
        self._cancel_btn = self._locations_section.get_by_role("button", name="Cancel", exact=True)

    @staticmethod
    def _option_pattern(value):
        text = str(value).strip()
        if "-" in text:
            code, description = text.split("-", 1)
            return re.compile(
                rf"^\s*{re.escape(code.strip())}\s*-\s*{re.escape(description.strip())}\s*$", re.IGNORECASE
            )
        return re.compile(rf"^\s*{re.escape(text)}(?:\s*-.*)?$", re.IGNORECASE)

    @staticmethod
    def _zip_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        if len(digits) == 5:
            return re.compile(rf"^{re.escape(digits)}(?:-\d{{4}})?$")
        if len(digits) == 9:
            return re.compile(rf"^{re.escape(digits[:5])}-?{re.escape(digits[5:])}$")
        return re.compile(rf"^{re.escape(str(value).strip())}$")

    def _wait_for_loading(self):
        expect(self._loader).to_be_hidden(timeout=60000)

    def _wait_for_angular(self):
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )

    def _select_autocomplete(self, locator, value):
        text = str(value).strip()
        search_text = text.split("-", 1)[1].strip() if "-" in text else text
        locator.fill(search_text)
        matching_option = self._autocomplete_options.filter(has_text=self._option_pattern(text))
        expect(matching_option).to_have_count(1, timeout=15000)
        matching_option.click()
        expect(locator).to_have_value(self._option_pattern(text))

    def open_locations(self):
        self._wait_for_loading()
        self._wait_for_angular()
        self._locations_btn.click()
        self._wait_for_angular()
        expect(self._locations_btn.locator("xpath=ancestor::li[1]")).to_have_class(re.compile(r"\bactive\b"))
        expect(self._add_new_btn).to_be_visible(timeout=30000)

    def add_locations(self, records: list[dict]):
        if not records:
            raise ValueError("No Locations records were loaded for this Scenario ID.")
        for index, record in enumerate(records, start=1):
            for field in ("zipcode", "location_address", "sic", "naics"):
                if record.get(field) is None or not str(record[field]).strip():
                    raise ValueError(f"Locations record {index} is missing {field}.")

        initial_count = self._listing_rows.count()
        self._add_new_btn.click()
        for index, record in enumerate(records):
            expect(self._zip_input).to_be_visible()
            # A fresh form must not retain the preceding location's ZIP lookup result.
            expect(self._state_input).to_have_value("")
            expect(self._city_input).to_have_value("")
            self._zip_input.fill(str(record["zipcode"]).strip())
            self._zip_input.press("Tab")
            expect(self._state_input).to_have_value(re.compile(r"\S"), timeout=30000)
            expect(self._city_input).to_have_value(re.compile(r"\S"), timeout=30000)
            self._wait_for_loading()
            self._address_input.fill(str(record["location_address"]).strip())
            self._select_autocomplete(self._sic_input, record["sic"])
            self._select_autocomplete(self._naics_input, record["naics"])

            if index < len(records) - 1:
                self._save_add_new_btn.click()
                expect(self._zip_input).to_have_value("", timeout=30000)
            else:
                self._save_btn.click()
                expect(self._save_btn).to_be_hidden(timeout=30000)
            self._wait_for_loading()
            expect(self._listing_rows).to_have_count(initial_count + index + 1, timeout=30000)

        expect(self._add_new_btn).to_be_visible(timeout=30000)

    def matches_locations(self, records: list[dict]) -> bool:
        expect(self._add_new_btn).to_be_visible()
        offset = self._listing_rows.count() - len(records)
        if not records or offset < 0:
            return False
        for index, record in enumerate(records, start=offset):
            expect(self._listing_columns["zipcode"].nth(index)).to_have_text(self._zip_pattern(record["zipcode"]))
            address_pattern = re.escape(str(record["location_address"]).strip())
            address_pattern = re.sub(
                r"\bST\\\.(?!\w)", lambda _: r"(?:ST\.|SAINT)", address_pattern, flags=re.IGNORECASE
            )
            address_pattern = re.sub(r"\bDRIVE\b", "(?:DRIVE|DR)", address_pattern, flags=re.IGNORECASE)
            expect(self._listing_columns["location_address"].nth(index)).to_have_text(
                re.compile(rf"^{address_pattern}$", re.IGNORECASE)
            )
            for field in ("state", "city"):
                expect(self._listing_columns[field].nth(index)).to_have_text(re.compile(r"\S"))
            for field in ("sic", "naics"):
                expect(self._listing_columns[field].nth(index)).to_have_text(self._option_pattern(record[field]))
        return True

    def refresh_property_insight(self):
        self._wait_for_loading()
        expect(self._add_new_btn).to_be_visible()
        self._refresh_btn.click()
        self._wait_for_loading()
        expect(self._add_new_btn).to_be_visible()
