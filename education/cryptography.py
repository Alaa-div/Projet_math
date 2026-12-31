"""Explanations for Part II: RSA and Diffie-Hellman."""

from algorithms.diffie_hellman import DHExchange
from algorithms.rsa import RSAKeyPair, RSAOperation, RSARoundTrip
from education.arithmetic import bezout_table, euclid_table, modexp_table
from education.report import Check, Report, Step, yes_no

SECURITY_WARNING = ("Educational implementation: tiny numbers, no padding. It must never be used to protect sensitive data.")


def _prime_text(label: str, report) -> str:
    if report.method == "trial division":
        return f"No divisor of {report.n} was found up to √{report.n} (about {report.checked_up_to}): {label} is prime."
    return f"{label} = {report.n} passes the Miller-Rabin test" + ("." if report.certain else " (probable prime).")


# ---- RSA ---------------------------------------------------------------------------------

def explain_rsa_keys(k: RSAKeyPair) -> Report:
    mult = (k.e * k.d - 1) // k.phi
    steps = [
        Step("1. Check that p is prime", "p must be prime", f"p = {k.p}: prime", _prime_text("p", k.p_primality)),
        Step("2. Check that q is prime and q ≠ p", "q must be prime, q ≠ p", f"q = {k.q}: prime, different from p",
             _prime_text("q", k.q_primality) + " Two distinct primes are required so that φ(n) = (p − 1)(q − 1)."),
        Step("3. Compute the modulus n", "n = p × q", f"n = {k.p} × {k.q} = {k.n}",
             "n is part of both keys and is public. Its security rests on the difficulty of recovering p and q from n (factorization)."),
        Step("4. Compute Euler's totient φ(n)", "φ(n) = (p − 1)(q − 1)", f"φ(n) = {k.p - 1} × {k.q - 1} = {k.phi}",
             "φ(n) counts the integers from 1 to n that are coprime with n. The ones that are not are the q multiples of p and the p multiples of q, "
             "with n counted twice: n − (p + q − 1) = (p − 1)(q − 1). Only someone who knows p and q can compute it easily."),
        Step("5. Choose the public exponent e",
             "1 < e < φ(n)   and   PGCD(e, φ(n)) = 1", f"e = {k.e}   ({'chosen automatically' if k.auto_e else 'entered by the user'})",
             f"e must be coprime with φ(n), otherwise it has no inverse modulo φ(n). Euclid's algorithm gives PGCD({k.e}, {k.phi}) = {k.gcd_e_phi.gcd}.",
             table=euclid_table(k.gcd_e_phi, f"PGCD({k.e}, {k.phi})", collapsed=True)),
        Step("6. Compute the private exponent d", "d = e⁻¹ mod φ(n)    i.e.    e × d ≡ 1 (mod φ(n))", f"d = {k.d}",
             "d is the modular inverse of e modulo φ(n), found with the extended Euclidean algorithm (Bézout identity).",
             table=bezout_table(k.inverse.bezout, f"Bézout for ({k.e}, {k.phi})")),
        Step("7. Relationship between e, d and φ(n)", "e × d = 1 + k × φ(n)", f"{k.e} × {k.d} = {k.e * k.d} = 1 + {mult} × {k.phi}",
             "Because e×d ≡ 1 (mod φ(n)), raising M to e×d returns M: by Euler's theorem M^φ(n) ≡ 1 (mod n), so "
             "(M^e)^d = M^(1 + k·φ(n)) ≡ M (mod n). This is why decryption works."),
        Step("8. The keys", "Public key (e, n)   —   Private key (d, n)", f"public = ({k.e}, {k.n});   private = ({k.d}, {k.n})",
             "The public key may be published. The private key (d) must stay secret: p, q and φ(n) must be kept secret too.", visibility="public"),
    ]
    checks = [Check("p is prime", k.p_primality.is_prime), Check("q is prime", k.q_primality.is_prime), Check("p ≠ q", k.p != k.q),
              Check(f"n = p × q = {k.n}", k.n == k.p * k.q), Check("PGCD(e, φ(n)) = 1", k.gcd_e_phi.gcd == 1),
              Check(f"e × d mod φ(n) = {(k.e * k.d) % k.phi}", (k.e * k.d) % k.phi == 1)]
    answer = [("n = p × q", str(k.n)), ("φ(n)", str(k.phi)), ("e", str(k.e)), ("d", str(k.d)),
              ("Public key (e, n)", f"({k.e}, {k.n})"), ("Private key (d, n)", f"({k.d}, {k.n})")]
    data = {"p": k.p, "q": k.q, "n": k.n, "phi": k.phi, "e": k.e, "d": k.d,
            "public_key": {"e": k.e, "n": k.n}, "private_key": {"d": k.d, "n": k.n}, "auto_e": k.auto_e}
    warnings = [SECURITY_WARNING]
    if k.n < 10 ** 12:
        warnings.append(f"n has only {k.n.bit_length()} bits: it can be factored instantly. Real RSA uses 2048 bits or more.")
    return Report("RSA key generation", answer, steps, checks, warnings, data)


