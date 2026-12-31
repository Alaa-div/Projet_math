"""Structured, interface-independent explanations.

Algorithms return numbers; the `education` package turns them into a `Report`:
headline answer, ordered steps (formula, values, result, explanation, optional table or grid),
verification checks and warnings. The CLI and the website both render a Report, so
there is a single source of explanations.
"""

from dataclasses import asdict, dataclass, field, is_dataclass


@dataclass
class Table:
    title: str
    columns: list[str]
    rows: list[list[str]]
    caption: str = ""
    highlight: list[tuple[int, int]] = field(default_factory=list)   # (row, column) cells to emphasize
    stepper: bool = False       # the web UI lets the user reveal rows one at a time
    collapsed: bool = False     # shown folded by default


@dataclass
class GridItem:
    label: str
    note: str = ""
    mark: bool = False


@dataclass
class Grid:
    title: str
    items: list[GridItem]
    legend_marked: str
    legend_other: str


@dataclass
class Step:
    title: str
    formula: str = ""
    result: str = ""
    explanation: str = ""
    table: Table | None = None
    grid: Grid | None = None
    visibility: str = ""        # Diffie-Hellman: "public", "private", "exchanged" or "shared"
    owner: str = ""             # Diffie-Hellman: "alice", "bob" or "both"


@dataclass
class Check:
    statement: str
    holds: bool


@dataclass
class Report:
    title: str
    answer: list[tuple[str, str]]
    steps: list[Step]
    checks: list[Check] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    data: dict = field(default_factory=dict)      # raw values (ints) for programs and tests


def _plain(value):
    """Convert to JSON-safe data. Integers become strings so no precision is lost in JavaScript."""
    if is_dataclass(value) and not isinstance(value, type):
        return _plain(asdict(value))
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return str(value)


def report_to_dict(report: Report) -> dict:
    """Serialize a Report for JSON."""
    return _plain(report)


# ---- Text helpers shared by the explanation builders ---------------------------

def paren(n: int) -> str:
    """Negative numbers get parentheses inside expressions: 5 -> '5', -2 -> '(-2)'."""
    return f"({n})" if n < 0 else str(n)


def combination(u: int, first, v: int, second) -> str:
    """'u × first + v × second' with sensible parentheses."""
    return f"{paren(u)} × {first} + {paren(v)} × {second}"


def division_line(dividend: int, divisor: int, quotient: int, remainder: int) -> str:
    return f"{dividend} = {divisor} × {quotient} + {remainder}"


def yes_no(flag: bool) -> str:
    return "yes" if flag else "no"
