"""
Tests for UserResource (/user, /user/me, /user/all).

| ``Path``: tests/api/test_user_resource.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp

import httpx
import pytest
from pydantic import ValidationError

from squadron_ui.api import SquadronApiHttpStatusError, SquadronApiInvalidTokenError
from squadron_ui.api import SquadronApiUserNotFoundError, UserResponse

if tp.TYPE_CHECKING:
    from squadron_ui.api import ApiClient
    from tests.api.conftest import ClientFactory


async def _call_user_endpoint(
    client: ApiClient,
    method_name: str,
    username: str,
) -> UserResponse | list[UserResponse]:
    """Dispatch a UserResource method call by name."""
    if method_name == "user":
        return await client.user.user(username)
    if method_name == "user_me":
        return await client.user.user_me()
    return await client.user.user_all()


@pytest.mark.asyncio
async def test_user_by_username_success(
    make_client: ClientFactory,
    user_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /user sends username param and validates UserResponse."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=user_payload)

    client = make_client(handler)
    client.set_token("tok-1")

    result: UserResponse = await client.user.user("pilot_one")

    assert result == UserResponse.model_validate(user_payload)
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/user"
    assert dict(captured[0].url.params) == {"username": "pilot_one"}
    assert captured[0].headers["authorization"] == "Bearer tok-1"


@pytest.mark.asyncio
async def test_user_me_success(
    make_client: ClientFactory,
    user_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /user/me sends bearer auth and validates UserResponse."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=user_payload)

    client = make_client(handler)
    client.set_token("tok-2")

    result: UserResponse = await client.user.user_me()

    assert result == UserResponse.model_validate(user_payload)
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/user/me"
    assert dict(captured[0].url.params) == {}
    assert captured[0].headers["authorization"] == "Bearer tok-2"


@pytest.mark.asyncio
async def test_user_all_success_and_empty(
    make_client: ClientFactory,
    user_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /user/all handles populated and empty user lists."""
    second_user: dict[str, tp.Any] = {
        "id": 2,
        "username": "pilot_two",
        "status": 0,
        "info": "Offline",
    }
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=[user_payload, second_user])

    client = make_client(handler)
    users: list[UserResponse] = await client.user.user_all()

    assert len(users) == 2
    assert users[0].username == "pilot_one"
    assert users[1].username == "pilot_two"
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/user/all"

    empty_client = make_client(lambda _: httpx.Response(200, json=[]))
    assert await empty_client.user.user_all() == []


@pytest.mark.asyncio
@pytest.mark.parametrize("method_name", ["user", "user_me", "user_all"])
@pytest.mark.parametrize(
    ("status_code", "expected_exc"),
    [
        (401, SquadronApiInvalidTokenError),
        (404, SquadronApiUserNotFoundError),
        (500, SquadronApiHttpStatusError),
        (400, SquadronApiHttpStatusError),
    ],
)
async def test_user_endpoints_error_handling(
    make_client: ClientFactory,
    method_name: str,
    status_code: int,
    expected_exc: type[Exception],
) -> None:
    """Verify user endpoints map HTTP errors to the expected API exceptions."""
    client = make_client(lambda _: httpx.Response(status_code))

    with pytest.raises(expected_exc):
        await _call_user_endpoint(client, method_name, "ghost")


@pytest.mark.asyncio
@pytest.mark.parametrize("method_name", ["user", "user_me", "user_all"])
async def test_user_endpoints_invalid_payload_raises_validation_error(
    make_client: ClientFactory,
    method_name: str,
) -> None:
    """Ensure malformed payloads from user endpoints raise ValidationError."""
    bad_json: tp.Any = [{"id": "bad"}] if method_name == "user_all" else {"id": "bad"}
    client = make_client(lambda _: httpx.Response(200, json=bad_json))

    with pytest.raises(ValidationError):
        await _call_user_endpoint(client, method_name, "pilot_one")
