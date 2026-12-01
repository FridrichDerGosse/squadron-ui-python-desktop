"""
API User Resource to get user information.

| ``Path``: squadron_ui/api/_resources/_user.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from .._constants import ApiGetPaths
from .._exceptions import SquadronApiInvalidTokenError, SquadronApiUserNotFoundError
from .._models import UserResponse, UserResponseList
from ._base_resource import BaseResource

if tp.TYPE_CHECKING:
    from httpx import Response


class UserResource(BaseResource):
    """
    API User Resource to get user information.

    - GET /user?username=<username> - get user information by username
    - GET /user/me - get own user information
    - GET /user/all - get all users information
    """

    __slots__: tuple[str, ...] = ()

    async def user(self, username: str) -> UserResponse:
        """
        GET /user?username=<username> - get user information by username.

        :param username: Username to get user information by.
        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(
            ApiGetPaths.USER,
            params={"username": username},
            custom_error_codes=[
                SquadronApiInvalidTokenError,
                SquadronApiUserNotFoundError,
            ],
        )

        validated_response: UserResponse = UserResponse.model_validate(response.json())

        return validated_response

    async def user_me(self) -> UserResponse:
        """
        GET /user/me - get own user information.

        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(
            ApiGetPaths.USER_ME,
            custom_error_codes=[
                SquadronApiInvalidTokenError,
                SquadronApiUserNotFoundError,
            ],
        )

        validated_response: UserResponse = UserResponse.model_validate(response.json())

        return validated_response

    async def user_all(self) -> list[UserResponse]:
        """
        GET /user/all - get all users information.

        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(
            ApiGetPaths.USER_ALL,
            custom_error_codes=[
                SquadronApiInvalidTokenError,
                SquadronApiUserNotFoundError,
            ],
        )

        validated_response: list[UserResponse] = UserResponseList.validate_python(
            response.json()
        )

        return validated_response
