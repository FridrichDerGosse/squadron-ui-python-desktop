"""
<Description>.

| ``Path``: squadron_ui/ui/_windows/_tray_window.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 22.11.2026
| ``Authors``: LukasKrah
"""

from customtkinter import CTk
import typing as tp

from .._views import DashboardView

if tp.TYPE_CHECKING:
    from tkinter import Event, Misc


class TrayWindow(CTk):
    """
    Small TopLevel TrayWindow with the core functionality of the program.
    """

    __slots__ = ("__on_focus_out_callback", "__dashboard_view")

    __on_focus_out_callback: tp.Callable[[Event[Misc]], None] | None

    __dashboard_view: DashboardView

    def __init__(
        self,
        *,
        title: str = "Squadron",
        on_focus_out_callback: tp.Callable[[Event[Misc]], None] | None = None,
    ) -> None:
        super().__init__()

        self.__on_focus_out_callback = on_focus_out_callback

        self.title(title)
        self.lift()
        self.focus_force()

        self.bind("<FocusOut>", self.__on_focus_out)

        # Views
        self.__dashboard_view = DashboardView(self)

        self.__dashboard_view.grid(row=0, column=0, sticky="NSEW")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)


    def __on_focus_out(self, event: Event[Misc]) -> None:
        if event.widget.winfo_toplevel() is not self:
            return

        self.after_idle(self.__check_focus, event)


    def __check_focus(self, event: Event[Misc]) -> None:
        if not self.winfo_exists():
            return

        focused = self.focus_displayof()

        if focused is None or focused.winfo_toplevel() is not self:
            self.destroy()
            if self.__on_focus_out_callback is not None:
                self.__on_focus_out_callback(event)
