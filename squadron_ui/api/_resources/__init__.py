"""
API Resources.

| ``Path``: squadron_ui/api/_resources/__init__.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

from ._alert import AlertResource
from ._auth import AuthResource
from ._status import StatusResource
from ._user import UserResource

__all__ = ["AlertResource", "AuthResource", "StatusResource", "UserResource"]
