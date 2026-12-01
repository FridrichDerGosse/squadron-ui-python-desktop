"""
API Resources.

| ``Path``: squadron_ui/api/_resources/__init__.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

from ._auth import AuthResource
from ._user import UserResource
from ._status import StatusResource
from ._alert import AlertResource

__all__ = ["AlertResource", "AuthResource", "StatusResource", "UserResource"]
