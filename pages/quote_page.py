from playwright.sync_api import Page

from pages.base_page import BasePage


class QuotePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        # Locators
        self._quote_btn = self.page.get_by_role("button", name="+ Quote")

        self._quote_dialog = self.page.locator(".pagemodal-content")

        self._first_combobox = self._quote_dialog.locator("select[formcontrolname='LOB']")

        self._second_combobox = self._quote_dialog.locator("select[formcontrolname='State']")

        self._no_text_option = self.page.get_by_text("No", exact=True)

        self._no_radio_btn = self.page.get_by_role("radio", name="No")

        self._ok_btn = self.page.get_by_role("button", name="OK", exact=True)

        # self._full_quote_url = f"({Config.AQ_BASE_URL.rstrip('/')}/#/agenciiq/workbook/fullquote)"
        self._full_quote_url = "https://aqnext.azurewebsites.net/#/agenciiq/workbook/fullquote"

        # cancel button for confirming the flow
        self._cancel_btn = self._cancel_btn = self.page.locator(".linkButtons button.special-bg").filter(
            has_text="Cancel"
        )

    # ========================================================
    # CREATE QUOTE
    # ========================================================

    def click_quote_btn(self):
        self._quote_btn.click()

    def combobox_lob(self, value_1):
        self._first_combobox.select_option(value_1)

    def combobox_ps(self, value_2):
        self._second_combobox.select_option(value_2)

    def click_no_text(self):
        self._no_text_option.click()

    def click_ok_btn(self):
        self._ok_btn.click()

    def click_cncl_btn(self):
        self._cancel_btn.wait_for(state="visible", timeout=60000)

        self._cancel_btn.click(timeout=60000)

    @property
    def quote_url(self):
        return self._full_quote_url

    def create_quote(self, value_1: str, value_2: str):

        self.click_quote_btn()

        self.combobox_lob(value_1)

        self.combobox_ps(value_2)

        self.click_no_text()

        self.click_ok_btn()

    # ========================================================
    # NAVIGATE TO FULL QUOTE
    # ========================================================

    def navigate_to_full_quote(self):

        self.navigate_to(self.quote_url)

    def cancel_process(self):
        self.page.wait_for_load_state("domcontentloaded")
        self._cancel_btn.wait_for(state="visible", timeout=60000)
        self.click_cncl_btn()

    # ========================================================
    # VERIFY FULL QUOTE PAGE
    # ========================================================

    def is_full_quote_page_open(self):

        return self.page.url == self.quote_url
