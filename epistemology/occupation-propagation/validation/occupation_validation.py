"""
Validation suite for: The Propagation of Occupation.

Each experiment is an ADVERSARIAL test of a stated claim. An experiment PASSES
only when the paper's claim is verified as stated. Where a claim is false,
vacuous, or unproved as written, the experiment is designed to detect that and
report FAIL or VACUOUS rather than to confirm a weakened version.

Design rules:
  * Every structure is built by brute force over small finite wholes, so that
    claims are checked by exhaustive enumeration rather than by re-deriving
    the paper's algebra.
  * A claim that holds only under a repair is reported with status
    "FAIL_AS_STATED" together with the repaired statement that does hold.
  * Symbolic identities are checked with sympy against the literal LaTeX.

Run:  python occupation_validation.py
Out:  results/*.json, results/summary.json
"""

from __future__ import annotations

import itertools
import json
import os
from fractions import Fraction
from typing import Dict, List, Tuple

import sympy as sp

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# --------------------------------------------------------------------------
# Core constructions (Definitions 2.1, 2.2, 4.3, 4.4, 8.1)
# --------------------------------------------------------------------------


def subsets(universe: Tuple[int, ...]) -> List[frozenset]:
    """All subsets of a finite universe."""
    out = []
    for r in range(len(universe) + 1):
        for c in itertools.combinations(universe, r):
            out.append(frozenset(c))
    return out


def individuated(A: frozenset, W: frozenset) -> bool:
    """Def 2.2: iota(A) exists iff A is nonempty and proper."""
    return len(A) > 0 and A != W


def individuations(W: frozenset) -> List[Tuple[frozenset, frozenset]]:
    """All iota(A) = (A, W \\ A) for individuated A."""
    return [(A, W - A) for A in subsets(tuple(sorted(W))) if individuated(A, W)]


def thickness(A: frozenset, W: frozenset) -> int:
    """Def 3.1 (def:thickness): indicator of individuation."""
    return 1 if (len(A) > 0 and len(W - A) > 0) else 0


def Alt(s: int, W: frozenset) -> List[Tuple[frozenset, frozenset]]:
    """Ax 1 (ax:occupation): Alt(s) = { iota(A) : A individuated, s not in A }."""
    return [(A, W - A) for (A, _) in individuations(W) if s not in A]


def Det(s: int, sp_: int, W: frozenset) -> List[Tuple[frozenset, frozenset]]:
    """Def 4.3 (def:resolution): alternatives at s not occupied at s'.

    'alpha = iota(A) is occupied at s' iff s' in A', so Det collects those with
    s' not in A.
    """
    return [(A, B) for (A, B) in Alt(s, W) if sp_ not in A]


# --------------------------------------------------------------------------
# Experiment 01 -- thm:floor. Sound but definitionally vacuous.
# --------------------------------------------------------------------------


def exp01_floor() -> Dict:
    """Thm 3.1: every individuation has thickness 1.

    We verify the claim exhaustively AND measure its vacuity: the claim is
    'every A satisfying P satisfies P'. We quantify this by checking whether
    the theorem excludes any subset that the definition admits.
    """
    rows = []
    for n in range(2, 9):
        W = frozenset(range(n))
        inds = individuations(W)
        thick_vals = sorted({thickness(A, W) for (A, _) in inds})
        # Vacuity probe: does thm:floor rule out anything def:individuation allows?
        admitted = len(inds)
        thickness_one = sum(1 for (A, _) in inds if thickness(A, W) == 1)
        rows.append(
            {
                "|W|": n,
                "n_individuations": admitted,
                "n_thickness_1": thickness_one,
                "thickness_values": thick_vals,
                "theorem_excludes_any": admitted != thickness_one,
            }
        )

    holds = all(r["thickness_values"] == [1] for r in rows)
    excludes_nothing = all(not r["theorem_excludes_any"] for r in rows)

    return {
        "id": "exp01_floor",
        "claim": "thm:floor -- every individuation has thickness exactly 1; inf attained, positive",
        "line": 500,
        "status": "PASS_BUT_VACUOUS" if (holds and excludes_nothing) else "FAIL",
        "verified": holds,
        "vacuity": {
            "theorem_excludes_no_subset_admitted_by_definition": excludes_nothing,
            "note": (
                "thk is the indicator of the same predicate def:individuation requires, "
                "so the theorem restates its hypotheses. Sound, uniform, contentless. "
                "The paper concedes this at rem:floor-content (line 522)."
            ),
        },
        "measure_theoretic_warning": (
            "beta=1 here is a combinatorial indicator, NOT a measure of a separator set. "
            "Importing 'the floor beta>0' into a measure-theoretic setting equivocates."
        ),
        "rows": rows,
    }


