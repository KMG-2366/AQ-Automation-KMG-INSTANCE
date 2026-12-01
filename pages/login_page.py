import re

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        # ====================================================
        # LOCATORS
        # ====================================================
        self._microsoft_login_btn = self.page.get_by_role("button", name=re.compile(r"login with microsoft", re.I))
        self._email_input = self.page.get_by_role("textbox", name=re.compile(r"enter your email", re.I))
        self._next_btn = self.page.get_by_role("button", name="Next")
        self._password_input = self.page.locator("#i0118")
        self._signin_btn = self.page.get_by_role("button", name="Sign in")
        self._stay_signed_in_yes_btn = self.page.get_by_role("button", name="Yes")

    # ========================================================
    # NAVIGATION
    # ========================================================
    def open_login_page(self) -> None:
        self.navigate_to("/")

    # ========================================================
    # LOGIN ACTIONS
    # ========================================================
    def click_ms_login_btn(self) -> None:
        self._microsoft_login_btn.click()

    def input_email(self, email: str) -> None:
        self._email_input.fill(email)

    def click_next_btn(self) -> None:
        self._next_btn.click()

    def input_password(self, password: str) -> None:
        self._password_input.wait_for(state="visible")
        self._password_input.fill(password)

    def click_signin_btn(self) -> None:
        self._signin_btn.click()

    def click_stay_signin_btn(self, timeout: float = 5000) -> None:
        try:
            self._stay_signed_in_yes_btn.wait_for(state="visible", timeout=timeout)
            self._stay_signed_in_yes_btn.click()
        except PlaywrightTimeoutError:
            # Prompt does not always appear
            pass

    @property
    def ms_login_btn(self):
        return self._microsoft_login_btn

    def login_with_microsoft(self, email: str, password: str) -> None:
        self.click_ms_login_btn()
        self.input_email(email)
        self.click_next_btn()
        self.input_password(password)
        self.click_signin_btn()
        self.click_stay_signin_btn()
