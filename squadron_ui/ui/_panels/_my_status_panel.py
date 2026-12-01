"""
<Description>.

| ``Path``: squadron_ui/ui/_panels/_my_status_panel.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

lazy from tkinter import Misc

from customtkinter import CTkFrame, CTkLabel

from .._components import StatusSelector, UserProfileCard


class MyStatusPanel(CTkFrame):
    def __init__(self, master: Misc) -> None:
        super().__init__(master)

        self.__header = CTkLabel(self, text="Your Status")
        self.__user_profile_card = UserProfileCard(self)
        self.__status_selector = StatusSelector(self)

        self.__header.grid(row=0, column=0, sticky="NSEW")
        self.__user_profile_card.grid(row=1, column=0, sticky="NSEW")
        self.__status_selector.grid(row=2, column=0, sticky="NSEW")

        self.grid_rowconfigure((1, 2), weight=1, uniform="equal_rows")
        self.grid_columnconfigure(0, weight=1)
