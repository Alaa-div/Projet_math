"""PPCM (least common multiple).

PPCM(a, b) is the smallest positive integer that is a multiple of both a and b
(by convention PPCM(a, 0) = 0). For non-zero a and b:
    PGCD(a, b) * PPCM(a, b) = |a * b|      so      PPCM(a, b) = |a * b| / PGCD(a, b).
Python integers have arbitrary precision, so |a*b| never overflows.
"""

from dataclasses import dataclass

from algorithms.euclid import EuclidResult, euclid
from algorithms.primes import FactorRow, factor_comparison


@dataclass(frozen=True)
class PpcmResult:
    a: int
    b: int
    euclid: EuclidResult
    gcd: int
    product: int                              # |a * b|
    ppcm: int
    factor_rows: tuple[FactorRow, ...] | None


def ppcm(a: int, b: int) -> PpcmResult:
    run = euclid(a, b)
    product = abs(a * b)
    value = 0 if a == 0 or b == 0 else product // run.gcd
    return PpcmResult(a, b, run, run.gcd, product, value, factor_comparison(a, b))
