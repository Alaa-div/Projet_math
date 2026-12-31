"""Educational RSA on integers (no text encoding).

Key generation: n = p*q, φ(n) = (p-1)(q-1), 1 < e < φ(n) with PGCD(e, φ(n)) = 1,
d = e^(-1) mod φ(n).   Public key (e, n), private key (d, n).
Encryption of an integer 0 <= M < n:  C = M^e mod n.   Decryption: M = C^d mod n.

Why decryption works: e*d = 1 + k*φ(n). For M coprime with n, Euler's theorem gives
M^φ(n) ≡ 1 (mod n), so (M^e)^d = M^(1 + k*φ(n)) = M * (M^φ(n))^k ≡ M (mod n).
(It also holds when M shares a factor with n, because n = p*q is squarefree.)

Educational only: tiny keys, no padding, deterministic encryption. Never protect real data with it.
"""

import random
from dataclasses import dataclass

from algorithms.euclid import EuclidResult, euclid
from algorithms.modexp import ModExpResult, modular_power_trace
from algorithms.modular_inverse import InverseResult, modular_inverse
from algorithms.primes import PrimalityResult, check_primality, generate_prime
from utils.errors import InputError


@dataclass(frozen=True)
class RSAKeyPair:
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int
    p_primality: PrimalityResult
    q_primality: PrimalityResult
    gcd_e_phi: EuclidResult        # Euclid's algorithm on (e, φ(n)): shows PGCD = 1
    inverse: InverseResult         # derivation of d = e^(-1) mod φ(n)
    auto_e: bool                   # True if e was chosen by the program

    @property
    def public_key(self) -> tuple[int, int]:
        return (self.e, self.n)

    @property
    def private_key(self) -> tuple[int, int]:
        return (self.d, self.n)


@dataclass(frozen=True)
class RSAOperation:
    kind: str                      # "encrypt" or "decrypt"
    value: int                     # M (encrypt) or C (decrypt)
    exponent: int
    modulus: int
    output: int                    # C (encrypt) or M (decrypt)
    modexp: ModExpResult
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class RSARoundTrip:
    encryption: RSAOperation
    decryption: RSAOperation
    verified: bool                 # recovered message equals the original


def _describe_non_prime(label: str, report: PrimalityResult) -> str:
    if report.n < 2:
        return f"{label} = {report.n} is not prime (primes are at least 2)."
    if report.smallest_factor is not None:
        return (f"{label} = {report.n} is not prime: it is divisible by {report.smallest_factor} "
                f"({report.n} = {report.smallest_factor} × {report.n // report.smallest_factor}).")
    return f"{label} = {report.n} is not prime (it fails the Miller-Rabin test)."


def choose_public_exponent(phi: int) -> int:
    """Pick a valid e: a usual small value if possible, otherwise the first odd e coprime with φ(n)."""
    preferred = (65537, 17, 5, 3, 257) if phi > 10 ** 9 else (17, 5, 3, 257, 65537)
    for candidate in preferred:
        if candidate < phi and euclid(candidate, phi).gcd == 1:
            return candidate
    for candidate in range(7, phi, 2):
        if euclid(candidate, phi).gcd == 1:
            return candidate
    raise InputError(f"No valid e exists for φ(n) = {phi}: choose larger primes.")


def suggest_primes(minimum: int = 100, maximum: int = 1000) -> tuple[int, int]:
    """Two distinct random primes (for demonstrations)."""
    p = generate_prime(minimum, maximum)
    q = generate_prime(minimum, maximum)
    while q == p:
        q = generate_prime(minimum, maximum)
    return p, q


def generate_rsa_keys(p: int, q: int, e: int | None = None) -> RSAKeyPair:
    """Validate p, q, e and compute the RSA key pair with all intermediate results."""
    p_report, q_report = check_primality(p), check_primality(q)
    if not p_report.is_prime:
        raise InputError(_describe_non_prime("p", p_report))
    if not q_report.is_prime:
        raise InputError(_describe_non_prime("q", q_report))
    if p == q:
        raise InputError("p and q must be different primes (if p = q, then φ(n) is not (p-1)(q-1)).")
    n = p * q
    phi = (p - 1) * (q - 1)
    if phi <= 2:
        raise InputError(f"φ(n) = {phi} is too small: there is no integer e with 1 < e < φ(n). Choose larger primes.")
    auto_e = e is None
    if auto_e:
        e = choose_public_exponent(phi)
    if not 1 < e < phi:
        raise InputError(f"e must satisfy 1 < e < φ(n) = {phi}; here e = {e}.")
    gcd_run = euclid(e, phi)
    if gcd_run.gcd != 1:
        raise InputError(f"e = {e} is not coprime with φ(n) = {phi}: PGCD(e, φ(n)) = {gcd_run.gcd}, "
                         "so e has no inverse modulo φ(n) and no private key d exists.")
    inverse = modular_inverse(e, phi)
    return RSAKeyPair(p, q, n, phi, e, inverse.inverse, p_report, q_report, gcd_run, inverse, auto_e)


def _check_key(key: tuple[int, int], name: str) -> tuple[int, int]:
    exponent, modulus = key
    if exponent < 1:
        raise InputError(f"The {name} exponent must be a positive integer.")
    if modulus < 6:
        raise InputError("n must be at least 6 (the smallest product of two distinct primes).")
    return exponent, modulus


def _operation_warnings(value: int, modulus: int, label: str) -> tuple[str, ...]:
    warnings = []
    if value in (0, 1):
        warnings.append(f"{label} = {value}: the result equals {label} itself, so nothing is hidden.")
    common = euclid(value, modulus).gcd if value else modulus
    if 1 < common < modulus:
        warnings.append(f"PGCD({label}, n) = {common} is a factor of n: this value would reveal the factorization of n.")
    if modulus < 10 ** 12:
        warnings.append(f"n has only {modulus.bit_length()} bits: it can be factored instantly. Real RSA uses 2048 bits or more.")
    return tuple(warnings)


def rsa_encrypt(message: int, public_key: tuple[int, int]) -> RSAOperation:
    """C = M^e mod n for an integer message 0 <= M < n."""
    e, n = _check_key(public_key, "public")
    if not 0 <= message < n:
        raise InputError(f"The message must be an integer with 0 ≤ M < n = {n}. "
                         "A longer message must be split into blocks smaller than n.")
    run = modular_power_trace(message, e, n)
    return RSAOperation("encrypt", message, e, n, run.result, run, _operation_warnings(message, n, "M"))


def rsa_decrypt(ciphertext: int, private_key: tuple[int, int]) -> RSAOperation:
    """M = C^d mod n for an integer ciphertext 0 <= C < n."""
    d, n = _check_key(private_key, "private")
    if not 0 <= ciphertext < n:
        raise InputError(f"The ciphertext must be an integer with 0 ≤ C < n = {n}.")
    run = modular_power_trace(ciphertext, d, n)
    return RSAOperation("decrypt", ciphertext, d, n, run.result, run, ())


def rsa_roundtrip(message: int, e: int, d: int, n: int) -> RSARoundTrip:
    """Encrypt then decrypt, and check that the original message is recovered."""
    encryption = rsa_encrypt(message, (e, n))
    decryption = rsa_decrypt(encryption.output, (d, n))
    return RSARoundTrip(encryption, decryption, decryption.output == message)


def suggest_message(n: int) -> int:
    """A random valid message for the modulus n (for demonstrations)."""
    return random.randrange(2, n)
