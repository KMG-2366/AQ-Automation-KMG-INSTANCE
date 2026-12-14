import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class UnderwritingNotesPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._notes_tab = self.page.locator("#Sidebar").get_by_text("Underwriting Notes", exact=True)
        heading = self.page.locator("h4.fb-section_heading", has_text=re.compile(r"^\s*Underwriting Notes\s*$"))
        self._section = self.page.locator("[id^='PageScrollContent-']").filter(has=heading)
        self._heading = self._section.locator("h4.fb-section_heading")

    def open_underwriting_notes(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        self.page.wait_for_function(
            "() => { const apps = window.getAllAngularTestabilities?.(); "
            "return apps?.length > 0 && apps.every(app => app.isStable()); }",
            timeout=60000,
        )
        expect(self._notes_tab).to_be_visible(timeout=30000)
        expect(self._notes_tab.locator("xpath=..")).not_to_have_class(re.compile(r"\bstep-disabled\b"))
        self._notes_tab.click()
        self.page.wait_for_timeout(1000)

    def is_underwriting_notes_open(self):
        expect(self._loader).to_be_hidden(timeout=60000)
        expect(self._notes_tab.locator("xpath=ancestor::li[1]")).to_have_class(re.compile(r"\bactive\b"))
        expect(self._section).to_have_count(1)
        expect(self._heading).to_be_visible(timeout=30000)
        return True
