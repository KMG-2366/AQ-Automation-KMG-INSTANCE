import re
from datetime import date, datetime

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class PriorHistoryPage(BasePage):
    _PRIOR_CARRIER_FIELDS = (
        "year",
        "prior_history_lob",
        "other_lob",
        "carrier",
        "policy_number",
        "premium",
        "effective_date",
        "expiration_date",
    )
    _LOSS_HISTORY_FIELDS = (
        "date_of_occurrence",
        "loss_history_lob",
        "type_description_of_occurrence_or_claim",
        "date_of_claim",
        "amount_paid",
        "amount_reserved",
        "subrogation",
        "claim_open",
    )

    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")

        # Left sidebar & module container
        self._prior_history_tab = self.page.locator("#Sidebar").get_by_text("Prior History", exact=True)
        self._prior_history_section = self.page.locator("#PageScrollContent-5")
        self._prior_history_heading = self._prior_history_section.locator("h4.fb-section_heading")

        # Top workbook toolbar buttons
        self._save_and_close_btn = self.page.get_by_role("button", name="Save & Close", exact=True)
        self._save_and_continue_btn = self.page.get_by_role("button", name="Save & Continue", exact=True)
        self._toolbar_cancel_btn = self.page.locator("div.linkButtons").get_by_role("button", name="Cancel", exact=True)
        self._toolbar_previous_btn = self.page.locator("div.linkButtons").get_by_role(
            "button", name="Previous", exact=True
        )
        self._toolbar_next_btn = self.page.locator("div.linkButtons").get_by_role("button", name="Next", exact=True)

        # Prior Carrier Information section
        self._prior_carrier_section = self._prior_history_section.locator("aq-list").filter(
            has_text="Prior Carrier Information"
        )
        self._prior_carrier_add_new_btn = self._prior_carrier_section.get_by_role("button", name="Add New", exact=True)
        self._prior_carrier_rows = self._prior_carrier_section.locator("#ListCellTable.row")
        self._prior_carrier_form = self._prior_carrier_section.locator("#ListCellTable.locationContainerAddNew")

        self._year_input = self._field_control(self._prior_carrier_section, "aq-input", "Year", "input")
        self._prior_lob_select = self._field_control(
            self._prior_carrier_section, "aq-select", "Line of Business", "select"
        )
        self._other_lob_input = self._field_control(self._prior_carrier_section, "aq-input", "Other LOB", "input")
        self._carrier_input = self._field_control(self._prior_carrier_section, "aq-input", "Carrier", "input")
        self._policy_number_input = self._field_control(
            self._prior_carrier_section, "aq-input", "Policy Number", "input"
        )
        self._premium_input = self._field_control(self._prior_carrier_section, "aq-currency", "Premium", "input")
        self._effective_date_input = self._field_control(
            self._prior_carrier_section, "aq-date", "Effective Date", "input"
        )
        self._effective_date_calendar = self._field_control(
            self._prior_carrier_section, "aq-date", "Effective Date", "span.fb-calendar_icon"
        )
        self._expiration_date_input = self._field_control(
            self._prior_carrier_section, "aq-date", "Expiration Date", "input"
        )
        self._expiration_date_calendar = self._field_control(
            self._prior_carrier_section, "aq-date", "Expiration Date", "span.fb-calendar_icon"
        )

        self._prior_carrier_save_btn = self._prior_carrier_form.get_by_role("button", name="Save", exact=True)
        self._prior_carrier_save_add_new_btn = self._prior_carrier_form.get_by_role(
            "button", name="Save & Add New", exact=True
        )
        self._prior_carrier_cancel_btn = self._prior_carrier_form.get_by_role("button", name="Cancel", exact=True)

        # Loss History section
        self._loss_history_section = self._prior_history_section.locator("aq-list").filter(has_text="Loss History")
        self._loss_history_add_new_btn = self._loss_history_section.get_by_role("button", name="Add New", exact=True)
        self._loss_history_rows = self._loss_history_section.locator("#ListCellTable.row")
        self._loss_history_form = self._loss_history_section.locator("#ListCellTable.locationContainerAddNew")

        self._date_of_occurrence_input = self._field_control(
            self._loss_history_section, "aq-date", "Date of Occurrence", "input"
        )
        self._date_of_occurrence_calendar = self._field_control(
            self._loss_history_section, "aq-date", "Date of Occurrence", "span.fb-calendar_icon"
        )
        self._loss_lob_input = self._field_control(self._loss_history_section, "aq-input", "Line of business", "input")
        self._claim_description_input = self._field_control(
            self._loss_history_section, "aq-input", "Type/Description of Occurrence or Claim", "input"
        )
        self._date_of_claim_input = self._field_control(self._loss_history_section, "aq-date", "Date of Claim", "input")
        self._date_of_claim_calendar = self._field_control(
            self._loss_history_section, "aq-date", "Date of Claim", "span.fb-calendar_icon"
        )
        self._amount_paid_input = self._field_control(self._loss_history_section, "aq-currency", "Amount Paid", "input")
        self._amount_reserved_input = self._field_control(
            self._loss_history_section, "aq-currency", "Amount Reserved", "input"
        )
        self._loss_radios = {
            "subrogation": {
                "yes": (self.page.locator("#LossIsSubrogation1"), self.page.locator("label[for='LossIsSubrogation1']")),
                "no": (self.page.locator("#LossIsSubrogation2"), self.page.locator("label[for='LossIsSubrogation2']")),
            },
            "claim_open": {
                "yes": (self.page.locator("#LossIsOpen1"), self.page.locator("label[for='LossIsOpen1']")),
                "no": (self.page.locator("#LossIsOpen2"), self.page.locator("label[for='LossIsOpen2']")),
            },
        }

        self._loss_history_save_btn = self._loss_history_form.get_by_role("button", name="Save", exact=True)
        self._loss_history_save_add_new_btn = self._loss_history_form.get_by_role(
            "button", name="Save & Add New", exact=True
        )
        self._loss_history_cancel_btn = self._loss_history_form.get_by_role("button", name="Cancel", exact=True)

    def _field_control(self, section: Locator, tag: str, label: str, control_selector: str) -> Locator:
        """Scope an Angular form control by its container tag and exact label text."""

        label_locator = self.page.locator("label", has_text=re.compile(rf"^\s*{re.escape(label)}\s*\*?\s*$", re.I))
        return section.locator(tag).filter(has=label_locator).locator(control_selector)

    @staticmethod
    def _has_value(value) -> bool:
        return value is not None and str(value).strip() != ""

    @classmethod
    def _has_section_data(cls, record: dict, fields: tuple[str, ...]) -> bool:
        return any(cls._has_value(record.get(field)) for field in fields)

    @staticmethod
    def _normalize_date(value: date | datetime | str) -> date:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        text = str(value).strip()
        for fmt in ("%m/%d/%Y", "%d-%m-%Y", "%Y-%m-%d", "%m-%d-%Y"):
            try:
                return datetime.strptime(text, fmt).date()
            except ValueError:
                continue
        raise ValueError(f"Unsupported date format: {value!r}")

    @staticmethod
    def _normalize_currency(value) -> str:
        text = str(value).strip().replace("$", "").replace(",", "")
        if text.endswith(".0") and text[:-2].lstrip("-").isdigit():
            return text[:-2]
        return text

    @staticmethod
    def _yes_or_no(value, field_name: str) -> str:
        choice = str(value).strip().casefold()
        if choice not in {"yes", "no"}:
            raise ValueError(f"{field_name} must contain Yes or No in the Prior History sheet.")
        return choice

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _fill_if_present(self, locator: Locator, value) -> None:
        if not self._has_value(value):
            return
        expect(locator).to_be_visible()
        expect(locator).to_be_enabled()
        locator.fill(str(value).strip())

    def _fill_currency_if_present(self, locator: Locator, value) -> None:
        if not self._has_value(value):
            return
        expect(locator).to_be_visible()
        expect(locator).to_be_enabled()
        locator.fill(self._normalize_currency(value))

    def _select_date_if_present(self, date_input: Locator, calendar_icon: Locator, value) -> None:
        if not self._has_value(value):
            return
        self.select_date(date_input, calendar_icon, self._normalize_date(value))

    def _select_radio_if_present(self, field_name: str, value) -> None:
        if not self._has_value(value):
            return
        choice = self._yes_or_no(value, field_name)
        radio_input, radio_label = self._loss_radios[field_name][choice]
        if not radio_input.is_checked():
            radio_label.click()
        expect(radio_input).to_be_checked()

    def open_prior_history(self) -> None:
        """Open the Prior History tab from the left workbook sidebar."""

        self._wait_for_loading()
        expect(self._prior_history_tab).to_be_visible(timeout=30000)
        self._prior_history_tab.click()
        self._wait_for_loading()
        expect(self._prior_history_heading).to_be_visible(timeout=30000)
        expect(self._prior_carrier_add_new_btn).to_be_visible(timeout=30000)
        expect(self._loss_history_add_new_btn).to_be_visible(timeout=30000)

    def add_prior_carrier_record(self, record: dict) -> None:
        """Click Add New in Prior Carrier Information, enter one record, and save it."""

        initial_count = self._prior_carrier_rows.count()
        expect(self._prior_carrier_add_new_btn).to_be_visible(timeout=30000)
        self._prior_carrier_add_new_btn.click()
        expect(self._prior_carrier_form).to_be_visible(timeout=15000)

        self._fill_if_present(self._year_input, record.get("year"))
        if self._has_value(record.get("prior_history_lob")):
            lob_label = str(record["prior_history_lob"]).strip()
            expect(self._prior_lob_select).to_be_visible()
            self._prior_lob_select.select_option(label=lob_label)
            if lob_label.casefold() == "other":
                self._fill_if_present(self._other_lob_input, record.get("other_lob"))

        self._fill_if_present(self._carrier_input, record.get("carrier"))
        self._fill_if_present(self._policy_number_input, record.get("policy_number"))
        self._fill_currency_if_present(self._premium_input, record.get("premium"))
        self._select_date_if_present(
            self._effective_date_input, self._effective_date_calendar, record.get("effective_date")
        )
        self._select_date_if_present(
            self._expiration_date_input, self._expiration_date_calendar, record.get("expiration_date")
        )

        self._prior_carrier_save_btn.click()
        self._wait_for_loading()
        expect(self._prior_carrier_form).to_be_hidden(timeout=30000)
        expect(self._prior_carrier_rows).to_have_count(initial_count + 1, timeout=30000)
        expect(self._prior_carrier_add_new_btn).to_be_visible(timeout=30000)

    def add_loss_history_record(self, record: dict) -> None:
        """Click Add New in Loss History, enter one record, and save it."""

        initial_count = self._loss_history_rows.count()
        expect(self._loss_history_add_new_btn).to_be_visible(timeout=30000)
        self._loss_history_add_new_btn.click()
        expect(self._loss_history_form).to_be_visible(timeout=15000)

        self._select_date_if_present(
            self._date_of_occurrence_input, self._date_of_occurrence_calendar, record.get("date_of_occurrence")
        )
        self._fill_if_present(self._loss_lob_input, record.get("loss_history_lob"))
        self._fill_if_present(self._claim_description_input, record.get("type_description_of_occurrence_or_claim"))
        self._select_date_if_present(
            self._date_of_claim_input, self._date_of_claim_calendar, record.get("date_of_claim")
        )
        self._fill_currency_if_present(self._amount_paid_input, record.get("amount_paid"))
        self._fill_currency_if_present(self._amount_reserved_input, record.get("amount_reserved"))
        self._select_radio_if_present("subrogation", record.get("subrogation"))
        self._select_radio_if_present("claim_open", record.get("claim_open"))

        self._loss_history_save_btn.click()
        self._wait_for_loading()
        expect(self._loss_history_form).to_be_hidden(timeout=30000)
        expect(self._loss_history_rows).to_have_count(initial_count + 1, timeout=30000)
        expect(self._loss_history_add_new_btn).to_be_visible(timeout=30000)

    def add_prior_history(self, records: list[dict]) -> None:
        """Add every Prior Carrier and Loss History record from Excel for the active scenario."""

        if not records:
            raise ValueError("No Prior History records were loaded for this Scenario ID.")

        for record in records:
            if self._has_section_data(record, self._PRIOR_CARRIER_FIELDS):
                self.add_prior_carrier_record(record)
            if self._has_section_data(record, self._LOSS_HISTORY_FIELDS):
                self.add_loss_history_record(record)

    def matches_prior_history(self, records: list[dict]) -> bool:
        """Verify saved Prior Carrier and Loss History rows match the expected Excel record counts."""

        expected_prior_carrier = [r for r in records if self._has_section_data(r, self._PRIOR_CARRIER_FIELDS)]
        expected_loss_history = [r for r in records if self._has_section_data(r, self._LOSS_HISTORY_FIELDS)]

        if not expected_prior_carrier and not expected_loss_history:
            return False

        expect(self._prior_carrier_rows).to_have_count(len(expected_prior_carrier), timeout=30000)
        expect(self._loss_history_rows).to_have_count(len(expected_loss_history), timeout=30000)

        for idx, record in enumerate(expected_prior_carrier):
            row = self._prior_carrier_rows.nth(idx)
            for field in ("year", "prior_history_lob", "other_lob", "carrier", "policy_number"):
                if self._has_value(record.get(field)):
                    expect(row).to_contain_text(str(record[field]).strip(), ignore_case=True)

        for idx, record in enumerate(expected_loss_history):
            row = self._loss_history_rows.nth(idx)
            for field in ("loss_history_lob", "type_description_of_occurrence_or_claim", "subrogation", "claim_open"):
                if self._has_value(record.get(field)):
                    expect(row).to_contain_text(str(record[field]).strip(), ignore_case=True)

        return True
