import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class ContactInformationPage(BasePage):
    _premises_columns = (
        "location_number",
        "building_number",
        "street",
        "city",
        "state",
        "county",
        "zipcode",
        "premises_info_interest",
        "full_time_emp",
        "part_time_emp",
        "description_of_operations",
    )

    def __init__(self, page: Page):
        super().__init__(page)
        self._section = page.locator("#PageScrollContent-3")
        self._contact_tab = page.locator("#Sidebar").get_by_text("Contact Information", exact=True)
        self._contact_tab_item = self._contact_tab.locator("xpath=..")
        self._loader = page.locator("app-loader .loader")

        self._text_fields = {
            "contact_name": self._field("aq-input", "Contact Name", "input"),
            "primary_phone": self._field("aq-phone", "Primary Phone", "input"),
            "primary_e_mail_address": self._field("aq-email", "Primary E-mail Address", "input"),
            "description_of_primary_operation": self._field(
                "aq-textarea", "Description of Primary Operation", "textarea"
            ),
            "additional_interest_name": self._field("aq-input", "Name", "input"),
            "additional_interest_address": self._field("aq-input", "Address", "input"),
            "rank": self._field("aq-input", "Rank", "input"),
            "reference_loan_number": self._field("aq-input", "Reference Loan Number", "input"),
            "lien_amount": self._field("aq-currency", "LIEN Amount", "input"),
            "phone_a_c_no_ext": self._field("aq-phone", "Phone (A/C, No, Ext.)", "input"),
            "reason_for_interest": self._field("aq-input", "Reason for Interest", "input"),
            "e_mail_address": self._field("aq-email", "E-mail Address", "input"),
            "fax_a_c_no": self._field("aq-phone", "Fax (A/C, No)", "input"),
            "location": self._field("aq-input", "Location", "input"),
            "building": self._field("aq-input", "Building", "input"),
            "vehicle": self._field("aq-input", "Vehicle", "input"),
            "boat": self._field("aq-input", "Boat", "input"),
            "airport": self._field("aq-input", "Airport", "input"),
            "aircraft": self._field("aq-input", "Aircraft", "input"),
            "item_class": self._field("aq-input", "Item Class", "input"),
            "item": self._field("aq-input", "Item", "input"),
            "item_description": self._field("aq-textarea", "Item Description", "textarea"),
        }
        self._business_date = self._field("aq-date", "Date of Business Started", "input")
        self._business_calendar = self._field("aq-date", "Date of Business Started", "span.fb-calendar_icon")
        self._interest_end_date = self._field("aq-date-text", "Interest End Date", "input")
        self._interest_end_calendar = self._field("aq-date-text", "Interest End Date", "span.fb-calendar_icon")
        self._interest = self._section.locator("aq-multiselect").filter(
            has=self.page.locator("#search-AddlIntInterestType")
        )
        self._interest_search = self._interest.locator("#search-AddlIntInterestType")
        self._interest_options = self._interest.locator("#list li")
        self._selected_interest = self._interest.locator(".row-options").first
        self._evidence = self._field("aq-select", "Evidence", "select")
        self._premises = self._section.locator("aq-list").filter(has_text="Premises Information")
        self._premises_add_new = self._premises.get_by_role("button", name="Add New", exact=True)
        self._premises_rows = self._premises.locator("#ListCellTable.row")
        self._premises_save = self._premises.get_by_role("button", name="Save", exact=True)
        self._premises_save_add_new = self._premises.get_by_role("button", name="Save & Add New", exact=True)
        self._premises_cancel = self._premises.get_by_role("button", name="Cancel", exact=True)
        self._premises_location = self._premises_field("aq-coverage-location", "Location Number", "select")
        self._premises_interest = self._premises_field("aq-select", "Interest", "select")
        self._premises_text_fields = {
            "building_number": self._premises_field("aq-input", "Building Number", "input"),
            "street": self._premises_field("aq-input", "Street", "input"),
            "city": self._premises_field("aq-input", "City", "input"),
            "state": self._premises_field("aq-input", "State", "input"),
            "county": self._premises_field("aq-input", "County", "input"),
            "zipcode": self._premises_field("aq-input", "ZIP", "input"),
            "full_time_emp": self._premises_field("aq-number", "Full Time Emp", "input"),
            "part_time_emp": self._premises_field("aq-number", "Part Time Emp", "input"),
            "description_of_operations": self._premises_field("aq-input", "Description of Operations", "input"),
        }

    def _field(self, component: str, label: str, control: str):
        label_locator = self.page.locator("label").filter(
            has_text=re.compile(rf"^\s*{re.escape(label)}\s*\*?\s*$", re.IGNORECASE)
        )
        return self._section.locator(component).filter(has=label_locator).locator(control)

    def _premises_field(self, component: str, label: str, control: str):
        label_locator = self.page.locator("label").filter(
            has_text=re.compile(rf"^\s*{re.escape(label)}\s*\*?\s*$", re.IGNORECASE)
        )
        return self._premises.locator(component).filter(has=label_locator).locator(control)

    @staticmethod
    def _has_value(value):
        return value is not None and str(value).strip() != ""

    def _skip_blank(self, locator, field: str, value) -> bool:
        if self._has_value(value):
            return False
        count = locator.count()
        if count != 1:
            raise ValueError(f"Cannot determine whether '{field}' is required: found {count} matching controls.")
        component = locator.locator("xpath=ancestor::*[starts-with(local-name(), 'aq-')][1]")
        label = component.locator("label").first
        if label.count() != 1:
            raise ValueError(f"Cannot determine whether '{field}' is required: its form label is missing.")
        required = (
            locator.get_attribute("required") is not None
            or locator.get_attribute("aria-required") == "true"
            or component.get_attribute("aria-required") == "true"
            or label.locator(".required").count() > 0
        )
        if required:
            raise ValueError(f"Required Contact Information field '{field}' is blank in Excel.")
        return True

    @staticmethod
    def _digits_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        if not digits:
            raise ValueError("Expected a numeric Contact Information value.")
        return re.compile(r"^\D*" + r"\D*".join(map(re.escape, digits)) + r"\D*$")

    @staticmethod
    def _currency_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        if not digits:
            raise ValueError("Expected a numeric LIEN Amount.")
        return re.compile(r"^\D*" + r"\D*".join(map(re.escape, digits)) + r"(?:\.0{1,2})?\D*$")

    def _fill_text(self, field: str, value):
        locator = self._text_fields[field]
        if self._skip_blank(locator, field, value):
            return
        expect(locator).to_be_visible()
        expect(locator).to_be_enabled()
        locator.fill(str(value).strip())

    @staticmethod
    def _select_exact_option(select, value, field):
        text = str(value).strip()
        options = select.locator("option").all_text_contents()
        matches = [option.strip() for option in options if option.strip().casefold() == text.casefold()]
        if len(matches) != 1:
            raise ValueError(f"{field}: expected one exact dropdown option for the Excel value; found {len(matches)}.")
        select.select_option(label=matches[0])
        expect(select.locator("option:checked")).to_have_text(matches[0])

    def _fill_premises_record(self, record):
        expect(self._premises_location).to_be_visible()
        expect(self._premises_location).to_be_enabled()
        self._premises_location.scroll_into_view_if_needed()
        self._premises_location.click()
        location = str(record["location_number"]).strip()
        matching_option = self._premises_location.locator("option").filter(
            has_text=re.compile(rf"^\s*{re.escape(location)}\s*$", re.IGNORECASE)
        )
        expect(matching_option).to_have_count(1, timeout=15000)
        self._select_exact_option(self._premises_location, record["location_number"], "Location Number")
        expect(self._loader).to_be_hidden(timeout=60000)
        for field, locator in self._premises_text_fields.items():
            value = record.get(field)
            if self._skip_blank(locator, field, value):
                continue
            expect(locator).to_be_visible()
            if locator.is_enabled() and locator.get_attribute("readonly") is None:
                locator.fill(str(value).strip())
            expect(locator).to_have_value(str(value).strip())
        interest = record.get("premises_info_interest")
        if not self._skip_blank(self._premises_interest, "premises_info_interest", interest):
            self._select_exact_option(self._premises_interest, interest, "Premises Interest")

    def _available_premises_locations(self) -> set[str]:
        expect(self._premises_location).to_be_visible()
        expect(self._loader).to_be_hidden(timeout=60000)
        return {
            text.strip().casefold()
            for text in self._premises_location.locator("option").all_text_contents()
            if text.strip() and text.strip().casefold() != "select"
        }

    def add_premises_information(self, records: list[dict]) -> dict:
        candidates = [
            record
            for record in records
            if any(self._has_value(record.get(column)) for column in self._premises_columns)
        ]
        expect(self._contact_tab_item).to_have_class(re.compile(r"\bactivated\b"))
        initial_count = self._premises_rows.count()
        if not candidates:
            raise ValueError("No Premises Information records were found for the current Scenario ID.")

        expect(self._premises_add_new).to_be_visible()
        self._premises_add_new.scroll_into_view_if_needed()
        self._premises_add_new.click()
        expect(self._premises_save_add_new).to_have_count(1)
        expect(self._premises_save_add_new).to_be_visible()
        expect(self._premises_save_add_new).to_be_enabled()
        available = self._available_premises_locations()
        if not available:
            self._premises_cancel.click()
            expect(self._premises_save_add_new).to_be_hidden(timeout=30000)
            expect(self._premises_rows).to_have_count(initial_count)
            raise AssertionError("Locations were not saved in this quote: Premises Location Number has only Select.")

        for index, record in enumerate(candidates, start=1):
            location = record.get("location_number")
            if not self._has_value(location) or str(location).strip().casefold() not in available:
                self._premises_cancel.click()
                expect(self._premises_save_add_new).to_be_hidden(timeout=30000)
                expect(self._premises_rows).to_have_count(initial_count)
                raise ValueError(f"Premises record {index} has no exact saved Location Number match in this quote.")

        outcomes = []
        for saved_index, record in enumerate(candidates):
            expect(self._loader).to_be_hidden(timeout=60000)
            expect(self._premises_save_add_new).to_have_count(1)
            expect(self._premises_save_add_new).to_be_visible()
            expect(self._premises_save_add_new).to_be_enabled()
            current_available = self._available_premises_locations()
            if current_available != available:
                raise AssertionError("Premises Location Number options changed while processing Excel records.")
            self._fill_premises_record(record)
            if saved_index < len(candidates) - 1:
                save_action = "Save & Add New"
                self._premises_save_add_new.scroll_into_view_if_needed()
                self._premises_save_add_new.click()
            else:
                save_action = "Save"
                expect(self._premises_save).to_have_count(1)
                expect(self._premises_save).to_be_visible()
                expect(self._premises_save).to_be_enabled()
                self._premises_save.scroll_into_view_if_needed()
                self._premises_save.click()
            expect(self._loader).to_be_hidden(timeout=60000)
            expect(self._premises_rows).to_have_count(initial_count + saved_index + 1, timeout=30000)
            self._assert_premises_row(initial_count + saved_index, record)
            expect(self._contact_tab_item).to_have_class(re.compile(r"\bactivated\b"))
            outcomes.append({"status": "SAVED", "record": record, "save_action": save_action})
            if saved_index < len(candidates) - 1:
                expect(self._premises_location).to_be_visible(timeout=30000)
                expect(self._premises_location).to_be_enabled()
                expect(self._premises_save_add_new).to_be_visible(timeout=30000)
                for field, locator in self._premises_text_fields.items():
                    if self._has_value(record.get(field)):
                        expect(locator).to_have_value("", timeout=30000)
                        break

        expect(self._premises_save_add_new).to_be_hidden(timeout=30000)
        result = {"status": "SAVED", "initial_count": initial_count, "outcomes": outcomes}
        self.matches_premises_information(result)
        return result

    def _assert_premises_row(self, index: int, record: dict):
        row = self._premises_rows.nth(index)
        expect(row).to_be_visible()
        cells = row.locator(":scope > .cell")
        for column, field in enumerate(self._premises_columns):
            value = record.get(field)
            if not self._has_value(value):
                continue
            normalized = re.split(r"\s+", str(value).strip())
            suffix = "" if field == "location_number" else r"\s*$"
            expected = re.compile(r"^\s*" + r"\s+".join(map(re.escape, normalized)) + suffix, re.IGNORECASE)
            expect(cells.nth(column)).to_have_text(expected, timeout=30000)

    def matches_premises_information(self, result: dict) -> bool:
        expect(self._contact_tab_item).to_have_class(re.compile(r"\bactivated\b"))
        expect(self._premises_add_new).to_be_visible()
        saved_outcomes = result["outcomes"]
        if (
            result["status"] != "SAVED"
            or not saved_outcomes
            or any(item["status"] != "SAVED" for item in saved_outcomes)
        ):
            raise AssertionError("Every applicable Premises record must be saved and verified.")
        for index, outcome in enumerate(saved_outcomes):
            expected_action = "Save & Add New" if index < len(saved_outcomes) - 1 else "Save"
            if outcome["save_action"] != expected_action:
                raise AssertionError("Premises Save action order does not match the Excel record order.")
        expect(self._premises_rows).to_have_count(result["initial_count"] + len(saved_outcomes), timeout=30000)
        headers = self._premises.locator("#ListCell.row > .cell")
        expected_headers = (
            "Location Number",
            "Building Number",
            "Street",
            "City",
            "State",
            "County",
            "ZIP",
            "Interest",
            "Full Time Emp",
            "Part Time Emp",
            "Description of Operations",
        )
        for column, header in enumerate(expected_headers):
            expect(headers.nth(column)).to_have_text(header)
        for index, outcome in enumerate(saved_outcomes, start=result["initial_count"]):
            self._assert_premises_row(index, outcome["record"])
        return True

    def _select_date(self, date_input, calendar_icon, value):
        if self._skip_blank(date_input, "date", value):
            return
        expect(self._loader).to_be_hidden(timeout=60000)
        self.select_date(date_input, calendar_icon, value)

    def _select_interest(self, value):
        if self._skip_blank(self._interest_search, "contact_additional_interest", value):
            return
        text = str(value).strip()
        self._interest_search.fill(text)
        option = self._interest_options.filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE))
        expect(option).to_have_count(1, timeout=15000)
        option.click()
        expect(self._selected_interest).to_contain_text(text)

    def _select_evidence(self, value):
        if self._skip_blank(self._evidence, "additional_interest_evidence", value):
            return
        text = str(value).strip()
        option = self._evidence.locator("option", has_text=re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE))
        expect(option).to_have_count(1)
        self._evidence.select_option(label=option.inner_text().strip())

    def open_contact_information(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )
        expect(self._loader).to_be_hidden(timeout=60000)
        expect(self._contact_tab).to_be_visible(timeout=30000)
        self._contact_tab.click()
        expect(self._loader).to_be_hidden(timeout=60000)
        expect(self._contact_tab_item).to_have_class(re.compile(r"\bactivated\b"), timeout=30000)
        expect(self._text_fields["contact_name"]).to_be_visible(timeout=30000)

    def fill_contact_information(self, data: dict):
        self._fill_text("contact_name", data.get("contact_name"))
        self._fill_text("primary_phone", data.get("primary_phone"))
        self._fill_text("primary_e_mail_address", data.get("primary_e_mail_address"))
        self._select_date(self._business_date, self._business_calendar, data.get("date_of_business_started"))
        self._fill_text("description_of_primary_operation", data.get("description_of_primary_operation"))
        self._select_interest(data.get("contact_additional_interest"))
        self._fill_text("additional_interest_name", data.get("additional_interest_name"))
        self._fill_text("additional_interest_address", data.get("additional_interest_address"))
        self._fill_text("rank", data.get("rank"))
        self._select_evidence(data.get("additional_interest_evidence"))
        self._fill_text("reference_loan_number", data.get("reference_loan_number"))
        self._select_date(self._interest_end_date, self._interest_end_calendar, data.get("interest_end_date"))
        self._fill_text("lien_amount", data.get("lien_amount"))
        self._fill_text("phone_a_c_no_ext", data.get("phone_a_c_no_ext"))
        self._fill_text("reason_for_interest", data.get("reason_for_interest"))
        self._fill_text("e_mail_address", data.get("e_mail_address"))
        self._fill_text("fax_a_c_no", data.get("fax_a_c_no"))
        for field in ("location", "building", "vehicle", "boat", "airport", "aircraft", "item_class", "item"):
            self._fill_text(field, data.get(field))
        self._fill_text("item_description", data.get("item_description"))

    def matches_contact_information(self, data: dict) -> bool:
        formatted_numbers = {"primary_phone", "phone_a_c_no_ext", "fax_a_c_no"}
        for field, locator in self._text_fields.items():
            value = data.get(field)
            if not self._has_value(value):
                continue
            if field == "lien_amount":
                expect(locator).to_have_value(self._currency_pattern(value))
            elif field in formatted_numbers:
                expect(locator).to_have_value(self._digits_pattern(value))
            else:
                expect(locator).to_have_value(str(value).strip())
        for field, locator in (
            ("date_of_business_started", self._business_date),
            ("interest_end_date", self._interest_end_date),
        ):
            value = data.get(field)
            if self._has_value(value):
                expect(locator).to_have_value(self._date_pattern(value))
        if self._has_value(data.get("contact_additional_interest")):
            expect(self._selected_interest).to_contain_text(str(data["contact_additional_interest"]).strip())
        if self._has_value(data.get("additional_interest_evidence")):
            expect(self._evidence.locator("option:checked")).to_have_text(
                re.compile(rf"^\s*{re.escape(str(data['additional_interest_evidence']).strip())}\s*$", re.IGNORECASE)
            )
        return True
