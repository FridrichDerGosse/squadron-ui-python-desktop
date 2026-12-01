"""
<Description>.

| ``Path``: squadron_ui/api/__init__.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

from ._api_client import ApiClient
from ._constants import ApiGetPaths, ApiMethods, ApiPostPaths, ApiSsePaths
from ._exceptions import SquadronApiError, SquadronApiHttpStatusError
from ._exceptions import SquadronApiInvalidCredentialsError
from ._exceptions import SquadronApiInvalidTokenError
from ._exceptions import SquadronApiUnhashablePasswordError
from ._exceptions import SquadronApiUserAlreadyRegisteredError
from ._exceptions import SquadronApiUserNotFoundError
from ._models import AlertResponse, AlertResponseList, ApiTokenType
from ._models import LoginResponse, RegisterResponse, StatusResponse
from ._models import StatusResponseList, UserResponse, UserResponseList
from ._resources import AlertResource, AuthResource, StatusResource, UserResource

__all__ = [
    "AlertResource",
    "AlertResponse",
    "AlertResponseList",
    "ApiClient",
    "ApiGetPaths",
    "ApiMethods",
    "ApiPostPaths",
    "ApiSsePaths",
    "ApiTokenType",
    "AuthResource",
    "LoginResponse",
    "RegisterResponse",
    "SquadronApiError",
    "SquadronApiHttpStatusError",
    "SquadronApiInvalidCredentialsError",
    "SquadronApiInvalidTokenError",
    "SquadronApiUnhashablePasswordError",
    "SquadronApiUserAlreadyRegisteredError",
    "SquadronApiUserNotFoundError",
    "StatusResource",
    "StatusResponse",
    "StatusResponseList",
    "UserResource",
    "UserResponse",
    "UserResponseList",
]
