from uuid import uuid4

import pytest
import requests

from clients.api_manager import ApiManager
from pages.login_page import LoginPage
from pages.movie_page import MoviePage


@pytest.fixture
def reviewer_credentials(settings):
    if settings.ui_email or settings.ui_password:
        email, password = settings.ui_email, settings.ui_password
    else:
        email, password = settings.admin_email, settings.admin_password
    if not (email and password):
        pytest.fail("Set both UI_EMAIL and UI_PASSWORD in .env", pytrace=False)
    return email, password


@pytest.fixture(scope="session")
def base_url(settings):
    return settings.ui_url


@pytest.fixture
def login_page(page, base_url):
    login = LoginPage(page, base_url)
    login.open()
    return login


@pytest.fixture
def review_movie(login_page, reviewer_credentials, created_movie, settings):
    login_page.sign_in(*reviewer_credentials)
    movie = MoviePage(login_page.page, login_page.base_url)
    movie_id = created_movie["id"]
    movie.open(movie_id)

    with requests.Session() as session:
        manager = ApiManager(session, settings)
        auth = manager.auth_api.login(*reviewer_credentials).json()
        session.headers["Authorization"] = f"Bearer {auth['accessToken']}"
        yield movie, created_movie["data"]["name"]
        response = manager.movies_api.delete_own_review(
            movie_id, expected_status=None
        )
        assert response.status_code in (200, 404), (
            f"Could not delete review of movie {movie_id}: HTTP "
            f"{response.status_code}"
        )


@pytest.fixture
def review_text():
    return f"Учебный отзыв AQA {uuid4().hex}"
