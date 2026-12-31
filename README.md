# CryptoLab

An educational **mathematics and cryptography laboratory**. It covers exactly the arithmetic and
number theory behind RSA and Diffie–Hellman, then applies it to the two protocols. Every calculation
accepts your own values, shows its intermediate steps, explains why the method works and verifies
its own result.

It has two interfaces that share the same algorithms, explanations and input validation:

- a **website** (Flask, HTML/CSS and vanilla JavaScript) with tables, step-through controls and diagrams;
- a **terminal application** (Rich).

> ⚠️ **Security warning.** The cryptography here is educational. It uses small numbers, integer messages
> and no padding. **Never use it to protect real data.** For real applications, use a vetted cryptography library.

## Topics covered

**Part I: Arithmetic and number theory** (Mathematics Laboratory)

| # | Module | What you can do |
|---|---|---|
| 1 | PGCD | Greatest common divisor, with the successive divisions and a prime-factorization cross-check |
| 2 | Euclid's algorithm | Step through every iteration `a = bq + r`; the final non-zero remainder is highlighted |
| 3 | Bézout | Extended algorithm: coefficients `x`, `y`, the back-substitution table and the verification `ax + by = PGCD` |
| 4 | Gauss | Test the hypotheses of Gauss's theorem, see the proof with your numbers, or a counterexample |
| 5 | Diophantine equation | Solvability, particular solution, general solution `(x₀ + kb/g, y₀ − ka/g)`, a table of solutions for any range of `k`, non-negative solutions |
| 6 | PPCM | Least common multiple from the PGCD, with a prime-exponent cross-check and a minimality certificate |
| 7 | Fermat's little theorem | Conditions, `a^(p−1) mod p` by square-and-multiply, the cycle of powers, counterexamples and pseudoprimes |
| 8 | Euler's totient | `φ(n)` from the prime factorization, the list of coprime integers (small `n`), links to RSA |
| 9 | Modular inverse | Existence condition, Bézout derivation, positive representative, verification, residue table |

**Part II: Cryptography** (Cryptography Laboratory)

- **RSA**: key generation from `p`, `q` (checks, `n`, `φ(n)`, `e`, `d`, public and private keys), encryption and decryption of integer messages, round-trip verification, a flow diagram.
- **Diffie–Hellman**: an Alice and Bob simulation where public values, private values, exchanged values and the shared secret are clearly separated.

### About "Gauss"

The syllabus order (PGCD, Euclid, Bézout, *Gauss*, Diophantine equation) is the standard arithmetic sequence
in which Gauss means the **théorème (lemme) de Gauss**: *if a divides bc and PGCD(a, b) = 1, then a divides c*.
That is what CryptoLab implements (`algorithms/gauss.py`), and it is the theorem used to prove the general solution
of `ax + by = c`. It is deliberately isolated in its own module. No Gaussian matrix elimination is included. If your
course means something else, only that module and its explanation need to change.

## Architecture

```
CryptoLab/
├── main.py                 # terminal entry point
├── requirements.txt        # Flask, rich
├── algorithms/             # pure mathematics: no printing, no input(), no Flask, no Rich
│   ├── euclid.py           #   PGCD, Euclid (the single implementation)
│   ├── bezout.py           #   extended algorithm with back-substitution
│   ├── gauss.py  diophantine.py  ppcm.py  fermat.py  totient.py  modular_inverse.py
│   ├── modexp.py           #   square-and-multiply (with optional trace)
│   ├── primes.py           #   primality (trial division, Miller–Rabin), factorization
│   └── rsa.py  diffie_hellman.py
├── education/              # turns results into explanations (shared by CLI and web)
│   ├── report.py           #   Report / Step / Table / Grid / Check structures
│   ├── arithmetic.py  cryptography.py   # explanation builders
│   └── catalog.py          #   the 14 modules: fields, examples, run()
├── utils/
│   ├── validation.py  errors.py         # input validation, user-facing InputError
│   └── ui.py                            # Rich helpers (terminal)
├── menus/                  # terminal menus (mathematics, cryptography, shared runner)
├── web/
│   ├── app.py              # Flask pages, error handling
│   ├── routes/api.py       # one generic JSON endpoint driven by the catalog
│   ├── templates/          # base, home, group, module, rsa, diffie_hellman, lessons/
│   └── static/  css/ (main, pages)   js/ (main, report, module, rsa, diffie_hellman)
└── tests/                  # unittest suites
```

