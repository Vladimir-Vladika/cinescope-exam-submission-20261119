import allure
from playwright.sync_api import Page

from pages.actions import PageActions


class BasePage(PageActions):
    def __init__(self, page: Page, base_url: str):
        super().__init__(page)
        self.base_url = base_url.rstrip("/")

    def open_path(self, path: str):
        with allure.step(f"Открыть страницу {path}"):
            self.page.goto(
                f"{self.base_url}{path}", wait_until="domcontentloaded"
            )
