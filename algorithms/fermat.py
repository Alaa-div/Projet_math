"""Petit théorème de Fermat.

    If p is prime and p does not divide a, then  a^(p-1) ≡ 1 (mod p).
    Equivalent form (valid for every integer a when p is prime):  a^p ≡ a (mod p).

Both hypotheses matter: p must be prime, and p must not divide a (if p | a, then
a^(p-1) ≡ 0). The converse is false: some composite numbers (Fermat pseudoprimes,
e.g. 341 for the base 2) also satisfy a^(n-1) ≡ 1.
(This is Fermat's *little* theorem, not Fermat's Last Theorem.)
"""

from dataclasses import dataclass

from algorithms.euclid import pgcd
from algorithms.modexp import ModExpResult, modular_power, modular_power_trace
from algorithms.primes import PrimalityResult, check_primality
from utils.errors import InputError

MAX_POWER_TABLE = 60     # list a^k mod p for k = 1..p-1 only when p is small


@dataclass(frozen=True)
class FermatResult:
    p: int
    a: int
    a_mod_p: int
    primality: PrimalityResult
    p_divides_a: bool
    gcd_a_p: int
    applicable: bool                     # p prime and p does not divide a
    power_pm1: ModExpResult              # a^(p-1) mod p
    power_p: ModExpResult                # a^p mod p
    holds_pm1: bool                      # a^(p-1) ≡ 1 (mod p)
    holds_p: bool                        # a^p ≡ a (mod p)
    pseudoprime: bool                    # p composite although a^(p-1) ≡ 1 (mod p)
    powers: tuple[tuple[int, int], ...] | None   # (k, a^k mod p) for k = 1..p-1 (small p)
    order: int | None                    # smallest k >= 1 with a^k ≡ 1 (visible in `powers`)


def fermat(p: int, a: int) -> FermatResult:
    """Check Fermat's little theorem for the pair (p, a)."""
    if p < 2:
        raise InputError("p must be at least 2.")
    primality = check_primality(p)
    a_mod_p = a % p
    power_pm1 = modular_power_trace(a, p - 1, p)
    power_p = modular_power_trace(a, p, p)
    powers = order = None
    if p <= MAX_POWER_TABLE:
        powers = tuple((k, modular_power(a, k, p)) for k in range(1, p))
        order = next((k for k, value in powers if value == 1 % p), None)
    holds_pm1 = power_pm1.result == 1 % p
    return FermatResult(
        p=p, a=a, a_mod_p=a_mod_p, primality=primality, p_divides_a=a_mod_p == 0,
        gcd_a_p=pgcd(a, p), applicable=primality.is_prime and a_mod_p != 0,
        power_pm1=power_pm1, power_p=power_p, holds_pm1=holds_pm1,
        holds_p=power_p.result == a_mod_p,
        pseudoprime=(not primality.is_prime) and holds_pm1,
        powers=powers, order=order)
