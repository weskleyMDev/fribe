from fastapi import status
from httpx2 import AsyncClient
import pytest

from fribe_api.v1.database.settings import settings


@pytest.mark.asyncio
async def test_login_creates_session_cookie(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert "csrf_token" in data
    assert data["csrf_token"]

    assert "access_token" not in data
    assert settings.SESSION_COOKIE_ID.get_secret_value() not in data

    cookie = response.cookies.get(
        settings.SESSION_COOKIE_ID.get_secret_value()
    )

    assert cookie is not None

    cookie_header = response.headers.get("set-cookie", "").lower()

    assert "httponly" in cookie_header
    assert f"samesite={settings.SESSION_COOKIE_SAMESITE}" in cookie_header

    assert f"max-age={settings.SESSION_EXPIRE_MINUTES * 60}" in cookie_header


@pytest.mark.asyncio
async def test_login_does_not_expose_session_id(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    cookie_session_id = response.cookies.get(
        settings.SESSION_COOKIE_ID.get_secret_value()
    )

    assert cookie_session_id is not None

    assert cookie_session_id not in str(data)

    assert "session_id" not in data
    assert "session_ref" not in data
    assert "access_token" not in data


@pytest.mark.asyncio
async def test_authenticated_request_with_session_cookie(
    authenticated_test_client: AsyncClient,
):
    response = await authenticated_test_client.get(
        "/api/v1/users/me"
    )

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_authenticated_request_without_cookie(
    test_client: AsyncClient,
):
    response = await test_client.get("/api/v1/users/me")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_authenticated_request_without_csrf_token(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.pop("X-CSRF-Token")

    response = await authenticated_test_client.post(
        "/api/v1/auth/logout"
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Invalid CSRF Token"


@pytest.mark.asyncio
async def test_authenticated_request_with_invalid_csrf_token(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.update({
        "X-CSRF-Token": "invalid-csrf-token",
    })

    response = await authenticated_test_client.post(
        "/api/v1/auth/logout"
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Invalid CSRF Token"


@pytest.mark.asyncio
async def test_authenticated_request_with_invalid_origin(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.update({
        "Origin": "https://malicious.example",
    })

    response = await authenticated_test_client.post(
        "/api/v1/auth/logout"
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Invalid request origin"
