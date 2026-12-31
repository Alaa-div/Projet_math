"""Input validation, explanation reports and the module catalog (shared by CLI and web)."""

import random
import unittest

from education.arithmetic import explain_bezout, explain_diophantine, explain_euclid, explain_pgcd
from education.catalog import MODULES, get_module, modules_in
from education.cryptography import explain_dh, explain_rsa_keys
from education.report import Report, report_to_dict
from algorithms.diffie_hellman import run_diffie_hellman
from algorithms.rsa import generate_rsa_keys
from utils.errors import InputError
from utils.validation import MAX_DIGITS, parse_integer, parse_optional_integer

# Examples that deliberately illustrate a failing hypothesis (so one of their checks is expected to be false).
NEGATIVE_EXAMPLES = {("gauss", "Counterexample: PGCD ≠ 1"), ("gauss", "a does not divide bc"),
                     ("inverse", "No inverse: 6 modulo 9"), ("diophantine", "No solution (6x + 9y = 10)"),
                     ("diffie-hellman", "g not a primitive root")}


class TestValidation(unittest.TestCase):
    def test_accepts_integers_and_numeric_strings(self):
        self.assertEqual(parse_integer(252, "a"), 252)
        self.assertEqual(parse_integer(" -15 ", "a"), -15)
        self.assertEqual(parse_integer("+7", "a"), 7)
        self.assertEqual(parse_integer("1 000", "a"), 1000)
        self.assertEqual(parse_integer("0", "a"), 0)
        big = "9" * MAX_DIGITS
        self.assertEqual(parse_integer(big, "a"), int(big))

    def test_rejects_everything_else(self):
        for bad in ["", "  ", None, "abc", "1.5", "1e3", "--1", "12a", "٣", "0x10", 1.0, 2.5, True, False, [1], {"a": 1}, "9" * (MAX_DIGITS + 1)]:
            with self.assertRaises(InputError, msg=repr(bad)):
                parse_integer(bad, "a")

    def test_bounds(self):
        self.assertEqual(parse_integer(5, "n", minimum=5, maximum=5), 5)
        with self.assertRaises(InputError):
            parse_integer(4, "n", minimum=5)
        with self.assertRaises(InputError):
            parse_integer(6, "n", maximum=5)

    def test_optional(self):
        self.assertIsNone(parse_optional_integer("", "e"))
        self.assertIsNone(parse_optional_integer(None, "e"))
        self.assertEqual(parse_optional_integer("17", "e"), 17)
        with self.assertRaises(InputError):
            parse_optional_integer("x", "e")

    def test_error_messages_name_the_field(self):
        with self.assertRaises(InputError) as ctx:
            parse_integer("abc", "Prime p")
        self.assertIn("Prime p", str(ctx.exception))


def all_strings(value):
    """Every leaf of a serialized report."""
    if isinstance(value, dict):
        for item in value.values():
            yield from all_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from all_strings(item)
    else:
        yield value


class TestCatalogAndReports(unittest.TestCase):
    def test_catalog_has_exactly_the_syllabus(self):
        self.assertEqual([m.slug for m in modules_in("mathematics")],
                         ["pgcd", "euclid", "bezout", "gauss", "diophantine", "ppcm", "fermat", "totient", "inverse"])
        self.assertEqual([m.slug for m in modules_in("cryptography")],
                         ["rsa-keys", "rsa-encrypt", "rsa-decrypt", "rsa-roundtrip", "diffie-hellman"])
        self.assertEqual(len({m.slug for m in MODULES}), len(MODULES))
        self.assertIsNone(get_module("caesar"))
        self.assertIsNone(get_module("vigenere"))

    def test_every_example_runs_and_its_checks_hold(self):
        for module in MODULES:
            self.assertTrue(module.examples, module.slug)
            for label, values in module.examples:
                report = module.run(values)
                self.assertIsInstance(report, Report)
                self.assertTrue(report.answer and report.steps, (module.slug, label))
                if (module.slug, label) not in NEGATIVE_EXAMPLES:
                    failed = [c.statement for c in report.checks if not c.holds]
                    self.assertEqual(failed, [], (module.slug, label))

    def test_report_structure_is_consistent(self):
        for module in MODULES:
            for label, values in module.examples:
                report = module.run(values)
                for step in report.steps:
                    self.assertTrue(step.title)
                    if step.table:
                        for row in step.table.rows:
                            self.assertEqual(len(row), len(step.table.columns), (module.slug, step.title))
                        for r, c in step.table.highlight:
                            self.assertLess(r, len(step.table.rows))
                            self.assertLess(c, len(step.table.columns))
                    if step.grid:
                        self.assertTrue(step.grid.items)

    def test_serialized_reports_contain_no_raw_integers(self):
        """Integers must travel as strings (JavaScript loses precision above 2**53)."""
        for module in MODULES:
            for _, values in module.examples:
                data = report_to_dict(module.run(values))
                for leaf in all_strings(data):
                    self.assertFalse(isinstance(leaf, int) and not isinstance(leaf, bool), (module.slug, leaf))

    def test_large_numbers_survive_serialization_exactly(self):
        n = 10 ** 40 + 123
        data = report_to_dict(get_module("pgcd").run({"a": str(n * 3), "b": str(n * 5)}))
        self.assertEqual(data["answer"][0][1], str(n))

    def test_modules_only_raise_user_facing_errors(self):
        """Fuzz: whatever garbage is typed in a field, the only exception is InputError."""
        garbage = ["", " ", "abc", "1.5", "1e3", "--1", "٣", "0", "-1", "1", "2", "-7", "9" * 70, "999999999999999", "10000000000000"]
        rng = random.Random(12)
        for module in MODULES:
            for _ in range(60):
                values = {f.name: rng.choice(garbage) for f in module.fields}
                try:
                    report = module.run(values)
                except InputError:
                    continue
                self.assertTrue(report.answer)

    def test_missing_required_fields(self):
        for module in MODULES:
            required = [f for f in module.fields if not f.optional]
            with self.assertRaises(InputError, msg=module.slug):
                module.run({f.name: "" for f in module.fields} if required else {})

    def test_domain_error_messages(self):
        cases = [("gauss", {"a": "0", "b": "3", "c": "5"}, "non-zero"), ("fermat", {"p": "1", "a": "3"}, "at least 2"),
                 ("totient", {"n": "0"}, "at least 1"), ("inverse", {"a": "3", "n": "1"}, "at least 2"),
                 ("diophantine", {"a": "1", "b": "1", "c": "1", "k_min": "5", "k_max": "1"}, "greater than or equal"),
                 ("diophantine", {"a": "1", "b": "1", "c": "1", "k_min": "0", "k_max": "100"}, "At most"),
                 ("rsa-keys", {"p": "60", "q": "53", "e": ""}, "not prime"), ("rsa-keys", {"p": "61", "q": "53", "e": "15"}, "coprime"),
                 ("rsa-encrypt", {"message": "3233", "e": "17", "n": "3233"}, "0 ≤ M < n"),
                 ("diffie-hellman", {"p": "24", "g": "5", "a": "6", "b": "15"}, "not prime")]
        for slug, values, fragment in cases:
            with self.assertRaises(InputError, msg=slug) as ctx:
                get_module(slug).run(values)
            self.assertIn(fragment, str(ctx.exception))


