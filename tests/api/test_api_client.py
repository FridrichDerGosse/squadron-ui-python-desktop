"""
Tests for core ApiClient functionality, headers, error mapping, and lifecycle.

| ``Path``: tests/api/test_api_client.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp
from urllib.parse import parse_qs

import httpx
import pytest

from squadron_ui.api import AlertResource, ApiClient, ApiGetPaths, ApiMethods
from squadron_ui.api import ApiPostPaths, AuthResource, SquadronApiHttpStatusError
from squadron_ui.api import SquadronApiInvalidCredentialsError
from squadron_ui.api import SquadronApiInvalidTokenError, SquadronApiUserNotFoundError
from squadron_ui.api import StatusResource, UserResource
from tests.api.conftest import BASE_URL

if tp.TYPE_CHECKING:
    from tests.api.conftest import ApiPayloads, ClientFactory


def test_client_exposes_all_resources(make_client: ClientFactory) -> None:
    """Verify ApiClient exposes auth, user, status, and alert resources."""
    client: ApiClient = make_client(lambda _: httpx.Response(200))

    assert isinstance(client.auth, AuthResource)
    assert isinstance(client.user, UserResource)
    assert isinstance(client.status, StatusResource)
    assert isinstance(client.alert, AlertResource)


@pytest.mark.asyncio
async def test_async_context_manager() -> None:
    """Verify ApiClient works as an async context manager."""
    transport: httpx.MockTransport = httpx.MockTransport(
        lambda _: httpx.Response(200, json={"ok": True})
    )
    async with ApiClient(base_url=BASE_URL, transport=transport) as client:
        response: httpx.Response = await client.get(ApiGetPaths.ALERTS)
        assert response.status_code == 200
        assert response.json() == {"ok": True}


@pytest.mark.asyncio
async def test_set_overwrite_and_clear_token(make_client: ClientFactory) -> None:
    """Verify bearer token attachment, overwrite, and removal behavior."""
    seen_auth_headers: list[str | None] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_auth_headers.append(request.headers.get("authorization"))
        return httpx.Response(200, json={})

    client: ApiClient = make_client(handler)

    # No token initially
    await client.get(ApiGetPaths.USER_ME)

    # Clear when no token is set should be a safe no-op
    client.clear_token()
    await client.get(ApiGetPaths.USER_ME)

    # Set token
    client.set_token("token-v1")
    await client.get(ApiGetPaths.USER_ME)

    # Overwrite token
    client.set_token("token-v2")
    await client.get(ApiGetPaths.USER_ME)

    # Clear token again
    client.clear_token()
    await client.get(ApiGetPaths.USER_ME)

    assert seen_auth_headers == [
        None,
        None,
        "Bearer token-v1",
        "Bearer token-v2",
        None,
    ]


@pytest.mark.asyncio
async def test_get_sends_method_path_and_query_params(
    make_client: ClientFactory,
) -> None:
    """Verify GET requests send the expected path and query parameters."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"ok": True})

    client: ApiClient = make_client(handler)
    response: httpx.Response = await client.get(
        ApiGetPaths.USER,
        params={"username": "alice"},
    )

    assert response.status_code == 200
    assert len(captured) == 1
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/user"
    assert dict(captured[0].url.params) == {"username": "alice"}


