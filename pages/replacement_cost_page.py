import re
from decimal import Decimal

from openpyxl.cell.cell import ERROR_CODES
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class ReplacementCostPage(BasePage):
    _FIELDS = ("coverage_location", "building", "building_description", "replacement_cost", "question_a")

    def __init__(self, page: Page):
        super().__init__(page)
        self._section = page.locator("#PageScrollContent-13")
        self._tab = page.locator("#Sidebar").get_by_text("Replacement Cost", exact=True)
        self._loader = page.locator("app-loader .loader")
        # The other LocationBuilding component in this section is hidden BetterView data.
        self._table = self._section.locator("aq-location-building").filter(has=page.locator("#LocationClassCodeCell"))
        self._rows = self._table.locator("#LocationClassCodeTableCell.row.outercell")
        self._editor = self._table.locator(".locationContainerAddNew")
        self._add_new = self._table.get_by_role("button", name="Add New", exact=True)
        self._location = self._editor.locator("aq-coverage-location select")
        self._building = self._editor.locator("aq-number input")
        self._description = self._editor.locator("aq-textarea textarea")
        self._amount = self._editor.locator("aq-currency input")
        self._radios = {
            "yes": self._editor.locator("#BVRplcmntCostCont1"),
            "no": self._editor.locator("#BVRplcmntCostCont2"),
        }

    @staticmethod
    def _has_value(value):
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _amount_value(value):
        text = str(value).strip()
        if not re.fullmatch(r"\$?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?", text):
            raise ValueError("Replacement Cost must be a non-negative currency amount with at most two decimal places.")
        return Decimal(text.replace("$", "").replace(",", ""))

    @staticmethod
    def _building_value(value):
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        text = str(value).strip()
        if not re.fullmatch(r"\d+", text) or int(text) < 1:
            raise ValueError("Replacement Cost Building # must be a positive whole number.")
        return text

    @staticmethod
    def _answer(value):
        answer = str(value).strip().casefold()
        if answer not in {"yes", "no"}:
            raise ValueError("Replacement Cost Question A must contain Yes or No.")
        return answer

    @classmethod
    def _validate_records(cls, records):
        if not records:
            raise ValueError("No Replacement Cost records were found for the active scenario.")
        associations = set()
        for index, row in enumerate(records, start=1):
            missing = set(cls._FIELDS) - row.keys()
            if missing:
                raise ValueError(
                    f"Replacement Cost record {index}: missing Excel columns: {', '.join(sorted(missing))}."
                )
            for key in cls._FIELDS:
                value = row[key]
                if (
                    isinstance(value, bool)
                    or (value is not None and not isinstance(value, (str, int, float, Decimal)))
                    or (isinstance(value, str) and value in ERROR_CODES)
                ):
                    raise ValueError(f"Replacement Cost record {index}: invalid Excel value for '{key}'.")
                if key != "building_description" and not cls._has_value(value):
                    raise ValueError(f"Replacement Cost record {index}: required field '{key}' is blank.")
            try:
                building = cls._building_value(row["building"])
                cls._amount_value(row["replacement_cost"])
                cls._answer(row["question_a"])
            except ValueError as exc:
                raise ValueError(f"Replacement Cost record {index}: {exc}") from exc
            association = (str(row["coverage_location"]).strip().casefold(), building)
            if association in associations:
                raise ValueError(f"Replacement Cost record {index}: duplicate Coverage Location and Building #.")
            associations.add(association)

    def _wait_for_angular(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )

    def _raise_validation_errors(self):
        messages = [text.strip() for text in self._editor.locator(".display-error:visible").all_text_contents()]
        messages = [text for text in messages if text]
        if messages:
            raise ValueError(f"Replacement Cost application validation: {'; '.join(messages)}")

    def open_replacement_cost(self):
        self._wait_for_angular()
        expect(self._tab).to_be_visible()
        expect(self._tab.locator("xpath=..")).not_to_have_class(re.compile(r"\bstep-disabled\b"))
        self._tab.click()
        self._wait_for_angular()
        expect(self._section).to_be_visible()
        expect(self._table).to_have_count(1)
        expect(self._add_new).to_be_visible()

    def _select_location(self, value):
        expect(self._location).to_have_count(1)
        expect(self._location).to_be_visible()
        options = self._location.locator("option").all_text_contents()
        matches = [text for text in options if text.strip().casefold() == str(value).strip().casefold()]
        if len(matches) != 1 or not matches[0].strip() or matches[0].strip().casefold() == "select":
            raise ValueError(
                f"Replacement Cost Coverage Location '{value}' is unavailable or ambiguous in the dropdown. "
                f"Available options: {options!r}. "
                "This native select does not support manual text entry; no alternative Location was selected."
            )
        self._location.select_option(label=matches[0])
        self._wait_for_angular()
        self._raise_validation_errors()
        self._verify_location(value)

    def _verify_location(self, value):
        expect(self._location.locator("option:checked")).to_have_text(
            re.compile(rf"^\s*{re.escape(str(value).strip())}\s*$", re.IGNORECASE)
        )

    def _fill_record(self, row):
        self._select_location(row["coverage_location"])
        expect(self._building).to_be_visible()
        self._building.fill(self._building_value(row["building"]))
        self._building.press("Tab")
        self._wait_for_angular()
        self._raise_validation_errors()
        expect(self._description).to_be_visible()
        description = str(row["building_description"]) if row["building_description"] is not None else ""
        self._description.fill(description)
        expect(self._amount).to_be_visible()
        amount = format(self._amount_value(row["replacement_cost"]), "f")
        maximum = self._amount.get_attribute("maxlength")
        if maximum and len(amount) > int(maximum):
            raise ValueError("Replacement Cost amount exceeds the UI maximum length.")
        self._amount.fill(amount)
        self._amount.press("Tab")
        answer = self._answer(row["question_a"])
        self._editor.locator(f'label[for="{self._radios[answer].get_attribute("id")}"]').click()
        self._wait_for_angular()
        self._raise_validation_errors()
        self._verify_record(row)

    def _verify_record(self, row):
        self._verify_location(row["coverage_location"])
        expect(self._building).to_have_value(self._building_value(row["building"]))
        description = str(row["building_description"]) if row["building_description"] is not None else ""
        expect(self._description).to_have_value(description)
        assert self._amount_value(self._amount.input_value()) == self._amount_value(row["replacement_cost"]), (
            "Replacement Cost amount differs from its Excel record."
        )
        expect(self._radios[self._answer(row["question_a"])]).to_be_checked()

    def _verify_empty_editor(self):
        expect(self._editor).to_have_count(1)
        expect(self._editor).to_be_visible()
        expect(self._location).to_have_value("")
        for control in (self._building, self._description, self._amount):
            expect(control).to_have_value("")
        for radio in self._radios.values():
            expect(radio).not_to_be_checked()

    def _save_record(self, row, index, more_records):
        action = "Save & Add New" if more_records else "Save"
        self._editor.get_by_role("button", name=action, exact=True).click()
        self._wait_for_angular()
        self._raise_validation_errors()
        expect(self._rows).to_have_count(index + 1, timeout=30000)
        saved_row = self._rows.nth(index)
        expect(saved_row).to_contain_text(self._building_value(row["building"]))
        if self._has_value(row["building_description"]):
            expect(saved_row).to_contain_text(str(row["building_description"]))
        if more_records:
            self._verify_empty_editor()
        else:
            expect(self._editor).to_have_count(0)
            expect(self._add_new).to_be_visible()

    def _verify_saved_record(self, index, row):
        # The summary omits amount and answer, so verify the actual saved editor.
        self._rows.nth(index).locator("button:has(i.fa-pencil)").click()
        self._wait_for_angular()
        expect(self._editor).to_have_count(1)
        expect(self._editor).to_be_visible()
        self._verify_record(row)
        # This scoped Cancel restores the row's pre-edit model; it is not quote Cancel.
        self._editor.get_by_role("button", name="Cancel", exact=True).click()
        self._wait_for_angular()
        expect(self._editor).to_have_count(0)

    def add_replacement_cost(self, records):
        self._validate_records(records)
        expect(self._table).to_have_count(1)
        expect(self._rows).to_have_count(0)
        expect(self._editor).to_have_count(0)
        self._add_new.click()
        self._wait_for_angular()
        self._verify_empty_editor()
        for index, row in enumerate(records):
            self._fill_record(row)
            self._save_record(row, index, index < len(records) - 1)

    def matches_replacement_cost(self, records):
        self._validate_records(records)
        expect(self._editor).to_have_count(0)
        expect(self._rows).to_have_count(len(records))
        for index, row in enumerate(records):
            self._verify_saved_record(index, row)
        return True
