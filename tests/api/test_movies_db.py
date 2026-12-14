import allure
import psycopg
import pytest
from psycopg.rows import dict_row

pytestmark = [
    pytest.mark.api,
    pytest.mark.admin,
    pytest.mark.db,
    allure.epic("CineScope API"),
    allure.feature("Хранение фильмов в PostgreSQL"),
]


@pytest.fixture
def movies_db(settings):
    if not settings.db_dsn:
        pytest.fail("Set CINESCOPE_DB_DSN in .env", pytrace=False)
    try:
        connection = psycopg.connect(
            settings.db_dsn,
            connect_timeout=10,
            autocommit=True,
            row_factory=dict_row,
            options=(
                "-c default_transaction_read_only=on -c statement_timeout=5000"
            ),
        )
    except psycopg.Error:
        pytest.fail(
            "Could not connect to CineScope PostgreSQL. "
            "Check CINESCOPE_DB_DSN and network access.",
            pytrace=False,
        )
    with connection:
        yield connection


@allure.title("Фильм, созданный через POST /movies, сохранён в PostgreSQL")
def test_create_movie_persists_in_db(movies_db, tracked_create, movie_data):
    with allure.step("Создать уникальный фильм через API"):
        movie_id = tracked_create(movie_data).json()["id"]

    with allure.step("Найти строку по ID и сверить сохранённые поля"):
        saved = movies_db.execute(
            """
            SELECT id, name, description, price, location, published, rating,
                   image_url AS "imageUrl", genre_id AS "genreId"
            FROM public.movies
            WHERE id = %s
            """,
            (movie_id,),
        ).fetchone()

        assert saved is not None, (
            f"Movie {movie_id} is missing from public.movies"
        )
        assert saved == {"id": movie_id, "rating": 0, **movie_data}
