import pytest
from fastapi import status
from httpx2 import AsyncClient

from fribe_api.v1.database.settings import settings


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
async def test_logout_revokes_session(
    authenticated_test_client: AsyncClient,
):
    session_cookie = settings.SESSION_COOKIE_ID.get_secret_value()

    assert authenticated_test_client.cookies.get(session_cookie)

    response = await authenticated_test_client.post(
        "/api/v1/auth/logout"
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT

    assert authenticated_test_client.cookies.get(session_cookie) is None

    user_response = await authenticated_test_client.get(
        "/api/v1/users/me"
    )

    assert user_response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_logout_without_session_cookie(
    test_client: AsyncClient,
):
    response = await test_client.post(
        "/api/v1/auth/logout",
        headers={
            "Origin": settings.FRONTEND_ORIGIN,
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


