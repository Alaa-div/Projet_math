"""Linear Diophantine equation  a*x + b*y = c  (integer unknowns x, y).

Let g = PGCD(a, b).
  - Solutions exist if and only if g divides c.
  - If g | c, Bézout gives a*u + b*v = g, so (x0, y0) = (u*c/g, v*c/g) is a particular solution.
  - General solution (a, b ≠ 0):   x = x0 + k*(b/g),   y = y0 - k*(a/g),   k in Z.
    Proof: subtract a*x0 + b*y0 = c. With a' = a/g, b' = b/g (coprime):
    a'(x - x0) = -b'(y - y0). So a' divides b'(y - y0), hence a' | (y - y0) by Gauss,
    i.e. y - y0 = -k*a', and then x - x0 = k*b'.
"""

from dataclasses import dataclass

from algorithms.bezout import BezoutResult, bezout
from algorithms.euclid import divides, pgcd


@dataclass(frozen=True)
class DiophantineResult:
    a: int
    b: int
    c: int
    gcd: int
    solvable: bool
    kind: str                                # "both" (a, b ≠ 0), "a_zero", "b_zero" or "both_zero"
    particular: tuple[int, int] | None       # (x0, y0)
    direction: tuple[int, int] | None        # (dx, dy): solutions are (x0 + k*dx, y0 + k*dy)
    bezout: BezoutResult | None              # only when a and b are both non-zero
    reduced: tuple[int, int, int] | None     # (a/g, b/g, c/g) when solvable


def solve_diophantine(a: int, b: int, c: int) -> DiophantineResult:
    """Solve a*x + b*y = c in integers, covering every special case of zero coefficients."""
    g = pgcd(a, b)
    if a == 0 and b == 0:
        if c == 0:   # 0 = 0: every pair works
            return DiophantineResult(a, b, c, 0, True, "both_zero", (0, 0), None, None, None)
        return DiophantineResult(a, b, c, 0, False, "both_zero", None, None, None, None)
    if b == 0:       # a*x = c : x is fixed, y is free
        ok = divides(a, c)
        return DiophantineResult(a, b, c, g, ok, "b_zero", (c // a, 0) if ok else None,
                                 (0, 1) if ok else None, None, None)
    if a == 0:       # b*y = c : y is fixed, x is free
        ok = divides(b, c)
        return DiophantineResult(a, b, c, g, ok, "a_zero", (0, c // b) if ok else None,
                                 (1, 0) if ok else None, None, None)
    derivation = bezout(a, b)
    if c % g != 0:
        return DiophantineResult(a, b, c, g, False, "both", None, None, derivation, None)
    scale = c // g
    return DiophantineResult(a, b, c, g, True, "both", (derivation.x * scale, derivation.y * scale),
                             (b // g, -(a // g)), derivation, (a // g, b // g, c // g))


def solution_for(result: DiophantineResult, k: int) -> tuple[int, int]:
    """Return the solution number k of the general solution."""
    if not result.solvable or result.particular is None or result.direction is None:
        raise ValueError("This equation has no one-parameter family of solutions.")
    (x0, y0), (dx, dy) = result.particular, result.direction
    return x0 + k * dx, y0 + k * dy


def solutions_in_range(result: DiophantineResult, k_min: int, k_max: int) -> list[tuple[int, int, int]]:
    """Return [(k, x, y)] for k from k_min to k_max."""
    return [(k, *solution_for(result, k)) for k in range(k_min, k_max + 1)]


def nonnegative_solutions(result: DiophantineResult, limit: int = 50):
    """For a, b > 0: the solutions with x >= 0 and y >= 0 (always finitely many).

    Returns (count, k_min, k_max, first `limit` triples (k, x, y)) or None if not applicable.
    """
    if not (result.solvable and result.kind == "both" and result.a > 0 and result.b > 0):
        return None
    (x0, y0), (dx, dy) = result.particular, result.direction
    k_min = -(x0 // dx)                                       # ceil(-x0 / dx) with dx > 0
    k_max = y0 // (-dy)                                       # floor(y0 / (a/g)) with -dy > 0
    if k_min > k_max:
        return 0, k_min, k_max, []
    triples = [(k, *solution_for(result, k)) for k in range(k_min, min(k_max, k_min + limit - 1) + 1)]
    return k_max - k_min + 1, k_min, k_max, triples
