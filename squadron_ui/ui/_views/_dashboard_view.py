"""
<Description>.

| ``Path``: squadron_ui/ui/_views/_dashboard_view.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from customtkinter import CTkFrame




from .._panels import MyStatusPanel, FriendsPanel

if tp.TYPE_CHECKING:
    from tkinter import Misc


class DashboardView(CTkFrame):
    """DashboardView class"""

    __my_status_panel: MyStatusPanel
    __friends_panel: FriendsPanel

    def __init__(self, master: Misc) -> None:
        super().__init__(master)

        self.__my_status_panel = MyStatusPanel(self)
        self.__friends_panel = FriendsPanel(self)

        self.__my_status_panel.grid(row=0, column=0, sticky="NSEW")
        self.__friends_panel.grid(row=0, column=1, sticky="NSEW")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure((0, 1), weight=1, uniform="equal_cols")
