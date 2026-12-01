"""
Shared fixtures for API unit tests.

| ``Path``: tests/api/conftest.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp

import httpx
import pytest
import pytest_asyncio

from squadron_ui.api import ApiClient

BASE_URL: str = "https://api.squadron.test"

type MockHandler = tp.Callable[
    [httpx.Request],
    httpx.Response | tp.Awaitable[httpx.Response],
]
type ClientFactory = tp.Callable[[MockHandler], ApiClient]


class ApiPayloads(tp.TypedDict):
    """Combined sample payloads for end-to-end API flow tests."""

    register: dict[str, tp.Any]
    login: dict[str, str]
    user: dict[str, tp.Any]
    status: dict[str, tp.Any]
    alert: dict[str, tp.Any]


@pytest_asyncio.fixture
async def make_client() -> tp.AsyncIterator[ClientFactory]:
    """
    Create mocked ApiClient instances and close them on teardown.

    Yields:
        Factory that builds ApiClient instances backed by httpx.MockTransport.

    """
    clients: list[ApiClient] = []

    def _factory(handler: MockHandler) -> ApiClient:
        client: ApiClient = ApiClient(
            base_url=BASE_URL,
            transport=httpx.MockTransport(handler),
        )
        clients.append(client)
        return client

    yield _factory

    for client in clients:
        await client.aclose()


@pytest.fixture
def user_payload() -> dict[str, tp.Any]:
    """Return a valid UserResponse payload."""
    return {
        "id": 1,
        "username": "pilot_one",
        "status": 2,
        "info": "In flight",
    }


@pytest.fixture
def status_payload() -> dict[str, tp.Any]:
    """Return a valid StatusResponse payload."""
    return {
        "status": 1,
        "info": "Available",
    }


@pytest.fixture
def alert_payload() -> dict[str, tp.Any]:
    """Return a valid AlertResponse payload."""
    return {
        "id": 42,
        "priority_level": "HIGH",
        "title": "Scramble",
        "info": "Report to briefing room",
        "time": 1764607500,
        "alerted_by": "commander",
    }


@pytest.fixture
def login_payload() -> dict[str, str]:
    """Return a valid LoginResponse payload."""
    return {
        "access_token": "jwt-access-token-123",
        "token_type": "bearer",
    }


@pytest.fixture
def register_payload(user_payload: dict[str, tp.Any]) -> dict[str, tp.Any]:
    """Return a valid RegisterResponse payload."""
    return {
        "success": True,
        "user": user_payload,
    }


@pytest.fixture
def api_payloads(
    register_payload: dict[str, tp.Any],
    login_payload: dict[str, str],
    user_payload: dict[str, tp.Any],
    status_payload: dict[str, tp.Any],
    alert_payload: dict[str, tp.Any],
) -> ApiPayloads:
    """Return a dictionary bundling all valid API response payloads."""
    return {
        "register": register_payload,
        "login": login_payload,
        "user": user_payload,
        "status": status_payload,
        "alert": alert_payload,
    }