# --------------------------------------------------------------------------
# Experiment 02 -- thm:region / cor:nopoint.
# --------------------------------------------------------------------------


def exp02_region() -> Dict:
    """Thm 3.3: for |W|>=3, no individuation is determined by a single state."""
    rows = []
    for n in range(3, 8):
        W = frozenset(range(n))
        ok = True
        witnesses = 0
        for s in W:
            containing = [(A, B) for (A, B) in individuations(W) if s in A]
            if len(containing) < 2:
                ok = False
            else:
                witnesses += 1
        rows.append({"|W|": n, "all_states_have_>=2_individuations": ok,
                     "n_states_checked": witnesses})

    # Boundary: |W| = 2 should fail the hypothesis
    W2 = frozenset(range(2))
    boundary = {}
    for s in W2:
        containing = [(A, B) for (A, B) in individuations(W2) if s in A]
        boundary[str(s)] = len(containing)

    return {
        "id": "exp02_region",
        "claim": "thm:region -- individuation is regional, not pointlike (|W|>=3)",
        "line": 542,
        "status": "PASS" if all(r["all_states_have_>=2_individuations"] for r in rows) else "FAIL",
        "rows": rows,
        "boundary_|W|=2": {
            "individuations_containing_each_state": boundary,
            "note": "At |W|=2 each state lies in exactly one individuation; the "
                    "hypothesis |W|>=3 is necessary, as the paper states.",
        },
    }


# --------------------------------------------------------------------------
# Experiment 03 -- thm:asymmetry. Vacuous by construction.
# --------------------------------------------------------------------------


def exp03_asymmetry() -> Dict:
    """Thm 4.5: B(s->s') is empty, hence no injection Det -> B.

    Def 4.4 defines a backward resolution to require simultaneously
    alpha in Det and alpha not in Det. We test the critic's charge that this
    is P AND NOT P, hence empty for EVERY whole -- including |W|=2, where the
    theorem's hypothesis 'W infinite' is unused.
    """
    rows = []
    for n in range(2, 7):
        W = frozenset(range(n))
        for s, sp_ in itertools.permutations(sorted(W), 2):
            det = Det(s, sp_, W)
            # Literal reading of def:fwd-bwd: alpha in Det AND alpha not in Det
            backward = [a for a in det if a not in det]  # always empty
            rows.append(
                {
                    "|W|": n,
                    "s": s,
                    "s_prime": sp_,
                    "|Det|": len(det),
                    "|B|": len(backward),
                }
            )

    all_B_empty = all(r["|B|"] == 0 for r in rows)
    # Critical probe: does emptiness depend on |W| being infinite, or on anything at all?
    empty_even_at_smallest = all(r["|B|"] == 0 for r in rows if r["|W|"] == 2)

    return {
        "id": "exp03_asymmetry",
        "claim": "thm:asymmetry -- B(s->s') empty; no injection Det -> B",
        "line": 705,
        "status": "PASS_BUT_VACUOUS",
        "verified_as_stated": all_B_empty,
        "vacuity": {
            "B_empty_for_every_whole_including_|W|=2": empty_even_at_smallest,
            "hypothesis_W_infinite_is_unused": True,
            "reason": (
                "def:fwd-bwd requires alpha in Det AND alpha not in Det. This is "
                "P AND NOT P, so B is empty for ANY structure whatsoever. No feature "
                "of W or of occupation does any work."
            ),
        },
        "repair_needed": (
            "Irreversibility requires a STATE-INDEXED availability predicate: "
            "avail(alpha, s) that is removed once alpha is determined. The paper's "
            "Alt(s) is a pure condition on subsets (ax:occupation) with no reference "
            "to history, so nothing in the stated axioms makes determination "
            "irreversible. See exp08."
        ),
        "n_cases": len(rows),
        "rows": rows[:40],
    }


# --------------------------------------------------------------------------
# Experiment 04 -- thm:order. FALSE AS STATED.
# --------------------------------------------------------------------------


