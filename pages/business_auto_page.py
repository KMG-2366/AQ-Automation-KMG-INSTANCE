import re
from collections import OrderedDict

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class BusinessAutoPage(BasePage):
    _driver_fields = {
        "drivers_information_name": ("aq-input", "Name", "input"),
        "drivers_information_marital_status": ("aq-input", "Marital Status", "input"),
        "drivers_information_drivers_lic": ("aq-input", "Drivers Lic # /SSN", "input"),
    }
    _vehicle_fields = {
        "vehicle_description_year": ("aq-input", "Year", "input"),
        "vehicle_description_make": ("aq-input", "Make", "input"),
        "vehicle_description_model": ("aq-input", "Model", "input"),
        "vehicle_description_vin": ("aq-input", "VIN", "input"),
        "vehicle_description_symbol_age": ("aq-input", "Symbol/Age", "input"),
        "vehicle_description_comp_otc_sym": ("aq-input", "COMP/OTC SYM", "input"),
        "vehicle_description_collision_symbol": ("aq-input", "Collision Symbol", "input"),
        "vehicle_description_license_state": ("aq-input", "License State", "input"),
        "vehicle_description_territory": ("aq-input", "Territory", "input"),
        "vehicle_description_class": ("aq-input", "Class", "input"),
        "vehicle_description_seat_capacity": ("aq-number", "Seat Capacity", "input"),
        "vehicle_description_cost_new": ("aq-currency", "Cost New", "input"),
        "vehicle_description_deductible_amount": ("aq-currency", "Deductible Amount", "input"),
    }
    _vehicle_selects = {
        "vehicle_description_vehicle_type": "Vehicle Type",
        "vehicle_description_radius": "Radius",
        "vehicle_description_use": "Use",
    }
    _vehicle_multiselects = {
        "vehicle_description_check_coverages": "Check Coverages",
        "vehicle_description_deductibles": "Deductibles",
    }
    # Saved-table columns, mapped to the application's header labels (resolved at runtime, not by position).
    _driver_columns = (
        ("drivers_information_name", "Name"),
        ("drivers_information_marital_status", "Marital Status"),
        ("drivers_information_date_of_birth", "Date of Birth"),
        ("drivers_information_drivers_lic", "Drivers Lic # /SSN"),
    )
    _vehicle_columns = (
        ("vehicle_description_year", "Year"),
        ("vehicle_description_make", "Make"),
        ("vehicle_description_model", "Model"),
        ("vehicle_description_vin", "VIN"),
        ("vehicle_description_vehicle_type", "Vehicle Type"),
        ("vehicle_description_symbol_age", "Symbol/Age"),
        ("vehicle_description_license_state", "License State"),
        ("vehicle_description_territory", "Territory"),
        ("vehicle_description_class", "Class"),
        ("vehicle_description_use", "Use"),
        ("vehicle_description_deductible_amount", "Deductible Amount"),
    )
    _auto_columns = ("Coverage Location", "Driver Count", "Vehicle Count")

    def __init__(self, page: Page):
        super().__init__(page)
        self._section = page.locator("#PageScrollContent-9")
        self._tab = page.locator("#Sidebar").get_by_text("Business Auto", exact=True)
        self._tab_item = self._tab.locator("xpath=..")
        self._loader = page.locator("app-loader .loader")
        self._class_code = self._field(self._section, "aq-classcode", "Class Code", "input")
        self._auto_list = self._section
        self._coverage_location = self._field(self._auto_list, "aq-coverage-location", "Coverage Location", "select")
        self._auto_add_new = self._auto_list.get_by_role("button", name="Add New", exact=True)
        self._auto_save = self._auto_list.get_by_role("button", name="Save", exact=True)
        self._auto_save_add_new = self._auto_list.get_by_role("button", name="Save & Add New", exact=True)
        # Saved Auto Coverage rows. The open Add New form reuses this id without the .row class.
        self._auto_rows = self._auto_list.locator("aq-location-building #LocationClassCodeTableCell.row")
        self._auto_headers = self._auto_list.locator("aq-location-building #LocationClassCodeCell.row > .cell")

        self._drivers = self._auto_list.locator("aq-list").filter(has=self._label("Drivers Information"))
        self._driver_add_new = self._drivers.get_by_role("button", name="Add New", exact=True)
        self._driver_save = self._drivers.get_by_role("button", name="Save", exact=True)
        self._driver_save_add_new = self._drivers.get_by_role("button", name="Save & Add New", exact=True)
        self._driver_rows = self._drivers.locator("#ListCellTable.row")
        self._driver_headers = self._drivers.locator("#ListCell.row > .cell")
        self._driver_inputs = {key: self._field(self._drivers, *spec) for key, spec in self._driver_fields.items()}
        self._driver_birth_date = self._field(self._drivers, "aq-date", "Date of Birth", "input")
        self._driver_calendar = self._field(self._drivers, "aq-date", "Date of Birth", "span.fb-calendar_icon")

        self._vehicles = self._auto_list.locator("aq-list").filter(has=self._label("Vehicle Description"))
        self._vehicle_add_new = self._vehicles.get_by_role("button", name="Add New", exact=True)
        self._vehicle_save = self._vehicles.get_by_role("button", name="Save", exact=True)
        self._vehicle_save_add_new = self._vehicles.get_by_role("button", name="Save & Add New", exact=True)
        self._vehicle_rows = self._vehicles.locator("#ListCellTable.row")
        self._vehicle_headers = self._vehicles.locator("#ListCell.row > .cell")
        self._vehicle_inputs = {key: self._field(self._vehicles, *spec) for key, spec in self._vehicle_fields.items()}
        self._vehicle_dropdowns = {
            key: self._field(self._vehicles, "aq-select", label, "select")
            for key, label in self._vehicle_selects.items()
        }
        self._vehicle_multi = {
            key: self._vehicles.locator("aq-multiselect").filter(has=self._label(label))
            for key, label in self._vehicle_multiselects.items()
        }

    def _label(self, text):
        return self.page.locator("label").filter(
            has_text=re.compile(rf"^\s*{re.escape(text)}\s*\*?\s*$", re.IGNORECASE)
        )

    def _field(self, scope, component, label, control):
        return scope.locator(component).filter(has=self._label(label)).locator(control)

    @staticmethod
    def _has_value(value):
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _flag(value, field):
        text = str(value or "").strip().casefold()
        if text not in {"yes", "no"}:
            raise ValueError(f"Business Auto '{field}' must be Yes or No in Excel.")
        return text == "yes"

    def _skip_blank(self, locator, field, value):
        expect(locator).to_have_count(1)
        if self._has_value(value):
            return False
        component = locator.locator("xpath=ancestor::*[starts-with(local-name(), 'aq-')][1]")
        label = component.locator("label").first
        required = (
            locator.get_attribute("required") is not None
            or locator.get_attribute("aria-required") == "true"
            or label.locator(".required").count() > 0
            or "*" in label.inner_text()
        )
        if required:
            raise ValueError(f"Required Business Auto field '{field}' is blank in Excel.")
        return True

    @staticmethod
    def _digits_pattern(value):
        digits = re.sub(r"\D", "", str(value))
        return re.compile(r"^\D*" + r"\D*".join(map(re.escape, digits)) + r"(?:\.0{1,2})?\D*$")

    def _wait_for_angular(self):
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )

    def _select_exact(self, locator, value, field):
        expected = str(value).strip()
        options = locator.locator("option").all_text_contents()
        matches = [text.strip() for text in options if text.strip().casefold() == expected.casefold()]
        if len(matches) != 1:
            raise ValueError(f"{field}: Excel value has {len(matches)} exact application dropdown matches.")
        locator.select_option(label=matches[0])
        self._wait_for_angular()
        expect(locator.locator("option:checked")).to_have_text(matches[0])

    def _fill_text(self, locator, field, value):
        if self._skip_blank(locator, field, value):
            return
        expect(locator).to_be_visible()
        expect(locator).to_be_enabled()
        text = str(value).strip()
        locator.fill(text)
        self._wait_for_angular()
        if "cost_new" in field or "deductible_amount" in field:
            expect(locator).to_have_value(self._digits_pattern(value))
        else:
            expect(locator).to_have_value(text)

    def _select_multi(self, locator, value, field):
        search = locator.locator("input[placeholder=' Search']")
        if self._skip_blank(search, field, value):
            return
        selected = locator.locator(".row-options .fb-slected-options")
        for text in (item.strip() for item in str(value).split(",") if item.strip()):
            search.fill(text)
            option = locator.locator("#list li").filter(
                has_text=re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE)
            )
            expect(option).to_have_count(1, timeout=15000)
            option.click()
            expect(selected.filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE))).to_have_count(1)

    def open_business_auto(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self._wait_for_angular()
        expect(self._tab).to_be_visible(timeout=30000)
        self._tab.click()
        expect(self._loader).to_be_hidden(timeout=60000)
        self._wait_for_angular()
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"), timeout=30000)
        expect(self._class_code).to_be_visible(timeout=30000)
        expect(self._auto_add_new).to_have_count(1)

    def _fill_driver(self, record):
        for field, locator in self._driver_inputs.items():
            self._fill_text(locator, field, record.get(field))
        date_value = record.get("drivers_information_date_of_birth")
        if not self._skip_blank(self._driver_birth_date, "drivers_information_date_of_birth", date_value):
            self.select_date(self._driver_birth_date, self._driver_calendar, date_value)
            expect(self._driver_birth_date).to_have_value(self._date_pattern(date_value))

    def _fill_vehicle(self, record):
        for field, locator in self._vehicle_inputs.items():
            self._fill_text(locator, field, record.get(field))
        for field, locator in self._vehicle_dropdowns.items():
            value = record.get(field)
            if not self._skip_blank(locator, field, value):
                self._select_exact(locator, value, field)
        for field, locator in self._vehicle_multi.items():
            self._select_multi(locator, record.get(field), field)

    @staticmethod
    def _columns(headers, labels):
        """Map each header label to its column index from the rendered header row."""
        expect(headers.first).to_be_attached()
        rendered = [" ".join(text.split()).casefold() for text in headers.all_text_contents()]
        columns = {}
        for label in labels:
            matches = [index for index, text in enumerate(rendered) if text == " ".join(label.split()).casefold()]
            if len(matches) != 1:
                raise AssertionError(f"Expected one '{label}' column header; found {len(matches)} in {rendered}.")
            columns[label] = matches[0]
        return columns

    def _verify_driver_row(self, index, record):
        columns = self._columns(self._driver_headers, [label for _, label in self._driver_columns])
        cells = self._driver_rows.nth(index).locator(":scope > .cell")
        for field, label in self._driver_columns:
            if not self._has_value(record.get(field)):
                continue
            text = str(record[field]).strip()
            cell = cells.nth(columns[label])
            if field.endswith("date_of_birth"):
                actual_date = cell.inner_text().strip()
                assert self._date_pattern(record[field]).fullmatch(actual_date), (
                    f"Driver DOB mismatch: expected {text}, actual {actual_date}"
                )
            else:
                expect(cell).to_have_text(re.compile(rf"^\s*{re.escape(text)}\s*$", re.IGNORECASE))

    @staticmethod
    def _location_pattern(value):
        # Saved cell shows e.g. " LOC 1  - 605 LAMKIN RD <div> City , State ZIP </div>".
        words = str(value).split()
        return re.compile(r"^\s*" + r"\s+".join(map(re.escape, words)) + r"(?:\s.*)?$", re.IGNORECASE | re.DOTALL)

    def _verify_vehicle_row(self, index, record):
        columns = self._columns(self._vehicle_headers, [label for _, label in self._vehicle_columns])
        cells = self._vehicle_rows.nth(index).locator(":scope > .cell")
        for field, label in self._vehicle_columns:
            if self._has_value(record.get(field)):
                expected = (
                    self._digits_pattern(record[field])
                    if field.endswith("deductible_amount")
                    else re.compile(rf"^\s*{re.escape(str(record[field]).strip())}\s*$", re.IGNORECASE)
                )
                expect(cells.nth(columns[label])).to_have_text(expected)

    def _verify_auto_row(self, index, group):
        columns = self._columns(self._auto_headers, self._auto_columns)
        cells = self._auto_rows.nth(index).locator(":scope > .cell")
        expect(cells.nth(columns["Coverage Location"])).to_have_text(self._location_pattern(group["location"]))
        expect(cells.nth(columns["Driver Count"])).to_have_text(str(len(group["drivers"])))
        expect(cells.nth(columns["Vehicle Count"])).to_have_text(str(len(group["vehicles"])))

    def _save_drivers(self, records):
        for index, record in enumerate(records):
            if index == 0:
                self._driver_add_new.click()
            expect(self._driver_inputs["drivers_information_name"]).to_be_visible()
            self._fill_driver(record)
            if index < len(records) - 1:
                self._driver_save_add_new.click()
                expect(self._driver_inputs["drivers_information_name"]).to_have_value("", timeout=30000)
            else:
                self._driver_save.click()
                expect(self._driver_save).to_be_hidden(timeout=30000)
            expect(self._driver_rows).to_have_count(index + 1, timeout=30000)
            self._verify_driver_row(index, record)

    def _save_vehicles(self, records):
        for index, record in enumerate(records):
            if index == 0:
                self._vehicle_add_new.click()
            expect(self._vehicle_inputs["vehicle_description_year"]).to_be_visible()
            self._fill_vehicle(record)
            if index < len(records) - 1:
                self._vehicle_save_add_new.click()
                expect(self._vehicle_inputs["vehicle_description_year"]).to_have_value("", timeout=30000)
            else:
                self._vehicle_save.click()
                expect(self._vehicle_save).to_be_hidden(timeout=30000)
            expect(self._vehicle_rows).to_have_count(index + 1, timeout=30000)
            self._verify_vehicle_row(index, record)

    def add_business_auto(self, records):
        groups = OrderedDict()
        for record in records:
            if not self._flag(record.get("business_auto_coverage"), "Business Auto Coverage"):
                continue
            location = record.get("coverage_location")
            if not self._has_value(location):
                raise ValueError("Business Auto Coverage is Yes but Coverage Location is blank in Excel.")
            key = str(location).strip().casefold()
            groups.setdefault(key, {"location": location, "drivers": [], "vehicles": []})
            if self._flag(record.get("drivers_information"), "Drivers Information"):
                groups[key]["drivers"].append(record)
            if self._flag(record.get("vehicle_description"), "Vehicle Description"):
                groups[key]["vehicles"].append(record)
        if not groups:
            raise ValueError("No Business Auto Coverage records marked Yes for this Scenario ID.")

        class_code = records[0].get("class_code")
        self._fill_text(self._class_code, "class_code", class_code)
        initial_count = self._auto_rows.count()
        results = []
        for index, group in enumerate(groups.values()):
            if index == 0:
                self._auto_add_new.click()
            expect(self._coverage_location).to_be_visible(timeout=30000)
            self._select_exact(self._coverage_location, group["location"], "Coverage Location")
            self._save_drivers(group["drivers"])
            self._save_vehicles(group["vehicles"])
            if index < len(groups) - 1:
                self._auto_save_add_new.click()
                expect(self._coverage_location.locator("option:checked")).to_have_text("Select", timeout=30000)
            else:
                self._auto_save.click()
                expect(self._auto_save).to_be_hidden(timeout=30000)
            expect(self._auto_rows).to_have_count(initial_count + index + 1, timeout=30000)
            self._verify_auto_row(initial_count + index, group)
            results.append(group)
        result = {"class_code": class_code, "initial_count": initial_count, "groups": results}
        self.matches_business_auto(result)
        return result

    def matches_business_auto(self, result):
        expect(self._tab_item).to_have_class(re.compile(r"\bactivated\b"))
        if self._has_value(result["class_code"]):
            expect(self._class_code).to_have_value(str(result["class_code"]).strip())
        expect(self._auto_rows).to_have_count(result["initial_count"] + len(result["groups"]))
        for index, group in enumerate(result["groups"], start=result["initial_count"]):
            self._verify_auto_row(index, group)
        expect(self._auto_add_new).to_have_count(1)
        return True
