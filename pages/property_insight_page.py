import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class PropertyInsightPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        # Locators
        self._property_insight_btn = self.page.locator("//span[normalize-space()='Property Insights']")

    def click_property_insight_btn(self):
        expect(self._property_insight_btn).to_be_visible(timeout=15000)
        self._property_insight_btn.click()

    def select_property_insight_dropdown(self, value: str):
        option_pattern = re.compile(f"^{re.escape(value.strip())}$", re.IGNORECASE)
        matching_options = self.page.locator("select:visible option").filter(has_text=option_pattern)
        expect(matching_options).to_have_count(1, timeout=15000)
        matching_option = matching_options.first
        dropdown = matching_option.locator("xpath=..")
        expect(dropdown).to_be_visible(timeout=15000)

        option_value = matching_option.get_attribute("value")

        if option_value is not None:
            dropdown.select_option(value=option_value)
        else:
            dropdown.select_option(label=matching_option.inner_text().strip())

    def fill_property_insight_dropdown(self, value: str = "Select"):
        self.select_property_insight_dropdown(value)
