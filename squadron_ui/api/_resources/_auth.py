"""
API Auth Resource for login and registration.

| ``Path``: squadron_ui/api/_resources/_auth.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from .._constants import ApiPostPaths
from .._exceptions import SquadronApiInvalidCredentialsError
from .._exceptions import SquadronApiUnhashablePasswordError
from .._exceptions import SquadronApiUserAlreadyRegisteredError
from .._models import LoginResponse, RegisterResponse
from ._base_resource import BaseResource

if tp.TYPE_CHECKING:
    from httpx import Response


class AuthResource(BaseResource):
    """
    API Auth Resource for login and registration.

    - POST /login - login with existing user
    - POST /register - register new user
    """

    __slots__: tuple[str, ...] = ()

    async def login(self, username: str, password: str) -> LoginResponse:
        """
        POST /login endpoint - login with existing user.

        :param username: Username of the account
        :param password: Password of the account
        :return: Validated server response
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiInvalidCredentialsError: If server returned status 401
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.post(
            ApiPostPaths.LOGIN,
            data={"username": username, "password": password},
            custom_error_codes=[SquadronApiInvalidCredentialsError],
        )

        validated_response: LoginResponse = LoginResponse.model_validate(
            response.json()
        )

        self._api_client.set_token(validated_response.access_token)

        return validated_response

    async def register(self, username: str, password: str) -> RegisterResponse:
        """
        POST /register endpoint - register new user.

        :param username: Username for the account
        :param password: Password for the account
        :return: Validated server response
        :raises ValidationError: If the response could not be validated.
        :raises SquadronApiUnhashablePasswordError: If server returned status 400
        :raises SquadronApiUserAlreadyRegisteredError: If server returned status 409
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self._api_client.post(
            ApiPostPaths.REGISTER,
            data={"username": username, "password": password},
            custom_error_codes=[
                SquadronApiUnhashablePasswordError,
                SquadronApiUserAlreadyRegisteredError,
            ],
        )

        validated_response: RegisterResponse = RegisterResponse.model_validate(
            response.json()
        )

        return validated_response
