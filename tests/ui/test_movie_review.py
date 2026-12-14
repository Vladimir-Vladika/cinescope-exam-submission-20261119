import allure
import pytest
from playwright.sync_api import expect


@pytest.mark.ui
@pytest.mark.admin
@allure.epic("CineScope UI")
@allure.feature("Отзывы о фильмах")
@allure.title("Пользователь публикует отзыв и видит его после перезагрузки")
def test_publish_movie_review(review_movie, review_text):
    movie, movie_name = review_movie
    rating = 4

    with allure.step("Убедиться, что открыта карточка созданного фильма"):
        expect(movie.title(movie_name)).to_be_visible()

    movie.publish_review(review_text, rating)

    with allure.step("Проверить текст и оценку опубликованного отзыва"):
        expect(movie.review_text(review_text)).to_be_visible()
        expect(movie.review_rating(review_text)).to_contain_text(f"{rating}/5")

    movie.reload()
    with allure.step("Убедиться, что отзыв и оценка сохранились"):
        expect(movie.review_text(review_text)).to_be_visible()
        expect(movie.review_rating(review_text)).to_contain_text(f"{rating}/5")
