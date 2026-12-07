import inspect
import re
from datetime import date, datetime

from playwright.sync_api import Locator, Page, expect

from utilities.logger import log_page_action


class BasePage:
    def __init_subclass__(cls, **kwargs):

        super().__init_subclass__(**kwargs)

        # Automatically log public methods of every POM
        for name, method in list(cls.__dict__.items()):
            if (
                inspect.isfunction(method)
                and not name.startswith("_")
                and not getattr(method, "_aq_auto_logged", False)
            ):
                setattr(cls, name, log_page_action(method))

    def __init__(self, page: Page):

        self.page = page

    def navigate_to(self, url: str = "/"):

        self.page.goto(url)

    def get_title(self):

        return self.page.title()

    def get_current_url(self):

        return self.page.url

    def wait_for_page_load(self):

        self.page.wait_for_load_state("domcontentloaded")

    @staticmethod
    def _parse_date(value: date | datetime | str) -> date:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        try:
            return datetime.strptime(str(value).strip(), "%m/%d/%Y").date()
        except ValueError as exc:
            raise ValueError("Date must be an Excel date or text in MM/DD/YYYY format.") from exc

    @classmethod
    def _date_pattern(cls, value: date | datetime | str):
        parsed = cls._parse_date(value)
        return re.compile(rf"^0?{parsed.month}/0?{parsed.day}/{parsed.year}$")

    def select_date(self, date_input: Locator, calendar_icon: Locator, date_value: date | datetime | str):
        parsed = self._parse_date(date_value)
        expected_date = self._date_pattern(parsed)
        if expected_date.fullmatch(date_input.input_value()):
            return

        expect(date_input).to_be_visible()
        expect(calendar_icon).to_be_visible()
        calendar_icon.click()

        date_picker = self.page.locator("ngb-datepicker.dropdown-menu.show")
        expect(date_picker).to_be_visible()
        navigation = date_picker.locator("ngb-datepicker-navigation")
        year_select = navigation.locator('select[aria-label="Select year"]')
        month_select = navigation.locator('select[aria-label="Select month"]')

        year_label = str(parsed.year)
        month_label = parsed.strftime("%b")
        expect(year_select.locator("option", has_text=re.compile(rf"^{re.escape(year_label)}$"))).to_have_count(1)
        year_select.select_option(label=year_label)
        expect(month_select.locator("option", has_text=re.compile(rf"^{re.escape(month_label)}$"))).to_have_count(1)
        month_select.select_option(label=month_label)

        day_name = f"{parsed.strftime('%A, %B')} {parsed.day}, {parsed.year}"
        day = date_picker.locator(".ngb-dp-content ngb-datepicker-month[role='grid']").get_by_role(
            "gridcell", name=day_name, exact=True
        )
        expect(day).to_be_visible()
        day.click()
        expect(date_input).to_have_value(expected_date)

    @log_page_action
    def cancel_quote(self) -> None:
        """Click the common top-bar Cancel button to discard the active workbook quote."""

        loader = self.page.locator("app-loader .loader")
        cancel_btn = self.page.locator(".linkButtons button.special-bg").filter(has_text="Cancel")
        expect(loader).to_be_hidden(timeout=60000)
        expect(cancel_btn).to_be_visible(timeout=60000)
        cancel_btn.click(timeout=60000)
        expect(loader).to_be_hidden(timeout=60000)
        expect(self.page.get_by_role("button", name="+ Quote")).to_be_visible(timeout=60000)
