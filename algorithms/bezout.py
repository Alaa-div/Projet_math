"""Bézout's identity and the extended Euclidean algorithm.

Bézout: for integers a, b there exist integers x, y with a*x + b*y = PGCD(a, b).

Method (back-substitution). With r0 = |a|, r1 = |b| and the divisions
    r(i-1) = q(i) * r(i) + r(i+1)        (i = 1, ..., n; r(n+1) = 0; PGCD = r(n))
the last useful division gives   PGCD = r(n-2) - q(n-1) * r(n-1).
We then replace r(n-1) using the previous division, then r(n-2), and so on,
until PGCD is written as a combination of r0 and r1.
"""

from dataclasses import dataclass

from algorithms.euclid import DivisionStep, EuclidResult, euclid


@dataclass(frozen=True)
class Combination:
    """PGCD = u * first + v * second, obtained from the division `via`."""

    first: int
    second: int
    u: int
    v: int
    via: DivisionStep


@dataclass(frozen=True)
class BezoutResult:
    a: int
    b: int
    gcd: int
    x: int
    y: int
    euclid: EuclidResult
    combinations: tuple[Combination, ...]

    @property
    def verified(self) -> bool:
        """True if a*x + b*y = PGCD(a, b)."""
        return self.a * self.x + self.b * self.y == self.gcd


def bezout(a: int, b: int) -> BezoutResult:
    """Return PGCD(a, b) with Bézout coefficients x, y and the whole derivation."""
    run = euclid(a, b)
    steps = run.steps
    n = len(steps)
    remainders = [abs(a), abs(b)] + [step.remainder for step in steps]  # r0, r1, ..., r(n+1)
    combinations: list[Combination] = []

    if n == 0:            # b = 0: PGCD = |a| = 1*|a| + 0*0
        u, v = 1, 0
    elif n == 1:          # r0 = q*r1: PGCD = r1 = 0*r0 + 1*r1
        u, v = 0, 1
    else:
        # Last useful division (number n-1):  PGCD = 1*r(n-2) + (-q(n-1))*r(n-1)
        u, v = 1, -steps[n - 2].quotient
        combinations.append(Combination(remainders[n - 2], remainders[n - 1], u, v, steps[n - 2]))
        # Substitute r(s+1) = r(s-1) - q(s)*r(s) for s = n-2, ..., 1.
        for s in range(n - 2, 0, -1):
            q = steps[s - 1].quotient
            u, v = v, u - q * v
            combinations.append(Combination(remainders[s - 1], remainders[s], u, v, steps[s - 1]))

    # The computation used |a| and |b|; restore the signs of a and b.
    x = u if a >= 0 else -u
    y = v if b >= 0 else -v
    return BezoutResult(a, b, run.gcd, x, y, run, tuple(combinations))
