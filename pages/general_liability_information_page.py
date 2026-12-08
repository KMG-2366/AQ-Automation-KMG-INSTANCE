import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class GeneralLiabilityInformationPage(BasePage):
    _QUESTION_RADIOS = {
        "question_1": "glIsMedicalFacilities",
        "question_2": "glRentEquipment",
        "question_3": "glParkingFacilities",
        "question_4": "glParkingFee",
        "question_5": "glRecreationFacilities",
        "question_6": "glApartmentsLodging",
        "question_7": "glSwimmingPool",
        "question_8": "glSocialEvents",
        "question_9": "glAthleticTeams",
        "question_10": "glStructuralContemplated",
        "question_11": "glDemolitionExposure",
        "question_12": "glDayCareFacilities",
        "question_13": "glCrimesOccurred",
        "question_14": "glSecurityPolicy",
        "question_15": "glPromotionLiterature",
    }
    _DETAIL_FIELDS = {
        "question_1": ("question_1_details",),
        "question_3": ("question_3_details",),
        "question_4": ("question_4_details",),
        "question_5": ("question_5_details",),
        "question_6": (
            "number_of_apartments",
            "total_apartment_area_sq_ft",
            "describe_other_lodging_operations",
        ),
        "question_7": ("question_7_specifications",),
        "question_8": ("question_8_details",),
        "question_10": ("question_10_details",),
        "question_11": ("question_11_details",),
        "question_12": ("question_12_details",),
        "question_13": ("question_13_details",),
        "question_14": ("question_14_details",),
        "question_15": ("question_15_details",),
    }
    _EQUIPMENT_FIELDS = (
        "question_2_equipment",
        "question_2_type_of_equipment",
        "question_2_instruction_given",
    )
    _ATHLETIC_FIELDS = ("type_of_sport", "extent_of_sponsorship", "age_group", "contact_sport")
    _TEXTAREA_LABELS = {
        "question_1_details": (
            "Kindly specify details about the Medical Facilities provided or Medical Professionals "
            "Employed or Contracted"
        ),
        "question_3_details": "Kindly specify details about the parking facilities.",
        "question_4_details": "Kindly specify details about the fee charged for Parking.",
        "question_5_details": "Kindly specify details about the Recreation facilities.",
        "question_8_details": "Kindly specify details about the Social Events Sponsored.",
        "question_10_details": "Kindly specify details about the Structural Alterations Contemplated.",
        "question_11_details": "Kindly specify details about the Demolition Exposure Contemplated.",
        "question_12_details": "Kindly specify details about the Day Care Facilities Operated or Controlled.",
        "question_13_details": (
            "Kindly specify details about the crimes occurred or been attempted on your premises "
            "within the last three (3) years."
        ),
        "question_14_details": "Kindly specify details about the Formal, Written Safety and Security Policy in Effect.",
        "question_15_details": (
            "Kindly provide details regarding the safety or security representations made "
            "in the business promotion literature."
        ),
    }

    def __init__(self, page: Page):
        super().__init__(page)
        self._loader = page.locator("app-loader .loader")
        self._tab = page.locator("#Sidebar").get_by_text("General Liability Information", exact=True)
        self._section = page.locator("#PageScrollContent-7")
        self._heading = self._section.get_by_role("heading", name="General Liability Information", exact=True)
        self._radios = {
            field: {
                choice: (
                    self._section.locator(f"#{prefix}{suffix}"),
                    self._section.locator(f"label[for='{prefix}{suffix}']"),
                )
                for choice, suffix in (("yes", "1"), ("no", "2"))
            }
            for field, prefix in self._QUESTION_RADIOS.items()
        }
        self._detail_controls = {
            field: self._field_control(self._section, label, "textarea")
            for field, label in self._TEXTAREA_LABELS.items()
        }
        for field, label in (
            ("number_of_apartments", "Number of Apartments"),
            ("total_apartment_area_sq_ft", "Total Apartment Area (Sq.ft)"),
            ("describe_other_lodging_operations", "Describe other Lodging Operations"),
        ):
            self._detail_controls[field] = self._field_control(self._section, label, "input")

        # The custom-element host is 0x0; its labelled inner form group is the visible control.
        pool_label = page.locator("label", has_text=re.compile(r"^\s*Swimming Pool Specifications\s*$"))
        self._pool = self._section.locator("aq-multiselect .form-group").filter(has=pool_label)
        self._pool_search = self._pool.locator("#search-glSwimpoolSpec")
        self._pool_caret = self._pool.locator(".row-options_caret").first
        self._pool_options = self._pool.locator("#list li label")
        self._pool_chips = self._pool.locator(".fb-slected-options")

        self._equipment_section = self._section.locator("aq-list").filter(has_text="Details of Equipment")
        self._athletic_section = self._section.locator("aq-list").filter(has_text="Details of Athletic Teams Sponsored")
        self._tables = {"equipment": self._equipment_section, "athletic": self._athletic_section}
        self._table_fields = {"equipment": self._EQUIPMENT_FIELDS, "athletic": self._ATHLETIC_FIELDS}
        self._forms = {
            name: section.locator("#ListCellTable.locationContainerAddNew") for name, section in self._tables.items()
        }
        self._rows = {name: section.locator("#ListCellTable.row") for name, section in self._tables.items()}
        self._table_buttons = {
            name: {
                action: section.get_by_role("button", name=action, exact=True)
                for action in ("Add New", "Save", "Save & Add New", "Cancel")
            }
            for name, section in self._tables.items()
        }
        self._equipment_controls = {
            field: self._field_control(self._forms["equipment"], label, selector)
            for field, label, selector in (
                ("question_2_equipment", "Equipment", "input"),
                ("question_2_type_of_equipment", "Type of Equipment", "select"),
                ("question_2_instruction_given", "Instruction Given", "select"),
            )
        }
        self._athletic_controls = {
            field: self._field_control(self._forms["athletic"], label, selector)
            for field, label, selector in (
                ("type_of_sport", "Type of Sport", "input"),
                ("extent_of_sponsorship", "Extent of Sponsorship", "input"),
                ("age_group", "Age Group", "select"),
            )
        }
        self._contact_radios = {
            choice: (
                self._forms["athletic"].locator(f"#glContactSport{suffix}"),
                self._forms["athletic"].locator(f"label[for='glContactSport{suffix}']"),
            )
            for choice, suffix in (("yes", "1"), ("no", "2"))
        }

    def _field_control(self, section: Locator, label: str, selector: str) -> Locator:
        label_locator = self.page.locator("label", has_text=re.compile(rf"^\s*{re.escape(label)}\s*$"))
        return section.locator(".form-group").filter(has=label_locator).locator(selector)

    @staticmethod
    def _has_value(value) -> bool:
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _text(value) -> str:
        return str(value).strip()

    @classmethod
    def _yes_or_no(cls, value, field: str) -> str:
        if not cls._has_value(value):
            raise ValueError(f"Missing Yes/No answer for {field} in General Liablity Information.")
        choice = cls._text(value).casefold()
        if choice not in {"yes", "no"}:
            raise ValueError(f"{field} must contain Yes or No in General Liablity Information.")
        return choice

    @classmethod
    def _scenario_values(cls, records: list[dict]) -> dict:
        """Repeated rows describe one quote; reject conflicting scalar values before interaction."""
        if not records:
            raise ValueError("No General Liablity Information records were loaded for this scenario.")
        scalar_fields = list(cls._QUESTION_RADIOS) + [f for fields in cls._DETAIL_FIELDS.values() for f in fields]
        expected_fields = scalar_fields + list(cls._EQUIPMENT_FIELDS) + list(cls._ATHLETIC_FIELDS)
        values = {}
        for index, record in enumerate(records, start=1):
            missing = [field for field in expected_fields if field not in record]
            if missing:
                raise ValueError(
                    f"General Liablity Information record {index} is missing columns: {', '.join(missing)}"
                )
            for field in scalar_fields:
                if not cls._has_value(record[field]):
                    continue
                if field == "question_7_specifications" and not isinstance(record[field], str):
                    raise ValueError(
                        "Pool specifications require a scalar label; multiple-value encoding is undefined."
                    )
                value = cls._text(record[field])
                if field in cls._QUESTION_RADIOS:
                    value = cls._yes_or_no(value, field)
                if field in values and values[field] != value:
                    raise ValueError(f"Conflicting {field} values across General Liablity Information records.")
                values[field] = value
        for field in cls._QUESTION_RADIOS:
            values[field] = cls._yes_or_no(values.get(field), field)
        for record in records:
            if values["question_9"] == "yes" and cls._has_value(record.get("contact_sport")):
                cls._yes_or_no(record["contact_sport"], "contact_sport")
        return values

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _select_radio(self, options: dict, value, field: str) -> None:
        radio, label = options[self._yes_or_no(value, field)]
        expect(radio).to_have_count(1)
        expect(label).to_be_visible()
        if not radio.is_checked():
            label.click()
        expect(radio).to_be_checked()

    def _select_option(self, control: Locator, value) -> None:
        text = self._text(value)
        expect(control).to_be_visible()
        expect(control).to_be_enabled()
        option = control.locator("option", has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))
        expect(option).to_have_count(1)
        if option.get_attribute("value") == "":
            raise ValueError("Excel supplied a dropdown placeholder rather than a business selection.")
        control.select_option(label=text)
        expect(control.locator("option:checked")).to_have_text(text)

    def _set_pool_specification(self, value: str) -> None:
        expect(self._pool).to_have_count(1)
        expect(self._pool).to_be_visible()
        expect(self._pool_search).to_be_visible()
        expect(self._pool_search).to_be_enabled()
        # Excel currently establishes one exact label, not a delimited list.
        self._pool_search.fill("")
        if not self._pool_options.first.is_visible():
            self._pool_caret.click()
        option = self._pool_options.filter(has_text=re.compile(rf"^\s*{re.escape(value)}\s*$"))
        expect(option, "Pool specifications require one exact option; delimiter parsing is unsupported.").to_have_count(
            1
        )
        expect(option).to_be_visible()
        while self._pool_chips.count():
            count = self._pool_chips.count()
            self._pool_chips.first.locator("i.fa-times").click()
            expect(self._pool_chips).to_have_count(count - 1)
        option.click()
        expect(self._pool_chips).to_have_text([re.compile(rf"^\s*{re.escape(value)}\s*$")])
        if self._pool_options.first.is_visible():
            self._pool_caret.click()

    def _verify_row(self, table: str, row: Locator, record: dict) -> None:
        cells = row.locator(":scope > .cell")
        for index, field in enumerate(self._table_fields[table]):
            if self._has_value(record.get(field)):
                expect(cells.nth(index)).to_have_text(re.compile(rf"^\s*{re.escape(self._text(record[field]))}\s*$"))

    def _fill_table_record(self, table: str, record: dict) -> None:
        if not any(self._has_value(record.get(f)) for f in self._table_fields[table]):
            raise ValueError(f"Cannot save an empty {table} record.")
        controls = self._equipment_controls if table == "equipment" else self._athletic_controls
        for field, control in controls.items():
            if self._has_value(record.get(field)):
                if field in {"question_2_type_of_equipment", "question_2_instruction_given", "age_group"}:
                    self._select_option(control, record[field])
                else:
                    expect(control).to_be_visible()
                    expect(control).to_be_enabled()
                    control.fill(self._text(record[field]))
                    expect(control).to_have_value(self._text(record[field]))
        if table == "athletic" and self._has_value(record.get("contact_sport")):
            self._select_radio(self._contact_radios, record["contact_sport"], "contact_sport")

    def _save_table_record(self, table: str, record: dict, save_and_add_new: bool, row_index: int | None) -> None:
        initial_count = self._rows[table].count()
        self._fill_table_record(table, record)
        action = "Save & Add New" if save_and_add_new else "Save"
        self._table_buttons[table][action].click()
        self._wait_for_loading()
        expect(self._rows[table]).to_have_count(initial_count + (row_index is None), timeout=30000)
        index = initial_count if row_index is None else row_index
        self._verify_row(table, self._rows[table].nth(index), record)
        if save_and_add_new:
            # These two aq-list components may close OR reset their editor after this action.
            expect(self._table_buttons[table]["Add New"].or_(self._table_buttons[table]["Save"]).first).to_be_visible()
        else:
            expect(self._forms[table]).to_be_hidden(timeout=30000)

    def _add_table_records(self, table: str, records: list[dict]) -> None:
        for index, record in enumerate(records):
            if self._forms[table].is_visible():
                # Do not inherit stale values if Save & Add New retained an editor.
                self.cancel_table_record(table)
            self._table_buttons[table]["Add New"].click()
            expect(self._forms[table]).to_be_visible()
            self._save_table_record(table, record, index < len(records) - 1, None)

    def open_general_liability_information(self) -> None:
        self._wait_for_loading()
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )
        self._tab.click()
        self._wait_for_loading()
        expect(self._tab.locator("xpath=ancestor::li[1]")).to_have_class(re.compile(r"\bactive\b"))
        expect(self._heading).to_be_visible(timeout=30000)

    def enter_general_liability_information(self, records: list[dict]) -> None:
        """Complete each question and its dependent data before selecting the next answer."""
        values = self._scenario_values(records)
        table_questions = {"question_2": "equipment", "question_9": "athletic"}
        for question in self._QUESTION_RADIOS:
            answer = values[question]
            self._select_radio(self._radios[question], answer, question)
            self._wait_for_loading()

            fields = self._DETAIL_FIELDS.get(question, ())
            table = table_questions.get(question)
            if table:
                dependent = self._tables[table].locator("label").first
            elif question == "question_7":
                dependent = self._pool
            else:
                dependent = self._detail_controls[fields[0]]

            if answer == "no":
                expect(dependent).to_be_hidden()
                continue
            expect(dependent).to_be_visible()

            if table:
                populated = [r for r in records if any(self._has_value(r.get(f)) for f in self._table_fields[table])]
                self._add_table_records(table, populated)
                continue
            for field in fields:
                if not self._has_value(values.get(field)):
                    continue
                if field == "question_7_specifications":
                    self._set_pool_specification(values[field])
                else:
                    control = self._detail_controls[field]
                    expect(control).to_have_count(1)
                    expect(control).to_be_visible()
                    expect(control).to_be_enabled()
                    control.fill(values[field])
                    expect(control).to_have_value(values[field])

    def cancel_table_record(self, table: str) -> None:
        self._table_buttons[table]["Cancel"].click()
        expect(self._forms[table]).to_be_hidden()
        expect(self._table_buttons[table]["Add New"]).to_be_visible()

    def edit_table_record(self, table: str, row_index: int, record: dict) -> None:
        """Edit an explicitly identified existing row; Excel provides no implicit update key."""
        if row_index < 0 or row_index >= self._rows[table].count():
            raise ValueError(f"No {table} row exists at index {row_index}.")
        if not any(self._has_value(record.get(f)) for f in self._table_fields[table]):
            raise ValueError(f"Cannot save an empty {table} record.")
        self._rows[table].nth(row_index).locator("button").filter(has=self.page.locator("i.fa-pencil")).click()
        expect(self._forms[table]).to_be_visible()
        self._save_table_record(table, record, False, row_index)

    def matches_general_liability_information(self, records: list[dict]) -> bool:
        values = self._scenario_values(records)
        for field, options in self._radios.items():
            expect(options[values[field]][0]).to_be_checked()
        for parent, fields in self._DETAIL_FIELDS.items():
            if values[parent] != "yes":
                continue
            for field in fields:
                if not self._has_value(values.get(field)):
                    continue
                if field == "question_7_specifications":
                    expect(self._pool_chips).to_have_text([re.compile(rf"^\s*{re.escape(values[field])}\s*$")])
                else:
                    expect(self._detail_controls[field]).to_have_value(values[field])
        for table, parent in (("equipment", "question_2"), ("athletic", "question_9")):
            if values[parent] != "yes":
                continue
            populated = [r for r in records if any(self._has_value(r.get(f)) for f in self._table_fields[table])]
            offset = self._rows[table].count() - len(populated)
            if offset < 0:
                return False
            for index, record in enumerate(populated, start=offset):
                self._verify_row(table, self._rows[table].nth(index), record)
        return True