class TestExplanationContent(unittest.TestCase):
    def test_pgcd_table_shows_the_divisions(self):
        report = explain_pgcd(252, 105)
        table = next(s.table for s in report.steps if s.table and "Division" in s.table.columns[1])
        self.assertEqual([r[1] for r in table.rows], ["252 = 105 × 2 + 42", "105 = 42 × 2 + 21", "42 = 21 × 2 + 0"])
        self.assertEqual(report.answer[0], ("PGCD(252, 105)", "21"))
        self.assertEqual(report.data["gcd"], 21)

    def test_euclid_highlights_the_last_nonzero_remainder(self):
        rng = random.Random(13)
        for _ in range(200):
            a, b = rng.randint(1, 10 ** 6), rng.randint(1, 10 ** 6)
            report = explain_euclid(a, b)
            table = next(s.table for s in report.steps if s.table)
            (row, col), = table.highlight
            self.assertTrue(table.stepper)
            if len(table.rows) >= 2:
                self.assertEqual(table.rows[row][col], str(report.data["gcd"]))
            self.assertEqual(table.rows[-1][3], "0")

    def test_bezout_report_verifies_the_identity(self):
        report = explain_bezout(252, 105)
        self.assertEqual(report.data["x"] * 252 + report.data["y"] * 105, report.data["gcd"])
        self.assertTrue(all(c.holds for c in report.checks))
        back = next(s.table for s in report.steps if s.table and s.table.title == "Step 2: Back-substitution")
        self.assertEqual(back.rows[-1][2], "21 = (-2) × 252 + 5 × 105")

    def test_diophantine_report_solutions_satisfy_the_equation(self):
        rng = random.Random(14)
        for _ in range(150):
            a, b, c = rng.randint(-40, 40), rng.randint(-40, 40), rng.randint(-200, 200)
            report = explain_diophantine(a, b, c)
            if report.data.get("x0") is not None and "dx" in report.data:
                x0, y0, dx, dy = (report.data[k] for k in ("x0", "y0", "dx", "dy"))
                self.assertEqual(a * x0 + b * y0, c, (a, b, c))
                self.assertEqual(a * dx + b * dy, 0, (a, b, c))
            self.assertTrue(all(ch.holds for ch in report.checks) or not report.data["solvable"])

    def test_rsa_report_lists_the_ten_stages_of_the_workflow(self):
        report = explain_rsa_keys(generate_rsa_keys(61, 53, 17))
        titles = [s.title for s in report.steps]
        for needle in ("p is prime", "q is prime", "modulus n", "totient", "public exponent", "private exponent", "Relationship", "keys"):
            self.assertTrue(any(needle in t for t in titles), needle)
        relation = next(s for s in report.steps if s.title.startswith("7."))
        self.assertEqual(relation.result, "17 × 2753 = 46801 = 1 + 15 × 3120")
        self.assertTrue(all(c.holds for c in report.checks))

    def test_dh_report_separates_public_and_private_information(self):
        report = explain_dh(run_diffie_hellman(23, 5, 6, 15))
        self.assertEqual([s.visibility for s in report.steps],
                         ["public", "private", "private", "public", "public", "exchanged", "shared", "shared", "shared"])
        self.assertEqual([s.owner for s in report.steps][1:3], ["alice", "bob"])
        # what travels on the public channel never contains the private values
        self.assertEqual(set(report.data["public_channel"]), {"p", "g", "A", "B"})
        self.assertEqual(report.data["public_channel"], {"p": 23, "g": 5, "A": 8, "B": 19})
        exchange_step = report.steps[5]
        self.assertNotIn("a =", exchange_step.result + exchange_step.formula)
        self.assertTrue(report.data["match"] and all(c.holds for c in report.checks))
        self.assertTrue(any("never leave" in w for w in report.warnings))


if __name__ == "__main__":
    unittest.main()
