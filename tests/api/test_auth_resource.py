"""
Tests for AuthResource (/login and /register).

| ``Path``: tests/api/test_auth_resource.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp
from urllib.parse import parse_qs

import httpx
import pytest
from pydantic import ValidationError

from squadron_ui.api import ApiGetPaths, LoginResponse, RegisterResponse
from squadron_ui.api import SquadronApiHttpStatusError
from squadron_ui.api import SquadronApiInvalidCredentialsError
from squadron_ui.api import SquadronApiUnhashablePasswordError
from squadron_ui.api import SquadronApiUserAlreadyRegisteredError
lazy from tests.api.conftest import ClientFactory


@pytest.mark.asyncio
async def test_login_success_and_sets_bearer_token(
    make_client: ClientFactory,
    login_payload: dict[str, str],
) -> None:
    """Verify POST /login returns LoginResponse and stores the bearer token."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        if request.url.path == "/login":
            return httpx.Response(200, json=login_payload)
        return httpx.Response(200, json={})

    client = make_client(handler)
    result: LoginResponse = await client.auth.login("pilot_one", "s3cr3t!")

    assert isinstance(result, LoginResponse)
    assert result.access_token == login_payload["access_token"]
    assert result.token_type == login_payload["token_type"]

    assert captured[0].method == "POST"
    assert captured[0].url.path == "/login"
    assert "application/x-www-form-urlencoded" in captured[0].headers["content-type"]
    assert parse_qs(captured[0].content.decode("utf-8")) == {
        "username": ["pilot_one"],
        "password": ["s3cr3t!"],
    }

    # Verify subsequent requests automatically include the Bearer token
    await client.get(ApiGetPaths.USER_ME)
    assert (
        captured[1].headers.get("authorization")
        == f"Bearer {login_payload['access_token']}"
    )


@pytest.mark.asyncio
async def test_login_401_raises_invalid_credentials_and_does_not_set_token(
    make_client: ClientFactory,
) -> None:
    """Ensure 401 on POST /login raises invalid credentials without setting a token."""
    seen_headers: list[str | None] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_headers.append(request.headers.get("authorization"))
        if request.url.path == "/login":
            return httpx.Response(401)
        return httpx.Response(200, json={})

    client = make_client(handler)

    with pytest.raises(SquadronApiInvalidCredentialsError):
        await client.auth.login("pilot_one", "wrong-password")

    await client.get(ApiGetPaths.USER_ME)
    assert seen_headers == [None, None]


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [400, 404, 422, 500])
async def test_login_unexpected_status_raises_http_status_error(
    make_client: ClientFactory,
    status_code: int,
) -> None:
    """Ensure unexpected statuses on POST /login raise SquadronApiHttpStatusError."""
    client = make_client(lambda _: httpx.Response(status_code))

    with pytest.raises(SquadronApiHttpStatusError) as exc_info:
        await client.auth.login("pilot_one", "secret")

    assert exc_info.value.status_code == status_code


@pytest.mark.asyncio
async def test_login_invalid_response_schema_raises_validation_error(
    make_client: ClientFactory,
) -> None:
    """Ensure invalid login response schema fails validation without setting token."""
    seen_headers: list[str | None] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_headers.append(request.headers.get("authorization"))
        if request.url.path == "/login":
            return httpx.Response(200, json={"wrong_field": "abc"})
        return httpx.Response(200, json={})

    client = make_client(handler)

    with pytest.raises(ValidationError):
        await client.auth.login("pilot_one", "secret")

    # Token must not have been set on validation failure
    await client.get(ApiGetPaths.USER_ME)
    assert seen_headers == [None, None]


@pytest.mark.asyncio
async def test_register_success_does_not_set_token(
    make_client: ClientFactory,
    register_payload: dict[str, tp.Any],
) -> None:
    """Verify POST /register returns RegisterResponse without setting a token."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        if request.url.path == "/register":
            return httpx.Response(200, json=register_payload)
        return httpx.Response(200, json={})

    client = make_client(handler)
    result: RegisterResponse = await client.auth.register("pilot_one", "new-pass")

    assert isinstance(result, RegisterResponse)
    assert result.success is True
    assert result.user.id == 1
    assert result.user.username == "pilot_one"

    assert captured[0].method == "POST"
    assert captured[0].url.path == "/register"
    assert parse_qs(captured[0].content.decode("utf-8")) == {
        "username": ["pilot_one"],
        "password": ["new-pass"],
    }

    await client.get(ApiGetPaths.USER_ME)
    assert captured[1].headers.get("authorization") is None


@pytest.mark.asyncio
async def test_register_400_raises_unhashable_password(
    make_client: ClientFactory,
) -> None:
    """Ensure 400 on POST /register raises SquadronApiUnhashablePasswordError."""
    client = make_client(lambda _: httpx.Response(400))

    with pytest.raises(SquadronApiUnhashablePasswordError):
        await client.auth.register("pilot_one", "x" * 1000)


@pytest.mark.asyncio
async def test_register_409_raises_user_already_registered(
    make_client: ClientFactory,
) -> None:
    """Ensure 409 on POST /register raises SquadronApiUserAlreadyRegisteredError."""
    client = make_client(lambda _: httpx.Response(409))

    with pytest.raises(SquadronApiUserAlreadyRegisteredError):
        await client.auth.register("pilot_one", "valid-password")


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [401, 404, 500])
async def test_register_unexpected_status_raises_http_status_error(
    make_client: ClientFactory,
    status_code: int,
) -> None:
    """Ensure unexpected statuses on POST /register raise SquadronApiHttpStatusError."""
    client = make_client(lambda _: httpx.Response(status_code))

    with pytest.raises(SquadronApiHttpStatusError) as exc_info:
        await client.auth.register("pilot_one", "valid-password")

    assert exc_info.value.status_code == status_code


@pytest.mark.asyncio
async def test_register_invalid_payload_raises_validation_error(
    make_client: ClientFactory,
) -> None:
    """Ensure invalid POST /register response payloads raise ValidationError."""
    client = make_client(lambda _: httpx.Response(200, json={"success": True}))

    with pytest.raises(ValidationError):
        await client.auth.register("pilot_one", "valid-password")
