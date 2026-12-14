from pathlib import Path

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class QuotePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        # Locators
        self._quote_btn = self.page.get_by_role("button", name="+ Quote")

        self._quote_dialog = self.page.locator(".pagemodal-content")

        self._first_combobox = self._quote_dialog.locator("select[formcontrolname='LOB']")

        self._second_combobox = self._quote_dialog.locator("select[formcontrolname='State']")

        self._yes_radio_btn = self._quote_dialog.locator("#acordYes")
        self._yes_text_option = self._quote_dialog.locator("label[for='acordYes']")

        self._no_radio_btn = self._quote_dialog.locator("#acordNo")
        self._no_text_option = self._quote_dialog.locator("label[for='acordNo']")

        self._acord_file_input = self._quote_dialog.locator("input#accordfile")
        self._dec_pdf_file_input = self._quote_dialog.locator(".import-dec-section input[type='file']")

        self._ok_btn = self._quote_dialog.get_by_role("button", name="OK", exact=True)

        # self._full_quote_url = f"({Config.AQ_BASE_URL.rstrip('/')}/#/agenciiq/workbook/fullquote)"
        self._full_quote_url = "https://aqnext.azurewebsites.net/#/agenciiq/workbook/fullquote"

        # cancel button for confirming the flow
        self._cancel_btn = self.page.locator(".linkButtons button.special-bg").filter(has_text="Cancel")

    @staticmethod
    def _clean_file_paths(file_path: str | list[str]) -> str | list[str]:
        if isinstance(file_path, list):
            return [str(Path(p.strip().strip('"').strip("'"))) for p in file_path if str(p).strip()]
        return str(Path(str(file_path).strip().strip('"').strip("'")))

    # ========================================================
    # CREATE QUOTE
    # ========================================================

    def click_quote_btn(self):
        self._quote_btn.click()

    def combobox_lob(self, value_1):
        self._first_combobox.select_option(value_1)

    def combobox_ps(self, value_2):
        self._second_combobox.select_option(value_2)

    def click_yes_text(self):
        if not self._yes_radio_btn.is_checked():
            self._yes_text_option.click()
        expect(self._yes_radio_btn).to_be_checked()

    def click_no_text(self):
        if not self._no_radio_btn.is_checked():
            self._no_text_option.click()
        expect(self._no_radio_btn).to_be_checked()

    def select_acord_option(self, choice: str | bool = "No"):
        if isinstance(choice, bool):
            normalized = "yes" if choice else "no"
        else:
            normalized = str(choice).strip().casefold()

        if normalized == "yes":
            self.click_yes_text()
        elif normalized == "no":
            self.click_no_text()
        else:
            raise ValueError(f"Unsupported ACORD option {choice!r}; expected 'Yes' or 'No'.")

    def upload_acord_file(self, file_path: str | list[str]):
        """Upload one or more ACORD PDF files after selecting Yes."""

        self._acord_file_input.wait_for(state="attached", timeout=15000)
        self._acord_file_input.set_input_files(self._clean_file_paths(file_path))

    def upload_dec_pdf(self, file_path: str):
        """Upload a DEC PDF file when No is selected."""

        self._dec_pdf_file_input.wait_for(state="attached", timeout=15000)
        self._dec_pdf_file_input.set_input_files(self._clean_file_paths(file_path))

    def click_ok_btn(self):
        self._ok_btn.click()

    def click_cncl_btn(self):
        self._cancel_btn.wait_for(state="visible", timeout=60000)

        self._cancel_btn.click(timeout=60000)

    @property
    def quote_url(self):
        return self._full_quote_url

    def create_quote(
        self,
        value_1: str,
        value_2: str,
        has_acord: str | bool = "No",
        file_path: str | list[str] | None = None,
    ):
        self.click_quote_btn()

        self.combobox_lob(value_1)

        self.combobox_ps(value_2)

        self.select_acord_option(has_acord)

        if file_path:
            is_yes = has_acord if isinstance(has_acord, bool) else str(has_acord).strip().casefold() == "yes"
            if is_yes:
                self.upload_acord_file(file_path)
            else:
                self.upload_dec_pdf(file_path)

        self.click_ok_btn()

    # ========================================================
    # NAVIGATE TO FULL QUOTE
    # ========================================================

    def navigate_to_full_quote(self):
        self.navigate_to(self.quote_url)

    def cancel_process(self):
        self.cancel_quote()

    # ========================================================
    # VERIFY FULL QUOTE PAGE
    # ========================================================

    def is_full_quote_page_open(self):
        return self.page.url == self.quote_url
