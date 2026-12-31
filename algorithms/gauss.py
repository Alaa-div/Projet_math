"""Théorème (lemme) de Gauss.

    If a divides b*c and PGCD(a, b) = 1, then a divides c.

Proof (the one the code follows): PGCD(a, b) = 1, so Bézout gives a*x + b*y = 1.
Multiply by c:  c = a*c*x + b*c*y.  The first term is a multiple of a, and b*c = a*k
is a multiple of a too, so  c = a*(c*x + k*y)  : a divides c.

The hypothesis "PGCD(a, b) = 1" cannot be dropped: 6 divides 4*3 = 12 but not 3.
This module is the Gauss used to prove the general solution of ax + by = c.
"""

from dataclasses import dataclass

from algorithms.bezout import BezoutResult, bezout
from algorithms.euclid import divides
from utils.errors import InputError


@dataclass(frozen=True)
class GaussResult:
    a: int
    b: int
    c: int
    product: int                       # b * c
    a_divides_product: bool
    gcd_ab: int
    coprime: bool
    hypotheses_hold: bool              # a | bc and PGCD(a, b) = 1
    conclusion_holds: bool             # a | c (checked directly)
    bezout: BezoutResult
    quotient: int | None               # k with b*c = a*k (when a | bc)
    witness: int | None                # w with c = a*w, built from the proof (when hypotheses hold)


def gauss_theorem(a: int, b: int, c: int) -> GaussResult:
    """Test the hypotheses of Gauss's theorem on (a, b, c) and apply the theorem."""
    if a == 0:
        raise InputError("a must be non-zero: 'a divides b*c' is only meaningful for a ≠ 0.")
    product = b * c
    a_divides_product = divides(a, product)
    derivation = bezout(a, b)
    coprime = derivation.gcd == 1
    quotient = product // a if a_divides_product else None
    witness = derivation.x * c + quotient * derivation.y if (coprime and a_divides_product) else None
    return GaussResult(a, b, c, product, a_divides_product, derivation.gcd, coprime,
                       coprime and a_divides_product, divides(a, c), derivation, quotient, witness)