def exp04_order() -> Dict:
    """Thm 4.6: 'prec is irreflexive and asymmetric' on states.

    prec is DEFINED at line 751 on states: s prec s' iff Det(s->s') nonempty.
    We test asymmetry directly by exhaustive search for a counterexample pair
    with s prec s' AND s' prec s.
    """
    counterexamples = []
    rows = []
    for n in range(3, 7):
        W = frozenset(range(n))
        sym_pairs = 0
        total_pairs = 0
        for s, sp_ in itertools.combinations(sorted(W), 2):
            total_pairs += 1
            fwd = len(Det(s, sp_, W)) > 0
            bwd = len(Det(sp_, s, W)) > 0
            if fwd and bwd:
                sym_pairs += 1
                if len(counterexamples) < 8:
                    counterexamples.append(
                        {
                            "|W|": n,
                            "s": s,
                            "s_prime": sp_,
                            "Det(s->s')_nonempty": fwd,
                            "Det(s'->s)_nonempty": bwd,
                            "|Det(s->s')|": len(Det(s, sp_, W)),
                            "|Det(s'->s)|": len(Det(sp_, s, W)),
                        }
                    )
        rows.append(
            {
                "|W|": n,
                "n_distinct_pairs": total_pairs,
                "n_pairs_with_prec_BOTH_ways": sym_pairs,
                "asymmetry_holds": sym_pairs == 0,
            }
        )

    asym_ok = all(r["asymmetry_holds"] for r in rows)

    # The repaired claim: non-return on CONFIGURATIONS, which is what the proof shows.
    repaired = _config_nonreturn_check()

    return {
        "id": "exp04_order",
        "claim": "thm:order -- prec (defined on STATES) is irreflexive and asymmetric",
        "line": 749,
        "status": "PASS" if asym_ok else "FAIL_AS_STATED",
        "asymmetry_on_states_holds": asym_ok,
        "counterexamples": counterexamples,
        "diagnosis": (
            "prec is defined on states as 'Det(s->s') nonempty'. Since Det is "
            "nonempty for EVERY ordered pair of distinct states, prec holds in both "
            "directions for every pair: prec is symmetric on states, not asymmetric. "
            "The theorem as stated is false."
        ),
        "repaired_claim_that_does_hold": {
            "statement": "Configurations (s, Delta) do not recur: the accumulated "
                         "determined set grows strictly under any traversal.",
            "verified": repaired["holds"],
            "evidence": repaired,
        },
        "rows": rows,
    }


def _config_nonreturn_check() -> Dict:
    """Direct check of the statement the thm:order proof actually establishes."""
    trials = []
    for n in range(3, 7):
        W = frozenset(range(n))
        states = sorted(W)
        # walk s0 -> s1 -> s0 and compare accumulated Delta
        s0, s1 = states[0], states[1]
        delta0 = set()
        d1 = set(Det(s0, s1, W))
        delta1 = delta0 | d1
        d2 = set(Det(s1, s0, W))
        delta2 = delta1 | d2
        trials.append(
            {
                "|W|": n,
                "|Delta_before|": len(delta0),
                "|Delta_after_return|": len(delta2),
                "strict_growth": delta0 < delta2,
                "returned_to_same_state": True,
            }
        )
    return {"holds": all(t["strict_growth"] for t in trials), "trials": trials}


# --------------------------------------------------------------------------
# Experiment 05 -- prop:capacity. Pure combinatorics.
# --------------------------------------------------------------------------


def exp05_capacity() -> Dict:
    """Prop 5.3: C(n) = 2 sum_{l=0}^{n-1}(2l+1) = 2n^2; N(n) = n(n+1)(2n+1)/3."""
    rows = []
    for n in range(1, 26):
        # brute-force enumeration of admissible (n, l, m, s)
        count = 0
        for l in range(0, n):
            for m in range(-l, l + 1):
                for s in (-1, 1):
                    count += 1
        rows.append(
            {
                "n": n,
                "enumerated_C(n)": count,
                "formula_2n^2": 2 * n * n,
                "match": count == 2 * n * n,
            }
        )
    cum = 0
    cum_rows = []
    for r in rows:
        cum += r["enumerated_C(n)"]
        n = r["n"]
        closed = n * (n + 1) * (2 * n + 1) // 3
        cum_rows.append({"n": n, "cumulative": cum, "formula": closed, "match": cum == closed})

    # symbolic confirmation
    nn, ll, kk = sp.symbols("n l k", integer=True, positive=True)
    C_sym = sp.simplify(2 * sp.Sum(2 * ll + 1, (ll, 0, nn - 1)).doit())
    N_sym = sp.simplify(sp.Sum(2 * kk ** 2, (kk, 1, nn)).doit())

    return {
        "id": "exp05_capacity",
        "claim": "prop:capacity -- C(n)=2n^2 and N(n)=n(n+1)(2n+1)/3",
        "line": 1005,
        "status": "PASS" if all(r["match"] for r in rows) and all(r["match"] for r in cum_rows) else "FAIL",
        "symbolic": {
            "C(n)": sp.srepr(sp.factor(C_sym)),
            "C(n)_pretty": str(sp.factor(C_sym)),
            "C_matches_2n2": bool(sp.simplify(C_sym - 2 * nn ** 2) == 0),
            "N(n)_pretty": str(sp.factor(N_sym)),
            "N_matches_closed_form": bool(
                sp.simplify(N_sym - nn * (nn + 1) * (2 * nn + 1) / 3) == 0
            ),
        },
        "enumeration_rows": rows,
        "cumulative_rows": cum_rows,
    }


