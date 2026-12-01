"""
<Description>.

| ``Path``: squadron_ui/ui/_components/_user_profile_card.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

lazy from tkinter import Misc

from customtkinter import CTkFrame, CTkLabel


class UserProfileCard(CTkFrame):
    def __init__(self, master: Misc) -> None:
        super().__init__(master)

        self.__user_image = CTkLabel(self, text="IMAGE", anchor="w")
        self.__user_name = CTkLabel(self, text="Example Name", anchor="w")
        self.__user_status = CTkLabel(self, text="Example Status", anchor="w")

        self.__user_image.grid(row=0, column=0, rowspan=2, sticky="NSEW")
        self.__user_name.grid(row=0, column=1, sticky="NSEW")
        self.__user_status.grid(row=1, column=1, sticky="NSEW")

        self.grid_rowconfigure((0, 1), weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=4)
