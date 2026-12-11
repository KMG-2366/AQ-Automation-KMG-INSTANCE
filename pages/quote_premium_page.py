import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class QuotePremiumPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._progress_bar = self.page.locator("#aqProgressBar")
        self._quote_premium_tab = self.page.locator("#Sidebar").get_by_text("Quote Premium", exact=True)
        self._quote_premium_item = self._quote_premium_tab.locator("xpath=ancestor::li[1]")
        self._quote_premium_heading = self.page.locator(
            "h4.fb-section_heading", has_text=re.compile(r"^\s*Quote Premium\s*$")
        )
        toolbar = self.page.locator("div.linkButtons")
        self._get_premium_btn = toolbar.get_by_role("button", name="Get Premium", exact=True)
        self._cancel_btn = toolbar.get_by_role("button", name="Cancel", exact=True)

    def open_quote_premium(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)
        expect(self._quote_premium_tab).to_be_visible(timeout=30000)
        expect(self._quote_premium_item).not_to_have_class(re.compile(r"\bstep-disabled\b"), timeout=60000)
        self._quote_premium_tab.click()
        expect(self._quote_premium_item).to_have_class(re.compile(r"\bactive\b"), timeout=60000)
        expect(self._quote_premium_heading).to_be_visible(timeout=60000)
        expect(self._loader).to_be_hidden(timeout=60000)

    def get_premium(self) -> None:
        expect(self._get_premium_btn).to_be_enabled(timeout=60000)
        self._get_premium_btn.click()
        expect(self._progress_bar).to_be_visible(timeout=60000)
        expect(self._progress_bar).to_be_hidden(timeout=300000)
        expect(self._loader).to_be_hidden(timeout=60000)

    def cancel_quote_premium(self) -> None:
        expect(self._cancel_btn).to_be_visible(timeout=60000)
        expect(self._cancel_btn).to_be_enabled(timeout=60000)
        self._cancel_btn.click()
