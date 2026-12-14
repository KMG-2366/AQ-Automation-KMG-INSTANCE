import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class CommercialLiabilityLimitsPage(BasePage):
    _hazard_columns = (
        "location_number",
        "hazard_number",
        "class_code",
        "premium_basis",
        "exposure",
        "classification_of_description",
    )

    def __init__(self, page: Page):
        super().__init__(page)
        self._section = page.locator("#PageScrollContent-6")
        self._tab = page.locator("#Sidebar").get_by_text("Commercial Liability Limits", exact=True)
        self._tab_item = self._tab.locator("xpath=..")
        self._loader = page.locator("app-loader .loader")

        self._limits_selects = {
            "coverages": self._field(self._section, "aq-select", "Coverages", "select"),
            "coverage_type": self._field(self._section, "aq-select", "Coverage Type", "select"),
            "deductible_type": self._field(self._section, "aq-select", "Deductible Type", "select"),
            "deductible_amt": self._field(self._section, "aq-select", "Deductible Amount", "select"),
            "deductible_basis": self._field(self._section, "aq-select", "Deductible Basis", "select"),
            "each_occurrence": self._field(self._section, "aq-select", "Each Occurrence", "select"),
            "general_aggregate": self._field(self._section, "aq-select", "General Aggregate", "select"),
            "products_completed_ops_aggregate": self._field(
                self._section, "aq-select", "Products & Completed Ops Aggregate", "select"
            ),
            "personal_advertising_injury": self._field(
                self._section, "aq-select", "Personal & Advertising Injury", "select"
            ),
            "medical_expense": self._field(self._section, "aq-select", "Medical Expense (Any one Person)", "select"),
            "fire_legal": self._field(self._section, "aq-select", "Fire Legal", "select"),
        }
        self._damage_to_rented_premises = self._field(
            self._section, "aq-currency", "Damage to Rented Premises (Each Occ)", "input"
        )
        self._other_coverages = self._field(
            self._section, "aq-textarea", "Other Coverages, Restrictions and/or Endorsements", "textarea"
        )
        self._risk_class_code = self._field(self._section, "aq-input", "Class Code", "input")
        self._interest = self._section.locator("aq-multiselect").filter(
            has=self.page.locator("#search-glAddlIntInterestType")
        )
        self._interest_search = self._interest.locator("#search-glAddlIntInterestType")
        self._interest_options = self._interest.locator("#list li")
        self._selected_interest = self._interest.locator(".row-options").first
        self._additional_text = {
            "name": self._field(self._section, "aq-input", "Name", "input"),
            "zipcode": self._field(self._section, "aq-zip", "ZIP", "input"),
            "county": self._field(self._section, "aq-input", "County", "input"),
            "street_address_a": self._field(self._section, "aq-input", "Street Address", "input"),
            "rank": self._field(self._section, "aq-input", "Rank", "input"),
            "reference_loan_number": self._field(self._section, "aq-input", "Reference Loan Number", "input"),
            "location": self._field(self._section, "aq-input", "Location", "input"),
            "building": self._field(self._section, "aq-input", "Building", "input"),
            "item_class": self._field(self._section, "aq-input", "Item Class", "input"),
            "item": self._field(self._section, "aq-input", "Item", "input"),
            "item_description": self._field(self._section, "aq-textarea", "Item Description", "textarea"),
        }
        self._additional_state = self._field(self._section, "aq-state", "State", "input")
        self._additional_city = self._field(self._section, "aq-input", "City", "input")
        self._primary_address = self._section.locator("#glAddlIntAddress71")
        self._primary_address_control = self._section.locator("label[for='glAddlIntAddress71'] .checkercheckbox")
        self._evidence = self._field(self._section, "aq-select", "Evidence", "select")
        self._optional_radio_ids = {
            "employee_benefits_liability": ("gloptnleplcoverage1", "gloptnleplcoverage2"),
            "abuse_molestation": ("gloptionalabuse1", "gloptionalabuse2"),
            "counselor_and_pastoral_liability": (
                "gloptnlcounselorpastoral1",
                "gloptnlcounselorpastoral2",
            ),
        }
        self._number_of_employees = self._field(self._section, "aq-number", "Number of Employees", "input")
        self._retroactive_date = self._field(self._section, "aq-date-text", "Retroactive Date", "input")
        self._retroactive_calendar = self._field(
            self._section, "aq-date-text", "Retroactive Date", "span.fb-calendar_icon"
        )
        self._am_limits = self._field(self._section, "aq-select", "Limits", "select")
        self._coverage_limit_inputs = self._field(self._section, "aq-currency", "Limit", "input")

        self._hazards = self._section.locator("aq-list").filter(has_text="Schedule of Hazards")
        self._add_new = self._hazards.get_by_role("button", name="Add New", exact=True)
        self._save = self._hazards.get_by_role("button", name="Save", exact=True)
        self._save_add_new = self._hazards.get_by_role("button", name="Save & Add New", exact=True)
        self._cancel = self._hazards.get_by_role("button", name="Cancel", exact=True)
        self._hazard_rows = self._hazards.locator("#ListCellTable.row")
        self._hazard_headers = self._hazards.locator("#ListCell.row > .cell")
        self._location = self._field(self._hazards, "aq-coverage-location", "Location Number", "select")
        self._hazard_fields = {
            "hazard_number": self._field(self._hazards, "aq-number", "Hazard Number", "input"),
            "class_code": self._field(self._hazards, "aq-classcode", "Class Code", "input"),
            "premium_basis": self._field(self._hazards, "aq-input", "Premium Basis", "input"),
            "exposure": self._field(self._hazards, "aq-input", "Exposure", "input"),
            "classification_of_description": self._field(
                self._hazards, "aq-textarea", "Classification of Description", "textarea"
            ),
        }

    def _field(self, scope, component: str, label: str, control: str):
        label_locator = self.page.locator("label").filter(
            has_text=re.compile(rf"^\s*{re.escape(label)}\s*\*?\s*$", re.IGNORECASE)
        )
        return scope.locator(component).filter(has=label_locator).locator(control)

    @staticmethod
    def _has_value(value) -> bool:
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _required(locator) -> bool:
        component = locator.locator("xpath=ancestor::*[starts-with(local-name(), 'aq-')][1]")
        label = component.locator("label").first
        return (
            locator.get_attribute("required") is not None
            or locator.get_attribute("aria-required") == "true"
            or label.locator(".required").count() > 0
            or "*" in label.inner_text()
        )

    def _skip_blank(self, locator, field: str, value) -> bool:
        expect(locator).to_have_count(1)
        if self._has_value(value):
            return False
        if self._required(locator):
            raise ValueError(f"Required Commercial Liability field '{field}' is blank in Excel.")
        return True

    def _select_exact_option(self, locator, value, field: str):
        text = str(value).strip()
        options = locator.locator("option").all_text_contents()
        matches = [option.strip() for option in options if option.strip().casefold() == text.casefold()]
        if len(matches) != 1:
            raise ValueError(f"{field}: expected one exact dropdown option for the Excel value; found {len(matches)}.")
        locator.select_option(label=matches[0])
        self._wait_for_angular()
        expect(locator.locator("option:checked")).to_have_text(matches[0])

    @staticmethod
    def _digits_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        if not digits:
            raise ValueError("Expected a numeric Commercial Liability amount.")
        return re.compile(r"^\D*" + r"\D*".join(map(re.escape, digits)) + r"\D*$")

    @staticmethod
    def _copied_address_pattern(value, field: str):
        text = str(value).strip()
        if field == "zipcode" and re.fullmatch(r"\d{5}", text):
            return re.compile(rf"^{re.escape(text)}(?:-\d{{4}})?$")
        return re.compile(r"^\s*" + r"\s+".join(map(re.escape, text.split())) + r"\s*$", re.IGNORECASE)

    def _wait_for_angular(self):
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )

    def open_commercial_liability_limits(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self._wait_for_angular()
        expect(self._tab).to_be_visible(timeout=30000)
        self._tab.click()
        expect(self._loader).to_be_hidden(timeout=60000)
        self._wait_for_angular()
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"), timeout=30000)
        expect(self._limits_selects["coverages"]).to_be_visible(timeout=30000)

    def fill_limits(self, data: dict):
        for field, locator in self._limits_selects.items():
            value = data.get(field)
            if self._skip_blank(locator, field, value):
                continue
            expect(locator).to_be_visible()
            self._select_exact_option(locator, value, field)
        value = data.get("damage_to_rented_premises")
        if not self._skip_blank(self._damage_to_rented_premises, "damage_to_rented_premises", value):
            expect(self._damage_to_rented_premises).to_be_enabled()
            self._damage_to_rented_premises.fill(str(value).strip())
        self._fill_text(
            self._other_coverages,
            "other_coverages_restrictions_and_or_endorsements",
            data.get("other_coverages_restrictions_and_or_endorsements"),
        )
        self.matches_limits(data)

    def matches_limits(self, data: dict) -> bool:
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"))
        for field, locator in self._limits_selects.items():
            if self._has_value(data.get(field)):
                expect(locator.locator("option:checked")).to_have_text(str(data[field]).strip(), ignore_case=True)
        if self._has_value(data.get("damage_to_rented_premises")):
            expect(self._damage_to_rented_premises).to_have_value(
                self._digits_pattern(data["damage_to_rented_premises"])
            )
        if self._has_value(data.get("other_coverages_restrictions_and_or_endorsements")):
            expect(self._other_coverages).to_have_value(
                str(data["other_coverages_restrictions_and_or_endorsements"]).strip()
            )
        return True

    def _fill_text(self, locator, field: str, value):
        if self._skip_blank(locator, field, value):
            return
        expect(locator).to_be_visible()
        expected = str(value).strip()
        if locator.is_enabled() and locator.get_attribute("readonly") is None and locator.input_value() != expected:
            locator.fill(expected)
            self._wait_for_angular()
        expect(locator).to_have_value(expected)

    def _select_interest(self, value):
        if self._skip_blank(self._interest_search, "interest", value):
            return
        text = str(value).strip()
        expect(self._interest_search).to_be_visible()
        self._interest_search.fill(text)
        option = self._interest_options.filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE))
        expect(option).to_have_count(1, timeout=15000)
        option.click()
        expect(self._selected_interest).to_contain_text(text)

    def _set_primary_address(self, value):
        if self._skip_blank(self._primary_address, "primary_address", value):
            return
        answer = str(value).strip().casefold()
        if answer not in {"yes", "no"}:
            raise ValueError("Primary Address must be Yes or No in Excel.")
        should_check = answer == "yes"
        expect(self._primary_address_control).to_be_visible()
        if self._primary_address.is_checked() != should_check:
            self._primary_address_control.click()
        if should_check:
            expect(self._primary_address).to_be_checked()
        else:
            expect(self._primary_address).not_to_be_checked()

    def _select_optional_radio(self, field: str, value):
        yes_id, no_id = self._optional_radio_ids[field]
        yes_input = self._section.locator(f"#{yes_id}")
        if self._skip_blank(yes_input, field, value):
            return
        answer = str(value).strip().casefold()
        if answer not in {"yes", "no"}:
            raise ValueError(f"{field} must be Yes or No in Excel.")
        radio_id = yes_id if answer == "yes" else no_id
        radio = self._section.locator(f"#{radio_id}")
        radio_label = self._section.locator(f"label[for='{radio_id}']")
        expect(radio_label).to_be_visible()
        radio_label.click()
        expect(radio).to_be_checked()

    def fill_remaining_sections(self, data: dict):
        expect(self._risk_class_code).to_have_value(re.compile(r"\S"))
        self._select_interest(data.get("interest"))
        self._fill_text(self._additional_text["name"], "name", data.get("name"))
        self._set_primary_address(data.get("primary_address"))
        for field in ("zipcode", "county", "street_address_a"):
            if str(data.get("primary_address") or "").strip().casefold() == "yes":
                if self._has_value(data.get(field)):
                    expect(self._additional_text[field]).to_have_value(self._copied_address_pattern(data[field], field))
            else:
                self._fill_text(self._additional_text[field], field, data.get(field))
        if self._has_value(data.get("zipcode")):
            expect(self._additional_state).to_have_value(re.compile(r"\S"))
            expect(self._additional_city).to_have_value(re.compile(r"\S"))
        self._fill_text(self._additional_text["rank"], "rank", data.get("rank"))
        if not self._skip_blank(self._evidence, "evidence", data.get("evidence")):
            self._select_exact_option(self._evidence, data["evidence"], "Evidence")
        for field in ("reference_loan_number", "location", "building", "item_class", "item", "item_description"):
            self._fill_text(self._additional_text[field], field, data.get(field))
        employee_answer = str(data.get("employee_benefits_liability") or "").strip().casefold()
        self._select_optional_radio("employee_benefits_liability", data.get("employee_benefits_liability"))
        if employee_answer == "yes":
            self._fill_text(self._number_of_employees, "number_of_employees", data.get("number_of_employees"))
            if not self._skip_blank(self._retroactive_date, "retroactive_date", data.get("retroactive_date")):
                self.select_date(self._retroactive_date, self._retroactive_calendar, data["retroactive_date"])
        elif self._has_value(data.get("number_of_employees")) or self._has_value(data.get("retroactive_date")):
            raise ValueError("Employee Benefits details are populated in Excel without a Yes selection.")

        abuse_answer = str(data.get("abuse_molestation") or "").strip().casefold()
        self._select_optional_radio("abuse_molestation", data.get("abuse_molestation"))
        if abuse_answer == "yes":
            if not self._skip_blank(self._am_limits, "am_limits", data.get("am_limits")):
                self._select_exact_option(self._am_limits, data["am_limits"], "AM Limits")
        elif self._has_value(data.get("am_limits")):
            raise ValueError("AM Limits is populated in Excel without Abuse & Molestation set to Yes.")

        self._select_optional_radio("counselor_and_pastoral_liability", data.get("counselor_and_pastoral_liability"))
        expected_limit_count = sum(
            str(data.get(field) or "").strip().casefold() == "yes"
            for field in ("employee_benefits_liability", "counselor_and_pastoral_liability")
        )
        expect(self._coverage_limit_inputs).to_have_count(expected_limit_count)
        for limit in self._coverage_limit_inputs.all():
            expect(limit).to_have_value(re.compile(r"\d"))
        self.matches_remaining_sections(data)

    def matches_remaining_sections(self, data: dict) -> bool:
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"))
        for field, locator in (*self._additional_text.items(),):
            if self._has_value(data.get(field)):
                if (
                    field in {"zipcode", "county", "street_address_a"}
                    and str(data.get("primary_address") or "").strip().casefold() == "yes"
                ):
                    expect(locator).to_have_value(self._copied_address_pattern(data[field], field))
                else:
                    expect(locator).to_have_value(str(data[field]).strip())
        if self._has_value(data.get("zipcode")):
            expect(self._additional_state).to_have_value(re.compile(r"\S"))
            expect(self._additional_city).to_have_value(re.compile(r"\S"))
        expect(self._risk_class_code).to_have_value(re.compile(r"\S"))
        if self._has_value(data.get("interest")):
            expect(self._selected_interest).to_contain_text(str(data["interest"]).strip())
        if self._has_value(data.get("primary_address")):
            if str(data["primary_address"]).strip().casefold() == "yes":
                expect(self._primary_address).to_be_checked()
            else:
                expect(self._primary_address).not_to_be_checked()
        if self._has_value(data.get("evidence")):
            expect(self._evidence.locator("option:checked")).to_have_text(str(data["evidence"]).strip())
        for field, (yes_id, no_id) in self._optional_radio_ids.items():
            if self._has_value(data.get(field)):
                radio_id = yes_id if str(data[field]).strip().casefold() == "yes" else no_id
                expect(self._section.locator(f"#{radio_id}")).to_be_checked()
        if self._has_value(data.get("number_of_employees")):
            expect(self._number_of_employees).to_have_value(str(data["number_of_employees"]).strip())
        if self._has_value(data.get("retroactive_date")):
            expect(self._retroactive_date).to_have_value(self._date_pattern(data["retroactive_date"]))
        if self._has_value(data.get("am_limits")):
            expect(self._am_limits.locator("option:checked")).to_have_text(
                str(data["am_limits"]).strip(), ignore_case=True
            )
        return True

    def _fill_hazard(self, record: dict):
        expect(self._location).to_be_visible()
        options = [text.strip() for text in self._location.locator("option").all_text_contents()]
        available = [text for text in options if text and text.casefold() != "select"]
        if available:
            if not self._has_value(record.get("location_number")):
                raise ValueError("Schedule of Hazards has saved Locations, but Excel Location Number is blank.")
            self._select_exact_option(self._location, record["location_number"], "Location Number")
        else:
            expect(self._location.locator("option:checked")).to_have_text(re.compile(r"^\s*Select\s*$", re.IGNORECASE))
        for field, locator in self._hazard_fields.items():
            value = record.get(field)
            if self._skip_blank(locator, field, value):
                continue
            expect(locator).to_be_visible()
            expect(locator).to_be_enabled()
            locator.fill(str(value).strip())
            expect(locator).to_have_value(str(value).strip())
        return bool(available)

    def add_schedule_of_hazards(self, records: list[dict], *, require_saved_location: bool) -> dict:
        candidates = [
            record for record in records if any(self._has_value(record.get(field)) for field in self._hazard_columns)
        ]
        initial_count = self._hazard_rows.count()
        if not candidates:
            return {
                "status": "SKIPPED_NO_DATA",
                "reason": "No Schedule of Hazards records for this Scenario ID",
                "initial_count": initial_count,
                "saved": [],
            }
        self._add_new.scroll_into_view_if_needed()
        self._add_new.click()
        expect(self._location).to_be_visible()
        expect(self._loader).to_be_hidden(timeout=60000)
        available = [
            text.strip()
            for text in self._location.locator("option").all_text_contents()
            if text.strip() and text.strip().casefold() != "select"
        ]
        if not available:
            self._cancel.click()
            expect(self._save).to_be_hidden(timeout=30000)
            expect(self._hazard_rows).to_have_count(initial_count)
            reason = "No saved Location Numbers available"
            if require_saved_location:
                raise AssertionError(f"Locations prerequisite did not populate Schedule of Hazards: {reason}.")
            return {
                "status": "SKIPPED_NO_LOCATIONS",
                "reason": reason,
                "initial_count": initial_count,
                "saved": [],
            }
        saved = []
        for index, record in enumerate(candidates):
            expect(self._save).to_be_visible()
            location_selected = self._fill_hazard(record)
            if index < len(candidates) - 1:
                self._save_add_new.click()
            else:
                self._save.click()
            expect(self._loader).to_be_hidden(timeout=60000)
            try:
                expect(self._hazard_rows).to_have_count(initial_count + index + 1, timeout=30000)
            except AssertionError as exc:
                errors = []
                for error in self._hazards.locator(".display-error:visible").all():
                    message = error.inner_text().strip()
                    if not message:
                        continue
                    component = error.locator("xpath=ancestor::*[starts-with(local-name(), 'aq-')][1]")
                    label = component.locator("label").first
                    field = label.inner_text().strip() if label.count() else "Schedule of Hazards"
                    errors.append(f"{field}: {message}")
                detail = "; ".join(errors) or "no visible field validation message"
                raise AssertionError(f"Schedule of Hazards Save did not add record {index + 1}: {detail}.") from exc
            saved.append({"record": record, "location_selected": location_selected})
            if index < len(candidates) - 1:
                expect(self._location).to_be_visible(timeout=30000)
                expect(self._hazard_fields["hazard_number"]).to_have_value("", timeout=30000)
        expect(self._save).to_be_hidden(timeout=30000)
        result = {"status": "SAVED", "reason": "", "initial_count": initial_count, "saved": saved}
        self.matches_schedule_of_hazards(result)
        return result

    def matches_schedule_of_hazards(self, result: dict) -> bool:
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"))
        expect(self._hazard_rows).to_have_count(result["initial_count"] + len(result["saved"]))
        if result["status"] in {"SKIPPED_NO_DATA", "SKIPPED_NO_LOCATIONS"}:
            if result["saved"] or not result["reason"]:
                raise AssertionError("Schedule of Hazards skipped without an explicit reason or with saved records.")
            expect(self._add_new).to_be_visible()
            expect(self._save).to_be_hidden()
            return True
        if result["status"] != "SAVED" or not result["saved"]:
            raise AssertionError("Schedule of Hazards did not report saved records or a valid skip outcome.")
        for column, label in enumerate(
            (
                "Location Number",
                "Hazard Number",
                "Class Code",
                "Premium Basis",
                "Exposure",
                "Classification of Description",
            )
        ):
            expect(self._hazard_headers.nth(column)).to_have_text(label)
        for index, item in enumerate(result["saved"], start=result["initial_count"]):
            record = item["record"]
            cells = self._hazard_rows.nth(index).locator(":scope > .cell")
            for column, field in enumerate(self._hazard_columns):
                if field == "location_number" and not item["location_selected"]:
                    expect(cells.nth(column)).to_have_text(re.compile(r"^\s*(?:Select)?\s*$", re.IGNORECASE))
                    continue
                value = record.get(field)
                if not self._has_value(value):
                    continue
                text = str(value).strip()
                if field == "exposure":
                    expect(cells.nth(column)).to_have_text(self._digits_pattern(value))
                elif field == "class_code":
                    expect(cells.nth(column)).to_contain_text(text)
                elif field == "location_number":
                    words = re.split(r"\s+", text)
                    expected = re.compile(
                        r"^\s*" + r"\s+".join(map(re.escape, words)) + r"(?:\s+.*)?\s*$", re.IGNORECASE
                    )
                    expect(cells.nth(column)).to_have_text(expected)
                else:
                    expect(cells.nth(column)).to_have_text(re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE))
        return True
