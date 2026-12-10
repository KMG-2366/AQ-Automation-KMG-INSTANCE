import re
from decimal import Decimal

from openpyxl.cell.cell import ERROR_CODES
from playwright.sync_api import Page, expect

from pages.base_page import BasePage

REMARKS_POLICY = "last"


class CrimePage(BasePage):
    # Workbook keys and DOM option prefixes verified during the Crime inspection.
    _COVERAGE_GROUPS = (
        (
            "coverages_employee_theft",
            "Crm_EmployeeTheft",
            "coverages_limit",
            None,
            "coverages_deductible",
            "Crm_EmplTheftDed",
        ),
        (None, None, "forgery_limit", "Forgery or Alteration", "forgery_deductible", "Crm_ForgDed"),
        (
            "inside_the_premise_theft_of_money_securities",
            "Crm_InPrmTheft",
            "inside_the_premise_limit_a",
            None,
            "inside_the_premise_deductible_a",
            "Crm_InPrmDed",
        ),
        (
            "inside_the_premise_robbery_or_burglary_of_other_property",
            "Crm_RobBurgOtherProp",
            "inside_the_premise_limit_b",
            None,
            "inside_the_premise_deductible_b",
            "Crm_RobBurgDed",
        ),
        (
            None,
            None,
            "outside_the_premises_limit",
            "Outside the Premises",
            "outside_the_premises_deductible",
            "Crm_OutPrmDed",
        ),
        (
            None,
            None,
            "money_orders_counterfeit_paper_currency_limit",
            "Money Orders & Counterfeit Paper Currency",
            "money_orders_counterfeit_paper_currency_deductible",
            "Crm_MoneyOrdDed",
        ),
        (None, None, "computer_fraud_limit", "Computer Fraud", "computer_fraud_deductible", "Crm_CompFraudDed"),
    )

    def __init__(self, page: Page):
        super().__init__(page)
        self._section = page.locator("#PageScrollContent-10")
        self._tab = page.locator("#Sidebar").get_by_text("Crime", exact=True)
        self._loader = page.locator("app-loader .loader")
        self._table = self._section.locator("aq-location-building")
        self._rows = self._table.locator("#LocationClassCodeTableCell.row.outercell")
        # Both the add editor and the row's inline edit editor have this class.
        self._editor = self._table.locator(".locationContainerAddNew")
        self._add_new = self._table.get_by_role("button", name="Add New", exact=True)
        self._remarks = self._section.locator("aq-textarea textarea")
        self._location = self._editor.locator("aq-coverage-location select")
        self._class_code = self._editor.locator("input#input-crm_class")

    @staticmethod
    def _has_value(value):
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _amount(value):
        text = str(value).strip()
        if not re.fullmatch(r"\$?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?", text):
            raise ValueError("Crime limit must be a non-negative currency amount with at most two decimal places.")
        return Decimal(text.replace("$", "").replace(",", ""))

    @staticmethod
    def _select_remarks(records, policy=None):
        policy = REMARKS_POLICY if policy is None else policy
        if policy not in {"first", "last", "error"}:
            raise ValueError("Crime Remarks policy must be first, last, or error.")
        if not records:
            raise ValueError("No Crime records were found for the active scenario.")
        values = [str(row["remarks"]) if CrimePage._has_value(row["remarks"]) else "" for row in records]
        if policy == "error":
            populated = list(dict.fromkeys(value for value in values if value))
            if len(populated) > 1:
                raise ValueError("Conflicting non-empty Crime Remarks values under the error policy.")
            return populated[0] if populated else ""
        return values[0] if policy == "first" else values[-1]

    @classmethod
    def _validate_records(cls, records):
        if not records:
            raise ValueError("No Crime records were found for the active scenario.")
        keys = {"coverage_location", "remarks", "crime_coverage"}
        for type_key, _, limit_key, _, deductible_key, _ in cls._COVERAGE_GROUPS:
            keys.update((limit_key, deductible_key))
            if type_key:
                keys.add(type_key)
        locations = set()
        for index, row in enumerate(records, start=1):
            missing = keys - row.keys()
            if missing:
                raise ValueError(f"Crime record {index} is missing Excel columns: {', '.join(sorted(missing))}.")
            for key in keys:
                value = row[key]
                if value is not None and not isinstance(value, (str, int, float, Decimal)):
                    raise ValueError(f"Crime record {index}: unsupported value for '{key}'.")
                if isinstance(value, bool) or (isinstance(value, str) and value in ERROR_CODES):
                    raise ValueError(f"Crime record {index}: invalid Excel value for '{key}'.")
            if str(row["crime_coverage"]).strip().casefold() != "yes":
                raise ValueError(f"Crime record {index}: crime_coverage must enable Crime in Applicant Information.")
            if not cls._has_value(row["coverage_location"]):
                raise ValueError(f"Crime record {index}: Coverage Location is blank.")
            location = str(row["coverage_location"]).strip().casefold()
            if location in locations:
                raise ValueError(
                    f"Crime record {index}: duplicate Coverage Location; the application rejects duplicates."
                )
            locations.add(location)
            for _, _, limit_key, _, _, _ in cls._COVERAGE_GROUPS:
                if cls._has_value(row[limit_key]):
                    try:
                        cls._amount(row[limit_key])
                    except ValueError as exc:
                        raise ValueError(f"Crime record {index}, {limit_key}: {exc}") from exc
        cls._select_remarks(records)

    def _wait_for_angular(self):
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )

    @staticmethod
    def _required(control):
        component = control.locator("xpath=ancestor::*[starts-with(local-name(), 'aq-')][1]")
        return (
            control.get_attribute("required") is not None
            or control.get_attribute("aria-required") == "true"
            or component.locator("label .required").count() > 0
        )

    def _skip_blank(self, control, key, value):
        expect(control).to_have_count(1)
        expect(control).to_be_visible()
        if self._has_value(value):
            return False
        if self._required(control):
            raise ValueError(f"Required Crime field '{key}' is blank in Excel.")
        return True

    def _dropdown(self, prefix):
        return self._editor.locator(f'aq-select:has(option[id^="{prefix}"]) select')

    def _limit(self, type_prefix, label):
        if type_prefix:
            anchor = self._editor.locator(f'aq-select:has(option[id^="{type_prefix}"])')
        else:
            anchor = self._editor.locator("aq-label").filter(
                has=self.page.locator("label", has_text=re.compile(rf"^\s*{re.escape(label)}\s*$"))
            )
        return anchor.locator("xpath=following-sibling::aq-currency[1]").locator("input")

    def _select(self, control, key, value):
        if self._skip_blank(control, key, value):
            return
        matches = [
            text.strip()
            for text in control.locator("option").all_text_contents()
            if text.strip().casefold() == str(value).strip().casefold()
        ]
        if len(matches) != 1 or matches[0].casefold() == "select":
            raise ValueError(f"Crime '{key}': Excel value does not match exactly one supported option.")
        control.select_option(label=matches[0])
        self._wait_for_angular()
        self._verify_select(control, value)

    @staticmethod
    def _verify_select(control, value):
        expect(control.locator("option:checked")).to_have_text(
            re.compile(rf"^\s*{re.escape(str(value).strip())}\s*$", re.IGNORECASE)
        )

    def _fill_limit(self, control, key, value):
        if self._skip_blank(control, key, value):
            return
        amount = format(self._amount(value), "f")
        maximum = control.get_attribute("maxlength")
        if maximum and len(amount) > int(maximum):
            raise ValueError(f"Crime '{key}': amount exceeds the UI maximum length.")
        control.fill(amount)
        control.press("Tab")
        self._wait_for_angular()
        self._verify_amount(control, value)

    def _verify_amount(self, control, value):
        assert self._amount(control.input_value()) == self._amount(value), "Crime currency differs from Excel."

    def _fill_record(self, row):
        self._select(self._location, "coverage_location", row["coverage_location"])
        expect(self._class_code).to_have_count(1)
        if self._required(self._class_code) and not self._has_value(self._class_code.input_value()):
            raise ValueError(
                "Crime Class Code is required by the UI but has no Excel mapping; stopping without guessing."
            )
        for type_key, type_prefix, limit_key, label, deductible_key, deductible_prefix in self._COVERAGE_GROUPS:
            if type_key:
                self._select(self._dropdown(type_prefix), type_key, row[type_key])
            self._fill_limit(self._limit(type_prefix, label), limit_key, row[limit_key])
            self._select(self._dropdown(deductible_prefix), deductible_key, row[deductible_key])
        self._verify_record(row)

    def _verify_record(self, row):
        self._verify_select(self._location, row["coverage_location"])
        for type_key, type_prefix, limit_key, label, deductible_key, deductible_prefix in self._COVERAGE_GROUPS:
            if type_key and self._has_value(row[type_key]):
                self._verify_select(self._dropdown(type_prefix), row[type_key])
            if self._has_value(row[limit_key]):
                self._verify_amount(self._limit(type_prefix, label), row[limit_key])
            if self._has_value(row[deductible_key]):
                self._verify_select(self._dropdown(deductible_prefix), row[deductible_key])

    def open_crime(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self._wait_for_angular()
        expect(self._tab).to_be_visible()
        expect(self._tab.locator("xpath=..")).not_to_have_class(re.compile(r"\bstep-disabled\b"))
        self._tab.click()
        self._wait_for_angular()
        expect(self._section).to_be_visible()
        expect(self._add_new).to_be_visible()

    def _verify_saved_record(self, index, row):
        saved = self._rows.nth(index)
        # The shipped component restores every tab value on edit, including Computer Fraud.
        saved.locator("button:has(i.fa-pencil)").click()
        expect(self._editor).to_be_visible()
        self._wait_for_angular()
        self._verify_record(row)
        # Module-local edit Cancel calls resetEditRow and restores the pre-edit model.
        self._editor.get_by_role("button", name="Cancel", exact=True).click()
        expect(self._editor).to_have_count(0)

    def _add_record(self, row, index):
        self._add_new.click()
        expect(self._editor).to_have_count(1)
        expect(self._editor).to_be_visible()
        self._wait_for_angular()
        self._fill_record(row)
        self._editor.get_by_role("button", name="Save", exact=True).click()
        self._wait_for_angular()
        errors = self._editor.locator(".display-error:visible")
        if errors.count():
            raise ValueError(f"Crime location {index + 1} could not be saved: {'; '.join(errors.all_text_contents())}")
        expect(self._editor).to_have_count(0)
        expect(self._rows).to_have_count(index + 1)
        self._verify_saved_record(index, row)

    def _fill_remarks(self, value):
        expect(self._remarks).to_have_count(1)
        expect(self._remarks).to_be_visible()
        self._remarks.fill(value)
        self._remarks.press("Tab")
        expect(self._remarks).to_have_value(value)

    def add_crime(self, records):
        self._validate_records(records)
        remarks = self._select_remarks(records)
        expect(self._editor).to_have_count(0)
        # Do not overwrite pre-existing location data or append duplicate rows on a retry.
        expect(self._rows).to_have_count(0)
        for index, row in enumerate(records):
            self._add_record(row, index)
        self._fill_remarks(remarks)

    def matches_crime(self, records):
        self._validate_records(records)
        expect(self._rows).to_have_count(len(records))
        for index, row in enumerate(records):
            self._verify_saved_record(index, row)
        expect(self._remarks).to_have_value(self._select_remarks(records))
        return True
