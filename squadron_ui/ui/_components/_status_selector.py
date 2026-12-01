"""
<Description>.

| ``Path``: squadron_ui/ui/_components/_status_selector.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 01.12.2026
| ``Authors``: LukasKrah
"""

import typing as tp

from customtkinter import CTkButton, CTkFrame

from squadron_ui.models import UserStatus

if tp.TYPE_CHECKING:
    from tkinter import Event, Misc


class SelectorButton(CTkButton):
    __status: UserStatus
    __index: int
    __selected: bool
    __hovered: bool

    def __init__(
        self,
        master: tp.Any,
        index: int,
        status: UserStatus,
        select_callback: tp.Callable[[int], None],
        *args: tp.Any,
        **kwargs: tp.Any,
    ) -> None:
        if "bg_color" not in kwargs:
            kwargs["bg_color"] = self.cget("bg_color")

        self.__status = status
        self.__index = index
        self.__selected = False
        self.__hovered = False

        super().__init__(
            master,
            *args,
            text=status.value.name,
            fg_color=status.value.color,
            hover_color=status.value.color,
            border_width=3,
            border_color=kwargs["bg_color"],
            corner_radius=10,
            command=lambda: select_callback(self.__index),
            **kwargs,
        )

        self.bind("<Enter>", self.__on_enter)
        self.bind("<Leave>", self.__on_leave)

        self.__update_style()

    def __update_style(self) -> None:
        if self.__selected:
            self.configure(
                border_color=self.__status.value.color,
                fg_color=self.__status.value.color,
            )
        elif self.__hovered:
            self.configure(
                border_color=self.__status.value.color,
                fg_color=self.__status.value.select_color,
            )
        else:
            self.configure(
                border_color=self.__status.value.color,
                fg_color=self.cget("bg_color"),
            )

    def __on_enter(self, _event: Event) -> None:
        self.__hovered = True
        self.__update_style()

    def __on_leave(self, _event: Event) -> None:
        self.__hovered = False
        self.__update_style()

    def set_select(self, *, selected: bool) -> None:
        self.__selected = selected
        self.__update_style()


class StatusSelector(CTkFrame):
    __slots__ = ("__status_buttons",)

    __status_buttons: list[SelectorButton]
    __selected_state: int

    def __init__(self, master: Misc) -> None:
        super().__init__(master)

        bg_color: str = self.cget("fg_color")
        self.__selected_state = -1

        self.__status_buttons = []
        for index, status in enumerate(UserStatus):
            self.__status_buttons.append(
                SelectorButton(
                    master=self,
                    index=index,
                    status=status,
                    select_callback=self.__select_state,
                    bg_color=bg_color,
                )
            )

            self.__status_buttons[-1].grid(
                column=index % 3, row=index // 3, sticky="nsew", padx=2, pady=2
            )

        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(tuple(range(index // 3 + 1)), weight=1)

    def __select_state(self, state: int) -> None:
        if self.__selected_state in range(len(self.__status_buttons)):
            self.__status_buttons[self.__selected_state].set_select(selected=False)

        self.__selected_state = state

        if self.__selected_state in range(len(self.__status_buttons)):
            self.__status_buttons[self.__selected_state].set_select(selected=True)
