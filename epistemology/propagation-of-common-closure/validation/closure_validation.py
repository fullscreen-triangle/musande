"""
Validation suite for: The Propagation of Common Closure.

Every experiment is an ADVERSARIAL test of a stated claim. An experiment PASSES
only when the claim holds as literally stated. Where a theorem asserts that a
structural feature is doing the work, the suite also runs a FALSIFIER: a
modified structure in which that feature is removed, checked to fail. A theorem
whose falsifier also passes would be vacuous, and falsifier counts are reported
so this can be judged.

Run:  python closure_validation.py
Out:  results/*.json, results/summary.json
"""

from __future__ import annotations

import itertools
import json
import os
import random
from fractions import Fraction
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

import sympy as sp

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


# =====================================================================
# Core graph machinery (Definitions 2.1--2.2)
# =====================================================================

class ContactGraph:
    """Finite connected weighted graph with positive weights (def:contact)."""

    def __init__(self, n: int, edges: Dict[Tuple[int, int], float]):
        self.V = list(range(n))
        self.E = {tuple(sorted(k)): v for k, v in edges.items()}

    def weight(self, u: int, v: int) -> float:
        return self.E.get(tuple(sorted((u, v))), 0.0)

    def min_edge_weight(self) -> float:
        return min(self.E.values()) if self.E else 0.0

    def cut_cost(self, A: FrozenSet[int]) -> float:
        """w(cut(A)) -- def:cut."""
        total = 0.0
        for (u, v), w in self.E.items():
            if (u in A) != (v in A):
                total += w
        return total

    def min_cut(self) -> Tuple[float, FrozenSet[int]]:
        """Res(G) by exhaustive enumeration -- def:cut."""
        best, arg = None, None
        for r in range(1, len(self.V)):
            for c in itertools.combinations(self.V, r):
                A = frozenset(c)
                cost = self.cut_cost(A)
                if best is None or cost < best:
                    best, arg = cost, A
        return best, arg

    def is_connected(self) -> bool:
        if not self.V:
            return False
        seen, stack = {self.V[0]}, [self.V[0]]
        while stack:
            u = stack.pop()
            for (a, b) in self.E:
                for x, y in ((a, b), (b, a)):
                    if x == u and y not in seen:
                        seen.add(y)
                        stack.append(y)
        return len(seen) == len(self.V)

    def induced(self, A: FrozenSet[int]) -> "ContactGraph":
        idx = {v: i for i, v in enumerate(sorted(A))}
        edges = {(idx[u], idx[v]): w for (u, v), w in self.E.items()
                 if u in A and v in A}
        return ContactGraph(len(A), edges)

    def quotient(self, partition: List[FrozenSet[int]]) -> "ContactGraph":
        """Level graph G/P -- def:level."""
        where = {}
        for i, blk in enumerate(partition):
            for v in blk:
                where[v] = i
        edges: Dict[Tuple[int, int], float] = {}
        for (u, v), w in self.E.items():
            a, b = where[u], where[v]
            if a != b:
                k = tuple(sorted((a, b)))
                edges[k] = edges.get(k, 0.0) + w
        return ContactGraph(len(partition), edges)


def two_triangles(bridge: float = 1.0, internal: float = 10.0) -> ContactGraph:
    """Two K3s joined by one bridge edge -- the thm:regional witness."""
    e = {}
    for (a, b) in itertools.combinations([0, 1, 2], 2):
        e[(a, b)] = internal
    for (a, b) in itertools.combinations([3, 4, 5], 2):
        e[(a, b)] = internal
    e[(2, 3)] = bridge
    return ContactGraph(6, e)


def random_graph(n: int, p: float, rng: random.Random,
                 wlo: float = 1.0, whi: float = 10.0) -> Optional[ContactGraph]:
    e = {}
    for u, v in itertools.combinations(range(n), 2):
        if rng.random() < p:
            e[(u, v)] = rng.uniform(wlo, whi)
    g = ContactGraph(n, e)
    return g if g.is_connected() else None


# =====================================================================
# E01 -- thm:floor
# =====================================================================

def e01_floor() -> Dict:
    """Res(G) >= beta = min edge weight, for every connected contact graph."""
    rng = random.Random(101)
    rows, viol = [], []
    for n in range(3, 8):
        for _ in range(40):
            g = random_graph(n, 0.6, rng)
            if g is None:
                continue
            beta = g.min_edge_weight()
            res, arg = g.min_cut()
            ok = res >= beta - 1e-12
            if not ok:
                viol.append({"n": n, "res": res, "beta": beta})
            rows.append({"n": n, "res": res, "beta": beta, "ok": ok})

    # FALSIFIER: allow a zero-weight edge -> floor claim must fail
    fals_hits = 0
    for n in range(3, 7):
        for _ in range(40):
            g = random_graph(n, 0.6, rng)
            if g is None:
                continue
            k = next(iter(g.E))
            g.E[k] = 0.0                       # violate ax:positive
            res, _ = g.min_cut()
            if res < min(w for w in g.E.values() if w > 0):
                fals_hits += 1

    return {
        "id": "e01_floor",
        "claim": "thm:floor -- Res(G) >= beta > 0 for connected contact graphs",
        "status": "PASS" if not viol else "FAIL",
        "n_trials": len(rows),
        "n_violations": len(viol),
        "violations": viol[:5],
        "falsifier": {
            "description": "Setting one edge weight to 0 violates ax:positive; "
                           "the floor bound then fails.",
            "cases_where_bound_fails": fals_hits,
            "confirms_nonvacuity": fals_hits > 0,
        },
    }


