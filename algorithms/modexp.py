"""Modular exponentiation by square-and-multiply.

To compute base^exponent mod m without building the huge number base^exponent,
write the exponent in binary, exponent = sum(e_i * 2^i), and use
    base^exponent = product of base^(2^i) over the bits with e_i = 1.
Each power base^(2^i) is obtained from the previous one by squaring, and every
product is reduced modulo m, so numbers never exceed m^2.

`modular_power` returns the number; `modular_power_trace` also returns the table
of steps. Both use the same loop.
"""

from dataclasses import dataclass

from utils.errors import InputError

MAX_TRACE_BITS = 256   # longer exponents are computed but their table is not recorded


@dataclass(frozen=True)
class ModExpRow:
    index: int      # i: position of the bit (0 = least significant)
    bit: int        # e_i
    power: int      # base^(2^i) mod m
    result: int     # partial product after processing bit i


@dataclass(frozen=True)
class ModExpResult:
    base: int
    exponent: int
    modulus: int
    reduced_base: int
    binary: str
    rows: tuple[ModExpRow, ...]
    result: int
    traced: bool


def _check(exponent: int, modulus: int) -> None:
    if modulus < 1:
        raise InputError("The modulus must be a positive integer.")
    if exponent < 0:
        raise InputError("The exponent must be a non-negative integer.")


def _square_and_multiply(base: int, exponent: int, modulus: int, rows: list[ModExpRow] | None) -> int:
    result = 1 % modulus
    power = base % modulus
    index = 0
    remaining = exponent
    while remaining > 0:
        bit = remaining & 1
        if bit:
            result = (result * power) % modulus
        if rows is not None:
            rows.append(ModExpRow(index, bit, power, result))
        power = (power * power) % modulus
        remaining >>= 1
        index += 1
    return result


def modular_power(base: int, exponent: int, modulus: int) -> int:
    """Return base**exponent mod modulus."""
    _check(exponent, modulus)
    return _square_and_multiply(base, exponent, modulus, None)


def modular_power_trace(base: int, exponent: int, modulus: int) -> ModExpResult:
    """Return base**exponent mod modulus together with the square-and-multiply table."""
    _check(exponent, modulus)
    traced = exponent.bit_length() <= MAX_TRACE_BITS
    rows: list[ModExpRow] | None = [] if traced else None
    result = _square_and_multiply(base, exponent, modulus, rows)
    return ModExpResult(base, exponent, modulus, base % modulus, bin(exponent)[2:],
                        tuple(rows or ()), result, traced)
