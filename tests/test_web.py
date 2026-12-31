"""Flask application: API, pages, error handling and consistency between templates, JavaScript and routes."""

import re
import shutil
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from algorithms.diffie_hellman import multiplicative_order
from algorithms.primes import is_prime
from markupsafe import escape
from education.catalog import MODULES, modules_in
from web.app import create_app

WEB = Path(__file__).resolve().parents[1] / "web"
JS = WEB / "static" / "js"
TEMPLATES = WEB / "templates"
read = lambda path: path.read_text(encoding="utf-8")  # noqa: E731


class WebTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.testing = True

    def setUp(self):
        self.client = self.app.test_client()

    def run_module(self, slug, payload):
        return self.client.post(f"/api/modules/{slug}", json=payload)

    def ok(self, slug, payload):
        response = self.run_module(slug, payload)
        self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
        data = response.get_json()
        self.assertTrue(data["ok"])
        return data["report"]

    def bad(self, slug, payload, fragment=None, status=400):
        response = self.run_module(slug, payload)
        self.assertEqual(response.status_code, status, response.get_data(as_text=True))
        data = response.get_json()
        self.assertFalse(data["ok"])
        if fragment:
            self.assertIn(fragment.lower(), data["error"].lower())
        return data


class TestModuleApi(WebTestCase):
    def test_every_example_of_every_module_works_through_the_api(self):
        for module in MODULES:
            for label, values in module.examples:
                report = self.ok(module.slug, values)
                for key in ("title", "answer", "steps", "checks", "warnings", "data"):
                    self.assertIn(key, report)
                self.assertTrue(report["steps"], (module.slug, label))

    def test_api_matches_the_python_report(self):
        report = self.ok("bezout", {"a": "252", "b": "105"})
        self.assertEqual(report["data"], {"a": "252", "b": "105", "gcd": "21", "x": "-2", "y": "5"})
        self.assertEqual(report["answer"][0], ["PGCD", "21"])

    def test_integers_are_serialized_as_strings_and_stay_exact(self):
        n = 10 ** 45 + 7
        report = self.ok("pgcd", {"a": str(3 * n), "b": str(5 * n)})
        self.assertEqual(report["data"]["gcd"], str(n))
        keys = self.ok("rsa-keys", {"p": str(2 ** 89 - 1), "q": str(2 ** 107 - 1), "e": ""})
        self.assertEqual(keys["data"]["n"], str((2 ** 89 - 1) * (2 ** 107 - 1)))

    def test_numbers_may_be_sent_as_json_numbers(self):
        self.assertEqual(self.ok("pgcd", {"a": 252, "b": 105})["data"]["gcd"], "21")

    def test_rsa_workflow_through_the_api(self):
        keys = self.ok("rsa-keys", {"p": "61", "q": "53", "e": "17"})["data"]
        self.assertEqual((keys["n"], keys["phi"], keys["d"]), ("3233", "3120", "2753"))
        enc = self.ok("rsa-encrypt", {"message": "65", "e": keys["public_key"]["e"], "n": keys["public_key"]["n"]})
        self.assertEqual(enc["data"]["output"], "2790")
        dec = self.ok("rsa-decrypt", {"ciphertext": enc["data"]["output"], "d": keys["private_key"]["d"], "n": keys["private_key"]["n"]})
        self.assertEqual(dec["data"]["output"], "65")
        trip = self.ok("rsa-roundtrip", {"message": "65", "e": "17", "d": "2753", "n": "3233"})
        self.assertIs(trip["data"]["verified"], True)

    def test_diffie_hellman_through_the_api(self):
        data = self.ok("diffie-hellman", {"p": "23", "g": "5", "a": "6", "b": "15"})["data"]
        self.assertEqual((data["A"], data["B"], data["secret_alice"], data["secret_bob"]), ("8", "19", "2", "2"))
        self.assertIs(data["match"], True)
        self.assertEqual(set(data["public_channel"]), {"p", "g", "A", "B"})

    def test_invalid_inputs_get_clear_400_errors(self):
        cases = [("pgcd", {"a": "abc", "b": "5"}, "whole number"), ("pgcd", {"a": "5"}, "b is required"),
                 ("pgcd", {"a": 1.5, "b": 2}, "whole number"), ("pgcd", {"a": True, "b": 2}, "whole number"),
                 ("gauss", {"a": "0", "b": "1", "c": "1"}, "non-zero"), ("totient", {"n": "10000000000000"}, "too large"),
                 ("inverse", {"a": "2", "n": "1"}, "at least 2"), ("fermat", {"p": "0", "a": "1"}, "at least 2"),
                 ("rsa-keys", {"p": "4", "q": "5", "e": ""}, "not prime"), ("rsa-keys", {"p": "5", "q": "5", "e": ""}, "different"),
                 ("rsa-keys", {"p": "61", "q": "53", "e": "4"}, "coprime"), ("rsa-encrypt", {"message": "-1", "e": "17", "n": "3233"}, "0 ≤ M < n"),
                 ("rsa-decrypt", {"ciphertext": "3233", "d": "2753", "n": "3233"}, "0 ≤ C < n"),
                 ("diffie-hellman", {"p": "23", "g": "1", "a": "6", "b": "15"}, "generator"),
                 ("diffie-hellman", {"p": "23", "g": "5", "a": "99", "b": "15"}, "private value a"),
                 ("diophantine", {"a": "1", "b": "1", "c": "1", "k_min": "0", "k_max": "500"}, "at most")]
        for slug, payload, fragment in cases:
            self.bad(slug, payload, fragment)

    def test_unknown_module_and_removed_algorithms(self):
        for slug in ("nope", "caesar", "vigenere"):
            self.bad(slug, {}, status=404)

    def test_suggestions_are_valid(self):
        for _ in range(20):
            s = self.client.post("/api/suggest").get_json()["suggestions"]
            p, q = int(s["rsa"]["p"]), int(s["rsa"]["q"])
            self.assertTrue(is_prime(p) and is_prime(q) and p != q)
            self.ok("rsa-keys", {"p": s["rsa"]["p"], "q": s["rsa"]["q"], "e": ""})
            d = s["diffie_hellman"]
            self.assertEqual(multiplicative_order(int(d["g"]), int(d["p"])), int(d["p"]) - 1)
            self.assertIs(self.ok("diffie-hellman", d)["data"]["match"], True)