def explain_rsa_operation(op: RSAOperation) -> Report:
    enc = op.kind == "encrypt"
    value_name, out_name = ("M", "C") if enc else ("C", "M")
    formula = "C = M^e mod n" if enc else "M = C^d mod n"
    steps = [
        Step("1. Check the range", f"0 ≤ {value_name} < n", f"0 ≤ {op.value} < {op.modulus}",
             "RSA works on integers smaller than n. A longer message must be cut into blocks smaller than n." if enc
             else "A valid ciphertext is an integer smaller than n."),
        Step(f"2. Compute {out_name} by modular exponentiation", formula,
             f"{out_name} = {op.value}^{op.exponent} mod {op.modulus} = {op.output}",
             "The huge number is never built: square-and-multiply reduces modulo n at every step.",
             table=modexp_table(op.modexp, stepper=True)),
    ]
    checks = [Check(f"0 ≤ {out_name} < n", 0 <= op.output < op.modulus)]
    warnings = list(op.warnings) + [SECURITY_WARNING]
    title = "RSA encryption" if enc else "RSA decryption"
    data = {"kind": op.kind, "input": op.value, "output": op.output, "exponent": op.exponent, "modulus": op.modulus}
    return Report(title, [(out_name, str(op.output))], steps, checks, warnings, data)


def explain_rsa_roundtrip(rt: RSARoundTrip) -> Report:
    enc, dec = explain_rsa_operation(rt.encryption), explain_rsa_operation(rt.decryption)
    steps = [Step(f"Encryption — {s.title}", s.formula, s.result, s.explanation, s.table) for s in enc.steps]
    steps += [Step(f"Decryption — {s.title}", s.formula, s.result, s.explanation, s.table) for s in dec.steps]
    m, c, m2 = rt.encryption.value, rt.encryption.output, rt.decryption.output
    steps.append(Step("Verification", "decrypt(encrypt(M)) = M", f"M = {m},   C = {c},   decrypted = {m2}",
                      "The original message is recovered exactly." if rt.verified else "The message was NOT recovered: the keys do not match."))
    checks = [Check(f"The decrypted message {m2} equals the original message {m}", rt.verified)]
    return Report("RSA encryption, decryption and verification",
                  [("Message M", str(m)), ("Ciphertext C", str(c)), ("Decrypted message", str(m2)), ("Original recovered", yes_no(rt.verified))],
                  steps, checks, enc.warnings, {"message": m, "ciphertext": c, "decrypted": m2, "verified": rt.verified})


# ---- Diffie-Hellman ------------------------------------------------------------------------------

