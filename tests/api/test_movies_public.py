import math

import allure
import pytest

from models.movies import MoviesPage

pytestmark = [
    pytest.mark.api,
    pytest.mark.public,
    allure.epic("CineScope API"),
    allure.feature("Публичный Movies API"),
]


@pytest.mark.smoke
@pytest.mark.parametrize(
    "page_size", [1, 3, 20], ids=["min", "regular", "max"]
)
@allure.title("Первая страница фильмов с размером {page_size}")
def test_get_movies(api_manager, page_size):
    response = api_manager.movies_api.get_movies(
        {"page": 1, "pageSize": page_size}
    )
    with allure.step("Проверить схему списка и пагинацию"):
        page = MoviesPage.model_validate_json(response.content)
        assert page.page == 1
        assert page.page_size == page_size
        assert len(page.movies) == min(page.count, page.page_size)
        assert page.page_count == math.ceil(page.count / page.page_size)


@pytest.mark.parametrize(
    "params",
    [
        {"page": "abc"},
        {"page": 0},
        {"pageSize": 0},
        {"pageSize": 21},
        {"minPrice": "abc"},
        {"maxPrice": "abc"},
        {"locations": "INVALID"},
        {"createdAt": "INVALID"},
    ],
    ids=[
        "page-text",
        "page-zero",
        "size-zero",
        "size-too-large",
        "min-text",
        "max-text",
        "location",
        "sort",
    ],
)
@allure.title("Список фильмов отклоняет некорректный параметр: {param_id}")
def test_invalid_list_parameters(api_manager, params):
    api_manager.movies_api.get_movies(params, expected_status=400)


@allure.title("Создание фильма требует авторизации")
def test_create_requires_authentication(api_manager, movie_data):
    api_manager.movies_api.create_movie(movie_data, expected_status=401)


@allure.title("Фильтр по цене отклоняет равные границы")
def test_equal_price_bounds_rejected(api_manager):
    body = api_manager.movies_api.get_movies(
        {"minPrice": 500, "maxPrice": 500}, expected_status=400
    ).json()
    assert body["statusCode"] == 400
    assert body["message"] == "minPrice must be less than maxPrice"
