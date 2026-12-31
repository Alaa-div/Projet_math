"""Diffie-Hellman key exchange (educational simulation).

Public parameters: a prime p and a generator g.   Private values: a (Alice), b (Bob).
Public values:     A = g^a mod p,  B = g^b mod p   (these are exchanged).
Shared secrets:    S_A = B^a mod p,  S_B = A^b mod p.
Both equal g^(a*b) mod p, because (g^b)^a = g^(a*b) = (g^a)^b.

Diffie-Hellman is a key-exchange protocol, not an encryption algorithm, and without
authentication it is vulnerable to a man-in-the-middle attack.
"""

import random
from dataclasses import dataclass

from algorithms.modexp import ModExpResult, modular_power, modular_power_trace
from algorithms.primes import MAX_FACTORIZATION, PrimalityResult, check_primality, generate_prime, prime_factorization
from utils.errors import InputError


@dataclass(frozen=True)
class DHExchange:
    p: int
    g: int
    a: int
    b: int
    A: int
    B: int
    secret_alice: int
    secret_bob: int
    p_primality: PrimalityResult
    power_A: ModExpResult
    power_B: ModExpResult
    power_secret_alice: ModExpResult
    power_secret_bob: ModExpResult
    shared_direct: ModExpResult      # g^(a*b) mod p, computed directly as a cross-check
    order_g: int | None              # multiplicative order of g modulo p (None if p-1 is too large to factor)
    primitive_root: bool | None
    warnings: tuple[str, ...]

    @property
    def secrets_match(self) -> bool:
        return self.secret_alice == self.secret_bob


def multiplicative_order(g: int, p: int) -> int | None:
    """Smallest k >= 1 with g^k ≡ 1 (mod p), for a prime p (None if p - 1 cannot be factored here)."""
    if p - 1 > MAX_FACTORIZATION:
        return None
    order = p - 1
    for prime in prime_factorization(p - 1):
        while order % prime == 0 and modular_power(g, order // prime, p) == 1:
            order //= prime
    return order


def suggest_parameters(minimum: int = 100, maximum: int = 1000) -> dict[str, int]:
    """A random prime p, its smallest primitive root g, and random private values a and b."""
    p = generate_prime(minimum, maximum)
    g = next(candidate for candidate in range(2, p - 1) if multiplicative_order(candidate, p) == p - 1)
    return {"p": p, "g": g, "a": random.randint(2, p - 2), "b": random.randint(2, p - 2)}


def run_diffie_hellman(p: int, g: int, a: int, b: int) -> DHExchange:
    """Validate the inputs and simulate the whole exchange."""
    report = check_primality(p)
    if not report.is_prime:
        detail = (f" (divisible by {report.smallest_factor})" if report.smallest_factor else "")
        raise InputError(f"p = {p} is not prime{detail}. Diffie-Hellman needs a prime modulus.")
    if p < 5:
        raise InputError("p must be at least 5 (smaller primes leave no valid generator).")
    if not 2 <= g <= p - 2:
        raise InputError(f"The generator g must satisfy 2 ≤ g ≤ p − 2 = {p - 2} (g = 1 and g = p − 1 are trivial).")
    for name, value in (("a", a), ("b", b)):
        if not 1 <= value <= p - 2:
            raise InputError(f"The private value {name} must satisfy 1 ≤ {name} ≤ p − 2 = {p - 2}.")

    pow_A = modular_power_trace(g, a, p)
    pow_B = modular_power_trace(g, b, p)
    big_a, big_b = pow_A.result, pow_B.result
    pow_sa = modular_power_trace(big_b, a, p)
    pow_sb = modular_power_trace(big_a, b, p)
    direct = modular_power_trace(g, a * b, p)

    order = multiplicative_order(g, p)
    primitive = None if order is None else order == p - 1
    warnings = []
    if order is None:
        warnings.append("p − 1 is too large to factor here, so the quality of g (primitive root) was not checked.")
    elif not primitive:
        warnings.append(f"g = {g} has order {order}, smaller than p − 1 = {p - 1}: it is not a primitive root. "
                        f"A and B can only take {order} different values, which makes the secret easier to guess.")
    if 1 in (a, b):
        warnings.append("A private value equal to 1 makes the public value equal to g: it hides nothing.")
    if 1 in (big_a, big_b):
        warnings.append("A public value equal to 1 forces the shared secret to be 1: choose other private values.")
    return DHExchange(p, g, a, b, big_a, big_b, pow_sa.result, pow_sb.result, report,
                      pow_A, pow_B, pow_sa, pow_sb, direct, order, primitive, tuple(warnings))
