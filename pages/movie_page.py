import allure

from pages.base_page import BasePage


class MoviePage(BasePage):
    def open(self, movie_id: int):
        self.open_path(f"/movies/{movie_id}")

    def title(self, name: str):
        return self.page.get_by_role("main").get_by_role(
            "heading", name=name, exact=True
        )

    def publish_review(self, text: str, rating: int):
        with allure.step(f"Опубликовать отзыв с оценкой {rating}/5"):
            self.fill("movie_review_input", text)
            self.click("movie_rating_select")
            self.page.get_by_role(
                "option", name=str(rating), exact=True
            ).click()
            self.click("movie_review_submit_button")

    def review_text(self, text: str):
        return self.page.get_by_role("main").get_by_text(text, exact=True)

    def review_rating(self, text: str):
        return (
            self.review_text(text)
            .locator("..")
            .get_by_role("heading", level=3)
        )

    def reload(self):
        with allure.step("Перезагрузить карточку фильма"):
            self.page.reload(wait_until="domcontentloaded")