Design rules:

- **One source of truth.** Euclid's algorithm, the extended algorithm and modular exponentiation each exist once; the inverse, RSA, Fermat and Diffie–Hellman are built on them.
- **Algorithms return data, `education` explains it.** A `Report` (answer, ordered steps with formula, values, result and explanation, tables, checks, warnings) is rendered by both the CLI and the browser.
- **Routes contain no mathematics.** `POST /api/modules/<slug>` looks the module up in the catalog and returns its report.
- **JavaScript performs no calculation.** It sends your values and displays the report. Integers travel as strings, so large numbers are never rounded. A test enforces this.
- **Only `InputError` messages are shown to users.** Any other exception is logged on the server and reported generically.

## Installation (Windows PowerShell)

Requirements: Python **3.11 or newer**.

```powershell
cd CryptoLab

# 1. Create the virtual environment (first time only)
python -m venv .venv

# 2. Activate it (the prompt then starts with "(.venv)")
.venv\Scripts\Activate.ps1
#    If PowerShell refuses to run the script:  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# 3. Install the dependencies (Flask and Rich)
python -m pip install -r requirements.txt
```

On Linux or macOS, activate with `source .venv/bin/activate`.

## Running the website

```powershell
python -m flask --app web.app run --debug
```

Open **http://127.0.0.1:5000**. Stop the server with **Ctrl+C**. Pages:

- `/` Home, `/mathematics` and `/mathematics/<module>` (pgcd, euclid, bezout, gauss, diophantine, ppcm, fermat, totient, inverse),
- `/cryptography`, `/cryptography/rsa`, `/cryptography/diffie-hellman`.

Each mathematics page has your inputs, an examples menu, the step-by-step report and a theory section. The theme (dark or light) follows your system and can be switched in the navigation bar.

## Putting the website online

The website is a standard Flask application, so it can be hosted on any Python host. Never use `--debug` on a public server.

- **Production command** (Linux hosts such as Render): `gunicorn web.app:app`. It is already in the `Procfile`, and `gunicorn` is installed from `requirements.txt` on non-Windows systems.
- **Python version:** `.python-version` pins Python 3.12 (the version the project was tested with).
- **Render (free plan):** push the project to a GitHub repository, create a *Web Service* from it, choose the *Free* instance type, build command `pip install -r requirements.txt`, start command `gunicorn web.app:app`. A free service goes to sleep after about 15 minutes without visits and takes around a minute to wake up.
- **PythonAnywhere (free plan):** upload the project, create a virtual environment and run `pip install -r requirements.txt`, add a *manual configuration* web app, and point its WSGI file at `from web.app import app as application` (with the project folder added to `sys.path`). A free web app must be renewed from the *Web* tab before it expires.
- The site has no accounts, no database and no secrets. It is public to anyone with the link, so keep the educational disclaimers visible.

## Running the terminal application

```powershell
python main.py
```

Main menu → Mathematics Laboratory (9 modules) or Cryptography Laboratory (RSA, Diffie–Hellman). Each module lets you enter your own values or load an example. RSA remembers the last generated key pair as default values for encryption and decryption.

## The two demonstrations