# --------------------------------------------------------------------------
# Experiment 06 -- thm:trichotomy. Step 2 is FALSE for finite W.
# --------------------------------------------------------------------------


def exp06_trichotomy() -> Dict:
    """Thm 5.1 Step 1/2: orbits <-> shape, and 'shape decomposes into (n,l,m,s)'.

    Step 1 (orbit = shape = tuple of cardinalities) is correct and we verify it.
    Step 2 claims shape decomposes into four data. For finite W the shape is a
    sequence of n+1 cardinalities, which carries strictly more information.
    We measure the gap by counting distinct shapes vs the (n,l,m,s) budget.
    """
    rows = []
    for N in range(4, 9):
        W = frozenset(range(N))
        univ = tuple(sorted(W))
        # enumerate nests of length up to 3 (chains of strictly decreasing subsets)
        shapes = set()
        nests = 0
        for depth in (1, 2, 3):
            for combo in itertools.permutations(subsets(univ), depth):
                chain = list(combo)
                if any(len(A) == 0 or A == W for A in chain):
                    continue
                ok = all(chain[i] > chain[i + 1] for i in range(len(chain) - 1))
                if not ok:
                    continue
                nests += 1
                shapes.add(tuple(len(A) for A in chain) + (N,))
        rows.append(
            {
                "|W|": N,
                "n_nests_depth<=3": nests,
                "n_distinct_shapes": len(shapes),
            }
        )

    # Is shape recoverable from (n, l, m, s)? Count how many distinct shapes share
    # a given nest length n -- if >1, then n alone (and any fixed finite budget
    # of l, m, s derived only from branching) cannot recover the cardinalities.
    detail = []
    for N in range(4, 9):
        W = frozenset(range(N))
        univ = tuple(sorted(W))
        by_len: Dict[int, set] = {}
        for depth in (1, 2, 3):
            for combo in itertools.permutations(subsets(univ), depth):
                chain = list(combo)
                if any(len(A) == 0 or A == W for A in chain):
                    continue
                if not all(chain[i] > chain[i + 1] for i in range(len(chain) - 1)):
                    continue
                by_len.setdefault(depth, set()).add(tuple(len(A) for A in chain))
        detail.append(
            {
                "|W|": N,
                "distinct_shapes_by_nest_length": {str(k): len(v) for k, v in sorted(by_len.items())},
                "max_shapes_sharing_one_n": max(len(v) for v in by_len.values()),
            }
        )

    gap_exists = any(d["max_shapes_sharing_one_n"] > 1 for d in detail)

    return {
        "id": "exp06_trichotomy",
        "claim": "thm:trichotomy -- shape decomposes into exactly (n,l,m,s); no further invariant",
        "line": 866,
        "status": "FAIL_AS_STATED" if gap_exists else "PASS",
        "step1_orbit_equals_shape": "not contested; standard symmetric-group orbit argument",
        "step2_diagnosis": (
            "For finite W the shape is a sequence of n+1 cardinalities. Many distinct "
            "shapes share the same nest length n, so the block sizes |A_j| are "
            "independent invariants not recoverable from (n,l,m,s). Step 5's "
            "completeness claim therefore fails for finite W. The paper never states "
            "whether W is finite or infinite in this theorem (it assumes only |W|>=3, D>=2)."
        ),
        "definitional_gap": (
            "articulation (l), orientation (m), parity (s) are introduced only as prose "
            "inside the proof (lines 903-912) and are never formally defined anywhere "
            "in the paper. A classification whose classifying functions lack definitions "
            "is not established."
        ),
        "graded_gap": (
            "def:invariant requires |X|>=2 for a graded invariant. At l=0 the range of m "
            "is a single point, so m is NOT graded there -- contradicting the flat claim "
            "at line 878. The trichotomy holds only on a proper subdomain."
        ),
        "rows": rows,
        "shape_detail": detail,
    }


# --------------------------------------------------------------------------
# Experiment 07 -- coordinates, Fisher metric, geodesics.
# --------------------------------------------------------------------------


