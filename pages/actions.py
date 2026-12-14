import allure
from playwright.sync_api import Page


class PageActions:
    def __init__(self, page: Page):
        self.page = page

    def by_qa_id(self, qa_id: str):
        return self.page.locator(f'[data-qa-id="{qa_id}"]')

    def fill(self, qa_id: str, value: str):
        # Record the field name only, including when filling a password.
        with allure.step(f"Заполнить поле {qa_id}"):
            self.by_qa_id(qa_id).fill(value)

    def click(self, qa_id: str):
        with allure.step(f"Нажать {qa_id}"):
            self.by_qa_id(qa_id).click()
