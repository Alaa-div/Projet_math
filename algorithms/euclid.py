"""PGCD and Euclid's algorithm.

Principle: if a = b*q + r with 0 <= r < b, then PGCD(a, b) = PGCD(b, r).
Every common divisor of a and b divides r = a - b*q, and every common divisor
of b and r divides a = b*q + r. So both pairs have the same common divisors.
Repeating the division, the remainders strictly decrease, so one of them becomes 0;
the last non-zero remainder is the PGCD.

This is the single implementation of Euclid's algorithm in the project: the
extended algorithm, the modular inverse, RSA and Diffie-Hellman all build on it.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DivisionStep:
    """One Euclidean division: dividend = divisor * quotient + remainder."""

    index: int
    dividend: int
    divisor: int
    quotient: int
    remainder: int


@dataclass(frozen=True)
class EuclidResult:
    a: int
    b: int
    steps: tuple[DivisionStep, ...]
    gcd: int


def euclid(a: int, b: int) -> EuclidResult:
    """Run Euclid's algorithm on |a| and |b| and keep every division.

    Conventions: PGCD(a, b) = PGCD(|a|, |b|), PGCD(a, 0) = |a| and PGCD(0, 0) = 0.
    If |a| < |b| the first division has quotient 0, which simply swaps the pair.
    """
    dividend, divisor = abs(a), abs(b)
    steps: list[DivisionStep] = []
    while divisor != 0:
        quotient, remainder = divmod(dividend, divisor)
        steps.append(DivisionStep(len(steps) + 1, dividend, divisor, quotient, remainder))
        dividend, divisor = divisor, remainder
    return EuclidResult(a, b, tuple(steps), dividend)


def pgcd(a: int, b: int) -> int:
    """Return PGCD(a, b)."""
    return euclid(a, b).gcd


def are_coprime(a: int, b: int) -> bool:
    """True if PGCD(a, b) = 1."""
    return pgcd(a, b) == 1


def divides(a: int, b: int) -> bool:
    """True if a divides b (a | b). Zero only divides zero."""
    return b == 0 if a == 0 else b % a == 0