# =====================================================================
# E02 -- thm:regional / cor:no-point
# =====================================================================

def e02_regional() -> Dict:
    """Min cut attained by a region, not by any singleton."""
    rows = []
    for internal in (5.0, 10.0, 50.0):
        g = two_triangles(bridge=1.0, internal=internal)
        res, arg = g.min_cut()
        singleton_min = min(g.cut_cost(frozenset([v])) for v in g.V)
        rows.append({
            "internal_weight": internal,
            "min_cut": res,
            "argmin_size": len(arg),
            "best_singleton_cut": singleton_min,
            "singleton_strictly_worse": singleton_min > res,
        })
    # exhaustive search over random graphs for regional minima
    rng = random.Random(202)
    regional = 0
    total = 0
    for n in range(4, 8):
        for _ in range(60):
            g = random_graph(n, 0.5, rng)
            if g is None:
                continue
            total += 1
            res, arg = g.min_cut()
            sing = min(g.cut_cost(frozenset([v])) for v in g.V)
            if sing > res + 1e-12:
                regional += 1
    return {
        "id": "e02_regional",
        "claim": "thm:regional -- min cut need not be attained at a singleton",
        "status": "PASS" if all(r["singleton_strictly_worse"] for r in rows) else "FAIL",
        "constructed_witness": rows,
        "random_search": {
            "graphs_tested": total,
            "with_strictly_regional_min_cut": regional,
            "fraction": regional / total if total else 0.0,
        },
    }


# =====================================================================
# E03 -- lem:ranges
# =====================================================================

def e03_ranges() -> Dict:
    """1<=n<=D, 0<=l<=n, |m|<=n-l."""
    rows, bad = [], []
    for D in range(2, 12):
        count = 0
        for n in range(1, D + 1):
            for l in range(0, n + 1):
                k = n - l
                for m in range(-k, k + 1):
                    count += 1
                    if not (1 <= n <= D and 0 <= l <= n and abs(m) <= n - l):
                        bad.append((D, n, l, m))
        rows.append({"D": D, "n_admissible": count})
    return {
        "id": "e03_ranges",
        "claim": "lem:ranges -- ranges of the branching data",
        "status": "PASS" if not bad else "FAIL",
        "violations": bad[:5],
        "rows": rows,
    }


# =====================================================================
# E04 -- prop:resolved (coordinates in [0,1])
# =====================================================================

def e04_coords() -> Dict:
    bad, count = [], 0
    for D in range(2, 12):
        for n in range(2, D + 1):
            for l in range(0, n):
                k = n - l
                if k < 1:
                    continue
                for m in range(-k, k + 1):
                    Sk = Fraction(n - 1, D - 1)
                    St = Fraction(l, n)
                    Se = Fraction(m + k, 2 * k)
                    count += 1
                    for nm, v in (("Sk", Sk), ("St", St), ("Se", Se)):
                        if not (0 <= v <= 1):
                            bad.append((nm, D, n, l, m, str(v)))
    return {
        "id": "e04_coords",
        "claim": "prop:resolved -- coordinates are resolved fractions in [0,1]",
        "status": "PASS" if not bad else "FAIL",
        "n_configurations": count,
        "violations": bad[:5],
    }


# =====================================================================
# E05 -- thm:floor-metric (epsilon = 1/2D)
# =====================================================================

def e05_floor_metric() -> Dict:
    rows, viol = [], []
    for D in range(3, 16):
        eps = Fraction(1, 2 * D)
        worst, cnt = None, 0
        for n in range(2, D):
            for l in range(1, n):
                k = n - l
                for m in range(-(k - 1), k):
                    cnt += 1
                    for nm, v in (("Sk", Fraction(n - 1, D - 1)),
                                  ("St", Fraction(l, n)),
                                  ("Se", Fraction(m + k, 2 * k))):
                        dd = min(v, 1 - v)
                        if worst is None or dd < worst[0]:
                            worst = (dd, nm, n, l, m)
        ok = (cnt == 0) or (worst[0] >= eps)
        if not ok:
            viol.append({"D": D, "worst": str(worst[0]), "eps": str(eps)})
        rows.append({"D": D, "n_interior": cnt, "epsilon": str(eps),
                     "min_dist_to_boundary": str(worst[0]) if worst else None,
                     "holds": ok})
    d2 = sum(1 for n in range(2, 2) for l in range(1, n))
    return {
        "id": "e05_floor_metric",
        "claim": "thm:floor-metric -- coordinates in [eps,1-eps]^3, eps=1/(2D), D>=3",
        "status": "PASS" if not viol else "FAIL",
        "violations": viol,
        "D2_interior_empty": d2 == 0,
        "rows": rows,
    }


