"""
Tests for API exception hierarchy and formatting.

| ``Path``: tests/api/test_exceptions.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import pytest

from squadron_ui.api import SquadronApiError, SquadronApiHttpStatusError
from squadron_ui.api import SquadronApiInvalidCredentialsError
from squadron_ui.api import SquadronApiInvalidTokenError
from squadron_ui.api import SquadronApiUnhashablePasswordError
from squadron_ui.api import SquadronApiUserAlreadyRegisteredError
from squadron_ui.api import SquadronApiUserNotFoundError


@pytest.mark.parametrize(
    ("exc_cls", "expected_status"),
    [
        (SquadronApiError, -1),
        (SquadronApiUnhashablePasswordError, 400),
        (SquadronApiInvalidTokenError, 401),
        (SquadronApiInvalidCredentialsError, 401),
        (SquadronApiUserNotFoundError, 404),
        (SquadronApiUserAlreadyRegisteredError, 409),
        (SquadronApiHttpStatusError, -1),
    ],
)
def test_exception_status_codes_and_inheritance(
    exc_cls: type[SquadronApiError],
    expected_status: int,
) -> None:
    """Verify each API exception inherits SquadronApiError and defines STATUS_CODE."""
    assert issubclass(exc_cls, SquadronApiError)
    assert expected_status == exc_cls.STATUS_CODE


def test_default_messages() -> None:
    """Verify default exception messages include expected descriptions and codes."""
    assert str(SquadronApiError()) == "An application error occurred."
    assert "400" in str(SquadronApiUnhashablePasswordError())
    assert "401" in str(SquadronApiInvalidTokenError())
    assert "401" in str(SquadronApiInvalidCredentialsError())
    assert "404" in str(SquadronApiUserNotFoundError())
    assert "409" in str(SquadronApiUserAlreadyRegisteredError())


def test_custom_message_and_extra_args() -> None:
    """Verify custom messages and extra positional arguments are preserved."""
    err: SquadronApiInvalidTokenError = SquadronApiInvalidTokenError(
        "Token expired",
        "extra-context",
    )
    assert err.args == ("Token expired", "extra-context")


def test_http_status_error_defaults_and_custom_values() -> None:
    """Verify SquadronApiHttpStatusError formatting for default and custom values."""
    default_err: SquadronApiHttpStatusError = SquadronApiHttpStatusError()
    assert default_err.status_code == "Unknown"
    assert (
        str(default_err) == "An unknown HTTP status code was returned (Status Unknown)"
    )

    custom_err: SquadronApiHttpStatusError = SquadronApiHttpStatusError(
        status_code=503,
        message="Backend unavailable",
    )
    assert custom_err.status_code == 503
    assert str(custom_err) == "Backend unavailable (Status 503)"

    extra_err: SquadronApiHttpStatusError = SquadronApiHttpStatusError(
        500,
        "Server crash",
        "trace-id-99",
    )
    assert extra_err.args == ("Server crash (Status 500)", "trace-id-99")
