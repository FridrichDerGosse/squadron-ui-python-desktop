"""
<Description>.

| ``Path``: squadron_ui/models/_user_status.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 22.11.2026
| ``Authors``: LukasKrah
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class UserStatusData:
    """
    Represents a selected user status.
    """

    number: int
    name: str
    color: str
    select_color: str


class UserStatus(Enum):
    """
    Available user status.
    """

    value: UserStatusData

    STANDBY = UserStatusData(1, "1 - Standby", "#1976D2", "#2F3E4C")
    READY = UserStatusData(2, "2 - Ready", "#0097A7", "#2B4346")
    COMING = UserStatusData(3, "3 -Coming", "#00796B", "#2B3E3C")
    ONLINE = UserStatusData(4, "4 - Online", "#388E3C", "#344234")
    REQUEST = UserStatusData(5, "5 - Request", "#D500F9", "#4D2B53")
    OFFLINE = UserStatusData(6, "6 - Offline", "#D32F2F", "#4D3232")
    LEAVING = UserStatusData(7, "7 - Leaving", "#FF8F00", "#54422B")
    AWAY = UserStatusData(8, "8 - Away", "#00796B", "#2B3E3C")
    PAUSE = UserStatusData(9, "9 - Pause", "#E65100", "#50382B")
