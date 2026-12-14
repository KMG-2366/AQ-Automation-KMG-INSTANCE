import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class PropertyInformationPage(BasePage):
    _BUILDING_FIELDS = (
        "coverage_location",
        "building_number",
        "building_description",
        "class_code",
    )
    _SOI_FIELDS = (
        "subject_of_insurance",
        "amount",
        "contents",
        "coins",
        "valuation",
        "causes_of_loss",
        "inflation_guard",
        "deductible",
        "wind_hail_deductible",
        "theft_deductible",
        "blanket",
        "forms_conditions_to_apply",
        "business_income_exposure",
        "income_with_extra_expense",
        "agreed_value",
    )
    _ADDITIONAL_COVERAGE_FIELDS = (
        "construction_type",
        "distance_to_fire_hydrant",
        "distance_to_fire_station",
        "protection_class",
        "number_of_stories",
        "number_of_basements",
        "year_built",
        "total_area_sq_ft",
        "wiring_year",
        "plumbing_year",
        "roofing_year",
        "heating_year",
        "roof_type",
        "burglar_alarm_type",
        "premises_fire_protection",
        "sprinklers",
    )
    _ADDITIONAL_INTEREST_FIELDS = (
        "additional_interest",
        "property_interest",
        "name",
        "address",
        "rank",
        "property_evidence",
        "reference_loan_number",
        "location",
        "building",
        "item_class",
        "item",
        "item_description",
    )

    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")

        # Left sidebar & module container
        self._property_info_tab = self.page.locator("#Sidebar").get_by_text("Property Information", exact=True)
        self._property_info_section = self.page.locator("#PageScrollContent-8")
        self._property_info_heading = self._property_info_section.locator("h4.fb-section_heading")

        # Outer building container & top-level remarks
        self._building_section = self._property_info_section.locator("aq-location-building")
        self._building_add_new_btn = self._building_section.locator("button.add_more_btn")
        self._building_rows = self._property_info_section.locator("#LocationClassCodeTableCell.row.outercell")
        self._building_form = self._property_info_section.locator("#LocationClassCodeTableCell.locationContainerAddNew")
        self._remarks_textarea = self._property_info_section.locator("form aq-form-component > aq-textarea textarea")

        # Building form fields
        self._coverage_location_select = self._building_form.locator("aq-coverage-location select")
        self._building_number_input = (
            self._building_form.locator("aq-number").filter(has_text="Building #").locator("input")
        )
        self._building_description_textarea = self._building_form.locator("> div > div > aq-textarea textarea")
        self._class_code_input = self._building_form.locator("aq-classcode input#input-CIPremClassCode")

        building_actions = self._building_form.locator("> div.mt-3")
        self._building_save_btn = building_actions.get_by_role("button", name="Save", exact=True)
        self._building_save_add_new_btn = building_actions.get_by_role("button", name="Save & Add New", exact=True)
        self._building_cancel_btn = building_actions.get_by_role("button", name="Cancel", exact=True)

        # Subject of Insurance sub-section
        self._soi_section = self._building_form.locator("> div > aq-list")
        self._soi_add_new_btn = self._soi_section.locator("button.add_more_btn")
        self._soi_rows = self._soi_section.locator("#ListCellTable.row")
        self._soi_form = self._soi_section.locator("#ListCellTable.locationContainerAddNew")

        self._soi_subject_select = self._form_group_control(self._soi_form, "Subject of Insurance", "select")
        self._soi_amount_input = self._form_group_control(self._soi_form, "Amount", "input")
        self._soi_contents_input = self._form_group_control(self._soi_form, "Contents", "input")
        self._soi_coins_select = self._form_group_control(self._soi_form, "Coins %", "select")
        self._soi_valuation_select = self._form_group_control(self._soi_form, "Valuation", "select")
        self._soi_causes_of_loss_input = self._form_group_control(self._soi_form, "Causes of Loss", "input")
        self._soi_inflation_guard_select = self._form_group_control(self._soi_form, "Inflation Guard %", "select")
        self._soi_deductible_select = self._form_group_control(self._soi_form, "Deductible", "select")
        self._soi_wind_hail_deductible_select = self._form_group_control(
            self._soi_form, "Wind Hail Deductible", "select"
        )
        self._soi_theft_deductible_select = self._form_group_control(self._soi_form, "Theft Deductible", "select")
        self._soi_blanket_select = self._form_group_control(self._soi_form, "Blanket", "select")
        self._soi_forms_conditions_input = self._form_group_control(
            self._soi_form, "Forms & Conditions to Apply", "input"
        )
        self._soi_business_income_input = self._form_group_control(self._soi_form, "Business income exposure", "input")
        self._soi_radios = {
            "income_with_extra_expense": {
                "yes": (
                    self.page.locator("#CIPremBusIncomeExtraExpense1"),
                    self.page.locator("label[for='CIPremBusIncomeExtraExpense1']"),
                ),
                "no": (
                    self.page.locator("#CIPremBusIncomeExtraExpense2"),
                    self.page.locator("label[for='CIPremBusIncomeExtraExpense2']"),
                ),
            },
            "agreed_value": {
                "yes": (
                    self.page.locator("#CIPremAgreedValue1"),
                    self.page.locator("label[for='CIPremAgreedValue1']"),
                ),
                "no": (
                    self.page.locator("#CIPremAgreedValue2"),
                    self.page.locator("label[for='CIPremAgreedValue2']"),
                ),
            },
        }
        self._soi_save_btn = self._soi_form.get_by_role("button", name="Save", exact=True)
        self._soi_save_add_new_btn = self._soi_form.get_by_role("button", name="Save & Add New", exact=True)
        self._soi_cancel_btn = self._soi_form.get_by_role("button", name="Cancel", exact=True)

        # Additional Coverage & Additional Interest tabs
        self._tabs_root = self._building_form.locator("#parent")
        self._additional_coverage_tab = self._tabs_root.locator(".menu button", has_text="Additional Coverage")
        self._additional_interest_tab = self._tabs_root.locator(".menu button", has_text="Additional Interest")
        self._additional_coverage_panel = self._tabs_root.locator(".tabs .tab").first

        self._additional_coverage_controls = {
            "construction_type": (
                "select",
                self._form_group_control(self._additional_coverage_panel, "Construction Type", "select"),
            ),
            "distance_to_fire_hydrant": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Distance to Fire Hydrant", "input"),
            ),
            "distance_to_fire_station": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Distance to Fire Station", "input"),
            ),
            "protection_class": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Protection Class", "input"),
            ),
            "number_of_stories": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Number of Stories", "input"),
            ),
            "number_of_basements": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Number of Basements", "input"),
            ),
            "year_built": ("text", self._form_group_control(self._additional_coverage_panel, "Year Built", "input")),
            "total_area_sq_ft": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Total Area ( Sq. ft.)", "input"),
            ),
            "wiring_year": ("text", self._form_group_control(self._additional_coverage_panel, "Wiring Year", "input")),
            "plumbing_year": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Plumbing Year", "input"),
            ),
            "roofing_year": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Roofing Year", "input"),
            ),
            "heating_year": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Heating Year", "input"),
            ),
            "roof_type": ("text", self._form_group_control(self._additional_coverage_panel, "Roof Type", "input")),
            "burglar_alarm_type": (
                "text",
                self._form_group_control(self._additional_coverage_panel, "Burglar Alarm Type", "input"),
            ),
            "premises_fire_protection": (
                "select",
                self._form_group_control(self._additional_coverage_panel, "Premises Fire Protection", "select"),
            ),
            "sprinklers": ("text", self._form_group_control(self._additional_coverage_panel, "Sprinklers %", "input")),
        }

        # Additional Interest sub-section
        self._ai_section = self._tabs_root.locator(".tabs aq-list")
        self._ai_add_new_btn = self._ai_section.locator("button.add_more_btn")
        self._ai_rows = self._ai_section.locator("#ListCellTable.row")
        self._ai_form = self._ai_section.locator("#ListCellTable.locationContainerAddNew")

        self._ai_interest_caret = self._ai_form.locator("aq-multiselect .row-options_caret").first
        self._ai_interest_dropdown = self._ai_form.locator("div#list.fb-multiselect-div")
        self._ai_interest_search = self._ai_form.locator("input#search-CIPremAddnlIntInterest")
        self._ai_interest_options = self._ai_interest_dropdown.locator("ul li label")

        self._ai_text_controls = {
            "name": self._form_group_control(self._ai_form, "Name", "input"),
            "address": self._form_group_control(self._ai_form, "Address", "input"),
            "rank": self._form_group_control(self._ai_form, "Rank", "input"),
            "reference_loan_number": self._form_group_control(self._ai_form, "Reference/Loan Number", "input"),
            "location": self._form_group_control(self._ai_form, "Location", "input"),
            "building": self._form_group_control(self._ai_form, "Building", "input"),
            "item_class": self._form_group_control(self._ai_form, "Item Class", "input"),
            "item": self._form_group_control(self._ai_form, "Item", "input"),
            "item_description": self._form_group_control(self._ai_form, "Item Description", "textarea"),
        }
        self._ai_evidence_select = self._form_group_control(self._ai_form, "Evidence", "select")
        self._ai_save_btn = self._ai_form.get_by_role("button", name="Save", exact=True)
        self._ai_save_add_new_btn = self._ai_form.get_by_role("button", name="Save & Add New", exact=True)
        self._ai_cancel_btn = self._ai_form.get_by_role("button", name="Cancel", exact=True)

    def _form_group_control(self, container: Locator, label: str, control_selector: str) -> Locator:
        """Locate an input, select, or textarea by exact form-group label inside container."""

        label_locator = self.page.locator("label", has_text=re.compile(rf"^\s*{re.escape(label)}\s*\*?\s*$", re.I))
        return container.locator("div.form-group").filter(has=label_locator).locator(control_selector)

    @staticmethod
    def _has_value(value) -> bool:
        return value is not None and str(value).strip() != ""

    @classmethod
    def _has_section_data(cls, record: dict, fields: tuple[str, ...]) -> bool:
        return any(cls._has_value(record.get(field)) for field in fields)

    @staticmethod
    def _normalize_text(value) -> str:
        text = str(value).strip()
        if text.endswith(".0") and text[:-2].lstrip("-").isdigit():
            return text[:-2]
        return text

    @classmethod
    def _normalize_currency(cls, value) -> str:
        return cls._normalize_text(value).replace("$", "").replace(",", "")

    @staticmethod
    def _normalize_option_token(text: str) -> str:
        return re.sub(r"[\$,\s]+", "", text).casefold()

    @staticmethod
    def _yes_or_no(value, field_name: str) -> str:
        choice = str(value).strip().casefold()
        if choice not in {"yes", "no"}:
            raise ValueError(f"{field_name} must contain Yes or No in the Property Information sheet.")
        return choice

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _fill_if_present(self, locator: Locator, value) -> None:
        if not self._has_value(value):
            return
        expect(locator).to_be_visible()
        expect(locator).to_be_enabled()
        locator.fill(self._normalize_text(value))

    def _fill_currency_if_present(self, locator: Locator, value) -> None:
        if not self._has_value(value):
            return
        expect(locator).to_be_visible()
        expect(locator).to_be_enabled()
        locator.fill(self._normalize_currency(value))

    def _select_by_label_if_present(self, dropdown: Locator, value) -> None:
        if not self._has_value(value):
            return
        expect(dropdown).to_be_visible()
        expect(dropdown).to_be_enabled()

        target = self._normalize_text(value)
        target_token = self._normalize_option_token(target)
        options = [opt.strip() for opt in dropdown.locator("option").all_inner_texts()]
        for opt in options:
            if opt.casefold() == target.casefold() or self._normalize_option_token(opt) == target_token:
                dropdown.select_option(label=opt)
                return

        raise ValueError(f"Option {target!r} not found in dropdown. Available options: {options}")

    def _select_soi_radio_if_present(self, field_name: str, value) -> None:
        if not self._has_value(value):
            return
        choice = self._yes_or_no(value, field_name)
        radio_input, radio_label = self._soi_radios[field_name][choice]
        if not radio_input.is_checked():
            radio_label.click()
            self._wait_for_loading()
        expect(radio_input).to_be_checked()

    def _select_interest_multiselect(self, value) -> None:
        if not self._has_value(value):
            return
        items = [part.strip() for part in str(value).split(",") if part.strip()]
        if not items:
            return

        expect(self._ai_interest_caret).to_be_visible()
        self._ai_interest_caret.click()
        expect(self._ai_interest_dropdown).to_be_visible(timeout=10000)

        selected_chips = self._ai_form.locator("aq-multiselect .row-options")
        for item in items:
            option = self._ai_interest_options.filter(has_text=re.compile(rf"^\s*{re.escape(item)}\s*$", re.I)).first
            expect(option).to_be_visible(timeout=10000)
            option.click()
            expect(selected_chips).to_contain_text(item, ignore_case=True)

        if self._ai_interest_dropdown.is_visible():
            self._ai_interest_caret.click()
            expect(self._ai_interest_dropdown).to_be_hidden(timeout=10000)

    def _fill_subject_of_insurance(self, record: dict) -> None:
        if not self._has_section_data(record, self._SOI_FIELDS):
            return

        initial_count = self._soi_rows.count()
        expect(self._soi_add_new_btn).to_be_visible(timeout=15000)
        self._soi_add_new_btn.click()
        expect(self._soi_form).to_be_visible(timeout=15000)

        self._select_by_label_if_present(self._soi_subject_select, record.get("subject_of_insurance"))
        self._fill_currency_if_present(self._soi_amount_input, record.get("amount"))
        self._fill_currency_if_present(self._soi_contents_input, record.get("contents"))
        self._select_by_label_if_present(self._soi_coins_select, record.get("coins"))
        self._select_by_label_if_present(self._soi_valuation_select, record.get("valuation"))
        self._fill_if_present(self._soi_causes_of_loss_input, record.get("causes_of_loss"))
        self._select_by_label_if_present(self._soi_inflation_guard_select, record.get("inflation_guard"))
        self._select_by_label_if_present(self._soi_deductible_select, record.get("deductible"))
        self._select_by_label_if_present(self._soi_wind_hail_deductible_select, record.get("wind_hail_deductible"))
        self._select_by_label_if_present(self._soi_theft_deductible_select, record.get("theft_deductible"))
        self._select_by_label_if_present(self._soi_blanket_select, record.get("blanket"))
        self._fill_if_present(self._soi_forms_conditions_input, record.get("forms_conditions_to_apply"))
        self._fill_currency_if_present(self._soi_business_income_input, record.get("business_income_exposure"))
        self._select_soi_radio_if_present("income_with_extra_expense", record.get("income_with_extra_expense"))
        self._select_soi_radio_if_present("agreed_value", record.get("agreed_value"))

        self._soi_save_btn.click()
        self._wait_for_loading()
        expect(self._soi_form).to_be_hidden(timeout=30000)
        expect(self._soi_rows).to_have_count(initial_count + 1, timeout=30000)

    def _fill_additional_coverage(self, record: dict) -> None:
        add_cov_flag = record.get("additional_coverage")
        if self._has_value(add_cov_flag) and str(add_cov_flag).strip().casefold() == "no":
            return
        if not self._has_section_data(record, self._ADDITIONAL_COVERAGE_FIELDS):
            return

        expect(self._additional_coverage_tab).to_be_visible(timeout=15000)
        self._additional_coverage_tab.click()
        expect(self._additional_coverage_panel).to_be_visible(timeout=15000)

        for field, (kind, locator) in self._additional_coverage_controls.items():
            value = record.get(field)
            if kind == "select":
                self._select_by_label_if_present(locator, value)
            else:
                self._fill_if_present(locator, value)

    def _fill_additional_interest(self, record: dict) -> None:
        if not self._has_section_data(record, self._ADDITIONAL_INTEREST_FIELDS):
            return

        expect(self._additional_interest_tab).to_be_visible(timeout=15000)
        self._additional_interest_tab.click()
        expect(self._ai_add_new_btn).to_be_visible(timeout=15000)

        initial_count = self._ai_rows.count()
        self._ai_add_new_btn.click()
        expect(self._ai_form).to_be_visible(timeout=15000)

        interest_value = record.get("property_interest") or record.get("additional_interest")
        self._select_interest_multiselect(interest_value)

        for field, locator in self._ai_text_controls.items():
            self._fill_if_present(locator, record.get(field))
        self._select_by_label_if_present(self._ai_evidence_select, record.get("property_evidence"))

        self._ai_save_btn.click()
        self._wait_for_loading()
        expect(self._ai_form).to_be_hidden(timeout=30000)
        expect(self._ai_rows).to_have_count(initial_count + 1, timeout=30000)

    def open_property_information(self) -> None:
        """Open the Property Information tab from the left workbook sidebar."""

        self._wait_for_loading()
        expect(self._property_info_tab).to_be_visible(timeout=30000)
        self._property_info_tab.click()
        self._wait_for_loading()
        expect(self._property_info_heading).to_be_visible(timeout=30000)
        expect(self._building_add_new_btn).to_be_visible(timeout=30000)

    def add_property_information_record(self, record: dict) -> None:
        """Click Add New, fill Building, Subject of Insurance, Additional Coverage & Additional Interest, and save."""

        initial_count = self._building_rows.count()
        expect(self._building_add_new_btn).to_be_visible(timeout=30000)
        self._building_add_new_btn.click()
        expect(self._building_form).to_be_visible(timeout=15000)

        self._select_by_label_if_present(self._coverage_location_select, record.get("coverage_location"))
        self._fill_if_present(self._building_number_input, record.get("building_number"))
        self._fill_if_present(self._building_description_textarea, record.get("building_description"))

        if self._has_value(record.get("class_code")):
            expect(self._class_code_input).to_be_visible()
            expect(self._class_code_input).to_be_enabled()
            self._class_code_input.clear()
            self._class_code_input.fill(self._normalize_text(record["class_code"]))
            self._wait_for_loading()

        self._fill_subject_of_insurance(record)
        self._fill_additional_coverage(record)
        self._fill_additional_interest(record)

        self._building_save_btn.click()
        self._wait_for_loading()
        expect(self._building_form).to_be_hidden(timeout=30000)
        expect(self._building_rows).to_have_count(initial_count + 1, timeout=30000)
        expect(self._building_add_new_btn).to_be_visible(timeout=30000)

        self._fill_if_present(self._remarks_textarea, record.get("remarks"))

    def add_property_information(self, records: list[dict]) -> None:
        """Add every Property Information record from Excel for the active scenario."""

        if not records:
            raise ValueError("No Property Information records were loaded for this Scenario ID.")

        for record in records:
            self.add_property_information_record(record)

    def matches_property_information(self, records: list[dict]) -> bool:
        """Verify saved Property Information building rows match the expected Excel records."""

        if not records:
            return False

        expect(self._building_rows).to_have_count(len(records), timeout=30000)
        for idx, record in enumerate(records):
            row = self._building_rows.nth(idx)
            for field in ("coverage_location", "building_number", "building_description"):
                if self._has_value(record.get(field)):
                    expect(row).to_contain_text(self._normalize_text(record[field]), ignore_case=True)

        return True
