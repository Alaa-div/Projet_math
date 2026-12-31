"""PPCM, Fermat's little theorem, Euler's totient and the modular inverse."""

import itertools
import math
import random
import unittest

from algorithms.fermat import fermat
from algorithms.modular_inverse import modular_inverse
from algorithms.ppcm import ppcm
from algorithms.totient import euler_phi
from utils.errors import InputError


class TestPpcm(unittest.TestCase):
    def test_against_math_lcm(self):
        rng = random.Random(5)
        for _ in range(800):
            a, b = rng.randint(-10 ** 9, 10 ** 9), rng.randint(-10 ** 9, 10 ** 9)
            self.assertEqual(ppcm(a, b).ppcm, math.lcm(a, b), (a, b))

    def test_relationship_with_pgcd(self):
        rng = random.Random(6)
        for _ in range(500):
            a, b = rng.randint(1, 10 ** 12), rng.randint(1, 10 ** 12)
            r = ppcm(a, b)
            self.assertEqual(r.gcd * r.ppcm, a * b)
            self.assertEqual(r.ppcm % a, 0)
            self.assertEqual(r.ppcm % b, 0)

    def test_known_values_and_special_cases(self):
        self.assertEqual(ppcm(12, 18).ppcm, 36)
        self.assertEqual(ppcm(9, 9).ppcm, 9)
        self.assertEqual(ppcm(-4, 6).ppcm, 12)
        self.assertEqual(ppcm(0, 7).ppcm, 0)
        self.assertEqual(ppcm(0, 0).ppcm, 0)
        self.assertEqual(ppcm(1, 99).ppcm, 99)

    def test_it_is_the_smallest_positive_common_multiple(self):
        for a, b in itertools.product(range(1, 25), repeat=2):
            smallest = next(m for m in range(1, a * b + 1) if m % a == 0 and m % b == 0)
            self.assertEqual(ppcm(a, b).ppcm, smallest)

    def test_large_integers_do_not_overflow(self):
        a, b = 123456789012345678901234567890, 987654321098765432109876543210
        self.assertEqual(ppcm(a, b).ppcm, math.lcm(a, b))

    def test_factorization_view(self):
        rows = ppcm(12, 18).factor_rows
        self.assertEqual([(r.prime, r.exponent_a, r.exponent_b) for r in rows], [(2, 2, 1), (3, 1, 2)])
        self.assertIsNone(ppcm(0, 5).factor_rows)


class TestFermat(unittest.TestCase):
    PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]

    def test_theorem_for_all_small_primes_and_bases(self):
        for p in self.PRIMES:
            for a in range(-60, 61):
                r = fermat(p, a)
                self.assertTrue(r.primality.is_prime)
                self.assertEqual(r.applicable, a % p != 0)
                if r.applicable:
                    self.assertTrue(r.holds_pm1, (p, a))
                    self.assertEqual(pow(a, p - 1, p), 1)
                self.assertTrue(r.holds_p, (p, a))          # a^p ≡ a holds for every a

    def test_when_p_divides_a(self):
        r = fermat(7, 14)
        self.assertFalse(r.applicable)
        self.assertTrue(r.p_divides_a)
        self.assertEqual(r.power_pm1.result, 0)
        self.assertFalse(r.holds_pm1)
        self.assertTrue(r.holds_p)

    def test_composite_p_is_not_applicable(self):
        r = fermat(15, 2)
        self.assertFalse(r.applicable)
        self.assertFalse(r.primality.is_prime)
        self.assertFalse(r.pseudoprime)

    def test_fermat_pseudoprimes(self):
        self.assertTrue(fermat(341, 2).pseudoprime)
        self.assertTrue(fermat(561, 2).pseudoprime)      # Carmichael number
        self.assertTrue(fermat(561, 5).pseudoprime)
        self.assertFalse(fermat(341, 3).pseudoprime)     # base 3 exposes 341 = 11 × 31

    def test_power_table_and_order(self):
        r = fermat(13, 2)
        self.assertEqual(r.powers[0], (1, 2))
        self.assertEqual(r.powers[-1], (12, 1))
        self.assertEqual(r.order, 12)
        self.assertEqual(fermat(13, 5).order, 4)
        self.assertEqual(12 % fermat(13, 5).order, 0)
        self.assertIsNone(fermat(101, 2).powers)

    def test_large_prime(self):
        r = fermat(10 ** 9 + 7, 123456789)
        self.assertTrue(r.applicable and r.holds_pm1)
        self.assertEqual(r.power_pm1.result, 1)

    def test_negative_a_is_reduced(self):
        r = fermat(7, -3)
        self.assertEqual(r.a_mod_p, 4)
        self.assertTrue(r.holds_pm1)

    def test_invalid_p(self):
        for p in (1, 0, -7):
            with self.assertRaises(InputError):
                fermat(p, 3)


