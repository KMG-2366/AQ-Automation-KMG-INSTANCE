import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class InlandMarinePage(BasePage):
    # Each repeatable section: (Excel key, UI label, aq component, control, kind).
    # "table" lists the fields the application renders in the section's saved table.
    _sections = (
        {
            "title": "Summary Information",
            "fields": (
                ("summary_information_location", "Location #", "aq-input", "input", "text"),
                ("summary_information_building", "Building #", "aq-input", "input", "text"),
                ("summary_information_class_code", "Class Code", "aq-classcode", "input", "text"),
                ("summary_information_blanket", "Blanket #", "aq-number", "input", "number"),
                ("summary_information_description", "Description", "aq-textarea", "textarea", "text"),
            ),
            "table": (
                "summary_information_building",
                "summary_information_blanket",
                "summary_information_description",
            ),
        },
        {
            "title": "Coverages/Cause of Loss",
            "fields": (
                ("coverages_cause_of_loss_limit", "Limit", "aq-currency", "input", "currency"),
                ("coverages_cause_of_loss_deductibles", "Deductible", "aq-currency", "input", "currency"),
                ("coverages_cause_of_loss_coinsurance", "Coinsurance %", "aq-decimal", "input", "decimal"),
                ("coverages_cause_of_loss_description", "Description", "aq-textarea", "textarea", "text"),
            ),
            "table": (
                "coverages_cause_of_loss_deductibles",
                "coverages_cause_of_loss_coinsurance",
                "coverages_cause_of_loss_description",
            ),
        },
        {
            "title": "Equipment Storage",
            "fields": (
                ("equipment_storage_location", "Location #", "aq-number", "input", "number"),
                ("equipment_storage_building", "Building #", "aq-number", "input", "number"),
                ("equipment_storage_maximum_value_inside", "Maximum Value Inside", "aq-currency", "input", "currency"),
                (
                    "equipment_storage_maximum_value_outside",
                    "Maximum Value Outside",
                    "aq-currency",
                    "input",
                    "currency",
                ),
            ),
            "table": (
                "equipment_storage_location",
                "equipment_storage_building",
                "equipment_storage_maximum_value_inside",
                "equipment_storage_maximum_value_outside",
            ),
        },
    )
    _coverage_flag = "inland_marine_coverage"

    def __init__(self, page: Page):
        super().__init__(page)
        heading = page.locator("h4.fb-section_heading").filter(has_text=re.compile(r"^\s*Inland Marine\s*$"))
        self._section = page.locator("[id^='PageScrollContent-']").filter(has=heading)
        self._heading = self._section.locator(heading)
        self._tab = page.locator("#Sidebar").get_by_text("Inland Marine", exact=True)
        self._tab_item = self._tab.locator("xpath=..")
        self._loader = page.locator("app-loader .loader")
        self._lists = {}
        for section in self._sections:
            container = self._section.locator("aq-list").filter(has=self._label(section["title"]))
            form = container.locator("#ListCellTable.locationContainerAddNew")
            self._lists[section["title"]] = {
                "container": container,
                "form": form,
                "add_new": container.get_by_role("button", name="Add New", exact=True),
                "save": form.get_by_role("button", name="Save", exact=True),
                "save_add_new": form.get_by_role("button", name="Save & Add New", exact=True),
                "rows": container.locator("#ListCellTable.row"),
                "headers": container.locator("#ListCell.row > .cell"),
                "controls": {
                    key: form.locator(component).filter(has=self._label(label)).locator(control)
                    for key, label, component, control, _ in section["fields"]
                },
            }

    # ============================================================
    # HELPERS
    # ============================================================

    def _label(self, text):
        return self.page.locator("label").filter(
            has_text=re.compile(rf"^\s*{re.escape(text)}\s*\*?\s*$", re.IGNORECASE)
        )

    @staticmethod
    def _has_value(value):
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _text(value):
        if isinstance(value, bool):
            return str(value)
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        if isinstance(value, (date, datetime)):
            return value.strftime("%m/%d/%Y")
        return str(value).replace("\r\n", "\n").strip()

    @classmethod
    def _text_pattern(cls, value):
        words = cls._text(value).split()
        return re.compile(r"^\s*" + r"\s+".join(map(re.escape, words)) + r"\s*$")

    @classmethod
    def _numeric_pattern(cls, value):
        """Match a number as the application formats it, e.g. 25000 -> '25,000' or '$25,000'."""
        text = cls._text(value)
        try:
            number = Decimal(text.replace(",", ""))
        except InvalidOperation:
            return cls._text_pattern(value)
        integer, _, fraction = format(number.normalize(), "f").partition(".")
        prefix = r"(?:-\s*\$?|\$?\s*-)\s*" if integer.startswith("-") else r"\$?\s*"
        digits = ",?".join(map(re.escape, integer.lstrip("-")))
        fraction_pattern = rf"\.{fraction}0*" if fraction else r"(?:\.0+)?"
        return re.compile(rf"^\s*{prefix}{digits}{fraction_pattern}\s*%?\s*$")

    def _pattern(self, kind, value):
        return self._text_pattern(value) if kind == "text" else self._numeric_pattern(value)

    def _wait_for_angular(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )

    @staticmethod
    def _columns(headers, labels):
        """Resolve each saved-table column from its rendered header label, not by position."""
        expect(headers.first).to_be_attached()
        rendered = [" ".join(text.split()).casefold() for text in headers.all_text_contents()]
        columns = {}
        for label in labels:
            matches = [index for index, text in enumerate(rendered) if text == " ".join(label.split()).casefold()]
            if len(matches) != 1:
                raise AssertionError(f"Expected one '{label}' column header; found {len(matches)} in {rendered}.")
            columns[label] = matches[0]
        return columns

    def _validate_columns(self, records):
        expected = {self._coverage_flag} | {field[0] for section in self._sections for field in section["fields"]}
        actual = set(records[0])
        if actual != expected:
            raise ValueError(
                "Inland Marine Excel columns do not match the automated fields. "
                f"Unmapped: {sorted(actual - expected)}; missing: {sorted(expected - actual)}."
            )

    def _section_records(self, section, records):
        """Only records with at least one value for this section become saved rows."""
        keys = [field[0] for field in section["fields"]]
        return [record for record in records if any(self._has_value(record.get(key)) for key in keys)]

    # ============================================================
    # NAVIGATION
    # ============================================================

    def open_inland_marine(self):
        self._wait_for_angular()
        expect(self._tab).to_be_visible(timeout=30000)
        self._tab.click()
        self._wait_for_angular()
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"), timeout=30000)
        expect(self._section).to_have_count(1)
        expect(self._heading).to_be_visible(timeout=30000)
        for section in self._sections:
            expect(self._lists[section["title"]]["container"]).to_have_count(1)
            expect(self._lists[section["title"]]["add_new"]).to_be_visible(timeout=30000)

    # ============================================================
    # FILL AND SAVE
    # ============================================================

    def _fill_form(self, section, record):
        controls = self._lists[section["title"]]["controls"]
        for key, _, _, _, kind in section["fields"]:
            control = controls[key]
            expect(control).to_have_count(1)
            value = record.get(key)
            if not self._has_value(value):
                continue
            expect(control).to_be_visible()
            expect(control).to_be_enabled()
            control.fill(self._text(value))
            control.press("Tab")
            self._wait_for_angular()
            if kind == "text":
                expect(control).to_have_value(self._text(value))
            else:
                expect(control).to_have_value(self._numeric_pattern(value))

    def _verify_row(self, section, index, record):
        ui = self._lists[section["title"]]
        labels = {field[0]: field[1] for field in section["fields"]}
        kinds = {field[0]: field[4] for field in section["fields"]}
        columns = self._columns(ui["headers"], [labels[key] for key in section["table"]])
        cells = ui["rows"].nth(index).locator(":scope > .cell")
        for key in section["table"]:
            if self._has_value(record.get(key)):
                expect(cells.nth(columns[labels[key]])).to_have_text(self._pattern(kinds[key], record[key]))

    def _save_section(self, section, records):
        ui = self._lists[section["title"]]
        initial_count = ui["rows"].count()
        for index, record in enumerate(records):
            is_last = index == len(records) - 1
            if index == 0:
                ui["add_new"].click()
            expect(ui["form"]).to_have_count(1, timeout=30000)
            self._fill_form(section, record)
            if is_last:
                ui["save"].click()
                self._wait_for_angular()
                expect(ui["form"]).to_have_count(0, timeout=30000)
            else:
                ui["save_add_new"].click()
                self._wait_for_angular()
            expect(ui["rows"]).to_have_count(initial_count + index + 1, timeout=30000)
            if not is_last:
                # Save & Add New must leave a fresh, empty form for the next record.
                expect(ui["form"]).to_have_count(1, timeout=30000)
                for control in ui["controls"].values():
                    expect(control).to_have_value("")
            self._verify_row(section, initial_count + index, record)
        expect(ui["add_new"]).to_be_visible(timeout=30000)
        return initial_count

    def add_inland_marine(self, records):
        self._validate_columns(records)
        flags = []
        for record in records:
            flag = str(record.get(self._coverage_flag) or "").strip().casefold()
            if flag not in {"yes", "no"}:
                raise ValueError("Inland Marine 'Inland Marine Coverage' must be Yes or No in Excel.")
            flags.append(flag == "yes")
        covered = [record for record, flag in zip(records, flags, strict=True) if flag]
        if not covered:
            raise ValueError("No Inland Marine records marked Inland Marine Coverage = Yes for this Scenario ID.")

        result = {}
        for section in self._sections:
            section_records = self._section_records(section, covered)
            if not section_records:
                result[section["title"]] = {
                    "initial_count": self._lists[section["title"]]["rows"].count(),
                    "records": [],
                }
                continue
            initial_count = self._save_section(section, section_records)
            result[section["title"]] = {"initial_count": initial_count, "records": section_records}
        return result

    # ============================================================
    # VERIFICATION
    # ============================================================

    def matches_inland_marine(self, result):
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"))
        expect(self._heading).to_be_visible()
        for section in self._sections:
            ui = self._lists[section["title"]]
            saved = result[section["title"]]
            expect(ui["form"]).to_have_count(0)
            expect(ui["rows"]).to_have_count(saved["initial_count"] + len(saved["records"]))
            for index, record in enumerate(saved["records"], start=saved["initial_count"]):
                self._verify_row(section, index, record)
        return True
