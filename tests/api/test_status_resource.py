"""
Tests for StatusResource (/status, /status/me, /status/all).

| ``Path``: tests/api/test_status_resource.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp

import httpx
import pytest
from pydantic import ValidationError

from squadron_ui.api import SquadronApiHttpStatusError, SquadronApiInvalidTokenError
from squadron_ui.api import SquadronApiUserNotFoundError, StatusResponse

if tp.TYPE_CHECKING:
    from squadron_ui.api import ApiClient
    from tests.api.conftest import ClientFactory


async def _call_status_endpoint(
    client: ApiClient,
    method_name: str,
    username: str,
) -> StatusResponse | list[StatusResponse]:
    """Dispatch a StatusResource method call by name."""
    if method_name == "status":
        return await client.status.status(username)
    if method_name == "status_me":
        return await client.status.status_me()
    return await client.status.status_all()


@pytest.mark.asyncio
async def test_status_by_username_success(
    make_client: ClientFactory,
    status_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /status sends username param and validates StatusResponse."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=status_payload)

    client = make_client(handler)
    client.set_token("tok-status")

    result: StatusResponse = await client.status.status("pilot_one")

    assert result == StatusResponse.model_validate(status_payload)
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/status"
    assert dict(captured[0].url.params) == {"username": "pilot_one"}
    assert captured[0].headers["authorization"] == "Bearer tok-status"


@pytest.mark.asyncio
async def test_status_me_success(
    make_client: ClientFactory,
    status_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /status/me validates the current user's StatusResponse."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=status_payload)

    client = make_client(handler)
    result: StatusResponse = await client.status.status_me()

    assert result == StatusResponse.model_validate(status_payload)
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/status/me"
    assert dict(captured[0].url.params) == {}


@pytest.mark.asyncio
async def test_status_all_success_and_empty(
    make_client: ClientFactory,
    status_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /status/all handles populated and empty status lists."""
    second_status: dict[str, tp.Any] = {"status": 3, "info": "Busy"}
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=[status_payload, second_status])

    client = make_client(handler)
    statuses: list[StatusResponse] = await client.status.status_all()

    assert len(statuses) == 2
    assert statuses[0].status == 1
    assert statuses[1].info == "Busy"
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/status/all"

    empty_client = make_client(lambda _: httpx.Response(200, json=[]))
    assert await empty_client.status.status_all() == []


@pytest.mark.asyncio
@pytest.mark.parametrize("method_name", ["status", "status_me", "status_all"])
@pytest.mark.parametrize(
    ("status_code", "expected_exc"),
    [
        (401, SquadronApiInvalidTokenError),
        (404, SquadronApiUserNotFoundError),
        (500, SquadronApiHttpStatusError),
        (403, SquadronApiHttpStatusError),
    ],
)
async def test_status_endpoints_error_handling(
    make_client: ClientFactory,
    method_name: str,
    status_code: int,
    expected_exc: type[Exception],
) -> None:
    """Verify status endpoints map HTTP errors to the expected API exceptions."""
    client = make_client(lambda _: httpx.Response(status_code))

    with pytest.raises(expected_exc):
        await _call_status_endpoint(client, method_name, "ghost")


@pytest.mark.asyncio
@pytest.mark.parametrize("method_name", ["status", "status_me", "status_all"])
async def test_status_endpoints_invalid_payload_raises_validation_error(
    make_client: ClientFactory,
    method_name: str,
) -> None:
    """Ensure malformed payloads from status endpoints raise ValidationError."""
    bad_json: tp.Any = (
        [{"status": "bad"}] if method_name == "status_all" else {"status": "bad"}
    )
    client = make_client(lambda _: httpx.Response(200, json=bad_json))

    with pytest.raises(ValidationError):
        await _call_status_endpoint(client, method_name, "pilot_one")
