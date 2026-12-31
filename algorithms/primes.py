"""Primality and factorization helpers.

They are support tools: RSA and Diffie-Hellman need to know whether p and q are
prime, and Euler's totient needs the prime factorization of n.

- Numbers up to 10**12 are tested by trial division (exact, and it finds a factor
  when the number is composite).
- Larger numbers use the Miller-Rabin test with the first 13 primes as bases, which
  is deterministic (always correct) below 3.3 * 10**24.
"""

import random
from dataclasses import dataclass
from math import isqrt

from algorithms.modexp import modular_power
from utils.errors import InputError

SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
DETERMINISTIC_LIMIT = 3_317_044_064_679_887_385_961_981
MAX_FACTORIZATION = 10 ** 12


def _miller_rabin_passes(n: int, base: int) -> bool:
    """True if n is a strong probable prime to the given base (n odd, n > base)."""
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = modular_power(base, d, n)
    if x in (1, n - 1):
        return True
    for _ in range(s - 1):
        x = (x * x) % n
        if x == n - 1:
            return True
    return False


def is_prime(n: int) -> bool:
    """Return True if n is prime (certain below 3.3 * 10**24, see module docstring)."""
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False
    return all(_miller_rabin_passes(n, base) for base in SMALL_PRIMES)


@dataclass(frozen=True)
class PrimalityResult:
    n: int
    is_prime: bool
    method: str                    # "trivial", "trial division" or "Miller-Rabin"
    certain: bool                  # False only for a probable prime above the deterministic limit
    smallest_factor: int | None    # a factor found when n is composite (trial division only)
    checked_up_to: int | None      # trial division: divisors tested up to this bound (sqrt n)


def check_primality(n: int) -> PrimalityResult:
    """Decide primality and say how it was decided (used in explanations)."""
    if n < 2:
        return PrimalityResult(n, False, "trivial", True, None, None)
    if n <= MAX_FACTORIZATION:
        bound = isqrt(n)
        divisor = 2
        while divisor <= bound:
            if n % divisor == 0:
                return PrimalityResult(n, False, "trial division", True, divisor, bound)
            divisor += 1 if divisor == 2 else 2
        return PrimalityResult(n, True, "trial division", True, None, bound)
    prime = is_prime(n)
    return PrimalityResult(n, prime, "Miller-Rabin", (not prime) or n < DETERMINISTIC_LIMIT, None, None)


def prime_factorization(n: int) -> dict[int, int]:
    """Return {prime: exponent} for n >= 1 (n = 1 gives {}). Limited to 10**12."""
    if n < 1:
        raise InputError("The number to factor must be at least 1.")
    if n > MAX_FACTORIZATION:
        raise InputError("This number is too large to factor by trial division (limit 10^12).")
    factors: dict[int, int] = {}
    remaining, divisor = n, 2
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            remaining //= divisor
        divisor += 1 if divisor == 2 else 2
    if remaining > 1:
        factors[remaining] = factors.get(remaining, 0) + 1
    return factors


def generate_prime(minimum: int = 100, maximum: int = 1000) -> int:
    """Return a random prime p with minimum <= p <= maximum (Python's `random`: for demos only)."""
    if minimum < 2 or maximum < minimum:
        raise InputError("Invalid range for a prime number.")
    span = maximum - minimum + 1
    start = random.randrange(span)
    for offset in range(span):
        candidate = minimum + (start + offset) % span
        if is_prime(candidate):
            return candidate
    raise InputError(f"There is no prime between {minimum} and {maximum}.")


@dataclass(frozen=True)
class FactorRow:
    prime: int
    exponent_a: int
    exponent_b: int


def factor_comparison(a: int, b: int) -> tuple[FactorRow, ...] | None:
    """Prime factorizations of |a| and |b| side by side, or None if not available (zero or too large)."""
    a, b = abs(a), abs(b)
    if a == 0 or b == 0 or max(a, b) > MAX_FACTORIZATION:
        return None
    fa, fb = prime_factorization(a), prime_factorization(b)
    return tuple(FactorRow(p, fa.get(p, 0), fb.get(p, 0)) for p in sorted(set(fa) | set(fb)))
