"""Modular exponentiation, primality, RSA and Diffie-Hellman."""

import itertools
import math
import random
import unittest

from algorithms.diffie_hellman import multiplicative_order, run_diffie_hellman, suggest_parameters
from algorithms.modexp import modular_power, modular_power_trace
from algorithms.primes import (check_primality, factor_comparison, generate_prime, is_prime,
                               prime_factorization)
from algorithms.rsa import (choose_public_exponent, generate_rsa_keys, rsa_decrypt, rsa_encrypt,
                            rsa_roundtrip, suggest_primes)
from utils.errors import InputError


class TestModularExponentiation(unittest.TestCase):
    def test_against_builtin_pow(self):
        rng = random.Random(8)
        for _ in range(1000):
            base, exp, mod = rng.randint(-10 ** 6, 10 ** 6), rng.randint(0, 10 ** 6), rng.randint(1, 10 ** 9)
            self.assertEqual(modular_power(base, exp, mod), pow(base, exp, mod))

    def test_huge_numbers_are_fast(self):
        mod = 2 ** 521 - 1
        self.assertEqual(modular_power(3, mod - 1, mod), 1)

    def test_trace_reconstructs_the_result(self):
        """The table must be a real square-and-multiply: product of the powers where bit = 1."""
        rng = random.Random(9)
        for _ in range(200):
            base, exp, mod = rng.randint(2, 10 ** 5), rng.randint(1, 10 ** 5), rng.randint(2, 10 ** 6)
            run = modular_power_trace(base, exp, mod)
            self.assertTrue(run.traced)
            self.assertEqual(run.result, pow(base, exp, mod))
            self.assertEqual(run.binary, bin(exp)[2:])
            product = 1
            for row in run.rows:
                self.assertEqual(row.power, pow(base, 2 ** row.index, mod))
                if row.bit:
                    product = product * row.power % mod
                self.assertEqual(row.result, product)
            self.assertEqual(product, run.result)

    def test_edge_cases(self):
        self.assertEqual(modular_power(5, 0, 7), 1)
        self.assertEqual(modular_power(5, 3, 1), 0)
        self.assertEqual(modular_power(0, 5, 7), 0)
        self.assertEqual(modular_power(-2, 3, 7), pow(-2, 3, 7))
        self.assertEqual(modular_power_trace(5, 0, 7).rows, ())

    def test_trace_is_skipped_for_very_long_exponents(self):
        run = modular_power_trace(3, 2 ** 300 + 1, 10 ** 9 + 7)
        self.assertFalse(run.traced)
        self.assertEqual(run.result, pow(3, 2 ** 300 + 1, 10 ** 9 + 7))

    def test_invalid_arguments(self):
        with self.assertRaises(InputError):
            modular_power(2, 3, 0)
        with self.assertRaises(InputError):
            modular_power(2, -1, 5)


class TestPrimes(unittest.TestCase):
    def test_is_prime_against_sieve(self):
        limit = 20000
        sieve = bytearray([1]) * (limit + 1)
        sieve[0] = sieve[1] = 0
        for i in range(2, int(limit ** 0.5) + 1):
            if sieve[i]:
                sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
        for n in range(limit + 1):
            self.assertEqual(is_prime(n), bool(sieve[n]), n)

    def test_tricky_numbers(self):
        for carmichael in (561, 1105, 1729, 2465, 6601, 8911, 41041, 825265):
            self.assertFalse(is_prime(carmichael), carmichael)
        for prime in (2 ** 31 - 1, 2 ** 61 - 1, 2 ** 89 - 1, 10 ** 9 + 7):
            self.assertTrue(is_prime(prime), prime)
        self.assertFalse(is_prime(2 ** 67 - 1))          # Cole's famous factorization
        self.assertFalse(is_prime(-7) or is_prime(0) or is_prime(1))

    def test_check_primality_reports_a_factor_or_the_method(self):
        r = check_primality(91)
        self.assertEqual((r.is_prime, r.smallest_factor, r.method), (False, 7, "trial division"))
        r = check_primality(97)
        self.assertTrue(r.is_prime and r.certain and r.checked_up_to == 9)
        # Below 3.3e24 Miller-Rabin with these bases is deterministic; above it a prime is only "probable".
        r = check_primality(2 ** 61 - 1)
        self.assertEqual((r.is_prime, r.method, r.certain), (True, "Miller-Rabin", True))
        r = check_primality(2 ** 89 - 1)
        self.assertEqual((r.is_prime, r.method, r.certain), (True, "Miller-Rabin", False))
        self.assertTrue(check_primality(2 ** 67 - 1).certain)       # a composite is always certain
        self.assertFalse(check_primality(1).is_prime)

    def test_factorization_reconstructs_n(self):
        rng = random.Random(10)
        for _ in range(300):
            n = rng.randint(1, 10 ** 10)
            factors = prime_factorization(n)
            self.assertEqual(math.prod(p ** e for p, e in factors.items()), n)
            self.assertTrue(all(is_prime(p) for p in factors))
        self.assertEqual(prime_factorization(1), {})
        self.assertEqual(prime_factorization(360), {2: 3, 3: 2, 5: 1})
        with self.assertRaises(InputError):
            prime_factorization(10 ** 13)

    def test_generate_prime(self):
        for _ in range(50):
            p = generate_prime(100, 200)
            self.assertTrue(is_prime(p) and 100 <= p <= 200)
        with self.assertRaises(InputError):
            generate_prime(24, 28)
        with self.assertRaises(InputError):
            generate_prime(1, 10)

    def test_factor_comparison(self):
        self.assertEqual([(r.prime, r.exponent_a, r.exponent_b) for r in factor_comparison(252, 105)],
                         [(2, 2, 0), (3, 2, 1), (5, 0, 1), (7, 1, 1)])
        self.assertIsNone(factor_comparison(0, 4))