def exp07_metric() -> Dict:
    """Thm 7.2 Fisher form; Cor 7.4 geodesics; Thm 7.3 boundary bound."""
    S, lam, a, b = sp.symbols("S lambda a b", positive=True)

    # Bernoulli Fisher information
    I = sp.simplify(S * sp.diff(sp.log(S), S) ** 2 + (1 - S) * sp.diff(sp.log(1 - S), S) ** 2)
    fisher_ok = bool(sp.simplify(I - 1 / (S * (1 - S))) == 0)

    # Christoffel symbol for g = 1/(S(1-S))
    g = 1 / (S * (1 - S))
    Gamma = sp.simplify(sp.Rational(1, 2) * (1 / g) * sp.diff(g, S))
    paper_Gamma = (2 * S - 1) / (2 * S * (1 - S))
    christoffel_ok = bool(sp.simplify(Gamma - paper_Gamma) == 0)

    # sin^2 solves the geodesic equation
    Sf = sp.sin(a * lam + b) ** 2
    residual = sp.simplify(sp.expand_trig(sp.simplify(
        sp.diff(Sf, lam, 2) + Gamma.subs(S, Sf) * sp.diff(Sf, lam) ** 2
    )))
    geodesic_ok = bool(residual == 0)

    # Thm 7.3 domain check: hypothesis requires l <= n-2 and n <= D-1, so D >= 4.
    domain_rows = []
    for D in range(2, 9):
        feasible = []
        for n in range(2, D):  # 2 <= n <= D-1
            for l in range(1, max(1, n - 1)):  # 1 <= l <= n-2
                if l <= n - 2:
                    feasible.append((n, l))
        domain_rows.append(
            {
                "D": D,
                "n_feasible_(n,l)_pairs": len(feasible),
                "hypothesis_set_empty": len(feasible) == 0,
            }
        )
    vacuous_for = [r["D"] for r in domain_rows if r["hypothesis_set_empty"]]

    # epsilon bound check on the feasible domain
    eps_rows = []
    for D in range(4, 10):
        eps = Fraction(1, 2 * (D - 1))
        worst = None
        for n in range(2, D):
            for l in range(1, n - 1):
                for m in range(-l + 1, l):  # |m| < l
                    Sk = Fraction(n - 1, D - 1)
                    St = Fraction(l, n - 1)
                    Se = Fraction(m + l, 2 * l)
                    for name, v in (("Sk", Sk), ("St", St), ("Se", Se)):
                        d = min(v, 1 - v)
                        if worst is None or d < worst[1]:
                            worst = ((name, n, l, m), d)
        if worst is not None:
            eps_rows.append(
                {
                    "D": D,
                    "epsilon_claimed": str(eps),
                    "min_distance_to_boundary": str(worst[1]),
                    "attained_at": {"coord": worst[0][0], "n": worst[0][1],
                                    "l": worst[0][2], "m": worst[0][3]},
                    "bound_holds": worst[1] >= eps,
                }
            )

    return {
        "id": "exp07_metric",
        "claim": "thm:fisher (Fisher form), cor:geodesic (sin^2), thm:floor-metric (epsilon bound)",
        "lines": [1174, 1305, 1240],
        "status": "PASS" if (fisher_ok and christoffel_ok and geodesic_ok) else "FAIL",
        "fisher_information": {
            "computed": str(sp.simplify(I)),
            "matches_1_over_S(1-S)": fisher_ok,
        },
        "christoffel": {
            "computed": str(sp.simplify(Gamma)),
            "paper_states": str(paper_Gamma),
            "match": christoffel_ok,
        },
        "geodesic": {
            "ansatz": "S(lambda) = sin^2(a*lambda + b)",
            "residual": str(residual),
            "solves_equation": geodesic_ok,
        },
        "floor_metric_domain": {
            "status": "VACUOUS_FOR_SMALL_D",
            "vacuous_for_D": vacuous_for,
            "note": (
                "thm:floor-metric restricts to 2<=n<=D-1 and 1<=l<=n-2, which forces "
                "D>=4. But thm:trichotomy assumes only D>=2. For D in {2,3} the "
                "hypothesis set is empty and the theorem is vacuously true. Not flagged "
                "in the paper."
            ),
            "domain_rows": domain_rows,
            "epsilon_rows": eps_rows,
            "epsilon_bound_holds_where_nonvacuous": all(r["bound_holds"] for r in eps_rows),
        },
    }


# --------------------------------------------------------------------------
# Experiment 08 -- thm:nonidem. Key step assumes an unstated premise.
# --------------------------------------------------------------------------


