"""Errors that are meant to be shown to the user.

Only `InputError` messages are ever displayed by the web interface and the CLI.
Any other exception is treated as a bug and reported generically.
"""


class InputError(ValueError):
    """The user supplied a value that is invalid for the requested calculation."""