**RSA** (`p = 61`, `q = 53`, `e = 17`):
`n = 3233`, `φ(n) = 60 × 52 = 3120`, `d = 17⁻¹ mod 3120 = 2753`, and `17 × 2753 = 46801 = 1 + 15 × 3120`.
Message `M = 65` → `C = 65¹⁷ mod 3233 = 2790` → `2790²⁷⁵³ mod 3233 = 65`. The page walks through each stage (check primes, `n`, `φ(n)`, `e`, `d`, relation `e·d = 1 + kφ(n)`, keys) and verifies that the original is recovered. Messages are integers `0 ≤ M < n`; primes up to about 10⁶⁰ are accepted (Miller–Rabin is deterministic below 3.3×10²⁴; above that a prime is reported as "probable").

**Diffie–Hellman** (`p = 23`, `g = 5`, `a = 6`, `b = 15`):
`A = 5⁶ mod 23 = 8`, `B = 5¹⁵ mod 23 = 19`, Alice computes `19⁶ mod 23 = 2`, Bob computes `8¹⁵ mod 23 = 2`, and the cross-check `g^(ab) mod p` is also 2. The interface separates *public* (p, g, A, B), *private* (a, b), *exchanged* (A, B) and *shared secret* information, and the "eavesdropper" box never lists `a` or `b`. Warnings appear when `g` is not a primitive root or a private value is trivial.

## API

All endpoints are `POST` with a JSON body and return `{"ok": true, "report": {...}}` or `{"ok": false, "error": "..."}`
(HTTP 400 for invalid input, 404, 405, 413 or a generic 500).

| Endpoint | Body |
|---|---|
| `/api/modules/<slug>` | the module's fields, for example `{"a": "252", "b": "105"}` |
| `/api/suggest` | none: random RSA primes and Diffie–Hellman parameters |

Slugs: `pgcd`, `euclid`, `bezout`, `gauss`, `diophantine` (`a`, `b`, `c`, optional `k_min`, `k_max`), `ppcm`, `fermat` (`p`, `a`),
`totient` (`n`), `inverse` (`a`, `n`), `rsa-keys` (`p`, `q`, optional `e`), `rsa-encrypt` (`message`, `e`, `n`),
`rsa-decrypt` (`ciphertext`, `d`, `n`), `rsa-roundtrip` (`message`, `e`, `d`, `n`), `diffie-hellman` (`p`, `g`, `a`, `b`).

Limits: values up to 60 digits; factorization-based modules (totient, primality by trial division, generator checks) up to 10¹² (larger numbers use Miller–Rabin where only primality is needed); at most 25 values of `k` displayed at once; request bodies up to 16 KB.

## Tests

```powershell
python -m unittest discover -v
```

The suite checks, with independent oracles (`math.gcd`, `math.lcm`, `pow(a, -1, n)`, brute force):

- Euclid, Bézout (including every intermediate line of the back-substitution), Gauss (exhaustively on small values), Diophantine solutions (completeness against brute force), PPCM, Fermat for all small primes and bases, totient, and the modular inverse;
- modular exponentiation tables, primality (sieve, Carmichael numbers, Mersenne numbers), RSA (all 3233 messages of the textbook key recovered, key invariants, rejected inputs), Diffie–Hellman (equal secrets for every `g`, `a`, `b` on small primes);
- input validation and fuzzing, report structure and serialization, the Flask API, error handling (no internal details leaked), pages, consistency between templates, JavaScript and routes (every endpoint, button and DOM id exists, no mathematics in JavaScript, JS syntax with Node.js if installed), and the terminal application.

## Limitations

- RSA and Diffie–Hellman are educational: small numbers by design, no padding, deterministic encryption of single integers, Python's `random` for suggestions. A man-in-the-middle can break unauthenticated Diffie–Hellman, which also encrypts nothing by itself.
- Factorization uses trial division (limit 10¹²), so `φ(n)` for arbitrary larger `n` is refused; RSA computes `φ(n)` from `p` and `q` instead.
- The Flask development server is for local use only: no authentication, no HTTPS.