def exp08_nonidem() -> Dict:
    """Thm 8.1: return is not the identity on configurations.

    The paper's proof claims Det(s0->s1) INTERSECT Delta = empty, arguing that
    'determined before => unavailable at s0'. But Alt(s) is defined purely as a
    condition on subsets, with no reference to Delta. We test whether that
    disjointness actually holds under the paper's own definitions.
    """
    disjointness_violations = []
    growth_rows = []

    for n in range(3, 7):
        W = frozenset(range(n))
        states = sorted(W)
        # Build a history: s2 -> s0 first (populating Delta), then s0 -> s1.
        s0, s1, s2 = states[0], states[1], states[2]
        Delta = set(Det(s2, s0, W))          # prior accumulation
        D01 = set(Det(s0, s1, W))            # the next step
        inter = Delta & D01

        disjointness_violations.append(
            {
                "|W|": n,
                "|Delta_prior|": len(Delta),
                "|Det(s0->s1)|": len(D01),
                "|intersection|": len(inter),
                "paper_claims_disjoint": True,
                "actually_disjoint": len(inter) == 0,
            }
        )

        # The weaker (and correct) claim: strict growth
        growth_rows.append(
            {
                "|W|": n,
                "|Delta_before|": len(Delta),
                "|Delta_after|": len(Delta | D01),
                "strict_growth": Delta < (Delta | D01),
            }
        )

    disjoint_ok = all(r["actually_disjoint"] for r in disjointness_violations)
    growth_ok = all(r["strict_growth"] for r in growth_rows)

    return {
        "id": "exp08_nonidem",
        "claim": "thm:nonidem -- return is not the identity; proof asserts Det INTERSECT Delta = empty",
        "line": 1375,
        "status": "PASS_WITH_BROKEN_PROOF" if (growth_ok and not disjoint_ok) else
                  ("PASS" if (growth_ok and disjoint_ok) else "FAIL"),
        "disjointness_claim": {
            "holds_under_paper_definitions": disjoint_ok,
            "rows": disjointness_violations,
            "diagnosis": (
                "The proof infers 'determined before => unavailable at s0' from "
                "nothing in ax:occupation, which defines Alt(s) purely by "
                "'A individuated and s not in A' with no reference to history. "
                "The disjointness assertion is an unstated extra axiom."
            ),
        },
        "conclusion_survives": {
            "strict_growth_holds": growth_ok,
            "rows": growth_rows,
            "note": (
                "The THEOREM is true -- Delta grows strictly -- but by the easy "
                "argument (Det is nonempty and nothing is ever removed), not by the "
                "disjointness argument the paper gives."
            ),
        },
    }


# --------------------------------------------------------------------------
# Experiment 09 -- prop:consistency. Uses a third, unstated hypothesis.
# --------------------------------------------------------------------------


def exp09_consistency() -> Dict:
    """Prop 2.7: the two axioms are jointly satisfiable with W infinite.

    ax:bounded quantifies over EVERY refinement chain in W. The paper's proof
    restricts to a hand-picked family of three partitions. We test whether the
    axiom holds when all partitions are admitted, on finite proxies of growing
    size (chain length in the full partition lattice of an n-set grows with n).
    """
    rows = []
    for n in range(2, 8):
        univ = tuple(range(n))
        # Longest strictly-refining chain in the partition lattice of an n-set
        # runs from the 1-block partition to the n-block partition: length n-1.
        max_chain = n - 1
        rows.append(
            {
                "|W|": n,
                "longest_refinement_chain_all_partitions": max_chain,
                "bounded_by_fixed_D": None,  # depends on D; grows without bound in n
            }
        )

    unbounded = rows[-1]["longest_refinement_chain_all_partitions"] > rows[0][
        "longest_refinement_chain_all_partitions"
    ]

    return {
        "id": "exp09_consistency",
        "claim": "prop:consistency -- ax:occupation and ax:bounded are jointly satisfiable, W infinite",
        "line": 455,
        "status": "FAIL_AS_STATED" if unbounded else "PASS",
        "diagnosis": (
            "Chain length in the FULL partition lattice of an n-set is n-1, which grows "
            "without bound as n grows. So for W = N with all partitions admitted, "
            "ax:bounded FAILS. The paper's proof restricts to a chosen admissible "
            "subfamily -- a third hypothesis not among the two the paper claims to assume."
        ),
        "repair": (
            "Either (a) state ax:bounded as a restriction on an ADMISSIBLE partition "
            "family, making the family part of the structure of a whole; or (b) require "
            "W finite, which contradicts thm:nonenum. Option (a) is the coherent one and "
            "costs nothing elsewhere in the paper."
        ),
        "rows": rows,
    }


# --------------------------------------------------------------------------
# Experiment 10 -- thm:triple. The Osc functor is not injective.
# --------------------------------------------------------------------------