class TestTotient(unittest.TestCase):
    @staticmethod
    def brute(n):
        return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)

    def test_against_brute_force(self):
        for n in range(1, 400):
            r = euler_phi(n)
            self.assertEqual(r.phi, self.brute(n), n)
            self.assertEqual(r.phi_by_ratio, r.phi)

    def test_known_values(self):
        self.assertEqual(euler_phi(1).phi, 1)
        self.assertEqual(euler_phi(36).phi, 12)
        self.assertEqual(euler_phi(97).phi, 96)
        self.assertEqual(euler_phi(3233).phi, 60 * 52)           # RSA: φ(61 × 53)
        self.assertEqual(euler_phi(2 ** 20).phi, 2 ** 19)

    def test_multiplicative_on_coprime_arguments(self):
        for m, n in [(9, 10), (7, 15), (35, 64), (121, 50)]:
            self.assertEqual(euler_phi(m * n).phi, euler_phi(m).phi * euler_phi(n).phi)

    def test_prime_and_semiprime_formulas(self):
        for p, q in [(3, 5), (11, 13), (61, 53), (101, 103)]:
            self.assertEqual(euler_phi(p).phi, p - 1)
            self.assertEqual(euler_phi(p * q).phi, (p - 1) * (q - 1))

    def test_coprime_list(self):
        r = euler_phi(12)
        self.assertEqual(r.coprime_integers, (1, 5, 7, 11))
        self.assertEqual(len(euler_phi(200).coprime_integers), euler_phi(200).phi)
        self.assertIsNone(euler_phi(201).coprime_integers)

    def test_large_value_by_factorization(self):
        n = 600851475143            # 71 × 839 × 1471 × 6857
        self.assertEqual(euler_phi(n).phi, 70 * 838 * 1470 * 6856)

    def test_invalid_n(self):
        for n in (0, -5, 10 ** 13):
            with self.assertRaises(InputError):
                euler_phi(n)


class TestModularInverse(unittest.TestCase):
    def test_brute_force_on_all_small_pairs(self):
        for n in range(2, 60):
            for a in range(-70, 71):
                r = modular_inverse(a, n)
                brute = [x for x in range(n) if (a * x) % n == 1]
                self.assertEqual(r.exists, bool(brute), (a, n))
                self.assertEqual(r.exists, math.gcd(a, n) == 1)
                if brute:
                    self.assertEqual(r.inverse, brute[0])
                    self.assertTrue(r.verified)
                    self.assertTrue(0 <= r.inverse < n)

    def test_against_python_builtin(self):
        rng = random.Random(7)
        for _ in range(500):
            n = rng.randint(2, 10 ** 18)
            a = rng.randint(-10 ** 18, 10 ** 18)
            r = modular_inverse(a, n)
            if math.gcd(a, n) == 1:
                self.assertEqual(r.inverse, pow(a, -1, n))
            else:
                self.assertFalse(r.exists)

    def test_rsa_example(self):
        self.assertEqual(modular_inverse(17, 3120).inverse, 2753)

    def test_no_inverse_explained_by_the_gcd(self):
        r = modular_inverse(6, 9)
        self.assertFalse(r.exists)
        self.assertEqual(r.bezout.gcd, 3)
        self.assertIsNone(r.inverse)
        self.assertFalse(modular_inverse(0, 7).exists)
        self.assertFalse(modular_inverse(14, 7).exists)

    def test_raw_coefficient_may_be_negative_and_is_reduced(self):
        r = modular_inverse(3, 7)
        self.assertEqual(r.inverse, 5)
        self.assertEqual((3 * r.coefficient) % 7, 1)

    def test_invalid_modulus(self):
        for n in (1, 0, -3):
            with self.assertRaises(InputError):
                modular_inverse(3, n)


if __name__ == "__main__":
    unittest.main()
