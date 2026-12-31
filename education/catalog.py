"""The catalog of laboratories: one entry per module, shared by the CLI and the website.

Each module declares its input fields, examples and a `run` function that validates the
input and returns a Report. Neither interface contains any mathematics or validation of its own.
"""

from collections.abc import Callable
from dataclasses import dataclass

from algorithms.diffie_hellman import run_diffie_hellman, suggest_parameters
from algorithms.rsa import generate_rsa_keys, rsa_decrypt, rsa_encrypt, rsa_roundtrip, suggest_primes
from education import arithmetic as arith
from education import cryptography as crypto
from education.report import Report
from utils.errors import InputError
from utils.validation import parse_integer, parse_optional_integer

MAX_RANGE = 25     # largest number of Diophantine solutions listed at once


@dataclass(frozen=True)
class Field:
    name: str
    label: str
    placeholder: str = ""
    optional: bool = False


@dataclass(frozen=True)
class Module:
    slug: str
    group: str                                   # "mathematics" or "cryptography"
    number: int
    title: str
    french: str
    summary: str
    fields: tuple[Field, ...]
    examples: tuple[tuple[str, dict], ...]       # (label, field values)
    run: Callable[[dict], Report]


def _ints(values: dict, *names_and_labels, **limits) -> list[int]:
    return [parse_integer(values.get(name), label, **limits) for name, label in names_and_labels]


def _gcd_pair(values, builder):
    a, b = _ints(values, ("a", "a"), ("b", "b"))
    return builder(a, b)


def _gauss(values):
    a, b, c = _ints(values, ("a", "a"), ("b", "b"), ("c", "c"))
    return arith.explain_gauss(a, b, c)


def _diophantine(values):
    a, b, c = _ints(values, ("a", "a"), ("b", "b"), ("c", "c"))
    k_min = parse_optional_integer(values.get("k_min"), "k from")
    k_max = parse_optional_integer(values.get("k_max"), "k to")
    k_min = -3 if k_min is None else k_min
    k_max = 3 if k_max is None else k_max
    if k_max < k_min:
        raise InputError("'k to' must be greater than or equal to 'k from'.")
    if k_max - k_min + 1 > MAX_RANGE:
        raise InputError(f"At most {MAX_RANGE} values of k can be displayed at once.")
    return arith.explain_diophantine(a, b, c, k_min, k_max)


def _fermat(values):
    p = parse_integer(values.get("p"), "p", minimum=2)
    a = parse_integer(values.get("a"), "a")
    return arith.explain_fermat(p, a)


def _totient(values):
    return arith.explain_totient(parse_integer(values.get("n"), "n", minimum=1))


def _inverse(values):
    a = parse_integer(values.get("a"), "a")
    n = parse_integer(values.get("n"), "n", minimum=2)
    return arith.explain_inverse(a, n)


def _rsa_keys(values):
    p = parse_integer(values.get("p"), "p", minimum=2)
    q = parse_integer(values.get("q"), "q", minimum=2)
    e = parse_optional_integer(values.get("e"), "e", minimum=2)
    return crypto.explain_rsa_keys(generate_rsa_keys(p, q, e))


def _rsa_encrypt(values):
    e, n, m = _ints(values, ("e", "e"), ("n", "n"), ("message", "Message M"))
    return crypto.explain_rsa_operation(rsa_encrypt(m, (e, n)))


def _rsa_decrypt(values):
    d, n, c = _ints(values, ("d", "d"), ("n", "n"), ("ciphertext", "Ciphertext C"))
    return crypto.explain_rsa_operation(rsa_decrypt(c, (d, n)))


def _rsa_roundtrip(values):
    e, d, n, m = _ints(values, ("e", "e"), ("d", "d"), ("n", "n"), ("message", "Message M"))
    return crypto.explain_rsa_roundtrip(rsa_roundtrip(m, e, d, n))


def _diffie_hellman(values):
    p, g, a, b = _ints(values, ("p", "p"), ("g", "g"), ("a", "Alice's private value a"), ("b", "Bob's private value b"))
    return crypto.explain_dh(run_diffie_hellman(p, g, a, b))


