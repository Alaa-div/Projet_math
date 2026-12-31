"""Explanations for Part I: Arithmetic and Number Theory.

Each `explain_*` function runs the algorithm and builds a Report. No calculation is
invented here: every number shown comes from the algorithm results.
"""

from algorithms.bezout import BezoutResult, bezout
from algorithms.diophantine import nonnegative_solutions, solutions_in_range, solve_diophantine
from algorithms.euclid import EuclidResult, divides, euclid
from algorithms.fermat import fermat
from algorithms.gauss import gauss_theorem
from algorithms.modexp import ModExpResult
from algorithms.modular_inverse import modular_inverse
from algorithms.ppcm import ppcm
from algorithms.totient import MAX_LIST, euler_phi
from algorithms.primes import factor_comparison
from education.report import (Check, Grid, GridItem, Report, Step, Table, combination, division_line,
                              paren, yes_no)

MAX_GRID = 60


# ---- Reusable tables -------------------------------------------------------------

def euclid_table(run: EuclidResult, title: str = "Euclidean divisions", stepper: bool = False,
                 collapsed: bool = False) -> Table | None:
    """The table  a = b·q + r  for every iteration; the last non-zero remainder is highlighted."""
    if not run.steps:
        return None
    rows = [[str(s.index), division_line(s.dividend, s.divisor, s.quotient, s.remainder),
             str(s.quotient), str(s.remainder)] for s in run.steps]
    n = len(run.steps)
    highlight = [(n - 2, 3)] if n >= 2 else [(0, 1)]
    caption = f"The last non-zero remainder is {run.gcd}: it is the PGCD." if n >= 2 else \
        f"The first division is exact (remainder 0), so the divisor {run.gcd} is the PGCD."
    return Table(title, ["#", "Division  (a = b × q + r)", "Quotient q", "Remainder r"], rows,
                 caption, highlight, stepper, collapsed)


def modexp_table(run: ModExpResult, collapsed: bool = False, stepper: bool = False) -> Table | None:
    """The square-and-multiply table of a modular power."""
    if not run.traced:
        return None
    rows = [[str(r.index), str(r.bit), str(r.power), str(r.result)] for r in run.rows]
    caption = (f"{run.exponent} in binary is {run.binary}. Bits are read from the right: when the bit is 1, "
               "multiply the result by the current power; the power is squared at every step.")
    return Table(f"{run.base}^{run.exponent} mod {run.modulus}",
                 ["i", "bit eᵢ", f"{run.reduced_base}^(2^i) mod {run.modulus}", "partial result"], rows,
                 caption, [(len(rows) - 1, 3)] if rows else [], stepper, collapsed)


def bezout_table(result: BezoutResult, title: str = "Back-substitution") -> Table | None:
    """How the PGCD is rewritten step by step as a combination of a and b."""
    if not result.combinations:
        return None
    g = result.gcd
    rows = []
    for i, c in enumerate(result.combinations):
        collected = f"{g} = {combination(c.u, c.first, c.v, c.second)}"
        if i == 0:
            substitution = f"{g} = {c.via.dividend} - {c.via.quotient} × {c.via.divisor}   (from division {c.via.index})"
        else:
            previous = result.combinations[i - 1]
            substitution = (f"{g} = {paren(previous.u)} × {previous.first} + {paren(previous.v)} × "
                            f"({c.via.dividend} - {c.via.quotient} × {c.via.divisor})   (division {c.via.index})")
        rows.append([str(i + 1), substitution, collected])
    return Table(title, ["#", "Substitution", "Collected expression"], rows,
                 "Each line replaces the smaller number by its expression from the previous division.",
                 [(len(rows) - 1, 2)], stepper=True)


def _euclid_data(run: EuclidResult) -> dict:
    return {"gcd": run.gcd, "divisions": len(run.steps)}


# ---- 3.1 PGCD ----------------------------------------------------------------------