class TestRsa(unittest.TestCase):
    def test_textbook_key_generation(self):
        k = generate_rsa_keys(61, 53, 17)
        self.assertEqual((k.n, k.phi, k.e, k.d), (3233, 3120, 17, 2753))
        self.assertEqual((k.public_key, k.private_key), ((17, 3233), (2753, 3233)))
        self.assertFalse(k.auto_e)
        self.assertEqual(k.gcd_e_phi.gcd, 1)
        self.assertEqual(k.inverse.inverse, 2753)

    def test_known_encryption(self):
        self.assertEqual(rsa_encrypt(65, (17, 3233)).output, 2790)
        self.assertEqual(rsa_decrypt(2790, (2753, 3233)).output, 65)

    def test_every_message_round_trips_for_the_textbook_key(self):
        """Exhaustive: all 3233 possible messages are recovered exactly."""
        k = generate_rsa_keys(61, 53, 17)
        for m in range(k.n):
            self.assertEqual(rsa_decrypt(rsa_encrypt(m, k.public_key).output, k.private_key).output, m)

    def test_round_trip_for_random_keys(self):
        rng = random.Random(11)
        for _ in range(60):
            p, q = suggest_primes(50, 500)
            k = generate_rsa_keys(p, q)
            m = rng.randrange(k.n)
            self.assertTrue(rsa_roundtrip(m, k.e, k.d, k.n).verified)

    def test_key_invariants(self):
        for _ in range(60):
            p, q = suggest_primes()
            k = generate_rsa_keys(p, q)
            self.assertTrue(is_prime(k.p) and is_prime(k.q) and k.p != k.q)
            self.assertEqual(k.n, k.p * k.q)
            self.assertEqual(k.phi, (k.p - 1) * (k.q - 1))
            self.assertEqual(math.gcd(k.e, k.phi), 1)
            self.assertTrue(1 < k.e < k.phi)
            self.assertEqual((k.e * k.d) % k.phi, 1)
            self.assertEqual(k.d, pow(k.e, -1, k.phi))
            self.assertTrue(k.auto_e)

    def test_large_primes(self):
        k = generate_rsa_keys(2 ** 89 - 1, 2 ** 107 - 1)
        self.assertEqual(k.e, 65537)
        m = 10 ** 40 + 12345
        self.assertTrue(rsa_roundtrip(m, k.e, k.d, k.n).verified)

    def test_invalid_primes_are_rejected_with_a_reason(self):
        for p, q, fragment in [(60, 53, "not prime"), (61, 51, "not prime"), (61, 61, "different"),
                               (1, 53, "not prime"), (-7, 53, "not prime"), (2, 3, "too small"), (91, 53, "7")]:
            with self.assertRaises(InputError, msg=(p, q)) as ctx:
                generate_rsa_keys(p, q)
            self.assertIn(fragment, str(ctx.exception))

    def test_invalid_public_exponent(self):
        for e in (1, 0, -3, 3120, 5000, 2, 15, 3119 + 1):
            with self.assertRaises(InputError, msg=e):
                generate_rsa_keys(61, 53, e)
        with self.assertRaises(InputError) as ctx:
            generate_rsa_keys(61, 53, 15)
        self.assertIn("PGCD(e, φ(n)) = 15", str(ctx.exception))

    def test_choose_public_exponent_is_always_valid(self):
        for phi in (4, 6, 10, 12, 3120, 65535, 65536, 2 * 3 * 5 * 7 * 11 * 13 * 17):
            e = choose_public_exponent(phi)
            self.assertTrue(1 < e < phi and math.gcd(e, phi) == 1, (phi, e))

    def test_message_and_ciphertext_range(self):
        for bad in (-1, 3233, 5000):
            with self.assertRaises(InputError):
                rsa_encrypt(bad, (17, 3233))
            with self.assertRaises(InputError):
                rsa_decrypt(bad, (2753, 3233))

    def test_invalid_key_values(self):
        for key in [(0, 3233), (17, 5), (-3, 3233)]:
            with self.assertRaises(InputError, msg=key):
                rsa_encrypt(2, key)

    def test_wrong_private_key_does_not_recover_the_message(self):
        c = rsa_encrypt(65, (17, 3233)).output
        self.assertNotEqual(rsa_decrypt(c, (2755, 3233)).output, 65)

    def test_warnings(self):
        self.assertTrue(any("equals M" in w for w in rsa_encrypt(0, (17, 3233)).warnings))
        self.assertTrue(any("equals M" in w for w in rsa_encrypt(1, (17, 3233)).warnings))
        self.assertTrue(any("factor of n" in w for w in rsa_encrypt(61, (17, 3233)).warnings))
        self.assertTrue(any("factored instantly" in w for w in rsa_encrypt(65, (17, 3233)).warnings))

    def test_encryption_exposes_the_modexp_table(self):
        op = rsa_encrypt(65, (17, 3233))
        self.assertEqual(op.modexp.result, op.output)
        self.assertEqual(op.modexp.binary, "10001")


