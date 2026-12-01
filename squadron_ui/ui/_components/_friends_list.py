"""
<Description>.

| ``Path``: squadron_ui/ui/_components/_friends_list.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

lazy from tkinter import Misc

from customtkinter import CTkScrollableFrame

from ._friend_row import FriendRow


class FriendsList(CTkScrollableFrame):
    def __init__(self, master: Misc) -> None:
        super().__init__(master, label_text="Your Squadron", label_anchor="w")

        self.__friends = []

        for name, status in [("Nilusink", "Online")] * 20:
            self.__friends.append(FriendRow(self, name=name, status=status))

            self.__friends[-1].grid(
                row=len(self.__friends) - 1, column=0, sticky="NSEW"
            )

            self.grid_rowconfigure(len(self.__friends) - 1, weight=1)
        self.grid_columnconfigure(0, weight=1)
