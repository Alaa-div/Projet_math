"""Input validation shared by the CLI and the web application.

Values can arrive as Python ints (JSON) or as strings (forms, terminal).
Everything is converted to an exact Python `int`: floats and booleans are rejected,
so that no precision is ever lost.
"""

import re

from utils.errors import InputError

MAX_DIGITS = 60          # general limit: |value| < 10**60
_INTEGER = re.compile(r"[+-]?[0-9]+")


def parse_integer(value, label: str, minimum: int | None = None, maximum: int | None = None) -> int:
    """Return `value` as an int or raise InputError with a readable message."""
    if value is None or (isinstance(value, str) and value.strip() == ""):
        raise InputError(f"{label} is required.")
    if isinstance(value, bool) or isinstance(value, float):
        raise InputError(f"{label} must be a whole number.")
    if isinstance(value, str):
        text = value.strip().replace(" ", "")
        if not _INTEGER.fullmatch(text):
            raise InputError(f"{label} must be a whole number (digits only, for example 252 or -15).")
        if len(text.lstrip("+-")) > MAX_DIGITS:
            raise InputError(f"{label} is too large (at most {MAX_DIGITS} digits).")
        number = int(text)
    elif isinstance(value, int):
        number = value
        if len(str(abs(number))) > MAX_DIGITS:
            raise InputError(f"{label} is too large (at most {MAX_DIGITS} digits).")
    else:
        raise InputError(f"{label} must be a whole number.")
    if minimum is not None and number < minimum:
        raise InputError(f"{label} must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise InputError(f"{label} must be at most {maximum}.")
    return number


def parse_optional_integer(value, label: str, minimum: int | None = None, maximum: int | None = None) -> int | None:
    """Like parse_integer, but an empty value means 'not provided' (None)."""
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return None
    return parse_integer(value, label, minimum, maximum)
