"""Mathematics laboratory menu (Part I)."""

from education.catalog import modules_in
from menus.lab_menu import module_menu
from utils import ui


def run() -> None:
    modules = modules_in("mathematics")
    options = [(str(m.number), f"{m.title}  [dim]{m.french}[/]") for m in modules] + [("0", "Return to main menu")]
    valid = [str(m.number) for m in modules] + ["0"]
    while True:
        ui.console.clear()
        ui.show_banner()
        ui.show_menu("Mathematics Laboratory", options)
        choice = ui.ask_choice(valid)
        if choice == "0":
            return
        module_menu(next(m for m in modules if str(m.number) == choice))
