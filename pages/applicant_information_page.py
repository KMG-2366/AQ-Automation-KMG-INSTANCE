import re
from datetime import date, datetime

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from utilities.logger import get_logger


class ApplicantInformationPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        def labelled_input(label: str):
            label_locator = self.page.locator("label:visible").filter(
                has_text=re.compile(rf"^\s*{re.escape(label)}\s*\*?\s*$", re.IGNORECASE)
            )
            return label_locator.locator("xpath=following-sibling::input[1]")

        self._name_input = labelled_input("Name (First Name Insured)")
        self._loader = self.page.locator("app-loader .loader")
        self._zip_input = labelled_input("ZIP")
        self._state_input = self.page.locator("input#input-PrimaryAddress2")
        self._county_input = labelled_input("County")
        self._city_input = labelled_input("City")
        self._street_address_input = labelled_input("Street Address")
        self._primary_location_checkbox = self.page.locator("#PrimaryAddress71")
        self._primary_location_label = self.page.locator('label[for="PrimaryAddress71"]')
        self._fein_input = labelled_input("FEIN OR SEC")
        self._sic_input = self.page.locator("#input-sic")
        self._naics_input = self.page.locator("#naics-naics")
        self._autocomplete_options = self.page.locator("ul.fb-autocomplete-list li:visible")
        self._phone_input = labelled_input("Business Phone Number")
        self._website_input = labelled_input("Website Address")

        effective_date_label = self.page.locator("label:visible").filter(
            has_text=re.compile(r"^\s*Effective Date\s*\*?\s*$", re.IGNORECASE)
        )
        effective_date_component = effective_date_label.locator("xpath=ancestor::aq-date[1]")
        self._effective_date_input = effective_date_component.locator('input[name="d"][placeholder="mm/dd/yyyy"]')
        self._effective_date_calendar = effective_date_component.locator("span[class*='calendar_icon']")

        policy_term_label = self.page.locator("label:visible").filter(
            has_text=re.compile(r"^\s*Policy Term\s*\*?\s*$", re.IGNORECASE)
        )
        self._policy_term_select = policy_term_label.locator("xpath=following-sibling::select[1]")

        expiration_date_label = self.page.locator("label:visible").filter(
            has_text=re.compile(r"^\s*Expiration Date\s*\*?\s*$", re.IGNORECASE)
        )
        self._expiration_date_input = expiration_date_label.locator("xpath=ancestor::aq-date[1]").locator("input")

        coverage_radio_ids = {
            "general_liability_coverage": ("GenralLiabCvg1", "GenralLiabCvg2"),
            "property_coverage": ("CommPropCvg1", "CommPropCvg2"),
            "business_auto_coverage": ("CommBusAuto1", "CommBusAuto2"),
            "crime_coverage": ("CommCrimeCvg1", "CommCrimeCvg2"),
            "inland_marine_coverage": ("CommInlandmarineCvg1", "CommInlandmarineCvg2"),
            "excess_liability_coverage": ("CommUmbrellaCvg1", "CommUmbrellaCvg2"),
        }
        self._coverage_radios = {
            field_name: {
                "yes": (self.page.locator(f"#{yes_id}"), self.page.locator(f'label[for="{yes_id}"]')),
                "no": (self.page.locator(f"#{no_id}"), self.page.locator(f'label[for="{no_id}"]')),
            }
            for field_name, (yes_id, no_id) in coverage_radio_ids.items()
        }

    @staticmethod
    def _has_value(value):
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _text(value):
        if isinstance(value, (date, datetime)):
            return value.strftime("%m/%d/%Y")
        return str(value).strip()

    @staticmethod
    def _yes_or_no(value, field_name: str):
        choice = str(value).strip().casefold()
        if choice not in {"yes", "no"}:
            raise ValueError(f"{field_name} must contain Yes or No in the Applicant Information sheet.")
        return choice

    @staticmethod
    def _digits_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        if not digits:
            raise ValueError("Expected a numeric value in the Applicant Information sheet.")
        return re.compile(r"^\D*" + r"\D*".join(map(re.escape, digits)) + r"\D*$")

    @staticmethod
    def _zip_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        if len(digits) == 5:
            return re.compile(rf"^{re.escape(digits)}(?:-\d{{4}})?$")
        if len(digits) == 9:
            return re.compile(rf"^{re.escape(digits[:5])}-?{re.escape(digits[5:])}$")
        return re.compile(rf"^{re.escape(str(value).strip())}$")

    @staticmethod
    def _option_pattern(value):
        text = str(value).strip()
        if "-" in text:
            code, description = text.split("-", 1)
            return re.compile(
                rf"^\s*{re.escape(code.strip())}\s*-\s*{re.escape(description.strip())}\s*$", re.IGNORECASE
            )
        return re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE)

    def _fill_text(self, locator, value):
        if self._has_value(value):
            expect(locator).to_be_enabled()
            locator.fill(self._text(value))

    def _run_field(self, field_name, value, action, *args):
        logger = get_logger()
        if not self._has_value(value):
            logger.info("APPLICANT FIELD SKIPPED | %s | blank Excel value", field_name)
            return
        logger.info("APPLICANT FIELD STARTED | %s", field_name)
        try:
            action(*args, value)
        except Exception as exc:
            logger.error("APPLICANT FIELD FAILED | %s | %s", field_name, type(exc).__name__)
            raise
        logger.info("APPLICANT FIELD COMPLETED | %s", field_name)

    def _wait_for_loading(self):
        expect(self._loader).to_be_hidden(timeout=60000)

    def _select_autocomplete(self, locator, value):
        if not self._has_value(value):
            return
        expect(locator).to_be_enabled()
        text = self._text(value)
        search_text = text.split("-", 1)[1].strip() if "-" in text else text
        locator.fill(search_text)
        self._wait_for_loading()
        matching_option = self._autocomplete_options.filter(has_text=self._option_pattern(value)).first
        expect(matching_option).to_be_visible(timeout=15000)
        matching_option.click()

    def _select_exact_option(self, dropdown, value):
        matching_option = dropdown.locator("option", has_text=self._option_pattern(value)).first
        expect(matching_option).to_have_count(1)
        option_value = matching_option.get_attribute("value")
        if option_value is not None:
            dropdown.select_option(value=option_value)
        else:
            dropdown.select_option(label=matching_option.inner_text().strip())

    def _select_policy_term(self, value):
        if self._has_value(value):
            self._select_exact_option(self._policy_term_select, value)

    def _select_coverage(self, field_name: str, value):
        if not self._has_value(value):
            return
        choice = self._yes_or_no(value, field_name)
        selected_radio, selected_label = self._coverage_radios[field_name][choice]
        self._wait_for_loading()
        if not selected_radio.is_checked():
            selected_label.click()
        expect(selected_radio).to_be_checked()

    def _wait_for_zip_fields(self, applicant_data: dict, expected_state, fill_county: bool = False):
        get_logger().info("APPLICANT ZIP FIELDS STARTED | state, city, county")
        for locator in (self._state_input, self._city_input):
            expect(locator).to_have_value(re.compile(r"\S"), timeout=20000)
        self.page.wait_for_function(
            "element => !element.disabled || Boolean(element.value.trim())",
            arg=self._county_input.element_handle(),
            timeout=20000,
        )
        if self._has_value(expected_state):
            expect(self._state_input).to_have_value(
                re.compile(rf"^\s*{re.escape(self._text(expected_state))}\s*$", re.IGNORECASE)
            )
        if self._has_value(applicant_data.get("county")):
            if fill_county and not self._county_input.input_value().strip():
                expect(self._county_input).to_be_enabled()
                self._county_input.fill(self._text(applicant_data["county"]))
            expect(self._county_input).to_have_value(
                re.compile(rf"^\s*{re.escape(self._text(applicant_data['county']))}\s*$", re.IGNORECASE)
            )
        get_logger().info("APPLICANT ZIP FIELDS COMPLETED | state, city, county")

    def open_applicant_information(self):
        # Create Quote starts the transition to the Applicant Information form.
        get_logger().info("APPLICANT FORM WAITING | First Name Insured")
        expect(self._name_input).to_be_visible(timeout=30000)
        get_logger().info("APPLICANT FORM READY | First Name Insured visible")

    def _fill_zip(self, applicant_data, expected_state, value):
        self._fill_text(self._zip_input, value)
        self._zip_input.press("Tab")
        self._wait_for_zip_fields(applicant_data, expected_state, fill_county=True)
        self._wait_for_loading()

    def _select_effective_date(self, value):
        self._wait_for_loading()
        self.select_date(self._effective_date_input, self._effective_date_calendar, value)

    def _set_primary_location(self, value):
        self._wait_for_loading()
        should_be_checked = self._yes_or_no(value, "Primary Location") == "yes"
        if self._primary_location_checkbox.is_checked() != should_be_checked:
            self._primary_location_label.click()
        if should_be_checked:
            expect(self._primary_location_checkbox).to_be_checked()
        else:
            expect(self._primary_location_checkbox).not_to_be_checked()

    def fill_applicant_information(self, applicant_data: dict, expected_state=None):
        self._run_field("name", applicant_data.get("name"), self._fill_text, self._name_input)
        self._run_field("zipcode", applicant_data.get("zipcode"), self._fill_zip, applicant_data, expected_state)
        self._run_field(
            "street_address_a", applicant_data.get("street_address_a"), self._fill_text, self._street_address_input
        )
        self._run_field("fein_or_sec", applicant_data.get("fein_or_sec"), self._fill_text, self._fein_input)
        self._run_field("sic", applicant_data.get("sic"), self._select_autocomplete, self._sic_input)
        self._run_field("naics", applicant_data.get("naics"), self._select_autocomplete, self._naics_input)
        self._run_field(
            "business_phone_number", applicant_data.get("business_phone_number"), self._fill_text, self._phone_input
        )
        self._run_field("website_address", applicant_data.get("website_address"), self._fill_text, self._website_input)
        self._run_field("effective_date", applicant_data.get("effective_date"), self._select_effective_date)
        self._run_field("policy_term", applicant_data.get("policy_term"), self._select_policy_term)

        for field_name in self._coverage_radios:
            self._run_field(field_name, applicant_data.get(field_name), self._select_coverage, field_name)

        self._run_field("primary_location", applicant_data.get("primary_location"), self._set_primary_location)

    def matches_applicant_information(self, applicant_data: dict, expected_state=None) -> bool:
        text_fields = {
            "name": self._name_input,
            "website_address": self._website_input,
        }
        for field_name, locator in text_fields.items():
            value = applicant_data.get(field_name)
            if self._has_value(value):
                expect(locator).to_have_value(self._text(value))

        street_address = applicant_data.get("street_address_a")
        if self._has_value(street_address):
            expect(self._street_address_input).to_have_value(
                re.compile(rf"^\s*{re.escape(self._text(street_address))}\s*$", re.IGNORECASE)
            )

        if self._has_value(applicant_data.get("zipcode")):
            expect(self._zip_input).to_have_value(self._zip_pattern(applicant_data["zipcode"]))
            self._wait_for_zip_fields(applicant_data, expected_state)

        for field_name, locator in {
            "fein_or_sec": self._fein_input,
            "business_phone_number": self._phone_input,
        }.items():
            value = applicant_data.get(field_name)
            if self._has_value(value):
                expect(locator).to_have_value(self._digits_pattern(value))

        for field_name, locator in {"sic": self._sic_input, "naics": self._naics_input}.items():
            value = applicant_data.get(field_name)
            if self._has_value(value):
                code = self._text(value).split("-", 1)[0].strip()
                expect(locator).to_have_value(re.compile(rf"^\s*{re.escape(code)}\b"))

        primary_location = applicant_data.get("primary_location")
        if self._has_value(primary_location):
            if self._yes_or_no(primary_location, "Primary Location") == "yes":
                expect(self._primary_location_checkbox).to_be_checked()
            else:
                expect(self._primary_location_checkbox).not_to_be_checked()

        if self._has_value(applicant_data.get("effective_date")):
            expect(self._effective_date_input).to_have_value(self._date_pattern(applicant_data["effective_date"]))
        if self._has_value(applicant_data.get("policy_term")):
            selected_option = self._policy_term_select.locator("option:checked")
            expect(selected_option).to_have_text(self._option_pattern(applicant_data["policy_term"]))
        if self._has_value(applicant_data.get("effective_date")) and self._has_value(applicant_data.get("policy_term")):
            expect(self._expiration_date_input).to_have_value(re.compile(r"^\d{1,2}/\d{1,2}/\d{4}$"))

        for field_name, radio_options in self._coverage_radios.items():
            value = applicant_data.get(field_name)
            if self._has_value(value):
                selected_radio, _ = radio_options[self._yes_or_no(value, field_name)]
                expect(selected_radio).to_be_checked()

        return True