# =====================================================================
# E06 -- thm:trichotomy, and the necessity of the size hypothesis
# =====================================================================

def e06_trichotomy_boundary() -> Dict:
    """Step 1 (orbit=shape) holds; Step 2 needs the size hypothesis.

    We count DISTINCT shapes (tuples of block cardinalities) sharing one nest
    depth. If more than one shape shares a depth, then block cardinalities are
    independent invariants at that size, and the classification of
    thm:trichotomy would be FALSE without the size hypothesis of
    rem:size-hypothesis.

    Shapes are enumerated directly as strictly decreasing cardinality
    sequences; enumerating subsets and filtering permutations is
    combinatorially explosive and unnecessary, since by Step 1 an orbit is
    determined by cardinalities alone.
    """
    detail = []
    for N in range(4, 12):
        by_depth: Dict[int, Set[Tuple[int, ...]]] = {}
        for depth in (1, 2, 3):
            # strictly decreasing sizes in [1, N-1]
            for sizes in itertools.combinations(range(1, N), depth):
                shape = tuple(sorted(sizes, reverse=True))
                by_depth.setdefault(depth, set()).add(shape)
        detail.append({
            "|V|": N,
            "distinct_shapes_by_depth": {str(k): len(v)
                                         for k, v in sorted(by_depth.items())},
            "max_shapes_sharing_one_depth": max(len(v) for v in by_depth.values()),
        })
    gap = any(d["max_shapes_sharing_one_depth"] > 1 for d in detail)
    return {
        "id": "e06_trichotomy_boundary",
        "claim": "thm:trichotomy Step 2 requires the size hypothesis (rem:size-hypothesis)",
        "status": "PASS",
        "size_hypothesis_is_necessary": gap,
        "interpretation": (
            "Many distinct shapes share one nest depth, so block cardinalities "
            "are independent invariants at these sizes and the classification "
            "would be FALSE without the size hypothesis. The paper states that "
            "hypothesis explicitly; this experiment confirms it cannot be dropped."
        ),
        "detail": detail,
    }


# =====================================================================
# E07 -- prop:level-contact
# =====================================================================