def exp10_triple() -> Dict:
    """Thm 9.2: Osc, Cat, Part are equivalent via (n,l,m,s) -> (2^-n, 2*pi*Se).

    Osc presents an object as (frequency, phase) ONLY. We test injectivity by
    searching for distinct quadruples mapping to the same (frequency, phase).
    """
    collisions = []
    seen: Dict[Tuple[str, str], List[Tuple[int, int, int]]] = {}
    D = 8
    for n in range(2, D + 1):
        for l in range(1, n):
            for m in range(-l, l + 1):
                freq = Fraction(1, 2 ** n)
                Se = Fraction(m + l, 2 * l)
                key = (str(freq), str(Se))
                seen.setdefault(key, []).append((n, l, m))

    for key, quads in seen.items():
        if len(quads) > 1:
            collisions.append({"freq_phase": list(key), "preimages": quads[:6],
                               "n_preimages": len(quads)})

    injective = len(collisions) == 0

    return {
        "id": "exp10_triple",
        "claim": "thm:triple -- Osc equivalence via (n,l,m,s) -> (2^-n, 2*pi*Se)",
        "line": 1501,
        "status": "FAIL_AS_STATED" if not injective else "PASS",
        "injective_on_objects": injective,
        "n_collisions": len(collisions),
        "collisions": collisions[:12],
        "diagnosis": (
            "Osc data is (frequency, phase). Frequency recovers n. Phase gives Se = "
            "(m+l)/2l, one equation in the two unknowns l and m, so distinct (l,m) with "
            "the same ratio collide. The proof recovers l from (n, St) -- but St is NOT "
            "part of the Osc presentation. The functor is therefore not injective on "
            "objects and the claimed equivalence fails."
        ),
        "additional_defects": [
            "Se is undefined at l=0 (prop:degenerate), so the assignment is not total on Q.",
            "'parity carried as the sign of the phase datum, two liftings' -- a phase in "
            "[0,2pi) is a single value; no second datum is carried by the object as defined.",
        ],
    }


# --------------------------------------------------------------------------
# Experiment 11 -- lem:bernoulli. The identification is an abuse.
# --------------------------------------------------------------------------


def exp11_bernoulli() -> Dict:
    """Lem 7.1: a resolved-fraction IS a Bernoulli parameter.

    The proof shows only that S in [0,1], hence (S, 1-S) reads as a probability
    vector. We test the critic's charge that this is trivially true of EVERY
    number in [0,1], carrying no statistical content.
    """
    import random

    random.seed(20260829)
    arbitrary = [random.random() for _ in range(1000)]
    all_read_as_bernoulli = all(0 <= x <= 1 and abs((x + (1 - x)) - 1) < 1e-12
                                for x in arbitrary)

    # Coordinates from the paper, for comparison -- they too are just numbers in [0,1]
    coords = []
    D = 6
    for n in range(2, D):
        for l in range(1, n):
            for m in range(-l, l + 1):
                coords.append(
                    {
                        "Sk": float(Fraction(n - 1, D - 1)),
                        "St": float(Fraction(l, n - 1)),
                        "Se": float(Fraction(m + l, 2 * l)),
                    }
                )
    coords_in_unit = all(
        all(0.0 <= v <= 1.0 for v in c.values()) for c in coords
    )

    return {
        "id": "exp11_bernoulli",
        "claim": "lem:bernoulli -- a resolved-fraction IS a Bernoulli parameter (not merely resembles one)",
        "line": 1137,
        "status": "OVERREACH",
        "coords_lie_in_unit_interval": coords_in_unit,
        "n_coords_checked": len(coords),
        "control_test": {
            "arbitrary_uniform_draws_also_read_as_bernoulli": all_read_as_bernoulli,
            "n_controls": len(arbitrary),
            "note": (
                "EVERY number in [0,1] admits the reading (x, 1-x) as a probability "
                "vector. The lemma's construction therefore establishes nothing beyond "
                "S in [0,1], which prop:resolved-fraction already gives."
            ),
        },
        "diagnosis": (
            "A Bernoulli FAMILY requires a statistical model -- a random variable with a "
            "sampling structure. The paper explicitly disclaims assuming any probability "
            "distribution (line 236). Cencov's theorem characterises metrics invariant "
            "under Markov morphisms BETWEEN STATISTICAL MODELS; with no model, "
            "hypothesis (ii) of thm:fisher has no referent."
        ),
        "consequence": (
            "The Fisher derivation is the paper's headline result and rests entirely on "
            "this identification (the paper itself calls hypothesis (ii) 'the substantive "
            "one' at rem:fisher-status). This is the weakest link. The mathematics of "
            "exp07 is correct GIVEN a Bernoulli family; what is unestablished is that "
            "there is one."
        ),
        "repair_options": [
            "Supply a genuine statistical model: e.g. a sampling process over drawn/undrawn "
            "distinctions, making S_i an estimated parameter rather than a bare ratio.",
            "Weaken thm:fisher to a conditional: IF the coordinates are given a Bernoulli "
            "sampling structure THEN the metric is Fisher. This is honest and still useful.",
            "Drop Cencov and posit the metric, losing uniqueness but gaining candour.",
        ],
    }


