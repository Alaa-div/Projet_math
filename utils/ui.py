"""Terminal user interface helpers (Rich). Display and input only: no mathematics.

Text coming from reports is wrapped in `Text`, so characters such as [ ] are shown literally.
"""

from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text

from education.report import Report

console = Console(highlight=False)

COLOR_TITLE = "cyan"
COLOR_SUCCESS = "green"
COLOR_ERROR = "red"
COLOR_WARNING = "yellow"


def show_banner() -> None:
    title = f"[bold {COLOR_TITLE}]CryptoLab[/]\n[dim]Mathematics and Cryptography Laboratory[/]"
    console.print(Panel(Align.center(title), border_style=COLOR_TITLE, padding=(1, 4)))


def show_menu(title: str, options: list[tuple[str, str]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column(justify="right", style=f"bold {COLOR_TITLE}")
    table.add_column()
    for key, label in options:
        table.add_row(key, label)
    console.print(Panel(table, title=title, border_style=COLOR_TITLE))


def ask_choice(valid_choices: list[str]) -> str:
    """Prompt until the user enters one of the valid choices."""
    while True:
        choice = Prompt.ask("[bold]Your choice[/]").strip()
        if choice in valid_choices:
            return choice
        error("Invalid choice. Please select one of the listed options.")


def ask_value(label: str, default: str = "") -> str:
    """Ask for a raw value; validation is done by the calculation itself (utils.validation)."""
    return Prompt.ask(f"[bold]{label}[/]", default=default, show_default=bool(default)).strip()


def ask_yes_no(prompt: str) -> bool:
    return Confirm.ask(f"[bold]{prompt}[/]", default=False)


def success(message: str) -> None:
    console.print(Text("[✔] ", style=COLOR_SUCCESS) + Text(message))


def error(message: str) -> None:
    console.print(Text("[✘] ", style=COLOR_ERROR) + Text(message))


def info(message: str) -> None:
    console.print(Text("[i] ", style=COLOR_WARNING) + Text(message))


def pause() -> None:
    Prompt.ask("\n[dim]Press Enter to continue[/]", default="", show_default=False)


def show_panel(title: str, body: str, style: str = COLOR_TITLE) -> None:
    console.print(Panel(Text(body), title=title, border_style=style, padding=(1, 2)))


# ---- Report rendering ---------------------------------------------------------------

def _render_table(table) -> None:
    out = Table(title=table.title, header_style=f"bold {COLOR_TITLE}", caption=table.caption or None)
    for column in table.columns:
        out.add_column(column, overflow="fold")
    marked = set(table.highlight)
    for r, row in enumerate(table.rows):
        out.add_row(*(Text(cell, style="bold green" if (r, c) in marked else "") for c, cell in enumerate(row)))
    console.print(out)


def _render_grid(grid) -> None:
    text = Text()
    for item in grid.items:
        label = item.label + (f"→{item.note}" if item.note else "")
        text.append(label + "  ", style="bold green" if item.mark else "dim")
    console.print(Panel(text, title=f"{grid.title}   [green]{grid.legend_marked}[/] / [dim]{grid.legend_other}[/]",
                        border_style="dim"))


def render_report(report: Report) -> None:
    """Show the answer, every step with its formula and explanation, the checks and the warnings."""
    answer = Table(show_header=False, box=None, padding=(0, 2))
    answer.add_column(style="bold")
    answer.add_column(overflow="fold")
    for label, value in report.answer:
        answer.add_row(Text(label), Text(value, style="bold green"))
    console.print(Panel(answer, title=report.title, border_style=COLOR_SUCCESS))
    for warning in report.warnings:
        console.print(Text("[!] ", style=COLOR_WARNING) + Text(warning, style=COLOR_WARNING))
    for step in report.steps:
        console.print()
        console.print(Text(step.title, style=f"bold {COLOR_TITLE}"))
        if step.formula:
            console.print(Text("    " + step.formula, style="cyan"))
        if step.result:
            console.print(Text("    " + step.result, style="bold green"))
        if step.explanation:
            console.print(Text("    " + step.explanation, style="dim"))
        if step.table is not None:
            _render_table(step.table)
        if step.grid is not None:
            _render_grid(step.grid)
    if report.checks:
        console.print()
        console.print(Text("Verification", style=f"bold {COLOR_TITLE}"))
        for check in report.checks:
            mark, color = ("✔", COLOR_SUCCESS) if check.holds else ("✘", COLOR_ERROR)
            console.print(Text(f"  {mark} ", style=color) + Text(check.statement))
