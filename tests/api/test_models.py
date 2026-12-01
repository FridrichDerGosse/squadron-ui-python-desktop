"""
Tests for Pydantic API response models and list TypeAdapters.

| ``Path``: tests/api/test_models.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp

import pytest
from pydantic import ValidationError

from squadron_ui.api import AlertResponse, AlertResponseList, LoginResponse
from squadron_ui.api import RegisterResponse, StatusResponse, StatusResponseList
from squadron_ui.api import UserResponse, UserResponseList


def test_user_response_valid(user_payload: dict[str, tp.Any]) -> None:
    """Verify UserResponse validates a well-formed payload."""
    model: UserResponse = UserResponse.model_validate(user_payload)
    assert model.id == 1
    assert model.username == "pilot_one"
    assert model.status == 2
    assert model.info == "In flight"


def test_user_response_list_valid_and_empty(user_payload: dict[str, tp.Any]) -> None:
    """Verify UserResponseList validates populated and empty lists."""
    users: list[UserResponse] = UserResponseList.validate_python([user_payload])
    assert len(users) == 1
    assert users[0].username == "pilot_one"
    assert UserResponseList.validate_python([]) == []


def test_user_response_invalid_raises() -> None:
    """Ensure UserResponse rejects malformed payloads."""
    with pytest.raises(ValidationError):
        UserResponse.model_validate({"id": "not-an-int", "username": "x"})


def test_register_response_valid(register_payload: dict[str, tp.Any]) -> None:
    """Verify RegisterResponse validates nested user payloads."""
    model: RegisterResponse = RegisterResponse.model_validate(register_payload)
    assert model.success is True
    assert isinstance(model.user, UserResponse)
    assert model.user.username == "pilot_one"


def test_register_response_invalid_nested_user() -> None:
    """Ensure RegisterResponse rejects incomplete nested user objects."""
    with pytest.raises(ValidationError):
        RegisterResponse.model_validate({"success": True, "user": {"id": 1}})


def test_login_response_valid(login_payload: dict[str, str]) -> None:
    """Verify LoginResponse validates token fields."""
    model: LoginResponse = LoginResponse.model_validate(login_payload)
    assert model.access_token == login_payload["access_token"]
    assert model.token_type == login_payload["token_type"]


def test_login_response_missing_token() -> None:
    """Ensure LoginResponse rejects payloads missing access_token."""
    with pytest.raises(ValidationError):
        LoginResponse.model_validate({"token_type": "bearer"})


def test_status_response_and_list(status_payload: dict[str, tp.Any]) -> None:
    """Verify StatusResponse and StatusResponseList validation."""
    single: StatusResponse = StatusResponse.model_validate(status_payload)
    assert single.status == 1
    assert single.info == "Available"

    items: list[StatusResponse] = StatusResponseList.validate_python([status_payload])
    assert items == [single]
    assert StatusResponseList.validate_python([]) == []


def test_alert_response_and_list(alert_payload: dict[str, tp.Any]) -> None:
    """Verify AlertResponse and AlertResponseList validation."""
    single: AlertResponse = AlertResponse.model_validate(alert_payload)
    assert single.id == 42
    assert single.priority_level == "HIGH"
    assert single.title == "Scramble"
    assert single.info == "Report to briefing room"
    assert single.time == 1764607500
    assert single.alerted_by == "commander"

    items: list[AlertResponse] = AlertResponseList.validate_python([alert_payload])
    assert items == [single]
    assert AlertResponseList.validate_python([]) == []


def test_alert_response_invalid_time() -> None:
    """Ensure AlertResponse rejects non-integer timestamps."""
    with pytest.raises(ValidationError):
        AlertResponse.model_validate(
            {
                "id": 1,
                "priority_level": "LOW",
                "title": "Test",
                "info": "Details",
                "time": "invalid-timestamp",
                "alerted_by": "admin",
            }
        )
