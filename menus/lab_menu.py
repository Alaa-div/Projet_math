"""Shared logic for running one laboratory module in the terminal."""

from education.catalog import Module
from utils import ui
from utils.errors import InputError


def ask_values(module: Module, defaults: dict | None = None) -> dict:
    """Prompt for every field of the module."""
    defaults = defaults or {}
    values = {}
    for field in module.fields:
        suffix = " (Enter = automatic)" if field.optional and field.placeholder == "auto" else ""
        values[field.name] = ui.ask_value(field.label + suffix, defaults.get(field.name, ""))
    return values


def choose_example(module: Module) -> dict | None:
    if not module.examples:
        return None
    ui.show_menu("Examples", [(str(i), label) for i, (label, _) in enumerate(module.examples, 1)] + [("0", "Cancel")])
    choice = ui.ask_choice([str(i) for i in range(len(module.examples) + 1)])
    return None if choice == "0" else module.examples[int(choice) - 1][1]


def run_module(module: Module, values: dict | None = None):
    """Run the module with `values` (asked if None). Returns the Report, or None if the input was invalid."""
    values = values if values is not None else ask_values(module)
    try:
        report = module.run(values)
    except InputError as exc:
        ui.error(str(exc))
        return None
    ui.console.print()
    ui.render_report(report)
    return report


def module_menu(module: Module) -> None:
    """Menu of one module: enter values, load an example, or go back."""
    options = [("1", "Enter my own values"), ("2", "Load an example"), ("0", "Back")]
    while True:
        ui.console.clear()
        ui.show_banner()
        ui.console.print(f"[bold]{module.title}[/]  [dim]({module.french})[/]\n[dim]{module.summary}[/]\n")
        ui.show_menu(module.title, options)
        choice = ui.ask_choice(["1", "2", "0"])
        if choice == "0":
            return
        values = None
        if choice == "2":
            values = choose_example(module)
            if values is None:
                continue
            ui.info("Example values: " + ", ".join(f"{k} = {v}" for k, v in values.items() if v != ""))
        run_module(module, values)
        ui.pause()
