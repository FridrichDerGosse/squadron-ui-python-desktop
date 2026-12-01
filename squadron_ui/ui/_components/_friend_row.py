"""
<Description>.

| ``Path``: squadron_ui/ui/_components/_friend_row.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

lazy from tkinter import Misc

from customtkinter import CTkFrame, CTkLabel


class FriendRow(CTkFrame):
    def __init__(self, master: Misc, name: str, status: str) -> None:
        super().__init__(master)

        self.__name_label = CTkLabel(self, text=name)
        self.__status_label = CTkLabel(self, text=status)

        self.__name_label.grid(row=0, column=0, sticky="NSEW")
        self.__status_label.grid(row=0, column=1, sticky="NSEW")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)
