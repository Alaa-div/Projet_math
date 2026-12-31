"""PGCD, Euclid's algorithm and Bézout (algorithms/euclid.py, algorithms/bezout.py)."""

import math
import random
import unittest

from algorithms.bezout import bezout
from algorithms.euclid import are_coprime, divides, euclid, pgcd


class TestEuclid(unittest.TestCase):
    def test_textbook_example_and_steps(self):
        run = euclid(252, 105)
        self.assertEqual(run.gcd, 21)
        self.assertEqual([(s.dividend, s.divisor, s.quotient, s.remainder) for s in run.steps],
                         [(252, 105, 2, 42), (105, 42, 2, 21), (42, 21, 2, 0)])

    def test_zero_inputs(self):
        self.assertEqual(pgcd(0, 35), 35)
        self.assertEqual(pgcd(35, 0), 35)
        self.assertEqual(pgcd(0, 0), 0)
        self.assertEqual(euclid(35, 0).steps, ())

    def test_negative_inputs(self):
        for a, b in [(-48, 18), (48, -18), (-48, -18), (-7, 0), (0, -9)]:
            self.assertEqual(pgcd(a, b), math.gcd(a, b), (a, b))

    def test_smaller_first_argument_swaps_through_quotient_zero(self):
        run = euclid(105, 252)
        self.assertEqual(run.steps[0].quotient, 0)
        self.assertEqual(run.gcd, 21)

    def test_every_division_is_valid_and_remainders_decrease(self):
        rng = random.Random(1)
        for _ in range(500):
            a, b = rng.randint(-10 ** 9, 10 ** 9), rng.randint(-10 ** 9, 10 ** 9)
            run = euclid(a, b)
            for before, after in zip(run.steps, run.steps[1:]):
                self.assertEqual(after.dividend, before.divisor)      # each division reuses the previous divisor...
                self.assertEqual(after.divisor, before.remainder)     # ...and the previous remainder
                self.assertLess(after.remainder, before.remainder)    # remainders strictly decrease
            for s in run.steps:
                self.assertEqual(s.dividend, s.divisor * s.quotient + s.remainder)
                self.assertTrue(0 <= s.remainder < s.divisor)
            self.assertEqual(run.gcd, math.gcd(a, b))

    def test_last_nonzero_remainder_is_the_gcd(self):
        run = euclid(1071, 462)
        self.assertEqual(run.steps[-1].remainder, 0)
        self.assertEqual(run.steps[-2].remainder, run.gcd)

    def test_large_integers(self):
        a, b = 3 ** 400 * 5 ** 7, 3 ** 350 * 7 ** 9
        self.assertEqual(pgcd(a, b), math.gcd(a, b))
        self.assertEqual(pgcd(10 ** 100 + 1, 10 ** 100 - 1), math.gcd(10 ** 100 + 1, 10 ** 100 - 1))

    def test_equal_numbers_and_one(self):
        self.assertEqual(pgcd(17, 17), 17)
        self.assertEqual(pgcd(1, 10 ** 30), 1)

    def test_fibonacci_is_the_slowest_case(self):
        # 987 = 610*1 + 377, 610 = 377*1 + 233, ..., 3 = 2*1 + 1, 2 = 1*2 + 0  ->  14 divisions
        self.assertEqual(len(euclid(987, 610).steps), 14)
        self.assertTrue(all(s.quotient == 1 for s in euclid(987, 610).steps[:-1]))

    def test_coprime_and_divides(self):
        self.assertTrue(are_coprime(17, 3120))
        self.assertFalse(are_coprime(15, 3120))
        self.assertTrue(divides(3, 12) and not divides(5, 12))
        self.assertTrue(divides(0, 0) and not divides(0, 3))
        self.assertTrue(divides(-3, 12))


class TestBezout(unittest.TestCase):
    def test_textbook_example(self):
        r = bezout(252, 105)
        self.assertEqual((r.gcd, r.x, r.y), (21, -2, 5))
        self.assertTrue(r.verified)
        self.assertEqual(len(r.combinations), 2)

    def test_identity_holds_for_random_inputs_including_signs_and_zero(self):
        rng = random.Random(2)
        cases = [(0, 0), (0, 5), (5, 0), (-5, 0), (0, -5), (7, 7), (1, 1), (-1, 1), (12, -18)]
        cases += [(rng.randint(-10 ** 8, 10 ** 8), rng.randint(-10 ** 8, 10 ** 8)) for _ in range(800)]
        for a, b in cases:
            r = bezout(a, b)
            self.assertEqual(r.gcd, math.gcd(a, b), (a, b))
            self.assertEqual(a * r.x + b * r.y, math.gcd(a, b), (a, b))
            self.assertTrue(r.verified)

    def test_every_intermediate_expression_of_the_derivation_is_valid(self):
        """Each line of the back-substitution must itself be a true equality."""
        rng = random.Random(3)
        for _ in range(300):
            a, b = rng.randint(1, 10 ** 7), rng.randint(1, 10 ** 7)
            r = bezout(a, b)
            for c in r.combinations:
                self.assertEqual(c.u * c.first + c.v * c.second, r.gcd)
                self.assertEqual(c.via.dividend, c.via.divisor * c.via.quotient + c.via.remainder)
            if r.combinations:
                last = r.combinations[-1]
                self.assertEqual((last.first, last.second), (a, b))
                self.assertEqual((last.u, last.v), (r.x, r.y))

    def test_large_integers(self):
        a, b = 2 ** 300 + 12345, 3 ** 200 + 6789
        r = bezout(a, b)
        self.assertEqual(r.gcd, math.gcd(a, b))
        self.assertTrue(r.verified)

    def test_coprime_numbers_give_one(self):
        r = bezout(17, 3120)
        self.assertEqual(r.gcd, 1)
        self.assertEqual(17 * r.x + 3120 * r.y, 1)

    def test_first_division_exact_needs_no_substitution(self):
        r = bezout(10, 5)
        self.assertEqual((r.gcd, r.x, r.y, r.combinations), (5, 0, 1, ()))


if __name__ == "__main__":
    unittest.main()
