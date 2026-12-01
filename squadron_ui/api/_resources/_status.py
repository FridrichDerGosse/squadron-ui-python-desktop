"""
API Status Resource to get the extra status, set by the user.

| ``Path``: squadron_ui/api/_resources/_status.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from .._constants import ApiGetPaths
from .._models import StatusResponse, StatusResponseList
from ._base_resource import BaseResource

if tp.TYPE_CHECKING:
    from httpx import Response


class StatusResource(BaseResource):
    """
    API Status Resource to get the extra status, set by the user.

    - GET /status?username=<username> - get user status by username
    - GET /status/me - get own user status
    - GET /status/all - get all users status
    """

    __slots__: tuple[str, ...] = ()

    async def status(self, username: str) -> StatusResponse:
        """
        GET /status?username=<username> - get user status by username.

        :param username: Username to get user status by.
        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(
            ApiGetPaths.STATUS,
            params={"username": username},
        )

        validated_response: StatusResponse = StatusResponse.model_validate(
            response.json()
        )

        return validated_response

    async def status_me(self) -> StatusResponse:
        """
        GET /status/me - get own user status.

        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(ApiGetPaths.STATUS_ME)

        validated_response: StatusResponse = StatusResponse.model_validate(
            response.json()
        )

        return validated_response

    async def status_all(self) -> StatusResponseList:
        """
        - GET /status/all - get all users status^.

        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(ApiGetPaths.STATUS_ALL)

        validated_response: StatusResponseList = StatusResponseList.validate_python(
            response.json()
        )

        return validated_response
