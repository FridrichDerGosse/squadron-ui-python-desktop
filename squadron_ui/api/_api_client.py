"""
<Description>.

| ``Path``: squadron_ui/api/_api_client.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from httpx import AsyncClient, HTTPStatusError

from ._constants import ApiMethods
from ._exceptions import SquadronApiHttpStatusError
from ._resources import AlertResource, AuthResource, StatusResource, UserResource

if tp.TYPE_CHECKING:
    from httpx import AsyncBaseTransport, Response

    from ._constants import ApiGetPaths, ApiPostPaths
    from ._exceptions import SquadronApiError


class ApiClient:
    """
    Core HTTP client for the API. Manages the session, auth token and base errors.
    """

    __slots__: tuple[str, ...] = ("__alert", "__auth", "__client", "__status", "__user")

    __client: AsyncClient

    __auth: AuthResource
    __user: UserResource
    __status: StatusResource
    __alert: AlertResource

    def __init__(
        self,
        base_url: str,
        timeout: float = 10.0,
        transport: AsyncBaseTransport | None = None,
    ) -> None:
        self.__client = AsyncClient(
            base_url=base_url,
            timeout=timeout,
            transport=transport,
        )

        self.__auth = AuthResource(api_client=self)
        self.__user = UserResource(api_client=self)
        self.__status = StatusResource(api_client=self)
        self.__alert = AlertResource(api_client=self)

    async def aclose(self) -> None:
        """Close the underlying HTTP client."""
        await self.__client.aclose()

    async def __aenter__(self) -> tp.Self:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    def set_token(self, token: str) -> None:
        """
        Attach a bearer token to all following requests.

        :param token: Token value
        """
        self.__client.headers["Authorization"] = f"Bearer {token}"

    def clear_token(self) -> None:
        """Remove the configured bearer token."""
        self.__client.headers.pop("Authorization", None)

    async def request(
        self,
        method: ApiMethods,
        path: ApiGetPaths | ApiPostPaths,
        *,
        params: tp.Mapping[str, str] | None = None,
        data: tp.Mapping[str, tp.Any] | None = None,
        custom_error_codes: tp.Sequence[type[SquadronApiError]] | None = None,
    ) -> Response:
        """
        Send http request to the API.

        :param method: Used HTTP method
        :param path: Path to send the request to
        :param params: Parameters to send
        :param data: Data to send
        :param custom_error_codes: Custom error classes to check for and raise
        :return: Response
        :raises SquadronApiUnhashablePasswordError: If server returned status 400
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiInvalidCredentialsError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiUserAlreadyRegisteredError: If server returned status 409
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        response: Response = await self.__client.request(
            method=method.value,
            url=path.value,
            params=params,
            data=data,
        )

        try:
            response.raise_for_status()
        except HTTPStatusError as error:
            for custom_error_code in custom_error_codes or ():
                if response.status_code == custom_error_code.STATUS_CODE:
                    raise custom_error_code() from error
            raise SquadronApiHttpStatusError(
                status_code=response.status_code
            ) from error

        return response

    async def get(
        self,
        path: ApiGetPaths,
        *,
        params: tp.Mapping[str, str] | None = None,
        data: tp.Mapping[str, tp.Any] | None = None,
        custom_error_codes: tp.Sequence[type[SquadronApiError]] | None = None,
    ) -> Response:
        """
        Send http GET request to the API.

        :param path: Path to send the request to
        :param params: Parameters to send
        :param data: Data/Parameters to send
        :param custom_error_codes: Custom error classes to check for and raise
        :return: Response
        :raises SquadronApiUnhashablePasswordError: If server returned status 400
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiUserAlreadyRegisteredError: If server returned status 409
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        return await self.request(
            ApiMethods.GET,
            path,
            params=params,
            data=data,
            custom_error_codes=custom_error_codes,
        )

    async def post(
        self,
        path: ApiPostPaths,
        *,
        params: tp.Mapping[str, str] | None = None,
        data: tp.Mapping[str, tp.Any] | None = None,
        custom_error_codes: tp.Sequence[type[SquadronApiError]] | None = None,
    ) -> Response:
        """
        Send http POST request to the API.

        :param path: Path to send the request to
        :param params: Parameters to send
        :param data: Data/Parameters to send
        :param custom_error_codes: Custom error classes to check for and raise
        :return: Response
        :raises SquadronApiUnhashablePasswordError: If server returned status 400
        :raises SquadronApiInvalidTokenError: If server returned status 401
        :raises SquadronApiInvalidCredentialsError: If server returned status 401
        :raises SquadronApiUserNotFoundError: If server returned status 404
        :raises SquadronApiUserAlreadyRegisteredError: If server returned status 409
        :raises SquadronApiHttpStatusError: If server returned any unknown status
            (1xx or 2xx or 4xx or 5xx)
        """
        return await self.request(
            ApiMethods.POST,
            path,
            params=params,
            data=data,
            custom_error_codes=custom_error_codes,
        )

    @property
    def auth(self) -> AuthResource:
        """
        AuthResource for login/register/logout.

        :return: AuthResource
        """
        return self.__auth

    @property
    def user(self) -> UserResource:
        """
        UserResource for getting status and information of users.

        :return: UserResource
        """
        return self.__user

    @property
    def status(self) -> StatusResource:
        """
        StatusResource for getting status of users.

        :return: StatusResource
        """
        return self.__status

    @property
    def alert(self) -> AlertResource:
        """
        AlertResource for handling alerts.

        :return: AlertResource
        """
        return self.__alert