def explain_dh(x: DHExchange) -> Report:
    steps = [
        Step("1. Public parameters", "p prime,  g a generator", f"p = {x.p},  g = {x.g}",
             "Alice and Bob agree on p and g in public. Anyone, including an eavesdropper, may know them.", visibility="public", owner="both"),
        Step("2. Alice chooses her private value", "a (kept secret)", f"a = {x.a}",
             "Alice never sends a. It stays on her side.", visibility="private", owner="alice"),
        Step("3. Bob chooses his private value", "b (kept secret)", f"b = {x.b}",
             "Bob never sends b. It stays on his side.", visibility="private", owner="bob"),
        Step("4. Alice computes her public value", "A = g^a mod p", f"A = {x.g}^{x.a} mod {x.p} = {x.A}",
             "Computing A is easy; recovering a from A is the discrete logarithm problem, believed hard for large p.",
             table=modexp_table(x.power_A, collapsed=True), visibility="public", owner="alice"),
        Step("5. Bob computes his public value", "B = g^b mod p", f"B = {x.g}^{x.b} mod {x.p} = {x.B}", "",
             table=modexp_table(x.power_B, collapsed=True), visibility="public", owner="bob"),
        Step("6. The public values are exchanged", "Alice → Bob: A      Bob → Alice: B", f"A = {x.A},   B = {x.B}",
             "Only A and B travel over the public channel. An eavesdropper sees p, g, A and B, never a or b.", visibility="exchanged", owner="both"),
        Step("7. Alice computes the shared secret", "S_A = B^a mod p", f"S_A = {x.B}^{x.a} mod {x.p} = {x.secret_alice}",
             "Alice combines Bob's public value with her private value.", table=modexp_table(x.power_secret_alice, collapsed=True),
             visibility="shared", owner="alice"),
        Step("8. Bob computes the shared secret", "S_B = A^b mod p", f"S_B = {x.A}^{x.b} mod {x.p} = {x.secret_bob}",
             "Bob combines Alice's public value with his private value.", table=modexp_table(x.power_secret_bob, collapsed=True),
             visibility="shared", owner="bob"),
        Step("9. Compare the secrets", "S_A = S_B", f"{x.secret_alice} {'=' if x.secrets_match else '≠'} {x.secret_bob}",
             "They are equal because  S_A = (g^b)^a = g^(a×b) = (g^a)^b = S_B  (mod p).  Cross-check: "
             f"g^(a×b) mod p = {x.g}^{x.a * x.b} mod {x.p} = {x.shared_direct.result}.", visibility="shared", owner="both"),
    ]
    checks = [Check("p is prime", x.p_primality.is_prime),
              Check(f"S_A = S_B = {x.secret_alice}", x.secrets_match),
              Check(f"S_A = g^(a×b) mod p = {x.shared_direct.result}", x.secret_alice == x.shared_direct.result)]
    if x.primitive_root is not None:
        checks.append(Check(f"g is a primitive root modulo p: the order of g is {x.order_g}, and p − 1 = {x.p - 1}", x.primitive_root))
    warnings = list(x.warnings) + [
        "Simulation only: both private values are on this screen for teaching. In a real exchange a and b never leave their owners.",
        "Without authentication, Diffie-Hellman is vulnerable to a man-in-the-middle attack, and it does not encrypt anything by itself: it only produces a shared secret."]
    data = {"p": x.p, "g": x.g, "a": x.a, "b": x.b, "A": x.A, "B": x.B, "secret_alice": x.secret_alice, "secret_bob": x.secret_bob,
            "match": x.secrets_match, "order_g": x.order_g, "primitive_root": x.primitive_root,
            "public_channel": {"p": x.p, "g": x.g, "A": x.A, "B": x.B}}
    return Report("Diffie-Hellman key exchange",
                  [("Alice's public value A", str(x.A)), ("Bob's public value B", str(x.B)),
                   ("Shared secret (Alice)", str(x.secret_alice)), ("Shared secret (Bob)", str(x.secret_bob)),
                   ("Secrets identical", yes_no(x.secrets_match))], steps, checks, warnings, data)