@pytest.mark.asyncio
async def test_post_sends_method_path_and_form_data(
    make_client: ClientFactory,
) -> None:
    """Verify POST requests send the expected path and form-encoded body."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"ok": True})

    client: ApiClient = make_client(handler)
    response: httpx.Response = await client.post(
        ApiPostPaths.LOGIN,
        data={"username": "alice", "password": "secret"},
    )

    assert response.status_code == 200
    assert len(captured) == 1
    assert captured[0].method == "POST"
    assert captured[0].url.path == "/login"
    assert parse_qs(captured[0].content.decode("utf-8")) == {
        "username": ["alice"],
        "password": ["secret"],
    }


@pytest.mark.asyncio
async def test_request_raises_matching_custom_error_with_cause(
    make_client: ClientFactory,
) -> None:
    """Verify matching custom error classes are raised with HTTPStatusError cause."""
    client: ApiClient = make_client(lambda _: httpx.Response(404))

    with pytest.raises(SquadronApiUserNotFoundError) as exc_info:
        await client.request(
            ApiMethods.GET,
            ApiGetPaths.USER,
            custom_error_codes=[
                SquadronApiInvalidTokenError,
                SquadronApiUserNotFoundError,
            ],
        )

    assert isinstance(exc_info.value.__cause__, httpx.HTTPStatusError)


@pytest.mark.asyncio
async def test_request_custom_error_order_respects_first_match(
    make_client: ClientFactory,
) -> None:
    """Verify the first matching custom error class wins on duplicate status codes."""
    client: ApiClient = make_client(lambda _: httpx.Response(401))

    with pytest.raises(SquadronApiInvalidCredentialsError):
        await client.request(
            ApiMethods.POST,
            ApiPostPaths.LOGIN,
            custom_error_codes=[
                SquadronApiInvalidCredentialsError,
                SquadronApiInvalidTokenError,
            ],
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [302, 403, 418, 422, 500, 502, 503])
async def test_request_unmatched_status_raises_http_status_error(
    make_client: ClientFactory,
    status_code: int,
) -> None:
    """Verify unmatched HTTP statuses raise SquadronApiHttpStatusError."""
    client: ApiClient = make_client(lambda _: httpx.Response(status_code))

    with pytest.raises(SquadronApiHttpStatusError) as exc_info:
        await client.get(
            ApiGetPaths.USER_ME,
            custom_error_codes=[
                SquadronApiInvalidTokenError,
                SquadronApiUserNotFoundError,
            ],
        )

    assert exc_info.value.status_code == status_code
    assert f"(Status {status_code})" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, httpx.HTTPStatusError)


@pytest.mark.asyncio
async def test_network_and_timeout_errors_propagate(
    make_client: ClientFactory,
) -> None:
    """Verify transport timeout and connection errors propagate unchanged."""

    def timeout_handler(request: httpx.Request) -> httpx.Response:
        msg = "timed out"
        raise httpx.ReadTimeout(msg, request=request)

    client: ApiClient = make_client(timeout_handler)
    with pytest.raises(httpx.ReadTimeout):
        await client.get(ApiGetPaths.USER_ME)

    def connect_handler(request: httpx.Request) -> httpx.Response:
        msg = "connection refused"
        raise httpx.ConnectError(msg, request=request)

    client2: ApiClient = make_client(connect_handler)
    with pytest.raises(httpx.ConnectError):
        await client2.get(ApiGetPaths.USER_ME)


@pytest.mark.asyncio
async def test_end_to_end_auth_and_resource_flow(
    make_client: ClientFactory,
    api_payloads: ApiPayloads,
) -> None:
    """Verify register, login, authenticated resource calls, and token clearing."""
    public_routes: dict[tuple[str, str], tp.Any] = {
        ("POST", "/register"): api_payloads["register"],
        ("POST", "/login"): api_payloads["login"],
    }
    protected_routes: dict[tuple[str, str], tp.Any] = {
        ("GET", "/user/me"): api_payloads["user"],
        ("GET", "/status/me"): api_payloads["status"],
        ("GET", "/alerts"): [api_payloads["alert"]],
    }
    expected_auth: str = f"Bearer {api_payloads['login']['access_token']}"

    def router(request: httpx.Request) -> httpx.Response:
        key: tuple[str, str] = (request.method, request.url.path)
        if key in public_routes:
            return httpx.Response(200, json=public_routes[key])

        if request.headers.get("authorization") != expected_auth:
            return httpx.Response(401)

        if key in protected_routes:
            return httpx.Response(200, json=protected_routes[key])

        return httpx.Response(404)

    client: ApiClient = make_client(router)

    reg = await client.auth.register("pilot_one", "strong-password")
    assert reg.success is True

    # Still unauthenticated before login
    with pytest.raises(SquadronApiInvalidTokenError):
        await client.user.user_me()

    # Login attaches token automatically
    login = await client.auth.login("pilot_one", "strong-password")
    assert login.access_token == api_payloads["login"]["access_token"]

    me = await client.user.user_me()
    assert me.username == "pilot_one"

    my_status = await client.status.status_me()
    assert my_status.status == 1

    alerts = await client.alert.alerts()
    assert len(alerts) == 1
    assert alerts[0].id == 42

    # Clearing token revokes subsequent access
    client.clear_token()
    with pytest.raises(SquadronApiInvalidTokenError):
        await client.alert.alerts()