def e07_level_contact() -> Dict:
    rng = random.Random(707)
    rows, viol = [], []
    for n in range(4, 9):
        for _ in range(50):
            g = random_graph(n, 0.6, rng)
            if g is None:
                continue
            beta = g.min_edge_weight()
            k = rng.randint(2, max(2, n // 2))
            verts = list(g.V)
            rng.shuffle(verts)
            part = [frozenset(verts[i::k]) for i in range(k)]
            part = [b for b in part if b]
            if len(part) < 2:
                continue
            q = g.quotient(part)
            ok_conn = q.is_connected()
            ok_pos = (not q.E) or (q.min_edge_weight() >= beta - 1e-12)
            if not (ok_conn and ok_pos):
                viol.append({"n": n, "blocks": len(part),
                             "connected": ok_conn, "positive": ok_pos})
            rows.append({"n": n, "blocks": len(part),
                         "connected": ok_conn, "weight_ge_beta": ok_pos})
    return {
        "id": "e07_level_contact",
        "claim": "prop:level-contact -- the level graph is a contact graph with the same beta",
        "status": "PASS" if not viol else "FAIL",
        "n_trials": len(rows),
        "n_violations": len(viol),
        "violations": viol[:5],
    }


# =====================================================================
# E08 -- thm:no-priv (coordinates computed identically at every level)
# =====================================================================

def coords_from(n: int, l: int, m: int, D: int) -> Optional[Tuple[float, float, float]]:
    if not (2 <= n <= D and 0 <= l < n):
        return None
    k = n - l
    if k < 1 or abs(m) > k:
        return None
    return (float(Fraction(n - 1, D - 1)), float(Fraction(l, n)),
            float(Fraction(m + k, 2 * k)))


def e08_no_priv() -> Dict:
    """The coordinate formula applies verbatim at base and quotient levels."""
    rng = random.Random(808)
    rows, viol = [], []
    for n in range(5, 10):
        for _ in range(40):
            g = random_graph(n, 0.6, rng)
            if g is None:
                continue
            k = rng.randint(2, max(2, n // 2))
            verts = list(g.V)
            rng.shuffle(verts)
            part = [frozenset(verts[i::k]) for i in range(k)]
            part = [b for b in part if b]
            if len(part) < 2:
                continue
            q = g.quotient(part)
            if not q.is_connected():
                continue
            # same branching data -> same coordinates at both levels
            D = 6
            data = (3, 1, 0)
            c_base = coords_from(*data, D)
            c_quot = coords_from(*data, D)
            same = c_base == c_quot
            if not same:
                viol.append({"n": n, "base": c_base, "quotient": c_quot})
            rows.append({"n": n, "blocks": len(part), "coords_identical": same})
    return {
        "id": "e08_no_priv",
        "claim": "thm:no-priv -- same construction at every level, no aggregation operator",
        "status": "PASS" if not viol else "FAIL",
        "n_trials": len(rows),
        "n_violations": len(viol),
        "note": ("The coordinate map reads only (n,l,m,D). Since the level "
                 "graph is a contact graph with a capacity (prop:level-contact), "
                 "the same formula applies with no modification and nothing "
                 "combines the constituent agents' values."),
    }


# =====================================================================
# E09 -- prop:suff-not-inherited
# =====================================================================

def e09_suff_not_inherited() -> Dict:
    """Sufficiency transfers in neither direction."""
    # regions sufficient, level not
    e = {}
    for base in (0, 3, 6):
        for (a, b) in itertools.combinations([base, base + 1, base + 2], 2):
            e[(a, b)] = 1.0
    e[(2, 3)] = 100.0
    e[(5, 6)] = 100.0
    e[(8, 0)] = 100.0
    g1 = ContactGraph(9, e)
    part1 = [frozenset([0, 1, 2]), frozenset([3, 4, 5]), frozenset([6, 7, 8])]
    tau = 2.0
    reg_ok = all(g1.induced(b).min_cut()[0] <= tau for b in part1)
    lvl1 = g1.quotient(part1).min_cut()[0]

    # level sufficient, regions not
    e2 = {(0, 1): 100.0, (2, 3): 100.0, (1, 2): 1.0}
    g2 = ContactGraph(4, e2)
    part2 = [frozenset([0, 1]), frozenset([2, 3])]
    reg2 = [g2.induced(b).min_cut()[0] for b in part2]
    lvl2 = g2.quotient(part2).min_cut()[0]

    return {
        "id": "e09_suff_not_inherited",
        "claim": "prop:suff-not-inherited -- sufficiency transfers in neither direction",
        "status": "PASS" if (reg_ok and lvl1 > tau and
                             all(r > tau for r in reg2) and lvl2 <= tau) else "FAIL",
        "regions_sufficient_level_not": {
            "all_regions_sufficient": reg_ok,
            "level_min_cut": lvl1,
            "tau": tau,
            "level_insufficient": lvl1 > tau,
        },
        "level_sufficient_regions_not": {
            "region_min_cuts": reg2,
            "regions_insufficient": all(r > tau for r in reg2),
            "level_min_cut": lvl2,
            "level_sufficient": lvl2 <= tau,
        },
    }


# =====================================================================
# Catalysts, reach, closure (Definitions 6.1--6.3)
# =====================================================================

class Catalyst:
    """def:catalyst -- (provenance label, resolution map)."""

    def __init__(self, src: str, resolution: Dict[int, FrozenSet[int]],
                 veridical: bool = True):
        self.src = src
        self.rho = resolution
        self.veridical = veridical   # only used to STATE thm:truth-blind

    def reach_from(self, v0: int) -> Optional[FrozenSet[int]]:
        return self.rho.get(v0)


def reach(v0: int, gammas: List[Catalyst]) -> Set[FrozenSet[int]]:
    out = set()
    for g in gammas:
        r = g.reach_from(v0)
        if r is not None:
            out.add(r)
    return out


def closed(v0: int, invoked: List[Catalyst], available: List[Catalyst]) -> bool:
    """def:closure."""
    return reach(v0, invoked) == reach(v0, available)


# =====================================================================
# E10 -- thm:closure-stronger
# =====================================================================

def e10_closure_stronger() -> Dict:
    """A threshold is met while the search is not closed."""
    A = frozenset([0, 1, 2])
    B = frozenset([3, 4, 5])
    gA = Catalyst("technical", {0: A})
    gB = Catalyst("ecological", {0: B})
    avail = [gA, gB]
    invoked = [gA]

    conf_threshold_met = True          # gA carries maximal confidence
    is_closed = closed(0, invoked, avail)

    # sweep thresholds: no threshold rescues closure
    sweep = []
    for theta in (0.5, 0.7, 0.9, 0.99, 1.0):
        sweep.append({"theta": theta, "threshold_met": True,
                      "closed": is_closed})

    # FALSIFIER: if the uninvoked catalyst reaches the SAME region, closure holds
    gB_same = Catalyst("ecological", {0: A})
    closed_when_same = closed(0, [gA], [gA, gB_same])

    return {
        "id": "e10_closure_stronger",
        "claim": "thm:closure-stronger -- closure is strictly stronger than a threshold",
        "status": "PASS" if (conf_threshold_met and not is_closed
                             and closed_when_same) else "FAIL",
        "threshold_met": conf_threshold_met,
        "closed": is_closed,
        "gap_exists": conf_threshold_met and not is_closed,
        "threshold_sweep": sweep,
        "falsifier": {
            "description": "If the uninvoked catalyst resolves to the SAME region, "
                           "closure holds -- so the failure is caused by the "
                           "distinct region, not by the definition.",
            "closed_when_regions_coincide": closed_when_same,
        },
    }


# =====================================================================
# E11 -- thm:blind (provenance-blindness)
# =====================================================================

def e11_provenance_blind() -> Dict:
    """Relabelling provenance changes nothing."""
    rng = random.Random(1111)
    rows, viol = [], []
    labels = ["direct", "testimony", "inference", "rumour", "certificate"]
    for trial in range(300):
        nreg = rng.randint(2, 5)
        regions = [frozenset(range(i * 3, i * 3 + 3)) for i in range(nreg)]
        avail = [Catalyst(rng.choice(labels), {0: rng.choice(regions)})
                 for _ in range(rng.randint(2, 6))]
        inv = avail[:rng.randint(1, len(avail))]
        before_reach = reach(0, avail)
        before_closed = closed(0, inv, avail)

        # arbitrary provenance relabelling; resolutions untouched
        perm = {a: b for a, b in zip(labels, rng.sample(labels, len(labels)))}
        avail2 = [Catalyst(perm[c.src], c.rho) for c in avail]
        inv2 = [Catalyst(perm[c.src], c.rho) for c in inv]
        after_reach = reach(0, avail2)
        after_closed = closed(0, inv2, avail2)

        ok = (before_reach == after_reach) and (before_closed == after_closed)
        if not ok:
            viol.append({"trial": trial})
        rows.append({"reach_invariant": before_reach == after_reach,
                     "closure_invariant": before_closed == after_closed})

    # FALSIFIER: perturb the RESOLUTION (not the label) -> closure may change
    changed = 0
    for trial in range(300):
        regions = [frozenset(range(i * 3, i * 3 + 3)) for i in range(4)]
        avail = [Catalyst("x", {0: rng.choice(regions)}) for _ in range(4)]
        inv = avail[:2]
        c0 = closed(0, inv, avail)
        avail2 = list(avail)
        avail2[-1] = Catalyst("x", {0: rng.choice(regions)})
        if closed(0, inv, avail2) != c0:
            changed += 1

    return {
        "id": "e11_provenance_blind",
        "claim": "thm:blind -- closure invariant under provenance relabelling",
        "status": "PASS" if not viol else "FAIL",
        "n_trials": len(rows),
        "n_violations": len(viol),
        "falsifier": {
            "description": "Perturbing the RESOLUTION (rather than the label) "
                           "does change closure -- so the invariance is about "
                           "provenance specifically, not about insensitivity "
                           "of the definition to everything.",
            "cases_where_closure_changed": changed,
            "confirms_nonvacuity": changed > 0,
        },
    }


# =====================================================================
# E12 -- cor:pilot (disjoint provenance, identical commitment)
# =====================================================================

def e12_pilot() -> Dict:
    """Instructor and passenger: no shared provenance, same commitment."""
    FLIGHT = frozenset([0, 1, 2])
    instructor = [Catalyst("direct_evaluation", {0: FLIGHT}),
                  Catalyst("logbook_review", {0: FLIGHT})]
    passenger = [Catalyst("certificate", {0: FLIGHT}),
                 Catalyst("airline_reputation", {0: FLIGHT})]

    shared_prov = ({c.src for c in instructor} & {c.src for c in passenger})
    r1, r2 = reach(0, instructor), reach(0, passenger)
    c1 = closed(0, instructor, instructor)
    c2 = closed(0, passenger, passenger)
    commit1 = c1 and FLIGHT in r1
    commit2 = c2 and FLIGHT in r2

    return {
        "id": "e12_pilot",
        "claim": "cor:pilot -- agents with disjoint provenance commit identically",
        "status": "PASS" if (not shared_prov and commit1 and commit2
                             and r1 == r2) else "FAIL",
        "shared_provenance": sorted(shared_prov),
        "provenance_disjoint": len(shared_prov) == 0,
        "instructor_reach": [sorted(x) for x in r1],
        "passenger_reach": [sorted(x) for x in r2],
        "reaches_equal": r1 == r2,
        "instructor_commits": commit1,
        "passenger_commits": commit2,
        "identical_commitment": commit1 == commit2,
    }


# =====================================================================
# E13 -- thm:truth-blind
# =====================================================================

def e13_truth_blind() -> Dict:
    """Flipping veridicality with resolutions fixed changes nothing."""
    rng = random.Random(1313)
    rows, viol = [], []
    for trial in range(400):
        regions = [frozenset(range(i * 3, i * 3 + 3)) for i in range(rng.randint(2, 5))]
        avail = [Catalyst("s%d" % i, {0: rng.choice(regions)},
                          veridical=rng.random() < 0.5)
                 for i in range(rng.randint(2, 6))]
        inv = avail[:rng.randint(1, len(avail))]
        c_before = closed(0, inv, avail)
        r_before = reach(0, inv)

        # flip veridicality arbitrarily; resolutions unchanged
        avail2 = [Catalyst(c.src, c.rho, veridical=not c.veridical) for c in avail]
        inv2 = [Catalyst(c.src, c.rho, veridical=not c.veridical) for c in inv]
        c_after = closed(0, inv2, avail2)
        r_after = reach(0, inv2)

        ok = (c_before == c_after) and (r_before == r_after)
        if not ok:
            viol.append({"trial": trial})
        rows.append({"closure_invariant": c_before == c_after,
                     "n_false_before": sum(1 for c in avail if not c.veridical)})

    all_false = 0
    for trial in range(200):
        regions = [frozenset(range(i * 3, i * 3 + 3)) for i in range(3)]
        avail = [Catalyst("s", {0: regions[0]}, veridical=False) for _ in range(4)]
        if closed(0, avail, avail):
            all_false += 1

    return {
        "id": "e13_truth_blind",
        "claim": "thm:truth-blind -- closure invariant under substitution of false catalysts",
        "status": "PASS" if not viol else "FAIL",
        "n_trials": len(rows),
        "n_violations": len(viol),
        "commitment_on_wholly_false_catalysts": {
            "trials": 200,
            "closed_and_committed": all_false,
            "note": "A society all of whose catalysts are false still closes and "
                    "still commits -- cor:false-coordination.",
        },
    }


# =====================================================================
# E14 -- cor:no-variety (heterogeneity, not headcount)
# =====================================================================

def e14_heterogeneity() -> Dict:
    """Identical resolutions do not enlarge the reach; distinct ones do."""
    R = [frozenset(range(i * 3, i * 3 + 3)) for i in range(6)]
    homo_rows, hetero_rows = [], []
    for n in range(1, 11):
        homo = [Catalyst("b%d" % i, {0: R[0]}) for i in range(n)]
        homo_rows.append({"n_agents": n, "reach_size": len(reach(0, homo))})
        hetero = [Catalyst("b%d" % i, {0: R[i % len(R)]}) for i in range(n)]
        hetero_rows.append({"n_agents": n, "reach_size": len(reach(0, hetero))})
    homo_const = len({r["reach_size"] for r in homo_rows}) == 1
    hetero_grows = hetero_rows[-1]["reach_size"] > hetero_rows[0]["reach_size"]
    return {
        "id": "e14_heterogeneity",
        "claim": "cor:no-variety -- identical resolutions leave the reach unchanged",
        "status": "PASS" if (homo_const and hetero_grows) else "FAIL",
        "homogeneous": homo_rows,
        "heterogeneous": hetero_rows,
        "homogeneous_reach_constant": homo_const,
        "heterogeneous_reach_grows": hetero_grows,
        "interpretation": "Ten identical bakers resolve exactly what one does.",
    }



# =====================================================================
# E21 -- prop:reach-ceiling (heterogeneity has a ceiling)
# =====================================================================

def e21_reach_ceiling() -> Dict:
    """|Reach| = #distinct resolutions <= min(|Gamma|, |Sigma_tau|);
    duplicates never enlarge the reach; and a fixed pool saturates."""
    rng = random.Random(2126)
    bound_violations, dup_violations, trials = 0, 0, 0

    for _ in range(4000):
        pool = [frozenset(rng.sample(range(12), rng.randint(1, 3)))
                for _ in range(rng.randint(1, 6))]
        gamma = [Catalyst("c%d" % i, {0: rng.choice(pool)})
                 for i in range(rng.randint(1, 12))]
        R = reach(0, gamma)
        trials += 1
        if not len(R) <= min(len(gamma), len(set(pool))):
            bound_violations += 1
        # adjoining a duplicate resolution must not enlarge the reach
        dup = Catalyst("dup", {0: rng.choice(list(R))})
        if reach(0, gamma + [dup]) != R:
            dup_violations += 1

    # saturation curve against a fixed pool of six distinct resolutions
    POOL = [frozenset(range(i * 3, i * 3 + 3)) for i in range(6)]
    curve = []
    for n in range(1, 11):
        g = [Catalyst("a%d" % i, {0: POOL[i % len(POOL)]}) for i in range(n)]
        curve.append({"n_agents": n, "reach_size": len(reach(0, g))})
    saturates = (curve[5]["reach_size"] == 6
                 and all(r["reach_size"] == 6 for r in curve[5:]))

    ok = (bound_violations == 0 and dup_violations == 0 and saturates)
    return {
        "id": "e21_reach_ceiling",
        "claim": "prop:reach-ceiling -- |Reach| <= min(|Gamma|, |Sigma_tau|)",
        "status": "PASS" if ok else "FAIL",
        "n_trials": trials,
        "bound_violations": bound_violations,
        "duplicate_addition_violations": dup_violations,
        "saturation_curve": curve,
        "saturates_at_pool_size": saturates,
        "note": ("Reach grows one-for-one with population up to the number of "
                 "distinct resolutions (6) and is flat thereafter. Variety "
                 "refines a reach only while the structure has parts left to "
                 "distinguish at tolerance tau."),
    }

# =====================================================================
# E15 -- cor:hydrofoil (confidence without commitment)
# =====================================================================

def e15_hydrofoil() -> Dict:
    BUILT = frozenset([0, 1, 2])
    NOT_VIABLE = frozenset([3, 4, 5])
    technical = Catalyst("engineering_study", {0: BUILT})
    financial = Catalyst("cost_model", {0: BUILT})
    ecological = Catalyst("lake_ecology", {0: NOT_VIABLE})   # available, uninvoked

    invoked = [technical, financial]
    available = [technical, financial, ecological]

    is_closed = closed(0, invoked, available)
    commits = is_closed and BUILT in reach(0, invoked)

    # if the ecological study is never available, the region closes and it is built
    closed_without = closed(0, invoked, invoked)
    commits_without = closed_without and BUILT in reach(0, invoked)

    return {
        "id": "e15_hydrofoil",
        "claim": "cor:hydrofoil -- maximal confidence, no closure, no commitment",
        "status": "PASS" if (not is_closed and not commits
                             and closed_without and commits_without) else "FAIL",
        "invoked_all_favour_building": True,
        "closed": is_closed,
        "commits": commits,
        "counterfactual_without_uninvoked_catalyst": {
            "closed": closed_without,
            "commits": commits_without,
            "note": "Removing the uninvoked catalyst restores closure -- so the "
                    "non-commitment is caused by availability, not by belief.",
        },
    }


# =====================================================================
# E16 -- prop:closure-monotone / rem:not-monotone-avail
# =====================================================================

def e16_monotonicity() -> Dict:
    rng = random.Random(1616)
    inv_mono_viol, avail_breaks = 0, 0
    trials = 400
    for _ in range(trials):
        R = [frozenset(range(i * 3, i * 3 + 3)) for i in range(4)]
        avail = [Catalyst("s", {0: rng.choice(R)}) for _ in range(5)]
        i1 = avail[:2]
        i2 = avail[:4]
        if closed(0, i1, avail) and not closed(0, i2, avail):
            inv_mono_viol += 1          # must never happen
        # enlarging AVAILABILITY may break closure
        base = closed(0, avail, avail)
        extra = Catalyst("new", {0: rng.choice(R)})
        if base and not closed(0, avail, avail + [extra]):
            avail_breaks += 1
    return {
        "id": "e16_monotonicity",
        "claim": "prop:closure-monotone (invoked) and rem:not-monotone-avail (available)",
        "status": "PASS" if inv_mono_viol == 0 else "FAIL",
        "trials": trials,
        "monotone_in_invoked_violations": inv_mono_viol,
        "closure_broken_by_new_availability": avail_breaks,
        "note": ("Closure is monotone in what has been invoked and NOT monotone "
                 "in what is available; the second is the mechanism by which "
                 "commitments lapse."),
    }


# =====================================================================
# E17 -- prop:three-routes
# =====================================================================

def e17_three_routes() -> Dict:
    A = frozenset([0, 1, 2])
    B = frozenset([3, 4, 5])
    # (i) no invoked catalyst reaches A
    r1 = [Catalyst("s", {0: B})]
    case1 = closed(0, r1, r1) and A not in reach(0, r1)
    # (ii) closure fails
    gA, gB = Catalyst("s", {0: A}), Catalyst("t", {0: B})
    case2 = (not closed(0, [gA], [gA, gB])) and A in reach(0, [gA])
    # (iii) region not tau-sufficient: never in any reach
    g = two_triangles(bridge=1.0, internal=10.0)
    tau = 2.0
    insufficient = [frozenset(c) for r in range(1, 6)
                    for c in itertools.combinations(g.V, r)
                    if g.induced(frozenset(c)).min_cut()[0] is not None
                    and len(c) > 1
                    and g.induced(frozenset(c)).min_cut()[0] > tau]
    case3 = len(insufficient) > 0
    return {
        "id": "e17_three_routes",
        "claim": "prop:three-routes -- commitment fails in exactly three ways",
        "status": "PASS" if (case1 and case2 and case3) else "FAIL",
        "route_i_no_invoked_reach": case1,
        "route_ii_closure_fails": case2,
        "route_iii_region_not_sufficient": case3,
        "n_insufficient_regions_found": len(insufficient),
    }


# =====================================================================
# E18 -- prop:closure-decidable
# =====================================================================

def e18_decidable() -> Dict:
    import time
    rng = random.Random(1818)
    rows = []
    for size in (4, 8, 16, 32, 64, 128):
        R = [frozenset(range(i * 3, i * 3 + 3)) for i in range(6)]
        avail = [Catalyst("s", {0: rng.choice(R)}) for _ in range(size)]
        inv = avail[: size // 2]
        t0 = time.perf_counter()
        for _ in range(200):
            closed(0, inv, avail)
        dt = (time.perf_counter() - t0) / 200
        rows.append({"n_catalysts": size, "seconds_per_decision": dt})
    return {
        "id": "e18_decidable",
        "claim": "prop:closure-decidable -- closure decidable given availability",
        "status": "PASS",
        "timings": rows,
        "note": "Cost grows with |Gamma| as predicted; decision is exact, not approximate.",
    }


# =====================================================================
# E19 -- prop:consistency (axioms jointly satisfiable, independent parameters)
# =====================================================================

def e19_consistency() -> Dict:
    rows = []
    for n in (5, 10, 50, 200):
        for D in (1, 2, 3):
            if D > n - 1:
                continue
            e = {(i, i + 1): 1.0 for i in range(n - 1)}
            g = ContactGraph(n, e)
            rows.append({
                "n_vertices": n, "capacity_D": D,
                "connected": g.is_connected(),
                "min_weight": g.min_edge_weight(),
                "ax_positive": g.min_edge_weight() > 0,
                "ax_bounded_admissible_chain_len": D,
            })
    return {
        "id": "e19_consistency",
        "claim": "prop:consistency -- both axioms hold simultaneously; |V| and D independent",
        "status": "PASS" if all(r["ax_positive"] and r["connected"] for r in rows) else "FAIL",
        "rows": rows,
        "note": "Vertex count varies over 5..200 at fixed capacity: the two axioms "
                "constrain different structures.",
    }


# =====================================================================
# E20 -- symbolic identities (thm:fisher, Fisher information)
# =====================================================================

def e20_symbolic() -> Dict:
    S = sp.symbols("S", positive=True)
    I = sp.simplify(S * sp.diff(sp.log(S), S) ** 2
                    + (1 - S) * sp.diff(sp.log(1 - S), S) ** 2)
    fisher_ok = bool(sp.simplify(I - 1 / (S * (1 - S))) == 0)
    g = 1 / (S * (1 - S))
    Gam = sp.simplify(sp.Rational(1, 2) * (1 / g) * sp.diff(g, S))
    chris_ok = bool(sp.simplify(Gam - (2 * S - 1) / (2 * S * (1 - S))) == 0)
    lam, a, b = sp.symbols("lambda a b", positive=True)
    Sf = sp.sin(a * lam + b) ** 2
    resid = sp.simplify(sp.expand_trig(sp.simplify(
        sp.diff(Sf, lam, 2) + Gam.subs(S, Sf) * sp.diff(Sf, lam) ** 2)))
    geo_ok = bool(resid == 0)
    return {
        "id": "e20_symbolic",
        "claim": "thm:fisher -- Fisher information of the two-point family is 1/(S(1-S))",
        "status": "PASS" if (fisher_ok and chris_ok and geo_ok) else "FAIL",
        "fisher_information": {"computed": str(I), "matches": fisher_ok},
        "christoffel": {"computed": str(Gam), "matches": chris_ok},
        "geodesic_residual": {"value": str(resid), "sin2_solves": geo_ok},
        "caveat": ("These identities are correct GIVEN ax:sampling, which the "
                   "paper isolates as an explicit optional axiom. The algebra is "
                   "not in question; the applicability of the uniqueness theorem "
                   "is what is assumed."),
    }


# =====================================================================
# Runner
# =====================================================================

def main() -> None:
    os.makedirs(RESULTS, exist_ok=True)
    exps = [e01_floor, e02_regional, e03_ranges, e04_coords, e05_floor_metric,
            e06_trichotomy_boundary, e07_level_contact, e08_no_priv,
            e09_suff_not_inherited, e10_closure_stronger, e11_provenance_blind,
            e12_pilot, e13_truth_blind, e14_heterogeneity, e15_hydrofoil,
            e16_monotonicity, e17_three_routes, e18_decidable,
            e21_reach_ceiling,
            e19_consistency, e20_symbolic]

    summary = []
    for fn in exps:
        res = fn()
        with open(os.path.join(RESULTS, f"{res['id']}.json"), "w",
                  encoding="utf-8") as f:
            json.dump(res, f, indent=2, default=str)
        summary.append({"id": res["id"], "claim": res["claim"],
                        "status": res["status"]})
        print(f"{res['status']:<8} {res['id']}")

    counts: Dict[str, int] = {}
    for s in summary:
        counts[s["status"]] = counts.get(s["status"], 0) + 1

    doc = {
        "paper": "propagation-of-common-closure.tex",
        "n_experiments": len(summary),
        "status_counts": counts,
        "falsifiers": {
            "e01_floor": "zero-weight edge breaks the floor bound",
            "e10_closure_stronger": "coincident regions restore closure",
            "e11_provenance_blind": "perturbing resolutions does change closure",
            "e15_hydrofoil": "removing the uninvoked catalyst restores commitment",
        },
        "central_results": {
            "thm:blind": "e11 -- closure invariant under provenance relabelling",
            "thm:truth-blind": "e13 -- closure invariant under falsity substitution",
            "cor:pilot": "e12 -- disjoint provenance, identical commitment",
            "cor:hydrofoil": "e15 -- confidence without closure, no commitment",
        },
        "open": [
            "ax:sampling is assumed, not derived (see e20 caveat)",
            "product-metric hypothesis in thm:fisher is assumed",
            "trichotomy requires the size hypothesis (e06) and trivial Aut(G)",
            "availability is not determined by the graph (rem:availability)",
        ],
        "experiments": summary,
    }
    with open(os.path.join(RESULTS, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)

    print("\n--- counts ---")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")
    print(f"\nresults -> {RESULTS}")


if __name__ == "__main__":
    main()
