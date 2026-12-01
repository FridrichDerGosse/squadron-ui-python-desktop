"""
Tests for API constants and endpoint enums.

| ``Path``: tests/api/test_constants.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

from squadron_ui.api import ApiGetPaths, ApiMethods, ApiPostPaths, ApiSsePaths


def test_api_methods_values() -> None:
    """Verify ApiMethods defines GET and POST."""
    assert ApiMethods.GET == "GET"
    assert ApiMethods.POST == "POST"
    assert {m.value for m in ApiMethods} == {"GET", "POST"}


def test_api_get_paths_values() -> None:
    """Verify all ApiGetPaths enum values match the API spec."""
    assert ApiGetPaths.USER == "/user"
    assert ApiGetPaths.USER_ME == "/user/me"
    assert ApiGetPaths.USER_ALL == "/user/all"
    assert ApiGetPaths.STATUS == "/status"
    assert ApiGetPaths.STATUS_ME == "/status/me"
    assert ApiGetPaths.STATUS_ALL == "/status/all"
    assert ApiGetPaths.ALERTS == "/alerts"


def test_api_post_paths_values() -> None:
    """Verify all ApiPostPaths enum values match the API spec."""
    assert ApiPostPaths.LOGIN == "/login"
    assert ApiPostPaths.REGISTER == "/register"
    assert ApiPostPaths.STATUS == "/status"
    assert ApiPostPaths.ALERT == "/alert"


def test_api_sse_paths_values() -> None:
    """Verify all ApiSsePaths enum values match the API spec."""
    assert ApiSsePaths.EVENTS == "/events"