class TestErrorHandling(WebTestCase):
    def test_body_must_be_a_json_object(self):
        for body in (dict(data="not json"), dict(data="not json", content_type="application/json"), dict(json=[1, 2]), dict(json="x")):
            response = self.client.post("/api/modules/pgcd", **body)
            self.assertEqual(response.status_code, 400)
            self.assertIn("json object", response.get_json()["error"].lower())

    def test_wrong_method_and_unknown_endpoint(self):
        response = self.client.get("/api/modules/pgcd")
        self.assertEqual(response.status_code, 405)
        self.assertFalse(response.get_json()["ok"])
        response = self.client.post("/api/does-not-exist", json={})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.get_json()["ok"])

    def test_oversized_request_rejected(self):
        response = self.run_module("pgcd", {"a": "1" * 20000, "b": "1"})
        self.assertEqual(response.status_code, 413)
        self.assertFalse(response.get_json()["ok"])

    def test_unexpected_exceptions_do_not_leak_details(self):
        def explode(values):
            raise RuntimeError("secret internal detail /etc/passwd")
        fake = SimpleNamespace(fields=(), run=explode)
        with patch("web.routes.api.get_module", return_value=fake), self.assertLogs(self.app.logger, level="ERROR"):
            response = self.run_module("pgcd", {})
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json(), {"ok": False, "error": "Internal server error."})
        self.assertNotIn("secret", response.get_data(as_text=True))
        self.ok("pgcd", {"a": "4", "b": "6"})          # the server keeps working

    def test_html_errors_for_pages(self):
        for path in ("/nope", "/mathematics/nope", "/mathematics/caesar", "/cryptography/nope", "/cryptography/caesar"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 404, path)
            self.assertIn("text/html", response.content_type)

    def test_security_headers(self):
        headers = self.client.get("/").headers
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["X-Frame-Options"], "DENY")


class TestPages(WebTestCase):
    def test_all_pages_load(self):
        paths = ["/", "/mathematics", "/cryptography", "/cryptography/rsa", "/cryptography/diffie-hellman"]
        paths += [f"/mathematics/{m.slug}" for m in modules_in("mathematics")]
        for path in paths:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            html = response.get_data(as_text=True)
            self.assertTrue("<title>" in html, "<title>")
            self.assertTrue("data-theme" in html, "data-theme")

    def test_home_page_content(self):
        html = self.client.get("/").get_data(as_text=True)
        for text in ("Mathematics Laboratory", "Cryptography Laboratory", "Learning objectives",
                     "From number theory to cryptography", "PGCD", "Diffie–Hellman"):
            self.assertTrue(text in html, text)

    def test_navigation_lists_exactly_the_syllabus(self):
        html = self.client.get("/mathematics/pgcd").get_data(as_text=True)
        for module in modules_in("mathematics"):
            self.assertTrue(f"/mathematics/{module.slug}" in html, f"/mathematics/{module.slug}")
        self.assertNotIn("Caesar", html)
        self.assertNotIn("Vigenère", html)

    def test_module_page_has_inputs_examples_and_theory(self):
        for module in modules_in("mathematics"):
            html = self.client.get(f"/mathematics/{module.slug}").get_data(as_text=True)
            for field in module.fields:
                self.assertIn(f'id="f-{field.name}"', html, (module.slug, field.name))
            self.assertTrue('id="example-select"' in html, 'id="example-select"')
            self.assertTrue('id="module-config"' in html, 'id="module-config"')
            self.assertTrue("Theory" in html, "Theory")
            self.assertTrue(str(escape(module.french)) in html, module.french)      # apostrophes are HTML-escaped

    def test_security_warnings_on_crypto_pages(self):
        rsa = self.client.get("/cryptography/rsa").get_data(as_text=True).lower()
        for phrase in ("never be used to protect", "textbook rsa", "tiny keys are insecure"):
            self.assertTrue(phrase in rsa, phrase)
        dh = self.client.get("/cryptography/diffie-hellman").get_data(as_text=True).lower()
        for phrase in ("man-in-the-middle", "not an encryption algorithm", "simulation", "no authentication"):
            self.assertTrue(phrase in dh, phrase)

    def test_every_asset_referenced_by_pages_is_served(self):
        for path in ("/", "/mathematics/bezout", "/cryptography/rsa", "/cryptography/diffie-hellman"):
            html = self.client.get(path).get_data(as_text=True)
            assets = re.findall(r'(?:href|src)="(/static/[^"]+)"', html)
            self.assertGreaterEqual(len(assets), 3, path)
            for asset in assets:
                response = self.client.get(asset)
                self.assertEqual(response.status_code, 200, asset)
                response.close()


class TestFrontendBackendConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.post_rules = {r.rule for r in cls.app.url_map.iter_rules() if "POST" in r.methods}

    def test_every_api_call_in_javascript_has_a_route_and_a_catalog_module(self):
        slugs = {m.slug for m in MODULES}
        used = set()
        for js_file in JS.glob("*.js"):
            source = read(js_file)
            used |= set(re.findall(r"""['"`](/api/[a-z/-]+)['"`]""", source))
            for slug in re.findall(r"/api/modules/([a-z-]+)['\"]", source):
                self.assertIn(slug, slugs, f"{js_file.name}: unknown module {slug}")
            for slug in re.findall(r"post\('([a-z-]+)'", source):
                self.assertIn(slug, slugs, f"{js_file.name}: unknown module {slug}")
        self.assertIn("/api/suggest", used)
        self.assertIn("/api/suggest", self.post_rules)
        self.assertIn("/api/modules/<slug>", self.post_rules)

    def test_every_dom_id_used_by_javascript_exists_in_the_templates(self):
        html = "".join(read(p) for p in TEMPLATES.rglob("*.html"))
        ids = set(re.findall(r'id="([\w-]+)"', html))
        for js_file in JS.glob("*.js"):
            source = read(js_file)
            used = set(re.findall(r"\$\('#([\w-]+)'", source)) | set(re.findall(r"\bfield\('([\w-]+)'\)", source))
            used |= set(re.findall(r"\$\('#([\w-]+)'\)", source))
            for dom_id in used:
                if dom_id.endswith("-"):          # built dynamically (module.js: '#f-' + field name): checked separately
                    continue
                self.assertIn(dom_id, ids, f"{js_file.name} uses #{dom_id}, missing from the templates")

    def test_every_button_in_the_templates_is_wired_up(self):
        pairs = {"module.html": "module.js", "rsa.html": "rsa.js", "diffie_hellman.html": "diffie_hellman.js"}
        for template, script in pairs.items():
            buttons = set(re.findall(r'<button[^>]*id="([\w-]+)"', read(TEMPLATES / template)))
            self.assertTrue(buttons, template)
            source = read(JS / script)
            for button in buttons:
                self.assertTrue(f"'{button}'" in source or f"'#{button}'" in source, f"{template}: #{button} has no handler in {script}")

    def test_diffie_hellman_stage_has_the_nine_steps(self):
        html = read(TEMPLATES / "diffie_hellman.html")
        steps = {int(n) for n in re.findall(r'data-step="(\d)"', html)}
        self.assertEqual(steps, set(range(1, 10)))

    def test_rsa_flow_has_the_eight_steps_and_the_script_marks_them(self):
        steps = {int(n) for n in re.findall(r'data-step="(\d)"', read(TEMPLATES / "rsa.html"))}
        self.assertEqual(steps, set(range(1, 9)))
        self.assertIn("markFlow(1, 6)", read(JS / "rsa.js"))

    def test_templates_reference_existing_static_files(self):
        for template in TEMPLATES.rglob("*.html"):
            for name in re.findall(r"filename='((?:js|css)/[\w.]+)'", read(template)):
                self.assertTrue((WEB / "static" / name).exists(), f"{template.name} references {name}")

    def test_no_mathematics_is_implemented_in_javascript(self):
        for js_file in JS.glob("*.js"):
            source = re.sub(r"/\*.*?\*/", "", read(js_file), flags=re.S)       # ignore comments
            source = re.sub(r"(?m)^\s*//.*$", "", source)
            for token in ("BigInt", "Math.pow", "Math.floor", "**", "modPow", "gcd(", "charCodeAt"):
                self.assertNotIn(token, source, f"{js_file.name} contains '{token}'")

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_javascript_files_have_valid_syntax(self):
        for js_file in sorted(JS.glob("*.js")):
            result = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, f"{js_file.name}: {result.stderr}")


if __name__ == "__main__":
    unittest.main()
