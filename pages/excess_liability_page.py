import re
from datetime import date, datetime

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class ExcessLiabilityPage(BasePage):
    _PRIMARY_LOC_FIELDS = (
        "primary_location_subsidiaries_name",
        "primary_location_subsidiaries_location",
        "primary_location_subsidiaries_description",
        "primary_location_subsidiaries_annual_payroll",
        "primary_location_subsidiaries_annual_gross_sales",
        "primary_location_subsidiaries_foreign_gross_sales",
        "primary_location_subsidiaries_employees",
    )
    _VEHICLE_FIELDS = (
        "excess_liability_vehicle_type",
        "units",
        "rates",
        "owned_vehicles",
        "non_owned_vehicles",
        "leased_vehicles",
        "local_radius_in_miles",
        "intermediate_radius_in_miles",
        "long_distance_radius_in_miles",
    )

    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")

        # Left sidebar & module container
        self._excess_tab_item = self.page.locator("#Sidebar li").filter(has_text="Excess Liability")
        self._excess_tab = self.page.locator("#Sidebar").get_by_text("Excess Liability", exact=True)
        self._excess_section = self.page.locator("#PageScrollContent-11")
        self._excess_heading = self._excess_section.locator("h4.fb-section_heading")

        # Policy Information & Limit of Liability
        self._transaction_type_select = self._control(self._excess_section, "aq-select", "Transaction Type", "select")
        self._coverage_type_select = self._control(self._excess_section, "aq-select", "Coverage", "select", index=0)
        self._expiring_policy_input = self._control(self._excess_section, "aq-input", "Expiring Policy #", "input")
        self._each_occurrence_limit_select = self._control(
            self._excess_section, "aq-select", "Each Occurrence Limit", "select"
        )
        self._aggregate_limit_input = self._control(self._excess_section, "aq-currency", "Aggregate Limit", "input")

        # First aq-list: Primary Location & Subsidiaries
        self._prim_list = self._excess_section.locator("aq-list").filter(
            has=self.page.locator("label.fb-textbox_borderlabel_relative", has_text="Primary Location & Subsidiaries")
        )
        self._prim_add_new_btn = self._prim_list.locator("button.add_more_btn")
        self._prim_rows = self._prim_list.locator("#ListCellTable.row")
        self._prim_form = self._prim_list.locator("#ListCellTable.locationContainerAddNew")
        self._prim_save_btn = self._prim_form.get_by_role("button", name="Save", exact=True)
        self._prim_save_add_new_btn = self._prim_form.get_by_role("button", name="Save & Add New", exact=True)
        self._prim_cancel_btn = self._prim_form.get_by_role("button", name="Cancel", exact=True)

        self._prim_fields = (
            ("primary_location_subsidiaries_name", "text", self._control(self._prim_form, "aq-input", "Name", "input")),
            (
                "primary_location_subsidiaries_location",
                "text",
                self._control(self._prim_form, "aq-input", "Location", "input"),
            ),
            (
                "primary_location_subsidiaries_description",
                "text",
                self._control(self._prim_form, "aq-input", "Description", "input"),
            ),
            (
                "primary_location_subsidiaries_annual_payroll",
                "currency",
                self._control(self._prim_form, "aq-currency", "Annual Payroll", "input"),
            ),
            (
                "primary_location_subsidiaries_annual_gross_sales",
                "currency",
                self._control(self._prim_form, "aq-currency", "Annual Gross Sales", "input"),
            ),
            (
                "primary_location_subsidiaries_foreign_gross_sales",
                "currency",
                self._control(self._prim_form, "aq-currency", "Foreign Gross Sales", "input"),
            ),
            (
                "primary_location_subsidiaries_employees",
                "text",
                self._control(self._prim_form, "aq-number", "# Employees", "input"),
            ),
        )

        # Underlying Automobile Liability (index 0 for duplicate labels)
        self._auto_carrier_input = self._control(
            self._excess_section, "aq-input", "Carrier / Policy Number", "input", index=0
        )
        self._auto_eff_date_input = self._control(
            self._excess_section, "aq-date", "Policy Effective Date", "input[name='d']", index=0
        )
        self._auto_eff_date_calendar = self._control(
            self._excess_section, "aq-date", "Policy Effective Date", "span.fb-calendar_icon", index=0
        )
        self._auto_exp_date_input = self._control(
            self._excess_section, "aq-date", "Policy Expiration Date", "input[name='d']", index=0
        )
        self._auto_exp_date_calendar = self._control(
            self._excess_section, "aq-date", "Policy Expiration Date", "span.fb-calendar_icon", index=0
        )
        self._auto_csl_input = self._control(
            self._excess_section, "aq-currency", "Combined Single Limit (Each Accident)", "input"
        )
        self._auto_rating_mod_input = self._control(self._excess_section, "aq-input", "Rating MOD", "input", index=0)

        # Underlying General Liability (index 1 for duplicate labels)
        self._gl_policy_type_select = self._control(self._excess_section, "aq-select", "Policy Type", "select")
        self._gl_carrier_input = self._control(
            self._excess_section, "aq-input", "Carrier / Policy Number", "input", index=1
        )
        self._gl_eff_date_input = self._control(
            self._excess_section, "aq-date", "Policy Effective Date", "input[name='d']", index=1
        )
        self._gl_eff_date_calendar = self._control(
            self._excess_section, "aq-date", "Policy Effective Date", "span.fb-calendar_icon", index=1
        )
        self._gl_exp_date_input = self._control(
            self._excess_section, "aq-date", "Policy Expiration Date", "input[name='d']", index=1
        )
        self._gl_exp_date_calendar = self._control(
            self._excess_section, "aq-date", "Policy Expiration Date", "span.fb-calendar_icon", index=1
        )
        self._gl_each_occurrence_input = self._control(
            self._excess_section, "aq-currency", "Each Occurrence Limit", "input"
        )
        self._gl_aggregate_input = self._control(
            self._excess_section, "aq-currency", "General Aggregate Limit", "input"
        )
        self._gl_products_ops_input = self._control(
            self._excess_section, "aq-currency", "Products & Completed Ops Aggregate Limit", "input"
        )
        self._gl_personal_adv_input = self._control(
            self._excess_section, "aq-currency", "Personal & Advertising Injury Limit", "input"
        )
        self._gl_medical_expense_input = self._control(
            self._excess_section, "aq-currency", "Medical Expense Limit", "input"
        )
        self._gl_rating_mod_input = self._control(self._excess_section, "aq-input", "Rating MOD", "input", index=1)

        # Umbrella Coverages
        self._um_limit_input = self._control(
            self._excess_section, "aq-currency", "Uninsured Motorist Limit (UM)", "input"
        )
        self._uim_limit_input = self._control(
            self._excess_section, "aq-currency", "Underinsured Motorist Limit(UIM)", "input"
        )
        self._med_pay_limit_input = self._control(
            self._excess_section, "aq-currency", "Medical Payments Limit", "input"
        )
        self._umbrella_coverage_select = self._control(self._excess_section, "aq-select", "Coverage", "select", index=1)
        self._umbrella_cgl_select = self._excess_section.locator("aq-select:has(option#umbgaragecombgl0) select")
        self._umbrella_exposure_present_select = self._control(
            self._excess_section, "aq-select", "Is the Exposure is present in following coverage?", "select"
        )
        self._umbrella_exposure_textarea = self._control(self._excess_section, "aq-textarea", "Exposure", "textarea")

        # Last aq-list: Vehicle
        self._veh_list = self._excess_section.locator("aq-list").filter(
            has=self.page.locator("label.fb-textbox_borderlabel_relative", has_text="Vehicle")
        )
        self._veh_add_new_btn = self._veh_list.locator("button.add_more_btn")
        self._veh_rows = self._veh_list.locator("#ListCellTable.row")
        self._veh_form = self._veh_list.locator("#ListCellTable.locationContainerAddNew")
        self._veh_save_btn = self._veh_form.get_by_role("button", name="Save", exact=True)
        self._veh_save_add_new_btn = self._veh_form.get_by_role("button", name="Save & Add New", exact=True)
        self._veh_cancel_btn = self._veh_form.get_by_role("button", name="Cancel", exact=True)

        self._veh_fields = (
            (
                "excess_liability_vehicle_type",
                "select",
                self._control(self._veh_form, "aq-select", "Vehicle Type", "select"),
            ),
            ("units", "text", self._control(self._veh_form, "aq-number", "Units", "input")),
            ("rates", "text", self._control(self._veh_form, "aq-number", "Rates", "input")),
            ("owned_vehicles", "text", self._control(self._veh_form, "aq-number", "# Owned Vehicles", "input")),
            (
                "non_owned_vehicles",
                "text",
                self._control(self._veh_form, "aq-number", "# Non - Owned Vehicles", "input"),
            ),
            ("leased_vehicles", "text", self._control(self._veh_form, "aq-number", "# Leased Vehicles", "input")),
            (
                "local_radius_in_miles",
                "text",
                self._control(self._veh_form, "aq-decimal", "Local Radius (in Miles)", "input"),
            ),
            (
                "intermediate_radius_in_miles",
                "text",
                self._control(self._veh_form, "aq-decimal", "Intermediate Radius (in Miles)", "input"),
            ),
            (
                "long_distance_radius_in_miles",
                "text",
                self._control(self._veh_form, "aq-decimal", "Long Distance Radius (in Miles)", "input"),
            ),
        )

    def _control(self, scope: Locator, tag: str, label: str, control_selector: str, index: int = 0) -> Locator:
        """Locate an Angular control by wrapper tag and exact label text inside scope."""

        return (
            scope.locator(tag).filter(has=self.page.get_by_text(label, exact=True)).nth(index).locator(control_selector)
        )

    @staticmethod
    def _has_value(value) -> bool:
        return value is not None and str(value).strip() != ""

    @classmethod
    def _has_section_data(cls, record: dict, fields: tuple[str, ...]) -> bool:
        return any(cls._has_value(record.get(field)) for field in fields)

    @staticmethod
    def _normalize_text(value) -> str:
        if isinstance(value, datetime):
            return value.strftime("%m/%d/%Y")
        if isinstance(value, date):
            return value.strftime("%m/%d/%Y")
        text = str(value).strip()
        if text.endswith(".0") and text[:-2].lstrip("-").isdigit():
            return text[:-2]
        return text

    @classmethod
    def _normalize_currency(cls, value) -> str:
        return cls._normalize_text(value).replace("$", "").replace(",", "")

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
    def _normalize_option_token(text: str) -> str:
        return re.sub(r"[\$,\s]+", "", text).casefold()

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

    def _select_date_if_present(self, date_input: Locator, calendar_icon: Locator, value) -> None:
        if not self._has_value(value):
            return
        self.select_date(date_input, calendar_icon, self._normalize_date(value))

    def _fill_field_group(self, fields: tuple[tuple[str, str, Locator], ...], record: dict) -> None:
        for key, kind, locator in fields:
            value = record.get(key)
            if kind == "select":
                self._select_by_label_if_present(locator, value)
            elif kind == "currency":
                self._fill_currency_if_present(locator, value)
            else:
                self._fill_if_present(locator, value)

    def open_excess_liability(self) -> None:
        """Open the Excess Liability tab from the left workbook sidebar."""

        self._wait_for_loading()
        expect(self._excess_tab).to_be_visible(timeout=30000)
        expect(self._excess_tab_item).not_to_have_class(re.compile(r"\bstep-disabled\b"), timeout=15000)
        self._excess_tab.click()
        self._wait_for_loading()
        expect(self._excess_heading).to_be_visible(timeout=30000)
        expect(self._prim_add_new_btn).to_be_visible(timeout=30000)
        expect(self._veh_add_new_btn).to_be_visible(timeout=30000)

    def fill_general_sections(self, record: dict) -> None:
        """Fill Policy Information, Limit of Liability, Underlying Insurance, and Umbrella Coverages."""

        self._select_by_label_if_present(self._transaction_type_select, record.get("transaction_type"))
        self._select_by_label_if_present(self._coverage_type_select, record.get("excess_liability_coverage_type"))
        self._fill_if_present(self._expiring_policy_input, record.get("expiring_policy"))
        self._select_by_label_if_present(
            self._each_occurrence_limit_select, record.get("excess_liability_limit_of_liability_each_occurrence_limit")
        )
        self._fill_currency_if_present(self._aggregate_limit_input, record.get("limit_of_liability_aggregate_limit"))

        # Underlying Automobile Liability
        self._fill_if_present(self._auto_carrier_input, record.get("automobile_liability_carrier_policy_number"))
        self._select_date_if_present(
            self._auto_eff_date_input,
            self._auto_eff_date_calendar,
            record.get("automobile_liability_policy_effective_date"),
        )
        self._select_date_if_present(
            self._auto_exp_date_input,
            self._auto_exp_date_calendar,
            record.get("automobile_liability_policy_expiration_date"),
        )
        self._fill_currency_if_present(
            self._auto_csl_input, record.get("automobile_liability_combined_single_limit_each_accident")
        )
        self._fill_if_present(self._auto_rating_mod_input, record.get("automobile_liability_rating_mod"))

        # Underlying General Liability
        self._select_by_label_if_present(self._gl_policy_type_select, record.get("general_liability_policy_type"))
        self._fill_if_present(self._gl_carrier_input, record.get("general_liability_carrier_policy_number"))
        self._select_date_if_present(
            self._gl_eff_date_input,
            self._gl_eff_date_calendar,
            record.get("general_liability_policy_effective_date"),
        )
        self._select_date_if_present(
            self._gl_exp_date_input,
            self._gl_exp_date_calendar,
            record.get("general_liability_policy_expiration_date"),
        )
        self._fill_currency_if_present(
            self._gl_each_occurrence_input, record.get("general_liability_each_occurrence_limit")
        )
        self._fill_currency_if_present(
            self._gl_aggregate_input, record.get("general_liability_general_aggregate_limit")
        )
        self._fill_currency_if_present(
            self._gl_products_ops_input, record.get("general_liability_products_completed_ops_aggregate_limit")
        )
        self._fill_currency_if_present(
            self._gl_personal_adv_input, record.get("general_liability_personal_advertising_injury_limit")
        )
        self._fill_currency_if_present(
            self._gl_medical_expense_input, record.get("general_liability_medical_expense_limit")
        )
        self._fill_if_present(self._gl_rating_mod_input, record.get("general_liability_rating_mod"))

        # Umbrella Coverages
        self._fill_currency_if_present(self._um_limit_input, record.get("uninsured_motorist_limit_um"))
        self._fill_currency_if_present(self._uim_limit_input, record.get("underinsured_motorist_limit_uim"))
        self._fill_currency_if_present(self._med_pay_limit_input, record.get("medical_payments_limit"))
        self._select_by_label_if_present(self._umbrella_coverage_select, record.get("umbrella_coverages_coverage"))
        if self._has_value(record.get("umbrella_coverages_coverage")):
            self._wait_for_loading()
        self._select_by_label_if_present(self._umbrella_cgl_select, record.get("umbrella_coverages_cgl_type"))
        self._select_by_label_if_present(
            self._umbrella_exposure_present_select, record.get("is_the_exposure_is_present_in_following_coverage")
        )
        if self._has_value(record.get("is_the_exposure_is_present_in_following_coverage")):
            self._wait_for_loading()
        self._fill_if_present(
            self._umbrella_exposure_textarea,
            record.get("umbrella_coverages_exposure") or record.get("exposure"),
        )

    def add_primary_location_record(self, record: dict) -> None:
        """Click Add New in Primary Location & Subsidiaries, fill fields, and save."""

        initial_count = self._prim_rows.count()
        expect(self._prim_add_new_btn).to_be_visible(timeout=30000)
        self._prim_add_new_btn.click()
        expect(self._prim_form).to_be_visible(timeout=15000)

        self._fill_field_group(self._prim_fields, record)

        self._prim_save_btn.click()
        self._wait_for_loading()
        expect(self._prim_form).to_be_hidden(timeout=30000)
        expect(self._prim_rows).to_have_count(initial_count + 1, timeout=30000)
        expect(self._prim_add_new_btn).to_be_visible(timeout=30000)

    def add_vehicle_record(self, record: dict) -> None:
        """Click Add New in Vehicle, fill fields, and save."""

        initial_count = self._veh_rows.count()
        expect(self._veh_add_new_btn).to_be_visible(timeout=30000)
        self._veh_add_new_btn.click()
        expect(self._veh_form).to_be_visible(timeout=15000)

        self._fill_field_group(self._veh_fields, record)

        self._veh_save_btn.click()
        self._wait_for_loading()
        expect(self._veh_form).to_be_hidden(timeout=30000)
        expect(self._veh_rows).to_have_count(initial_count + 1, timeout=30000)
        expect(self._veh_add_new_btn).to_be_visible(timeout=30000)

    def add_excess_liability(self, records: list[dict]) -> None:
        """Populate Excess Liability and repeat Add New entries for every Excel row in the scenario."""

        if not records:
            raise ValueError("No Excess Liability records were loaded for this Scenario ID.")

        self.fill_general_sections(records[0])

        for record in records:
            if self._has_section_data(record, self._PRIMARY_LOC_FIELDS):
                self.add_primary_location_record(record)
            if self._has_section_data(record, self._VEHICLE_FIELDS):
                self.add_vehicle_record(record)

    def matches_excess_liability(self, records: list[dict]) -> bool:
        """Verify top-level selections and saved Primary Location & Vehicle row counts/values."""

        if not records:
            return False

        first = records[0]
        for dropdown, key in (
            (self._transaction_type_select, "transaction_type"),
            (self._coverage_type_select, "excess_liability_coverage_type"),
            (self._each_occurrence_limit_select, "excess_liability_limit_of_liability_each_occurrence_limit"),
            (self._umbrella_coverage_select, "umbrella_coverages_coverage"),
            (self._umbrella_cgl_select, "umbrella_coverages_cgl_type"),
            (self._umbrella_exposure_present_select, "is_the_exposure_is_present_in_following_coverage"),
        ):
            if self._has_value(first.get(key)):
                selected = dropdown.locator("option:checked").inner_text().strip()
                assert self._normalize_option_token(selected) == self._normalize_option_token(
                    self._normalize_text(first[key])
                )

        exposure_text = first.get("umbrella_coverages_exposure") or first.get("exposure")
        if self._has_value(exposure_text):
            expect(self._umbrella_exposure_textarea).to_have_value(self._normalize_text(exposure_text))

        expected_prim = [r for r in records if self._has_section_data(r, self._PRIMARY_LOC_FIELDS)]
        expected_veh = [r for r in records if self._has_section_data(r, self._VEHICLE_FIELDS)]

        expect(self._prim_rows).to_have_count(len(expected_prim), timeout=30000)
        expect(self._veh_rows).to_have_count(len(expected_veh), timeout=30000)

        for idx, record in enumerate(expected_prim):
            row = self._prim_rows.nth(idx)
            for key in (
                "primary_location_subsidiaries_name",
                "primary_location_subsidiaries_location",
                "primary_location_subsidiaries_description",
            ):
                if self._has_value(record.get(key)):
                    expect(row).to_contain_text(self._normalize_text(record[key]), ignore_case=True)

        for idx, record in enumerate(expected_veh):
            row = self._veh_rows.nth(idx)
            for key in ("excess_liability_vehicle_type", "units", "rates"):
                if self._has_value(record.get(key)):
                    expect(row).to_contain_text(self._normalize_text(record[key]), ignore_case=True)

        return True
