"""Modular inverse.

x is an inverse of a modulo n if a*x ≡ 1 (mod n).
It exists if and only if PGCD(a, n) = 1:
  - if a*x - n*k = 1 for some integers x, k, then any common divisor of a and n divides 1;
  - conversely, if PGCD(a, n) = 1, Bézout gives a*u + n*v = 1, hence a*u ≡ 1 (mod n).
The inverse is the Bézout coefficient u reduced modulo n (to get a representative in 0..n-1).
"""

from dataclasses import dataclass

from algorithms.bezout import BezoutResult, bezout
from utils.errors import InputError


@dataclass(frozen=True)
class InverseResult:
    a: int
    n: int
    reduced: int               # a mod n
    bezout: BezoutResult       # Bézout identity for (a mod n, n)
    exists: bool
    coefficient: int | None    # raw Bézout coefficient u of a mod n
    inverse: int | None        # u mod n, in 0..n-1

    @property
    def verified(self) -> bool:
        return self.inverse is not None and (self.a * self.inverse) % self.n == 1


def modular_inverse(a: int, n: int) -> InverseResult:
    """Return the inverse of a modulo n (n >= 2) with the whole derivation."""
    if n < 2:
        raise InputError("The modulus n must be at least 2.")
    reduced = a % n
    derivation = bezout(reduced, n)
    if derivation.gcd != 1:
        return InverseResult(a, n, reduced, derivation, False, None, None)
    return InverseResult(a, n, reduced, derivation, True, derivation.x, derivation.x % n)
