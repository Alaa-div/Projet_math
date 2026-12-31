"""Gauss's theorem and the Diophantine equation ax + by = c."""

import itertools
import math
import random
import unittest

from algorithms.diophantine import nonnegative_solutions, solution_for, solutions_in_range, solve_diophantine
from algorithms.gauss import gauss_theorem
from utils.errors import InputError


class TestGauss(unittest.TestCase):
    def test_theorem_holds_exhaustively_on_small_values(self):
        """Whenever the hypotheses hold, the conclusion a | c must hold: checked for every triple."""
        applied = 0
        for a, b, c in itertools.product(range(-15, 16), repeat=3):
            if a == 0:
                continue
            r = gauss_theorem(a, b, c)
            self.assertEqual(r.a_divides_product, (b * c) % a == 0)
            self.assertEqual(r.coprime, math.gcd(a, b) == 1)
            if r.hypotheses_hold:
                applied += 1
                self.assertEqual(c % a, 0, (a, b, c))
                self.assertEqual(a * r.witness, c)
        self.assertGreater(applied, 500)

    def test_hypothesis_coprime_cannot_be_dropped(self):
        r = gauss_theorem(6, 4, 3)       # 6 | 12 but 6 ∤ 3
        self.assertTrue(r.a_divides_product)
        self.assertFalse(r.coprime)
        self.assertFalse(r.hypotheses_hold)
        self.assertFalse(r.conclusion_holds)

    def test_applies_example(self):
        r = gauss_theorem(5, 3, 10)
        self.assertTrue(r.hypotheses_hold and r.conclusion_holds)
        self.assertEqual((r.quotient, r.witness), (6, 2))

    def test_first_hypothesis_false(self):
        r = gauss_theorem(7, 3, 5)
        self.assertFalse(r.a_divides_product)
        self.assertIsNone(r.witness)

    def test_zero_a_is_rejected(self):
        with self.assertRaises(InputError):
            gauss_theorem(0, 3, 5)

    def test_large_integers(self):
        a, b = 10 ** 30 + 57, 10 ** 25 + 3
        c = a * 12345
        r = gauss_theorem(a, b, c)
        self.assertEqual(r.hypotheses_hold, math.gcd(a, b) == 1)
        if r.hypotheses_hold:
            self.assertEqual(a * r.witness, c)


class TestDiophantine(unittest.TestCase):
    def test_textbook_example(self):
        r = solve_diophantine(252, 105, 63)
        self.assertTrue(r.solvable)
        self.assertEqual(r.gcd, 21)
        self.assertEqual(r.particular, (-6, 15))
        self.assertEqual(r.direction, (5, -12))
        self.assertEqual(r.reduced, (12, 5, 3))

    def test_solvable_iff_gcd_divides_c(self):
        for a, b, c in itertools.product(range(-9, 10), range(-9, 10), range(-20, 21)):
            r = solve_diophantine(a, b, c)
            g = math.gcd(a, b)
            expected = (c == 0) if g == 0 else c % g == 0
            self.assertEqual(r.solvable, expected, (a, b, c))
            self.assertEqual(r.gcd, g)

    def test_every_member_of_the_family_is_a_solution(self):
        rng = random.Random(4)
        for _ in range(400):
            a, b = rng.randint(-60, 60), rng.randint(-60, 60)
            g = math.gcd(a, b)
            if g == 0:
                continue
            c = g * rng.randint(-50, 50)
            r = solve_diophantine(a, b, c)
            self.assertTrue(r.solvable)
            for k in range(-6, 7):
                x, y = solution_for(r, k)
                self.assertEqual(a * x + b * y, c, (a, b, c, k))

    def test_family_is_complete(self):
        """Every integer solution found by brute force belongs to the family (x0 + k*dx, y0 + k*dy)."""
        for a, b, c in [(7, 12, 100), (6, 9, 21), (-5, 8, 3), (10, 4, 6), (3, -7, -1)]:
            r = solve_diophantine(a, b, c)
            (x0, y0), (dx, dy) = r.particular, r.direction
            found = [(x, y) for x in range(-40, 41) for y in range(-40, 41) if a * x + b * y == c]
            self.assertTrue(found)
            for x, y in found:
                self.assertEqual((x - x0) % dx, 0)
                k = (x - x0) // dx
                self.assertEqual(y, y0 + k * dy, (a, b, c, x, y))

    def test_unsolvable(self):
        r = solve_diophantine(6, 9, 10)
        self.assertFalse(r.solvable)
        self.assertIsNone(r.particular)
        self.assertEqual([(x, y) for x in range(-50, 51) for y in range(-50, 51) if 6 * x + 9 * y == 10], [])

    def test_zero_coefficients(self):
        r = solve_diophantine(0, 5, 15)
        self.assertEqual((r.solvable, r.particular, r.direction), (True, (0, 3), (1, 0)))
        r = solve_diophantine(4, 0, 12)
        self.assertEqual((r.solvable, r.particular, r.direction), (True, (3, 0), (0, 1)))
        self.assertFalse(solve_diophantine(4, 0, 10).solvable)
        self.assertFalse(solve_diophantine(0, 5, 7).solvable)
        self.assertTrue(solve_diophantine(0, 0, 0).solvable)
        self.assertFalse(solve_diophantine(0, 0, 3).solvable)

    def test_c_zero_has_the_trivial_solution(self):
        r = solve_diophantine(12, 18, 0)
        self.assertEqual(r.particular, (0, 0))

    def test_negative_coefficients(self):
        r = solve_diophantine(-35, 21, 14)
        for k in range(-3, 4):
            x, y = solution_for(r, k)
            self.assertEqual(-35 * x + 21 * y, 14)

    def test_nonnegative_solutions_match_brute_force(self):
        for a, b, c in [(7, 12, 100), (3, 5, 40), (252, 105, 63), (6, 10, 8), (2, 3, 1), (5, 7, 0)]:
            r = solve_diophantine(a, b, c)
            expected = sorted((x, y) for x in range(0, c + 1) for y in range(0, c + 1) if a * x + b * y == c)
            count, lo, hi, listed = nonnegative_solutions(r)
            self.assertEqual(count, len(expected), (a, b, c))
            self.assertEqual(sorted((x, y) for _, x, y in listed), expected)

    def test_nonnegative_not_applicable_for_negative_coefficients(self):
        self.assertIsNone(nonnegative_solutions(solve_diophantine(-3, 5, 1)))
        self.assertIsNone(nonnegative_solutions(solve_diophantine(6, 9, 10)))

    def test_range_listing_and_errors(self):
        r = solve_diophantine(7, 12, 100)
        self.assertEqual([k for k, _, _ in solutions_in_range(r, -2, 2)], [-2, -1, 0, 1, 2])
        with self.assertRaises(ValueError):
            solution_for(solve_diophantine(6, 9, 10), 0)

    def test_large_integers(self):
        a, b = 10 ** 30 + 1, 10 ** 29 + 7
        c = math.gcd(a, b) * 987654321
        r = solve_diophantine(a, b, c)
        x, y = solution_for(r, 5)
        self.assertEqual(a * x + b * y, c)


if __name__ == "__main__":
    unittest.main()
