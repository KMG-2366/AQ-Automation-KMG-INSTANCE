import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class PropertyInsightPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        # Locators
        self._property_insight_btn = self.page.locator("//span[normalize-space()='Property Insights']")

        self._property_insight_dropdown = self.page.locator("#PageScrollContent-2 select")

    def click_property_insight_btn(self):
        expect(self._property_insight_btn).to_be_visible(timeout=15000)
        self._property_insight_btn.click()

    def select_property_insight_dropdown(self, value: str):

        dropdown = self._property_insight_dropdown

        matching_option = dropdown.locator(
            "option", has_text=re.compile(f"^{re.escape(value.strip())}$", re.IGNORECASE)
        ).first

        expect(matching_option).to_have_count(1)

        option_value = matching_option.get_attribute("value")

        if option_value is not None:
            dropdown.select_option(value=option_value)
        else:
            dropdown.select_option(label=matching_option.inner_text().strip())

    def fill_property_insight_dropdown(self, value: str = "Select"):
        self.select_property_insight_dropdown(value)