_AB = (Field("a", "a", "252"), Field("b", "b", "105"))

MODULES: tuple[Module, ...] = (
    Module("pgcd", "mathematics", 1, "PGCD", "Plus grand commun diviseur",
           "Greatest common divisor of two integers, with the successive divisions.", _AB,
           (("PGCD(252, 105)", {"a": "252", "b": "105"}), ("Negative input", {"a": "-48", "b": "18"}), ("With zero", {"a": "0", "b": "35"}), ("Coprime numbers", {"a": "17", "b": "3120"})),
           lambda v: _gcd_pair(v, arith.explain_pgcd)),
    Module("euclid", "mathematics", 2, "Euclidean algorithm", "Algorithme d'Euclide",
           "Follow every iteration a = bq + r until the remainder is zero.", _AB,
           (("252 and 105", {"a": "252", "b": "105"}), ("a < b", {"a": "105", "b": "252"}), ("Fibonacci numbers (slowest case)", {"a": "987", "b": "610"})),
           lambda v: _gcd_pair(v, arith.explain_euclid)),
    Module("bezout", "mathematics", 3, "Bézout identity", "Identité de Bézout",
           "Extended Euclidean algorithm: find x and y with ax + by = PGCD(a, b).", _AB,
           (("252 and 105", {"a": "252", "b": "105"}), ("Negative coefficient", {"a": "-35", "b": "21"}), ("Coprime numbers", {"a": "17", "b": "3120"})),
           lambda v: _gcd_pair(v, arith.explain_bezout)),
    Module("gauss", "mathematics", 4, "Gauss's theorem", "Théorème de Gauss",
           "If a divides bc and PGCD(a, b) = 1, then a divides c.",
           (Field("a", "a", "5"), Field("b", "b", "3"), Field("c", "c", "10")),
           (("Theorem applies", {"a": "5", "b": "3", "c": "10"}), ("Counterexample: PGCD ≠ 1", {"a": "6", "b": "4", "c": "3"}), ("a does not divide bc", {"a": "7", "b": "3", "c": "5"})),
           _gauss),
    Module("diophantine", "mathematics", 5, "Diophantine equation", "Équation diophantienne ax + by = c",
           "Decide whether ax + by = c has integer solutions and describe all of them.",
           (Field("a", "a", "252"), Field("b", "b", "105"), Field("c", "c", "63"),
            Field("k_min", "k from", "-3", True), Field("k_max", "k to", "3", True)),
           (("Solvable (252x + 105y = 63)", {"a": "252", "b": "105", "c": "63"}), ("No solution (6x + 9y = 10)", {"a": "6", "b": "9", "c": "10"}),
            ("Coins problem (7x + 12y = 100)", {"a": "7", "b": "12", "c": "100"}), ("A coefficient is zero", {"a": "0", "b": "5", "c": "15"})),
           _diophantine),
    Module("ppcm", "mathematics", 6, "PPCM", "Plus petit commun multiple",
           "Least common multiple, computed from the PGCD.", _AB,
           (("PPCM(12, 18)", {"a": "12", "b": "18"}), ("Negative input", {"a": "-4", "b": "6"}), ("Equal numbers", {"a": "9", "b": "9"}), ("Large integers", {"a": "123456789012345678901234567890", "b": "987654321098765432109876543210"})),
           lambda v: _gcd_pair(v, arith.explain_ppcm)),
    Module("fermat", "mathematics", 7, "Fermat's little theorem", "Petit théorème de Fermat",
           "If p is prime and p does not divide a, then a^(p−1) ≡ 1 (mod p).", (Field("p", "p (prime)", "7"), Field("a", "a", "3")),
           (("Valid: p = 7, a = 3", {"p": "7", "a": "3"}), ("Valid: p = 13, a = 2", {"p": "13", "a": "2"}), ("p divides a", {"p": "7", "a": "14"}),
            ("p not prime", {"p": "15", "a": "2"}), ("Fermat pseudoprime 341, base 2", {"p": "341", "a": "2"}), ("Large prime", {"p": "1000000007", "a": "123456789"})),
           _fermat),
    Module("totient", "mathematics", 8, "Euler's totient", "Indicatrice d'Euler φ(n)",
           "Count the integers from 1 to n that are coprime with n.", (Field("n", "n", "36"),),
           (("n = 36", {"n": "36"}), ("Prime: n = 13", {"n": "13"}), ("RSA: n = 3233 = 61 × 53", {"n": "3233"}), ("n = 1", {"n": "1"}), ("Large: n = 600851475143", {"n": "600851475143"})),
           _totient),
    Module("inverse", "mathematics", 9, "Modular inverse", "Inverse modulaire",
           "Find x such that ax ≡ 1 (mod n), using the extended Euclidean algorithm.", (Field("a", "a", "17"), Field("n", "n", "3120")),
           (("17 modulo 3120 (RSA)", {"a": "17", "n": "3120"}), ("3 modulo 7", {"a": "3", "n": "7"}), ("No inverse: 6 modulo 9", {"a": "6", "n": "9"}), ("Negative a", {"a": "-4", "n": "9"})),
           _inverse),
    Module("rsa-keys", "cryptography", 1, "RSA key generation", "RSA — génération des clés",
           "From two primes p and q to the public and private keys.",
           (Field("p", "Prime p", "61"), Field("q", "Prime q", "53"), Field("e", "Public exponent e", "auto", True)),
           (("Textbook: 61, 53, e = 17", {"p": "61", "q": "53", "e": "17"}), ("Automatic e", {"p": "61", "q": "53", "e": ""}), ("Larger primes", {"p": "1000000007", "q": "998244353", "e": ""})),
           _rsa_keys),
    Module("rsa-encrypt", "cryptography", 2, "RSA encryption", "RSA — chiffrement",
           "C = M^e mod n for an integer message M < n.", (Field("message", "Message M", "65"), Field("e", "e", "17"), Field("n", "n", "3233")),
           (("M = 65", {"message": "65", "e": "17", "n": "3233"}),), _rsa_encrypt),
    Module("rsa-decrypt", "cryptography", 3, "RSA decryption", "RSA — déchiffrement",
           "M = C^d mod n.", (Field("ciphertext", "Ciphertext C", "2790"), Field("d", "d", "2753"), Field("n", "n", "3233")),
           (("C = 2790", {"ciphertext": "2790", "d": "2753", "n": "3233"}),), _rsa_decrypt),
    Module("rsa-roundtrip", "cryptography", 4, "RSA round trip", "RSA — vérification",
           "Encrypt, decrypt and verify that the message is recovered.",
           (Field("message", "Message M", "65"), Field("e", "e", "17"), Field("d", "d", "2753"), Field("n", "n", "3233")),
           (("M = 65", {"message": "65", "e": "17", "d": "2753", "n": "3233"}),), _rsa_roundtrip),
    Module("diffie-hellman", "cryptography", 5, "Diffie–Hellman", "Échange de clés de Diffie–Hellman",
           "Alice and Bob agree on a shared secret over a public channel.",
           (Field("p", "Prime p", "23"), Field("g", "Generator g", "5"), Field("a", "Alice's private a", "6"), Field("b", "Bob's private b", "15")),
           (("Textbook: p = 23, g = 5", {"p": "23", "g": "5", "a": "6", "b": "15"}), ("g not a primitive root", {"p": "23", "g": "2", "a": "6", "b": "15"}), ("Larger prime", {"p": "1000000007", "g": "5", "a": "123456", "b": "654321"})),
           _diffie_hellman),
)

_BY_SLUG = {module.slug: module for module in MODULES}


def get_module(slug: str) -> Module | None:
    return _BY_SLUG.get(slug)


def modules_in(group: str) -> list[Module]:
    return [m for m in MODULES if m.group == group]


def suggestions() -> dict:
    """Random values for the 'suggest' buttons (RSA primes, Diffie-Hellman parameters)."""
    p, q = suggest_primes()
    return {"rsa": {"p": p, "q": q}, "diffie_hellman": suggest_parameters()}