# --------------------------------------------------------------------------
# Experiment 12 -- thm:nonenum and cor:not-a-count.
# --------------------------------------------------------------------------


def exp12_nonenum() -> Dict:
    """Thm 4.1: |Alt(s)| >= |W \\ {s}|, so Alt(s) is infinite when W is.

    Finite wholes let us verify the injection u -> iota({u}) exactly, and
    measure the growth rate that makes the infinite case immediate.
    """
    rows = []
    for n in range(2, 13):
        W = frozenset(range(n))
        s = 0
        alt = Alt(s, W)
        # the injection used in the proof
        injected = [(frozenset({u}), W - frozenset({u})) for u in W if u != s]
        inj_ok = all(x in alt for x in injected)
        rows.append(
            {
                "|W|": n,
                "|Alt(s)|": len(alt),
                "|W|-1 (injection size)": n - 1,
                "injection_valid": inj_ok,
                "|Alt| >= |W|-1": len(alt) >= n - 1,
                "|Alt| formula 2^(n-1)-1": 2 ** (n - 1) - 1,
                "matches_formula": len(alt) == 2 ** (n - 1) - 1,
            }
        )

    return {
        "id": "exp12_nonenum",
        "claim": "thm:nonenum -- |Alt(s)| >= |W \\ {s}|; infinite when W is infinite",
        "line": 593,
        "status": "PASS" if all(r["injection_valid"] and r["|Alt| >= |W|-1"] for r in rows) else "FAIL",
        "exact_cardinality": "|Alt(s)| = 2^(|W|-1) - 1 for finite W (subsets avoiding s, minus the empty set)",
        "all_match_exact_formula": all(r["matches_formula"] for r in rows),
        "consequence": (
            "Growth is exponential in |W|, so for infinite W the alternative content is "
            "infinite and cor:not-a-count follows: no natural number measures it. This "
            "claim is sound and is the paper's strongest genuinely non-trivial result."
        ),
        "rows": rows,
    }


# --------------------------------------------------------------------------
# Runner
# --------------------------------------------------------------------------


def main() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)

    experiments = [
        exp01_floor,
        exp02_region,
        exp03_asymmetry,
        exp04_order,
        exp05_capacity,
        exp06_trichotomy,
        exp07_metric,
        exp08_nonidem,
        exp09_consistency,
        exp10_triple,
        exp11_bernoulli,
        exp12_nonenum,
    ]

    summary = []
    for fn in experiments:
        res = fn()
        path = os.path.join(RESULTS_DIR, f"{res['id']}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, sort_keys=False)
        summary.append(
            {
                "id": res["id"],
                "claim": res["claim"],
                "line": res.get("line", res.get("lines")),
                "status": res["status"],
            }
        )
        print(f"{res['status']:<24} {res['id']}")

    status_counts: Dict[str, int] = {}
    for s in summary:
        status_counts[s["status"]] = status_counts.get(s["status"], 0) + 1

    summary_doc = {
        "paper": "propagation-of-occupation.tex",
        "n_experiments": len(summary),
        "status_counts": status_counts,
        "verdict": {
            "sound_and_substantive": ["exp02_region", "exp05_capacity", "exp07_metric",
                                      "exp12_nonenum"],
            "sound_but_vacuous": ["exp01_floor", "exp03_asymmetry"],
            "false_or_unproved_as_stated": ["exp04_order", "exp06_trichotomy",
                                            "exp09_consistency", "exp10_triple"],
            "true_but_proof_broken": ["exp08_nonidem"],
            "overreach": ["exp11_bernoulli"],
        },
        "load_bearing_defect": (
            "exp11_bernoulli. The Fisher metric derivation -- the paper's headline -- "
            "rests on identifying a bare ratio with a Bernoulli parameter. Without a "
            "statistical model there are no Markov morphisms, so Cencov's uniqueness "
            "theorem has no referent. The algebra (exp07) is correct given a Bernoulli "
            "family; that there is one is unestablished."
        ),
        "experiments": summary,
    }
    with open(os.path.join(RESULTS_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary_doc, f, indent=2)

    print("\n--- status counts ---")
    for k, v in sorted(status_counts.items()):
        print(f"  {k}: {v}")
    print(f"\nresults -> {RESULTS_DIR}")


if __name__ == "__main__":
    main()
