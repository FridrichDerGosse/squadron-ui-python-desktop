"""
<Description>.

| ``Path``: squadron_ui/ui/_panels/_friends_panel.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""
from tkinter import Misc

from customtkinter import CTkFrame

from .._components import FriendsList


class FriendsPanel(CTkFrame):
    """FriendsPanel class"""

    def __init__(self, master: Misc) -> None:
        super().__init__(master)
        
        self.__friends_list = FriendsList(self)

        self.__friends_list.grid(row=0, column=0, sticky="nsew")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
