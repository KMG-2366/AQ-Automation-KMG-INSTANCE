import inspect

from playwright.sync_api import Page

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
