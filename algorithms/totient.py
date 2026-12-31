"""Indicatrice d'Euler φ(n): the number of integers k with 1 <= k <= n and PGCD(k, n) = 1.

If n = p1^e1 * ... * pr^er (distinct primes), then
    φ(n) = n * (1 - 1/p1) * ... * (1 - 1/pr) = product of p_i^(e_i - 1) * (p_i - 1).
In particular φ(p) = p - 1 for a prime p, and φ(p*q) = (p - 1)(q - 1) for distinct primes
p, q: this is the value RSA uses.
"""

from dataclasses import dataclass

from algorithms.euclid import pgcd
from algorithms.primes import MAX_FACTORIZATION, prime_factorization
from utils.errors import InputError

MAX_LIST = 200     # list the coprime integers only for n <= 200


@dataclass(frozen=True)
class FactorTerm:
    prime: int
    exponent: int
    term: int          # p^(e-1) * (p-1)


@dataclass(frozen=True)
class TotientResult:
    n: int
    terms: tuple[FactorTerm, ...]
    phi: int                                   # from the product formula
    phi_by_ratio: int                          # from n * product(1 - 1/p), in exact integers
    coprime_integers: tuple[int, ...] | None   # integers in 1..n coprime with n (small n only)


def euler_phi(n: int) -> TotientResult:
    """Compute φ(n) from the prime factorization of n (1 <= n <= 10**12)."""
    if n < 1:
        raise InputError("n must be at least 1.")
    if n > MAX_FACTORIZATION:
        raise InputError("n is too large to factor by trial division in this tool (limit 10^12).")
    terms = tuple(FactorTerm(p, e, p ** (e - 1) * (p - 1)) for p, e in prime_factorization(n).items())
    phi = 1
    for term in terms:
        phi *= term.term
    ratio = n
    for term in terms:
        ratio = ratio // term.prime * (term.prime - 1)    # exact: p divides the running value
    coprimes = tuple(k for k in range(1, n + 1) if pgcd(k, n) == 1) if n <= MAX_LIST else None
    return TotientResult(n, terms, phi, ratio, coprimes)