class TestDiffieHellman(unittest.TestCase):
    def test_textbook_exchange(self):
        x = run_diffie_hellman(23, 5, 6, 15)
        self.assertEqual((x.A, x.B, x.secret_alice, x.secret_bob), (8, 19, 2, 2))
        self.assertTrue(x.secrets_match)
        self.assertEqual(x.shared_direct.result, 2)
        self.assertEqual((x.order_g, x.primitive_root), (22, True))
        self.assertEqual(x.warnings, ())

    def test_shared_secrets_are_always_equal(self):
        for p in (11, 13, 23, 29):
            for g, a, b in itertools.product(range(2, p - 1), range(1, p - 1), range(1, p - 1)):
                x = run_diffie_hellman(p, g, a, b)
                self.assertEqual(x.secret_alice, x.secret_bob)
                self.assertEqual(x.secret_alice, pow(g, a * b, p))

    def test_random_parameters(self):
        for _ in range(100):
            params = suggest_parameters()
            x = run_diffie_hellman(**params)
            self.assertTrue(x.secrets_match and x.primitive_root)
            self.assertEqual(x.A, pow(params["g"], params["a"], params["p"]))

    def test_large_prime(self):
        x = run_diffie_hellman(10 ** 9 + 7, 5, 123456, 654321)
        self.assertTrue(x.secrets_match)

    def test_multiplicative_order(self):
        self.assertEqual(multiplicative_order(5, 23), 22)
        self.assertEqual(multiplicative_order(2, 23), 11)
        for p in (7, 11, 13, 101):
            for g in range(2, p - 1):
                k = multiplicative_order(g, p)
                self.assertEqual(pow(g, k, p), 1)
                self.assertTrue(all(pow(g, j, p) != 1 for j in range(1, k)))

    def test_warnings(self):
        x = run_diffie_hellman(23, 2, 6, 15)
        self.assertFalse(x.primitive_root)
        self.assertTrue(any("not a primitive root" in w for w in x.warnings))
        self.assertTrue(any("equal to 1" in w for w in run_diffie_hellman(23, 5, 1, 4).warnings))

    def test_invalid_parameters(self):
        cases = [((24, 5, 6, 15), "not prime"), ((3, 2, 1, 1), "at least 5"), ((23, 1, 6, 15), "generator"),
                 ((23, 22, 6, 15), "generator"), ((23, 5, 0, 15), "private value a"), ((23, 5, 6, 22), "private value b"),
                 ((1, 5, 6, 15), "not prime")]
        for args, fragment in cases:
            with self.assertRaises(InputError, msg=args) as ctx:
                run_diffie_hellman(*args)
            self.assertIn(fragment, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
