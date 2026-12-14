from datetime import datetime

import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.admin,
    allure.epic("CineScope API"),
    allure.feature("Создание, чтение, изменение и удаление фильмов"),
]


def assert_movie_matches(actual, expected, *, genre, created_at=None):
    for field, value in expected.items():
        assert actual[field] == value, (
            f"{field}: expected {value!r}, got {actual[field]!r}"
        )
    assert actual["genreId"] == genre["id"]
    assert actual["genre"]["name"] == genre["name"]
    actual_created_at = datetime.fromisoformat(actual["createdAt"])
    assert actual_created_at.utcoffset() is not None
    if created_at is not None:
        assert actual_created_at == datetime.fromisoformat(created_at)
    rating = actual["rating"]
    assert type(rating) in (int, float) and rating == 0, (
        "A newly created movie without reviews must have rating 0"
    )


@pytest.mark.smoke
@allure.title("Создание фильма и чтение его по ID")
def test_create_movie(tracked_create, movie_data, api_manager, genre):
    created = tracked_create(movie_data).json()
    assert isinstance(created["id"], int)
    assert_movie_matches(created, movie_data, genre=genre)
    saved = api_manager.movies_api.get_movie(created["id"]).json()
    assert saved["id"] == created["id"]
    assert_movie_matches(
        saved, movie_data, genre=genre, created_at=created["createdAt"]
    )


@allure.title("Чтение фильма возвращает его данные и список отзывов")
def test_get_movie(created_movie, api_manager, genre):
    body = api_manager.movies_api.get_movie(created_movie["id"]).json()
    assert body["id"] == created_movie["id"]
    assert_movie_matches(
        body,
        created_movie["data"],
        genre=genre,
        created_at=created_movie["response"]["createdAt"],
    )
    assert isinstance(body["reviews"], list)


@pytest.mark.parametrize(
    "field",
    ["name", "price", "description", "location", "published", "genreId"],
)
@allure.title("Создание фильма без обязательного поля {field}")
def test_create_missing_required_field(tracked_create, movie_data, field):
    movie_data.pop(field)
    tracked_create(movie_data, expected_status=400)


@pytest.mark.parametrize(
    "field,value",
    [
        ("price", "not-a-number"),
        ("location", "INVALID"),
        ("published", "not-a-boolean"),
    ],
)
@allure.title("Создание фильма с невалидным полем {field}")
def test_create_invalid_field(tracked_create, movie_data, field, value):
    movie_data[field] = value
    tracked_create(movie_data, expected_status=400)


@allure.title("Создание фильма с уже существующим названием")
def test_duplicate_name(tracked_create, created_movie):
    tracked_create(created_movie["data"], expected_status=409)


@pytest.mark.smoke
@allure.title("Частичное обновление цены и описания фильма")
def test_patch_movie(admin_api, api_manager, created_movie, genre):
    original = created_movie["data"]
    changes = {
        "price": original["price"] + 1,
        "description": original["description"] + " Updated.",
    }
    response = admin_api.movies_api.update_movie(
        created_movie["id"], changes
    ).json()
    assert response["id"] == created_movie["id"]
    assert_movie_matches(
        response,
        {**original, **changes},
        genre=genre,
        created_at=created_movie["response"]["createdAt"],
    )
    saved = api_manager.movies_api.get_movie(created_movie["id"]).json()
    assert_movie_matches(
        saved,
        {**original, **changes},
        genre=genre,
        created_at=created_movie["response"]["createdAt"],
    )


@allure.title("Невалидный PATCH не меняет сохранённый фильм")
def test_patch_invalid_data_does_not_change_movie(
    admin_api, api_manager, created_movie, genre
):
    admin_api.movies_api.update_movie(
        created_movie["id"], {"location": "INVALID"}, expected_status=400
    )
    saved = api_manager.movies_api.get_movie(created_movie["id"]).json()
    assert_movie_matches(
        saved,
        created_movie["data"],
        genre=genre,
        created_at=created_movie["response"]["createdAt"],
    )


@pytest.mark.smoke
@allure.title("Удалённый фильм недоступен для чтения")
def test_delete_movie(admin_api, api_manager, created_movie):
    body = admin_api.movies_api.delete_movie(created_movie["id"]).json()
    assert body["id"] == created_movie["id"]
    api_manager.movies_api.get_movie(created_movie["id"], expected_status=404)


@allure.title("PATCH удалённого фильма возвращает 404")
def test_patch_deleted_movie_returns_not_found(admin_api, deleted_movie_id):
    admin_api.movies_api.update_movie(
        deleted_movie_id, {"price": 500}, expected_status=404
    )


@allure.title("Повторный DELETE удалённого фильма возвращает 404")
def test_delete_deleted_movie_returns_not_found(admin_api, deleted_movie_id):
    admin_api.movies_api.delete_movie(deleted_movie_id, expected_status=404)


@pytest.mark.parametrize("operation", ["patch", "delete"])
@allure.title("Операция {operation} требует авторизации")
def test_mutation_requires_authentication(
    api_manager, created_movie, operation, genre
):
    movie_id = created_movie["id"]
    if operation == "patch":
        api_manager.movies_api.update_movie(
            movie_id, {"price": 500}, expected_status=401
        )
    else:
        api_manager.movies_api.delete_movie(movie_id, expected_status=401)
    saved = api_manager.movies_api.get_movie(movie_id).json()
    assert_movie_matches(
        saved,
        created_movie["data"],
        genre=genre,
        created_at=created_movie["response"]["createdAt"],
    )
