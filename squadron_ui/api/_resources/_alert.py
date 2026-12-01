"""
Alert API Resource for handling alerts.

| ``Path``: squadron_ui/api/_resources/_alert.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from .._constants import ApiGetPaths
from .._models import AlertResponseList
from ._base_resource import BaseResource

if tp.TYPE_CHECKING:
    from httpx import Response


class AlertResource(BaseResource):
    """
    Alert API Resource for handling alerts.

    - GET /alerts - get all alerts not yet received by current user.
    """

    __slots__: tuple[str, ...] = ()

    async def alerts(self) -> AlertResponseList:
        """
        GET /alerts - get all alerts not yet received by current user.

        :return: Validated server response.
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.get(ApiGetPaths.ALERTS)

        validated_response: AlertResponseList = AlertResponseList.validate_python(
            response.json()
        )

        return validated_response
