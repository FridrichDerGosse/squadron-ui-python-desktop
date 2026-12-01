"""
Tests for AlertResource (/alerts).

| ``Path``: tests/api/test_alert_resource.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import json
import typing as tp

import httpx
import pytest
from pydantic import ValidationError

from squadron_ui.api import AlertResponse, SquadronApiHttpStatusError
from squadron_ui.api import SquadronApiInvalidTokenError, SquadronApiUserNotFoundError
lazy from tests.api.conftest import ClientFactory


@pytest.mark.asyncio
async def test_alerts_success_multiple_items(
    make_client: ClientFactory,
    alert_payload: dict[str, tp.Any],
) -> None:
    """Verify GET /alerts validates multiple alert entries and sends auth."""
    second_alert: dict[str, tp.Any] = {
        "id": 43,
        "priority_level": "LOW",
        "title": "Maintenance",
        "info": "Scheduled downtime at 02:00",
        "time": 1764611100,
        "alerted_by": "ops",
    }
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=[alert_payload, second_alert])

    client = make_client(handler)
    client.set_token("tok-alerts")

    result: list[AlertResponse] = await client.alert.alerts()

    assert len(result) == 2
    assert result[0] == AlertResponse.model_validate(alert_payload)
    assert result[1].id == 43
    assert result[1].alerted_by == "ops"
    assert captured[0].method == "GET"
    assert captured[0].url.path == "/alerts"
    assert captured[0].headers["authorization"] == "Bearer tok-alerts"


@pytest.mark.asyncio
async def test_alerts_empty_list(make_client: ClientFactory) -> None:
    """Verify GET /alerts returns an empty list when no alerts exist."""
    client = make_client(lambda _: httpx.Response(200, json=[]))

    assert await client.alert.alerts() == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "expected_exc"),
    [
        (401, SquadronApiInvalidTokenError),
        (404, SquadronApiUserNotFoundError),
        (500, SquadronApiHttpStatusError),
        (503, SquadronApiHttpStatusError),
    ],
)
async def test_alerts_error_handling(
    make_client: ClientFactory,
    status_code: int,
    expected_exc: type[Exception],
) -> None:
    """Verify GET /alerts maps HTTP errors to the expected API exceptions."""
    client = make_client(lambda _: httpx.Response(status_code))

    with pytest.raises(expected_exc):
        await client.alert.alerts()


@pytest.mark.asyncio
async def test_alerts_invalid_schema_raises_validation_error(
    make_client: ClientFactory,
) -> None:
    """Ensure malformed GET /alerts payloads raise ValidationError."""
    client = make_client(
        lambda _: httpx.Response(200, json=[{"id": 1, "title": "Incomplete"}])
    )

    with pytest.raises(ValidationError):
        await client.alert.alerts()


@pytest.mark.asyncio
async def test_alerts_non_json_body_raises_json_decode_error(
    make_client: ClientFactory,
) -> None:
    """Ensure non-JSON GET /alerts responses raise JSONDecodeError."""
    client = make_client(
        lambda _: httpx.Response(
            200,
            text="<html>not json</html>",
            headers={"content-type": "text/html"},
        )
    )

    with pytest.raises(json.JSONDecodeError):
        await client.alert.alerts()