def explain_pgcd(a: int, b: int) -> Report:
    run = euclid(a, b)
    g = run.gcd
    steps: list[Step] = []
    warnings: list[str] = []
    if a < 0 or b < 0:
        steps.append(Step("Use absolute values", "PGCD(a, b) = PGCD(|a|, |b|)", f"PGCD({abs(a)}, {abs(b)})",
                          "A number and its opposite have the same divisors, so signs do not matter."))
    if a == 0 and b == 0:
        warnings.append("PGCD(0, 0) is not defined by the usual definition (every integer divides 0); "
                        "by convention this tool returns 0.")
        steps.append(Step("Special case", "PGCD(0, 0) = 0", "0", "Every integer divides 0, so there is no greatest divisor; 0 is the usual convention."))
    elif b == 0 or a == 0:
        steps.append(Step("Special case: a zero input", "PGCD(a, 0) = |a|", str(g),
                          "Every integer divides 0, and the greatest divisor of |a| is |a| itself."))
    else:
        steps.append(Step("Repeated Euclidean division", "a = b × q + r,  then replace (a, b) by (b, r)", "",
                          "Divide, keep the remainder, and repeat with the divisor and the remainder until the remainder is 0.",
                          table=euclid_table(run)))
        steps.append(Step("Read the result", "PGCD(a, b) = last non-zero remainder", str(g),
                          "Because PGCD(a, b) = PGCD(b, r) at every step, the PGCD never changes. When the remainder "
                          "reaches 0 we have PGCD(x, 0) = x, so the last non-zero remainder is the answer."))
        rows = factor_comparison(a, b)
        if rows is not None:
            table = Table("Check with prime factorizations", ["Prime", f"Exponent in {abs(a)}", f"Exponent in {abs(b)}", "min"],
                          [[str(r.prime), str(r.exponent_a), str(r.exponent_b), str(min(r.exponent_a, r.exponent_b))] for r in rows],
                          "The PGCD is the product of each prime raised to the smaller of its two exponents.")
            steps.append(Step("Second method: prime factorization", "PGCD = ∏ pᵐⁱⁿ", str(g),
                              "Both methods agree; Euclid's algorithm is much faster for large numbers because it never needs to factor.",
                              table=table))
    checks = [Check(f"{g} divides {a}", divides(g, a)), Check(f"{g} divides {b}", divides(g, b))]
    if g > 0:
        checks.append(Check(f"PGCD({a // g}, {b // g}) = 1  (nothing common is left after dividing by the PGCD)",
                            euclid(a // g, b // g).gcd == 1))
    return Report(f"PGCD({a}, {b})", [(f"PGCD({a}, {b})", str(g))], steps, checks, warnings,
                  {"a": a, "b": b, **_euclid_data(run)})


# ---- 3.2 Euclid's algorithm -----------------------------------------------------------

def explain_euclid(a: int, b: int) -> Report:
    run = euclid(a, b)
    g = run.gcd
    n = len(run.steps)
    steps = [Step("The principle", "a = b × q + r   ⇒   PGCD(a, b) = PGCD(b, r)", "",
                  "Any common divisor of a and b divides r = a − b×q. Conversely, any common divisor of b and r divides "
                  "a = b×q + r. So the pairs (a, b) and (b, r) have exactly the same common divisors.")]
    if n:
        steps.append(Step("The iterations", "a = b × q + r  with  0 ≤ r < b", "",
                          "Use the buttons to follow the iterations one by one, or restart. Each division takes the divisor and the remainder of the previous one.",
                          table=euclid_table(run, "Euclid's algorithm", stepper=True)))
        steps.append(Step("Why it stops", "b > r₁ > r₂ > … ≥ 0", f"{n} division(s)",
                          "The remainders form a strictly decreasing sequence of non-negative integers, so one of them must be 0. "
                          "We stop at the first remainder equal to 0."))
        steps.append(Step("Conclusion", "PGCD(a, b) = last non-zero remainder", str(g),
                          f"The last non-zero remainder is {g}. Indeed PGCD({run.steps[-1].dividend}, {run.steps[-1].divisor}) = "
                          f"{g} because {run.steps[-1].divisor} divides {run.steps[-1].dividend}."))
    else:
        steps.append(Step("Nothing to iterate", "PGCD(a, 0) = |a|", str(g), "With b = 0 the algorithm stops immediately."))
    warnings = ["PGCD(0, 0) is conventionally 0."] if a == 0 and b == 0 else []
    return Report("Euclid's algorithm", [(f"PGCD({a}, {b})", str(g)), ("Number of divisions", str(n))], steps,
                  [Check(f"{g} divides {a} and {b}", divides(g, a) and divides(g, b))], warnings,
                  {"a": a, "b": b, **_euclid_data(run)})


# ---- 3.3 Bézout ---------------------------------------------------------------------------

def explain_bezout(a: int, b: int) -> Report:
    r = bezout(a, b)
    g = r.gcd
    steps = [Step("Bézout's identity", "a × x + b × y = PGCD(a, b)", "",
                  "For any integers a and b there are integers x and y with a×x + b×y = PGCD(a, b). "
                  "They are found by reversing Euclid's algorithm (extended Euclidean algorithm).")]
    table = euclid_table(r.euclid, "Step 1: Euclidean divisions", stepper=True)
    if table:
        steps.append(Step("Step 1: Euclidean divisions", "r(i-1) = q(i) × r(i) + r(i+1)", f"PGCD = {g}",
                          "First compute the PGCD with Euclid's algorithm and keep all the quotients.", table=table))
    back = bezout_table(r, "Step 2: Back-substitution")
    if back:
        steps.append(Step("Step 2: Back-substitution", "start from the last useful division", "",
                          "Write the PGCD from the last useful division (the one before the remainder 0), then substitute "
                          "each remainder by its expression from the previous division until only a and b remain.", table=back))
    else:
        steps.append(Step("Step 2: No substitution needed", "", "",
                          "The PGCD is already one of the two numbers (zero input or first division exact), so the identity is immediate."))
    signs = ""
    if a < 0 or b < 0:
        signs = " The computation is done with |a| and |b|; the sign of each coefficient is then adjusted to the sign of a and b."
    steps.append(Step("Step 3: The Bézout coefficients", "a × x + b × y = PGCD(a, b)", f"x = {r.x},  y = {r.y}",
                      "Reading the last line of the back-substitution." + signs))
    steps.append(Step("Step 4: Verification", f"{paren(a)} × {paren(r.x)} + {paren(b)} × {paren(r.y)}",
                      f"= {a * r.x} + {b * r.y} = {a * r.x + b * r.y}",
                      f"This is equal to PGCD({a}, {b}) = {g}: the identity holds."))
    if a != 0 and b != 0:
        da, db = a // g, b // g
        rows = [[str(k), str(r.x + k * db), str(r.y - k * da), str(a * (r.x + k * db) + b * (r.y - k * da))]
                for k in range(-2, 3)]
        steps.append(Step("The coefficients are not unique", "x' = x + k × b/g,  y' = y − k × a/g", "",
                          "Adding k×b/g to x and subtracting k×a/g from y does not change a×x + b×y. "
                          "The extended Euclidean algorithm returns one particular pair.",
                          table=Table("Other pairs satisfying the identity", ["k", "x'", "y'", "a×x' + b×y'"], rows, "", [], collapsed=True)))
    checks = [Check(f"{a} × {paren(r.x)} + {b} × {paren(r.y)} = {g}", r.verified),
              Check(f"The PGCD agrees with Euclid's algorithm ({r.euclid.gcd})", r.gcd == r.euclid.gcd)]
    return Report(f"Bézout identity for ({a}, {b})",
                  [("PGCD", str(g)), ("x", str(r.x)), ("y", str(r.y)), ("Identity", f"{a}×{paren(r.x)} + {b}×{paren(r.y)} = {g}")],
                  steps, checks, [], {"a": a, "b": b, "gcd": g, "x": r.x, "y": r.y})


# ---- 3.4 Gauss ------------------------------------------------------------------------------

def explain_gauss(a: int, b: int, c: int) -> Report:
    r = gauss_theorem(a, b, c)
    steps = [Step("Gauss's theorem (lemme de Gauss)", "a | b×c  and  PGCD(a, b) = 1   ⇒   a | c", "",
                  "If a divides a product b×c and a has no common factor with b, then a must divide the other factor c. "
                  "The two hypotheses are both necessary.")]
    k = f"{r.product} = {a} × {r.quotient}" if r.a_divides_product else f"{r.product} is not a multiple of {a}"
    steps.append(Step("Hypothesis 1: does a divide b × c?", f"b × c = {paren(b)} × {paren(c)} = {r.product}",
                      f"{yes_no(r.a_divides_product)}: {k}", f"Test whether {a} divides {r.product}."))
    steps.append(Step("Hypothesis 2: are a and b coprime?", f"PGCD({a}, {b})", f"= {r.gcd_ab}  ({yes_no(r.coprime)})",
                      "Computed with Euclid's algorithm.", table=euclid_table(r.bezout.euclid, "PGCD(a, b)", collapsed=True)))
    if r.hypotheses_hold:
        bz = r.bezout
        steps.append(Step("Proof for these values", f"a × x + b × y = 1   with   x = {bz.x},  y = {bz.y}",
                          f"{a}×{paren(bz.x)} + {b}×{paren(bz.y)} = {a * bz.x + b * bz.y}",
                          "Because PGCD(a, b) = 1, Bézout gives such x and y. Multiply the identity by c:  "
                          "c = a×c×x + b×c×y. Now b×c = a×k, so  c = a × (c×x + k×y)."))
        steps.append(Step("Conclusion", f"c = a × (c×x + k×y) = {a} × ({c}×{paren(bz.x)} + {r.quotient}×{paren(bz.y)})",
                          f"c = {a} × {r.witness}  ⇒  {a} divides {c}",
                          "Both terms are multiples of a, so a divides c, as the theorem states."))
    elif r.a_divides_product and not r.coprime:
        steps.append(Step("The theorem does not apply", f"PGCD({a}, {b}) = {r.gcd_ab} ≠ 1", f"a | c is {yes_no(r.conclusion_holds)}",
                          ("This is a counterexample: a divides b×c but does not divide c, so the hypothesis PGCD(a, b) = 1 cannot be dropped."
                           if not r.conclusion_holds else
                           "Here a | c happens to be true, but this is not guaranteed by the theorem: with a common factor it can fail (for example 6 | 4×3 but 6 ∤ 3).")))
    elif not r.a_divides_product:
        steps.append(Step("The theorem does not apply", f"{a} does not divide {r.product}", f"a | c is {yes_no(r.conclusion_holds)}",
                          "The first hypothesis is false, so Gauss's theorem says nothing about c."))
    checks = [Check("a divides b × c", r.a_divides_product), Check("PGCD(a, b) = 1", r.coprime),
              Check("Consistency: if both hypotheses hold, then a divides c", (not r.hypotheses_hold) or r.conclusion_holds)]
    if r.hypotheses_hold:
        checks.append(Check(f"c = a × {r.witness}", a * r.witness == c))
    answer = [("Hypotheses satisfied", yes_no(r.hypotheses_hold)), (f"{a} divides {c}", yes_no(r.conclusion_holds))]
    return Report(f"Gauss's theorem for (a, b, c) = ({a}, {b}, {c})", answer, steps, checks, [],
                  {"a": a, "b": b, "c": c, "hypotheses_hold": r.hypotheses_hold, "conclusion_holds": r.conclusion_holds})


# ---- 3.5 Diophantine equation ------------------------------------------------------------------

def explain_diophantine(a: int, b: int, c: int, k_min: int = -3, k_max: int = 3) -> Report:
    r = solve_diophantine(a, b, c)
    g = r.gcd
    eq = f"{a}x + {b}y = {c}"
    steps: list[Step] = []
    data = {"a": a, "b": b, "c": c, "gcd": g, "solvable": r.solvable}

    if r.kind == "both_zero":
        steps.append(Step("Special case: a = b = 0", "0×x + 0×y = c", "every (x, y)" if r.solvable else "no solution",
                          "The left side is always 0: every pair (x, y) is a solution if c = 0, and there is none otherwise."))
        return Report(f"Diophantine equation {eq}", [("Solutions", "all pairs (x, y) of integers" if r.solvable else "none")],
                      steps, [], [], data)
    if r.kind in ("a_zero", "b_zero"):
        coef, var, other = (a, "x", "y") if r.kind == "b_zero" else (b, "y", "x")
        steps.append(Step("Special case: one coefficient is zero", f"{coef}×{var} = {c}", f"PGCD = {g}",
                          f"The equation only involves {var}: it has a solution if and only if {coef} divides {c}. "
                          f"Then {var} = {c}/{coef} is fixed and {other} is any integer."))
        if r.solvable:
            (x0, y0), (dx, dy) = r.particular, r.direction
            sol = f"(x, y) = ({x0}, {y0}) + k × ({dx}, {dy})"
            rows = [[str(k), str(x), str(y), str(a * x + b * y)] for k, x, y in solutions_in_range(r, k_min, k_max)]
            steps.append(Step("General solution", sol, "k in Z", "", table=Table("Solutions", ["k", "x", "y", "a×x + b×y"], rows)))
            checks = [Check(f"k = {k}: {a}×{x} + {b}×{y} = {c}", a * x + b * y == c) for k, x, y in solutions_in_range(r, k_min, k_max)]
            data.update(x0=x0, y0=y0, dx=dx, dy=dy)
            return Report(f"Diophantine equation {eq}", [("Solutions", sol)], steps, checks, [], data)
        return Report(f"Diophantine equation {eq}", [("Solutions", "none")], steps,
                      [Check(f"{coef} divides {c}", False)], [], data)

    run = r.bezout.euclid
    steps.append(Step("Step 1: compute g = PGCD(a, b)", f"PGCD({a}, {b})", f"g = {g}", "Euclid's algorithm:",
                      table=euclid_table(run, "PGCD(a, b)", collapsed=True)))
    steps.append(Step("Step 2: existence condition", "a×x + b×y = c has integer solutions  ⇔  g | c",
                      f"{g} | {c} : {yes_no(r.solvable)}",
                      "Necessary: g divides a and b, so g divides a×x + b×y = c. Sufficient: Bézout writes g as a×u + b×v, and "
                      "multiplying by c/g gives a solution."))
    if not r.solvable:
        steps.append(Step("Conclusion", "", "no integer solution",
                          f"{c} is not a multiple of {g}, while every value of {a}x + {b}y is. The equation has no solution in integers."))
        return Report(f"Diophantine equation {eq}", [("PGCD(a, b)", str(g)), ("Integer solutions", "none")], steps,
                      [Check(f"{g} divides {c}", False)], [], data)
    a1, b1, c1 = r.reduced
    steps.append(Step("Step 3: divide by g", f"{a1}x + {b1}y = {c1}", f"PGCD({a1}, {b1}) = 1",
                      "Dividing the equation by g gives an equivalent equation with coprime coefficients."))
    bz = r.bezout
    steps.append(Step("Step 4: Bézout identity", f"{a}×{paren(bz.x)} + {b}×{paren(bz.y)} = {g}", f"u = {bz.x},  v = {bz.y}",
                      "Extended Euclidean algorithm:", table=bezout_table(bz, "Back-substitution")))
    (x0, y0), (dx, dy) = r.particular, r.direction
    steps.append(Step("Step 5: a particular solution", f"x₀ = u × c/g = {paren(bz.x)} × {c1},  y₀ = v × c/g = {paren(bz.y)} × {c1}",
                      f"(x₀, y₀) = ({x0}, {y0})",
                      f"Multiply the Bézout identity by c/g = {c1}.  Check: {a}×{paren(x0)} + {b}×{paren(y0)} = {a * x0 + b * y0}."))
    steps.append(Step("Step 6: the general solution", "x = x₀ + k × b/g,   y = y₀ − k × a/g   (k ∈ Z)",
                      f"x = {x0} + {dx}k,   y = {y0} + ({dy})k",
                      f"If (x, y) is another solution, subtracting gives a'(x − x₀) = −b'(y − y₀) with a' = {a1}, b' = {b1} coprime. "
                      "So a' divides b'(y − y₀), and by Gauss's theorem a' divides (y − y₀): y − y₀ = −k·a', then x − x₀ = k·b'. "
                      "Conversely, every such pair is a solution."))
    triples = solutions_in_range(r, k_min, k_max)
    rows = [[str(k), str(x), str(y), f"{a}×{paren(x)} + {b}×{paren(y)} = {a * x + b * y}"] for k, x, y in triples]
    steps.append(Step(f"Step 7: explore solutions (k from {k_min} to {k_max})", "(x, y) = (x₀ + k×b/g, y₀ − k×a/g)", f"{len(rows)} solutions",
                      "Change the range of k to explore more of the infinite family.",
                      table=Table("Solutions", ["k", "x", "y", "Verification"], rows)))
    positive = nonnegative_solutions(r)
    if positive is not None:
        count, lo, hi, listed = positive
        text = (f"Requiring x ≥ 0 and y ≥ 0 gives {lo} ≤ k ≤ {hi}: {count} solution(s)." if count else
                f"Requiring x ≥ 0 and y ≥ 0 gives {lo} ≤ k ≤ {hi}, which is impossible: there is no solution with x, y ≥ 0.")
        table = Table("Solutions with x ≥ 0 and y ≥ 0", ["k", "x", "y"], [[str(k), str(x), str(y)] for k, x, y in listed]) if listed else None
        steps.append(Step("Non-negative solutions", "x ≥ 0 and y ≥ 0", f"{count} solution(s)", text, table=table))
        data["nonnegative_count"] = count
    checks = [Check(f"k = {k}: {a}×{paren(x)} + {b}×{paren(y)} = {c}", a * x + b * y == c) for k, x, y in triples]
    data.update(x0=x0, y0=y0, dx=dx, dy=dy)
    return Report(f"Diophantine equation {eq}",
                  [("PGCD(a, b)", str(g)), ("Particular solution", f"(x₀, y₀) = ({x0}, {y0})"),
                   ("General solution", f"(x, y) = ({x0} + {dx}k, {y0} + ({dy})k),  k ∈ Z")],
                  steps, checks, [], data)


# ---- 3.6 PPCM --------------------------------------------------------------------------------------

def explain_ppcm(a: int, b: int) -> Report:
    r = ppcm(a, b)
    g, m = r.gcd, r.ppcm
    steps = [Step("Definition", "PPCM(a, b) = smallest positive common multiple of a and b", "",
                  "By convention PPCM(a, 0) = PPCM(0, b) = 0.")]
    if a == 0 or b == 0:
        steps.append(Step("Special case: a zero input", "PPCM(a, 0) = 0", "0", "The only common multiple of 0 and any number is 0."))
        return Report(f"PPCM({a}, {b})", [(f"PPCM({a}, {b})", "0")], steps, [Check("0 is a multiple of both numbers", True)], [], {"a": a, "b": b, "ppcm": 0, "gcd": g})
    steps.append(Step("Relationship with the PGCD", "PGCD(a, b) × PPCM(a, b) = |a × b|", "",
                      "Write a = g·a' and b = g·b' with a', b' coprime. The smallest common multiple is g·a'·b', and g × (g·a'·b') = (g·a')(g·b')."))
    steps.append(Step("Compute the PGCD", f"PGCD({a}, {b})", f"= {g}", "Euclid's algorithm:", table=euclid_table(r.euclid, "PGCD(a, b)", collapsed=True)))
    steps.append(Step("Apply the formula", f"PPCM = |a × b| / PGCD = {r.product} / {g}", f"= {m}",
                      "Dividing before multiplying (|a|/g × |b|) gives the same value with smaller intermediate numbers. "
                      "Python integers have arbitrary precision, so there is no overflow."))
    if r.factor_rows is not None:
        rows = [[str(f.prime), str(f.exponent_a), str(f.exponent_b), str(max(f.exponent_a, f.exponent_b)), str(min(f.exponent_a, f.exponent_b))] for f in r.factor_rows]
        steps.append(Step("Second method: prime factorization", "PPCM = ∏ pᵐᵃˣ,   PGCD = ∏ pᵐⁱⁿ", f"PPCM = {m}",
                          "The PPCM takes the larger exponent of each prime, the PGCD the smaller one.",
                          table=Table("Prime factorizations", ["Prime", f"in {abs(a)}", f"in {abs(b)}", "max", "min"], rows)))
    minimal = euclid(m // abs(a), m // abs(b)).gcd == 1
    checks = [Check(f"PGCD × PPCM = |a × b|   ({g} × {m} = {g * m} = {r.product})", g * m == r.product),
              Check(f"{a} divides {m}", m % a == 0), Check(f"{b} divides {m}", m % b == 0),
              Check(f"{m} is the smallest common multiple: PGCD({m // abs(a)}, {m // abs(b)}) = 1", minimal)]
    warnings = ["a = b: the PPCM is |a|."] if abs(a) == abs(b) else []
    return Report(f"PPCM({a}, {b})", [(f"PPCM({a}, {b})", str(m)), (f"PGCD({a}, {b})", str(g))], steps, checks, warnings,
                  {"a": a, "b": b, "ppcm": m, "gcd": g})


# ---- 3.7 Fermat's little theorem ---------------------------------------------------------------------

def explain_fermat(p: int, a: int) -> Report:
    r = fermat(p, a)
    prime = r.primality
    steps = [Step("The theorem", "p prime and p ∤ a   ⇒   a^(p−1) ≡ 1 (mod p)", "",
                  "Equivalent form, valid for every integer a when p is prime: a^p ≡ a (mod p). "
                  "(This is Fermat's little theorem, not Fermat's Last Theorem.)")]
    if prime.is_prime:
        how = (f"No divisor of {p} was found up to √{p} (trial division)." if prime.method == "trial division"
               else f"{p} passes the Miller-Rabin test" + ("." if prime.certain else " (a probable prime: the test is only deterministic below 3.3×10²⁴)."))
        steps.append(Step("Condition 1: p is prime", f"p = {p}", "yes", how))
    else:
        why = (f"{p} = {prime.smallest_factor} × {p // prime.smallest_factor}." if prime.smallest_factor else "It fails the Miller-Rabin test.")
        steps.append(Step("Condition 1: p is prime", f"p = {p}", "no", why))
    steps.append(Step("Condition 2: p does not divide a", f"a mod p = {a} mod {p} = {r.a_mod_p}",
                      "p does not divide a" if not r.p_divides_a else "p divides a",
                      "If p divides a then a^(p−1) ≡ 0 (mod p), never 1."))
    steps.append(Step("Are the conditions satisfied?", "p prime  and  p ∤ a", yes_no(r.applicable),
                      "The theorem applies: a^(p−1) must be ≡ 1." if r.applicable else
                      "The theorem cannot be applied directly. The computation below shows what actually happens."))
    steps.append(Step("Compute a^(p−1) mod p efficiently", f"{a}^{p - 1} mod {p}", f"= {r.power_pm1.result}",
                      "Square-and-multiply never builds the huge number a^(p−1): every product is reduced modulo p.",
                      table=modexp_table(r.power_pm1, stepper=True)))
    steps.append(Step("Equivalent form: a^p mod p", f"{a}^{p} mod {p}", f"= {r.power_p.result}   (a mod p = {r.a_mod_p})",
                      "For a prime p this always equals a mod p, even when p divides a.",
                      table=modexp_table(r.power_p, collapsed=True)))
    if r.powers is not None:
        items = [GridItem(f"k={k}", str(v), v == 1 % p) for k, v in r.powers]
        legend_order = f" The smallest k with a^k ≡ 1 is {r.order}." if r.order else ""
        steps.append(Step(f"All powers of a modulo {p}", "a¹, a², …, a^(p−1)  (mod p)", f"order of a: {r.order}" if r.order else "",
                          "Powers of a repeat periodically. If the theorem applies, the value 1 appears at k = p − 1 (and possibly earlier, at a divisor of p − 1)." + legend_order,
                          grid=Grid(f"aᵏ mod {p}", items, "equal to 1", "other values")))
    if not r.applicable:
        if r.p_divides_a and prime.is_prime:
            note = "Here p divides a, so a^(p−1) ≡ 0 (mod p), not 1. Only the form a^p ≡ a (mod p) still holds."
        elif r.pseudoprime:
            note = (f"{p} is not prime, yet a^(p−1) ≡ 1 (mod {p}). {p} is a Fermat pseudoprime to the base {a}: "
                    "the converse of Fermat's theorem is false, so this test cannot prove that a number is prime.")
        elif r.gcd_a_p != 1:
            note = f"PGCD(a, p) = {r.gcd_a_p} ≠ 1, so a^(p−1) can never be ≡ 1 (mod p): the result is not 1."
        else:
            note = f"Since {p} is not prime, the theorem does not apply and the result {r.power_pm1.result} is not guaranteed to be 1."
        steps.append(Step("What happens when the conditions fail", "", "", note))
    checks = []
    if r.applicable:
        checks.append(Check(f"a^(p−1) ≡ 1 (mod p):  {a}^{p - 1} mod {p} = {r.power_pm1.result}", r.holds_pm1))
    if prime.is_prime:
        checks.append(Check(f"a^p ≡ a (mod p):  {r.power_p.result} = {r.a_mod_p}", r.holds_p))
    answer = [(f"{a}^{p - 1} mod {p}", str(r.power_pm1.result)), ("Theorem applicable", yes_no(r.applicable))]
    warnings = [f"{p} is a Fermat pseudoprime to base {a}."] if r.pseudoprime else []
    return Report(f"Fermat's little theorem for p = {p}, a = {a}", answer, steps, checks, warnings,
                  {"p": p, "a": a, "applicable": r.applicable, "power": r.power_pm1.result, "p_is_prime": prime.is_prime})


# ---- 3.8 Euler's totient --------------------------------------------------------------------------------

def explain_totient(n: int) -> Report:
    r = euler_phi(n)
    steps = [Step("Definition", "φ(n) = number of k in {1, …, n} with PGCD(k, n) = 1", "",
                  "φ(n) counts the integers between 1 and n that are coprime with n (they share no divisor other than 1).")]
    if r.terms:
        rows = [[str(t.prime), str(t.exponent), f"{t.prime}^{t.exponent - 1} × ({t.prime} − 1) = {t.term}"] for t in r.terms]
        facto = " × ".join(f"{t.prime}" + (f"^{t.exponent}" if t.exponent > 1 else "") for t in r.terms)
        steps.append(Step("Prime factorization of n", f"{n} = {facto}", "", "φ is computed from the distinct prime factors of n.",
                          table=Table("Factors", ["Prime p", "Exponent e", "pᵉ⁻¹ (p − 1)"], rows)))
        ratio = " × ".join(f"(1 − 1/{t.prime})" for t in r.terms)
        steps.append(Step("Formula", f"φ(n) = n × ∏ (1 − 1/p) = {n} × {ratio}", f"= {r.phi_by_ratio}",
                          "Each prime p removes the fraction 1/p of the integers (the multiples of p); the factors multiply because "
                          "divisibility by distinct primes is independent."))
        steps.append(Step("Equivalent product form", "φ(n) = ∏ pᵉ⁻¹ (p − 1) = " + " × ".join(str(t.term) for t in r.terms), f"= {r.phi}",
                          "Both forms give the same integer."))
    else:
        steps.append(Step("The number 1", "φ(1) = 1", "1", "1 has no prime factor: the product is empty and equals 1 (and PGCD(1, 1) = 1)."))
    primes = [t for t in r.terms]
    if len(primes) == 1 and primes[0].exponent == 1:
        steps.append(Step("Special case: n is prime", "φ(p) = p − 1", str(r.phi), "Every integer from 1 to p − 1 is coprime with a prime p."))
    elif len(primes) == 2 and all(t.exponent == 1 for t in primes):
        p, q = primes[0].prime, primes[1].prime
        steps.append(Step("Special case: n = p × q (RSA)", f"φ(p×q) = (p − 1)(q − 1) = {p - 1} × {q - 1}", str(r.phi),
                          "For two distinct primes this is exactly the value used in RSA key generation."))
    if r.coprime_integers is not None:
        coprime = set(r.coprime_integers)
        items = [GridItem(str(k), "", k in coprime) for k in range(1, n + 1)]
        steps.append(Step("The integers coprime with n", f"{len(coprime)} integers", str(len(coprime)),
                          "For small n we can list them: k is highlighted when PGCD(k, n) = 1.",
                          grid=Grid(f"Integers from 1 to {n}", items, "coprime with n", "shares a factor with n")))
    else:
        steps.append(Step("The integers coprime with n", "", "", f"The list is only shown for n ≤ {MAX_LIST}: it would be too long."))
    checks = [Check(f"The two formulas agree: {r.phi} = {r.phi_by_ratio}", r.phi == r.phi_by_ratio), Check("φ(n) ≤ n", r.phi <= n)]
    if r.coprime_integers is not None:
        checks.append(Check(f"Counting the coprime integers gives {len(r.coprime_integers)} = φ(n)", len(r.coprime_integers) == r.phi))
    return Report(f"Euler's totient φ({n})", [(f"φ({n})", str(r.phi))], steps, checks, [],
                  {"n": n, "phi": r.phi, "factors": {t.prime: t.exponent for t in r.terms}})


# ---- 3.9 Modular inverse -------------------------------------------------------------------------------------

def explain_inverse(a: int, n: int) -> Report:
    r = modular_inverse(a, n)
    steps = [Step("The problem", "a × x ≡ 1 (mod n)", "",
                  "x is the modular inverse of a: multiplying by x modulo n undoes the multiplication by a.")]
    if r.reduced != a:
        steps.append(Step("Reduce a modulo n", f"{a} mod {n} = {r.reduced}", "", "Only the residue of a matters, so we work with the representative in 0..n−1."))
    steps.append(Step("Existence condition", "an inverse exists  ⇔  PGCD(a, n) = 1", f"PGCD({r.reduced}, {n}) = {r.bezout.gcd}",
                      "If a×x − n×k = 1, any common divisor of a and n would divide 1. Conversely, if PGCD(a, n) = 1, Bézout gives a×u + n×v = 1, "
                      "so a×u ≡ 1 (mod n).", table=euclid_table(r.bezout.euclid, "PGCD(a, n)", stepper=True)))
    if r.exists:
        bz = r.bezout
        steps.append(Step("Bézout identity", f"{r.reduced}×{paren(bz.x)} + {n}×{paren(bz.y)} = {bz.x * r.reduced + bz.y * n}", f"u = {bz.x}",
                          "Extended Euclidean algorithm. Reducing the identity modulo n, the term with n disappears: a×u ≡ 1 (mod n).",
                          table=bezout_table(bz, "Back-substitution")))
        steps.append(Step("Positive representative", f"x = u mod n = {bz.x} mod {n}", f"x = {r.inverse}",
                          "The coefficient u may be negative or larger than n; reducing it gives the inverse in 0..n−1."))
        steps.append(Step("Verification", f"{a} × {r.inverse} mod {n}", f"= {(a * r.inverse) % n}", "It must be 1."))
        if n <= MAX_GRID:
            items = [GridItem(f"x={x}", str((a * x) % n), (a * x) % n == 1) for x in range(n)]
            steps.append(Step(f"All the multiples of a modulo {n}", f"a × x mod {n}", "",
                              "Each chip shows a×x mod n. Since PGCD(a, n) = 1, the residues are all different, so the value 1 appears exactly once.",
                              grid=Grid(f"{a} × x mod {n}", items, "equal to 1", "other values")))
        steps.append(Step("Link with RSA", "d = e⁻¹ mod φ(n)", "",
                          "RSA computes the private exponent d as the inverse of e modulo φ(n). This is why e must be coprime with φ(n)."))
        answer = [(f"Inverse of {a} modulo {n}", str(r.inverse)), ("Check", f"{a} × {r.inverse} mod {n} = {(a * r.inverse) % n}")]
    else:
        g = r.bezout.gcd
        steps.append(Step("No inverse", f"PGCD({r.reduced}, {n}) = {g} ≠ 1", "does not exist",
                          f"{g} divides both {r.reduced} and {n}, so {g} divides a×x − n×k for all integers x and k. "
                          f"This quantity can therefore never equal 1, and {a} has no inverse modulo {n}."))
        answer = [(f"Inverse of {a} modulo {n}", "does not exist")]
    checks = [Check(f"{a} × {r.inverse} mod {n} = 1", r.verified)] if r.exists else [Check(f"PGCD({r.reduced}, {n}) = 1", False)]
    return Report(f"Modular inverse of {a} modulo {n}", answer, steps, checks, [],
                  {"a": a, "n": n, "exists": r.exists, "inverse": r.inverse, "gcd": r.bezout.gcd})
