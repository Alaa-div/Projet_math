"""The terminal application: navigation, every module, validation and error handling."""

import subprocess
import sys
import unittest
from pathlib import Path

from education.catalog import modules_in

ROOT = Path(__file__).resolve().parents[1]


def run_cli(inputs: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "main.py"], input="\n".join(inputs) + "\n", capture_output=True,
                          text=True, cwd=ROOT, timeout=90)


class TestCli(unittest.TestCase):
    def assertCleanRun(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_exit_and_about(self):
        result = run_cli(["3", "", "0"])
        self.assertCleanRun(result)
        for text in ("About CryptoLab", "PGCD", "RSA and Diffie–Hellman", "NEVER", "Goodbye"):
            self.assertIn(text, result.stdout)

    def test_main_menu_matches_the_new_syllabus(self):
        out = run_cli(["0"]).stdout
        self.assertIn("Mathematics Laboratory", out)
        self.assertIn("Cryptography Laboratory", out)
        self.assertNotIn("Caesar", out)
        self.assertNotIn("Vigenère", out)

    def test_every_mathematics_module_runs_with_its_first_example(self):
        modules = modules_in("mathematics")
        inputs = ["1"]
        for module in modules:
            inputs += [str(module.number), "2", "1", "", "0"]      # choose module, example #1, run, Enter, back
        inputs += ["0", "0"]
        result = run_cli(inputs)
        self.assertCleanRun(result)
        for text in ("PGCD(252, 105)", "Euclid's algorithm", "Bézout identity", "Gauss's theorem", "Diophantine equation",
                     "PPCM(12, 18)", "Fermat's little theorem", "Euler's totient", "Modular inverse of 17"):
            self.assertIn(text, result.stdout)
        self.assertGreaterEqual(result.stdout.count("Verification"), 9)       # one verification block per module

    def test_entering_own_values(self):
        result = run_cli(["1", "3", "1", "252", "105", "", "0", "0", "0"])
        self.assertCleanRun(result)
        for text in ("21 = (-2) × 252 + 5 × 105", "Back-substitution", "✔"):
            self.assertIn(text, result.stdout)

    def test_invalid_values_show_an_error_and_do_not_crash(self):
        result = run_cli(["1", "8", "1", "abc", "", "0", "0", "0"])
        self.assertCleanRun(result)
        self.assertIn("must be a whole number", result.stdout)
        result = run_cli(["1", "9", "1", "6", "9", "", "0", "0", "0"])     # no inverse of 6 modulo 9: an answer, not an error
        self.assertCleanRun(result)
        self.assertIn("does not exist", result.stdout)

    def test_rsa_workflow_reuses_the_generated_keys(self):
        # Cryptography -> RSA -> 1 generate (61, 53, 17) -> 5 round trip (message 65, defaults for e, d, n)
        result = run_cli(["2", "1", "1", "61", "53", "17", "", "5", "65", "", "", "", "", "0", "0", "0"])
        self.assertCleanRun(result)
        for text in ("RSA key generation", "Using the last generated key pair", "Original recovered", "2790"):
            self.assertIn(text, result.stdout)

    def test_rsa_validation_errors(self):
        result = run_cli(["2", "1", "1", "60", "53", "", "", "0", "0", "0"])
        self.assertCleanRun(result)
        self.assertIn("is not prime", result.stdout)

    def test_diffie_hellman_example_and_suggestions(self):
        result = run_cli(["2", "2", "3", "1", "", "2", "", "0", "0", "0"])
        self.assertCleanRun(result)
        self.assertIn("Secrets identical", result.stdout)
        self.assertIn("never leave", result.stdout)
        self.assertIn("Suggested values", result.stdout)

    def test_invalid_menu_choice_and_closed_input(self):
        result = run_cli(["9", "0"])
        self.assertCleanRun(result)
        self.assertIn("Invalid choice", result.stdout)
        result = subprocess.run([sys.executable, "main.py"], input="", capture_output=True, text=True, cwd=ROOT, timeout=30)
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
