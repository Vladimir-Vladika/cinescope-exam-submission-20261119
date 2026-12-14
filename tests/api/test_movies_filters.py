import allure
import pytest

from models.movies import MoviesPage

pytestmark = [
    pytest.mark.api,
    pytest.mark.admin,
    allure.epic("CineScope API"),
    allure.feature("Фильтрация фильмов"),
]


@allure.title("Фильтр включает обе границы диапазона цен")
def test_filter_by_price(api_manager, generator, genre_id, tracked_create):
    lower, upper = 350, 650
    prices = sorted({lower - 1, lower, (lower + upper) // 2, upper, upper + 1})
    owned = {}
    for price in prices:
        movie = tracked_create(
            generator.movie(genre_id, price=price, location="MSK")
        ).json()
        owned[movie["id"]] = price

    params = {
        "minPrice": lower,
        "maxPrice": upper,
        "genreId": genre_id,
        "locations": ["MSK"],
        "published": "true",
        "pageSize": 20,
        "createdAt": "desc",
    }
    seen = set()
    page = 1
    while True:
        response = api_manager.movies_api.get_movies({**params, "page": page})
        with allure.step(f"Проверить схему и фильтры страницы {page}"):
            body = MoviesPage.model_validate_json(response.content)
            assert body.page == page
            assert body.page_size == params["pageSize"]
            for movie in body.movies:
                assert lower <= movie.price <= upper
                assert movie.location == "MSK"
                assert movie.published is True
                assert movie.genre_id == genre_id
                if movie.id in owned:
                    assert movie.rating == 0
                seen.add(movie.id)
        if page >= body.page_count:
            break
        page += 1
        assert page <= 1000, "Unexpectedly large dataset; stop pagination"

    expected = {
        movie_id
        for movie_id, price in owned.items()
        if lower <= price <= upper
    }
    excluded = set(owned) - expected
    assert expected <= seen, (
        f"Filter omitted matching owned movies: {expected - seen}"
    )
    assert not excluded & seen, "Filter included out-of-range owned movies"
