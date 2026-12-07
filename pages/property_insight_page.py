import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class PropertyInsightPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self._loader = self.page.locator("app-loader .loader")
        self._property_insight_btn = self.page.locator("#Sidebar").get_by_text("Property Insights", exact=True)
        self._property_insight_section = self.page.locator("#PageScrollContent-2")
        self._property_insight_heading = self._property_insight_section.get_by_role(
            "heading", name="Property Insights", exact=True
        )
        self._location_dropdown = (
            self._property_insight_section.locator("div.form-group")
            .filter(has=self.page.locator("label", has_text=re.compile(r"^\s*Location\s*\*?\s*$", re.I)))
            .locator("select")
        )

    def _wait_for_loading(self) -> None:
        expect(self._loader).to_be_hidden(timeout=60000)

    def _find_matching_option_label(self, value: str) -> str:
        target = value.strip()
        options = [opt.strip() for opt in self._location_dropdown.locator("option").all_inner_texts()]
        exact_pattern = re.compile(rf"^{re.escape(target)}$", re.IGNORECASE)
        prefix_pattern = re.compile(rf"^{re.escape(target)}(?:,|\s|$)", re.IGNORECASE)

        for pattern in (exact_pattern, prefix_pattern):
            matches = [opt for opt in options if pattern.match(opt)]
            if matches:
                return matches[0]

        raise ValueError(f"Property Insight location {target!r} not found. Available options: {options}")

    def click_property_insight_btn(self) -> None:
        self._wait_for_loading()
        expect(self._property_insight_btn).to_be_visible(timeout=30000)
        self._property_insight_btn.click()
        self._wait_for_loading()
        expect(self._property_insight_heading).to_be_visible(timeout=30000)
        expect(self._location_dropdown).to_be_visible(timeout=30000)

    def select_property_insight_dropdown(self, value: str) -> None:
        expect(self._location_dropdown).to_be_visible(timeout=15000)
        expect(self._location_dropdown).to_be_enabled(timeout=15000)
        matched_label = self._find_matching_option_label(value)
        self._location_dropdown.select_option(label=matched_label)
        self._wait_for_loading()

    def fill_property_insight_dropdown(self, value: str = "Select") -> None:
        self.select_property_insight_dropdown(value)

    def matches_property_insight_dropdown(self, value: str) -> bool:
        expect(self._location_dropdown).to_be_visible(timeout=15000)
        selected_text = self._location_dropdown.locator("option:checked").inner_text().strip()
        target = value.strip()
        return bool(re.match(rf"^{re.escape(target)}(?:,|\s|$)", selected_text, re.IGNORECASE))
