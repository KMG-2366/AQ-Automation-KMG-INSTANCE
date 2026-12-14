import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class UnderwritingQuestionsPage(BasePage):
    _RADIO_IDS = {
        "question_1": ("PrevClaimKnowledge1", "PrevClaimKnowledge2"),
        "question_2": ("SexualMisconduct1", "SexualMisconduct2"),
        "question_3": ("MaintFundBalance1", "MaintFundBalance2"),
        "question_4": ("SchoolOperation1", "SchoolOperation2"),
        "question_5": ("CounselingService1", "CounselingService2"),
        "question_5_1": ("CounselingServiceDirect1", "CounselingServiceDirect2"),
        "question_6": ("SystemUpdated1", "SystemUpdated2"),
        "question_7": ("HostEvent1", "HostEvent2"),
        "question_8": ("ClaimFiveYrs1", "ClaimFiveYrs2"),
        "question_9": ("LossesFiveYrs1", "LossesFiveYrs2"),
        "question_9_3": ("OpenClaims1", "OpenClaims2"),
        "question_10": ("LargeLossExposures1", "LargeLossExposures2"),
        "question_11": ("SecuritySystemsPresent1", "SecuritySystemsPresent2"),
        "question_12": ("AnyEquipment1", "AnyEquipment2"),
        "question_13": ("LocationOccupancy1", "LocationOccupancy2"),
        "question_14": ("EmployeeOwnedVehicles1", "EmployeeOwnedVehicles2"),
        "question_15": ("DeliveryVehicles1", "DeliveryVehicles2"),
        "question_16": ("FinancialAccounts1", "FinancialAccounts2"),
        "question_16_1": ("EmployeeDishonestyIncidents1", "EmployeeDishonestyIncidents2"),
        "question_16_2": ("ItemsOnPremises1", "ItemsOnPremises2"),
    }

    _QUESTION_ORDER = (
        ("question_1", "radio"),
        ("question_2", "radio"),
        ("question_3", "radio"),
        ("question_4", "radio"),
        ("question_5", "radio"),
        ("question_5_1", "radio"),
        ("question_6", "radio"),
        ("question_7", "radio"),
        ("question_8", "radio"),
        ("question_9", "radio"),
        ("question_9_1", "select"),
        ("question_9_2", "select"),
        ("question_9_3", "radio"),
        ("question_10", "radio"),
        ("question_11", "radio"),
        ("question_12", "radio"),
        ("question_13", "radio"),
        ("question_14", "radio"),
        ("question_15", "radio"),
        ("question_16", "radio"),
        ("question_16_1", "radio"),
        ("question_16_2", "radio"),
    )

    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._uw_tab = self.page.locator("#Sidebar").get_by_text("Underwriting Questions", exact=True)
        self._uw_section = self.page.locator("#PageScrollContent-14")
        self._uw_heading = self._uw_section.locator("h4.fb-section_heading")

        self._selects = {
            "question_9_1": self._uw_section.locator("aq-select").filter(has_text="9.1 -").locator("select"),
            "question_9_2": self._uw_section.locator("aq-select").filter(has_text="9.2 -").locator("select"),
        }

    @staticmethod
    def _has_value(value) -> bool:
        return value is not None and str(value).strip() != ""

    @staticmethod
    def _yes_or_no(value, field_name: str) -> str:
        choice = str(value).strip().casefold()
        if choice not in {"yes", "no"}:
            raise ValueError(f"{field_name} must contain Yes or No in the Underwriting Question sheet.")
        return choice

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _radio_for_answer(self, field_name: str, choice: str) -> tuple[Locator, Locator]:
        yes_id, no_id = self._RADIO_IDS[field_name]
        target_id = yes_id if choice == "yes" else no_id
        radio = self._uw_section.locator(f"#{target_id}")
        label = self._uw_section.locator(f"label[for='{target_id}']")
        expect(radio).to_be_visible(timeout=15000)
        expect(label).to_be_visible(timeout=15000)
        return radio, label

    def open_underwriting_questions(self) -> None:
        """Open the Underwriting Questions tab from the left workbook sidebar."""

        self._wait_for_loading()
        expect(self._uw_tab).to_be_visible(timeout=30000)
        self._uw_tab.click()
        self._wait_for_loading()
        expect(self._uw_heading).to_be_visible(timeout=30000)

    def select_answers(self, answers: dict) -> None:
        """Answer all populated Underwriting Questions, including conditional sub-questions."""

        for field_name, kind in self._QUESTION_ORDER:
            value = answers.get(field_name)
            if not self._has_value(value):
                continue

            if kind == "radio":
                choice = self._yes_or_no(value, field_name)
                radio, label = self._radio_for_answer(field_name, choice)
                if not radio.is_checked():
                    label.click()
                    self._wait_for_loading()
                expect(radio).to_be_checked()
            else:
                dropdown = self._selects[field_name]
                expect(dropdown).to_be_visible(timeout=15000)
                expect(dropdown).to_be_enabled(timeout=15000)
                dropdown.select_option(label=str(value).strip())
                self._wait_for_loading()

    def matches_answers(self, answers: dict) -> bool:
        """Verify all populated Underwriting Questions match the Excel answers."""

        for field_name, kind in self._QUESTION_ORDER:
            value = answers.get(field_name)
            if not self._has_value(value):
                continue

            if kind == "radio":
                choice = self._yes_or_no(value, field_name)
                radio, _ = self._radio_for_answer(field_name, choice)
                expect(radio).to_be_checked()
            else:
                dropdown = self._selects[field_name]
                expect(dropdown).to_be_visible(timeout=15000)
                selected_text = dropdown.locator("option:checked").inner_text().strip()
                assert re.fullmatch(re.escape(str(value).strip()), selected_text, re.IGNORECASE), (
                    f"{field_name} expected {value!r}, got {selected_text!r}"
                )

        return True
