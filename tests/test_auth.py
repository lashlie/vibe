import pytest

from app.security import get_current_user
from conftest import (
    auth_headers,
    get_admin_token,
    override_get_current_user,
)
from main import app


@pytest.fixture(autouse=True)
def enable_real_auth():

    app.dependency_overrides.pop(
        get_current_user,
        None,
    )

    try:
        yield

    finally:
        app.dependency_overrides[get_current_user] = (
            override_get_current_user
        )


def test_login_success(client):
    token = get_admin_token(client)

    assert token is not None
    assert isinstance(token, str)


def test_login_invalid_credentials(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


def test_authorized_access(client):
    response = client.get(
        "/books/",
        headers=auth_headers(client),
    )

    assert response.status_code == 200


def test_unauthorized_access(client):
    response = client.get("/books/")

    assert response.status_code == 401


def test_error_response_format(client):
    response = client.get(
        "/books/9999",
        headers=auth_headers(client),
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Book not found"
    }


def test_successful_login_logging(client, caplog):
    get_admin_token(client)

    assert "Successful login" in caplog.text