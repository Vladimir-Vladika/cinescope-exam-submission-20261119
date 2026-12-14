import allure

from pages.base_page import BasePage


class LoginPage(BasePage):
    def open(self):
        self.open_path("/login")

    def sign_in(self, email: str, password: str):
        with allure.step("Войти через форму CineScope"):
            self.fill("login_email_input", email)
            self.fill("login_password_input", password)
            self.click("login_submit_button")
            self.page.wait_for_url(f"{self.base_url}/")
