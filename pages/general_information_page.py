from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class GeneralInformationPage(BasePage):
    _QUESTION_RADIOS = (
        ("question_1", ("isSubsidiary1", "isSubsidiary2")),
        ("question_2", ("isParent1", "isParent2")),
        ("question_3", ("PastSexualClaim1", "PastSexualClaim2")),
        ("question_4", ("FireSafetyCodViolations1", "FireSafetyCodViolations2")),
        ("question_5", ("PolicyDeclined1", "PolicyDeclined2")),
        ("question_6", ("ApplicantBankruptcy1", "ApplicantBankruptcy2")),
        ("question_7", ("ApplicantJudgment1", "ApplicantJudgment2")),
    )

    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._general_information_tab = self.page.locator("#Sidebar").get_by_text("General Information", exact=True)
        self._general_information_section = self.page.locator("#PageScrollContent-4")
        self._general_information_heading = self._general_information_section.get_by_role(
            "heading", name="General Information", exact=True
        )

    @staticmethod
    def _yes_or_no(value, field_name: str) -> str:
        choice = str(value).strip().casefold()
        if choice not in {"yes", "no"}:
            raise ValueError(f"{field_name} must contain Yes or No in the General Information sheet.")
        return choice

    def _radio_for_answer(self, field_name: str, choice: str):
        radio_ids = dict(self._QUESTION_RADIOS)[field_name]
        for radio_id in radio_ids:
            radio = self._general_information_section.locator(f"#{radio_id}")
            label = self._general_information_section.locator(f"label[for='{radio_id}']")
            expect(radio).to_have_count(1)
            expect(label).to_have_count(1)
            if label.inner_text().strip().casefold() == choice:
                return radio, label

        raise AssertionError(f"Could not find a {choice.title()} radio for {field_name}.")

    def open_general_information(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)
        expect(self._general_information_tab).to_be_visible(timeout=30000)
        self._general_information_tab.click()
        expect(self._general_information_heading).to_be_visible(timeout=30000)

    def select_answers(self, answers: dict) -> None:
        for field_name, _ in self._QUESTION_RADIOS:
            self._yes_or_no(answers.get(field_name), field_name)

        for field_name, _ in self._QUESTION_RADIOS:
            choice = self._yes_or_no(answers[field_name], field_name)
            radio, label = self._radio_for_answer(field_name, choice)
            if not radio.is_checked():
                label.click()
            expect(radio).to_be_checked()

    def matches_answers(self, answers: dict) -> bool:
        for field_name, _ in self._QUESTION_RADIOS:
            choice = self._yes_or_no(answers.get(field_name), field_name)
            radio, _ = self._radio_for_answer(field_name, choice)
            expect(radio).to_be_checked()
        return True
