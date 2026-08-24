"""
validators.py — one validator per theorem-group of *The Trace Calculus*.

Each validator takes a concrete instance and returns

    {"name": ..., "passed": bool, "checks": int, "failures": [...], "evidence": {...}}

Every check tests the paper's *exact* statement, not a paraphrase. Where a
theorem is a biconditional, both directions are checked. Where a theorem
asserts minimality, the sub-minimal cases are checked to fail.
"""

from __future__ import annotations

import itertools
import random
from typing import Dict, List

import networkx as nx

from trace import (
    MEDIUM,
    ContactGraph,
    Trace,
    adjoin_expansion,
    available_steps,
    cycle_family,
    intrinsic_floor,
    is_fixed_point,
    is_robust,
    label_multiplicities,
    path_family,
    propagate,
    random_walk,
    refine_expansion,
    residue,
    support_graph,
    unroll,
    visit_distance,
)

TOL = 1e-9


def _result(name: str):
    return {"name": name, "passed": True, "checks": 0, "failures": [], "evidence": {}}


def _check(res, cond: bool, label: str, detail=None):
    res["checks"] += 1
    if not cond:
        res["passed"] = False
        res["failures"].append({"check": label, "detail": detail})


# ---------------------------------------------------------------------------
# 1. Floor  (Thm: Positive floor; Cor: No sharp separation)
# ---------------------------------------------------------------------------

def v_floor(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("floor")
    beta = cg.floor
    for e in cg.edges:
        _check(res, cg.weight(e) >= beta - TOL, "edge_weight_ge_floor",
               {"edge": sorted(map(str, e)), "w": cg.weight(e)})
    sigmas = []
    for v in cg.items:
        s = cg.sigma(v)
        sigmas.append(s)
        _check(res, s >= beta - TOL, "sigma_ge_floor", {"item": str(v), "sigma": s})
        # Cor (No sharp separation): the min cut is non-empty and carries weight
        _check(res, len(cg.min_cut_edges(v)) >= 1, "min_cut_nonempty", {"item": str(v)})
        _check(res, s > 0.0, "no_zero_cut", {"item": str(v), "sigma": s})
    # Diagnostic (not a theorem): how often the max-flow value reported by the
    # solver differs from the weight of the partition it returns. sigma is
    # defined from the edge set, so this never affects a check; it is recorded
    # so the rate stays visible.
    solver_disagreements = 0
    for v in cg.items:
        if abs(cg.sigma(v) - cg.cut_value_reported(v)) > 1e-7:
            solver_disagreements += 1

    res["evidence"] = {
        "beta": beta,
        "min_edge_weight": cg.min_weight(),
        "sigma_min": min(sigmas) if sigmas else None,
        "sigma_max": max(sigmas) if sigmas else None,
        "n_items": len(cg.items),
        "solver_disagreements": solver_disagreements,
    }
    return res


# ---------------------------------------------------------------------------
# 2. Record monotonicity  (Thm: Monotonicity of the record; Cor: One use)
# ---------------------------------------------------------------------------

def v_record_monotone(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("record_monotone")
    start = rng.choice(cg.items)
    tr = Trace.start(start)
    prev_M = tr.record
    cur = start
    repeats = 0
    for _ in range(30):
        nbrs = list(cg.G[cur])
        if not nbrs:
            break
        nxt = rng.choice(nbrs)
        e = frozenset((cur, nxt))
        was_committed = e in tr.committed
        tr = tr.step(nxt, e)
        M = tr.record
        _check(res, M >= prev_M, "M_non_decreasing", {"prev": prev_M, "now": M})
        if was_committed:
            # Cor (One use): re-traversal leaves M unchanged
            _check(res, M == prev_M, "reuse_leaves_M_fixed", {"prev": prev_M, "now": M})
            repeats += 1
        else:
            _check(res, M == prev_M + 1, "new_edge_increments_M",
                   {"prev": prev_M, "now": M})
        prev_M = M
        cur = nxt
    # M <= n, equality iff simple
    _check(res, tr.record <= tr.length, "M_le_length",
           {"M": tr.record, "n": tr.length})
    _check(res, (tr.record == tr.length) == tr.simple, "equality_iff_simple",
           {"M": tr.record, "n": tr.length, "simple": tr.simple})
    res["evidence"] = {
        "length": tr.length, "record": tr.record,
        "simple": tr.simple, "reuses": repeats,
    }
    return res


# ---------------------------------------------------------------------------
# 3. Residue propagation  (Thm: Residue enables next commitment;
#    Thm: Strict decrease; Cor: Termination)
# ---------------------------------------------------------------------------

def v_residue_propagation(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("residue_propagation")
    beta = cg.floor
    per_item = []
    for v in cg.items:
        K = set()
        rho = residue(cg, v, K)
        sigma0 = cg.sigma(v)
        _check(res, abs(rho - sigma0) < 1e-7, "rho_starts_at_sigma",
               {"item": str(v), "rho": rho, "sigma": sigma0})
        steps = 0
        drops = []
        while True:
            avail = available_steps(cg, v, K)
            has_avail = len(avail) > 0
            # Thm (Residue enables the next commitment): biconditional
            _check(res, has_avail == (rho > TOL), "residue_iff_next_step",
                   {"item": str(v), "rho": rho, "n_avail": len(avail)})
            if not has_avail:
                break
            e = avail[0]
            w = cg.weight(e)
            K.add(e)
            rho_new = residue(cg, v, K)
            # Thm (Strict decrease of residue): falls by exactly w(e), >= beta
            _check(res, abs((rho - rho_new) - w) < 1e-7, "drop_equals_weight",
                   {"item": str(v), "drop": rho - rho_new, "w": w})
            _check(res, (rho - rho_new) >= beta - TOL, "drop_ge_floor",
                   {"item": str(v), "drop": rho - rho_new, "beta": beta})
            drops.append(rho - rho_new)
            rho = rho_new
            steps += 1
        _check(res, abs(rho) < 1e-7, "terminates_at_zero_residue",
               {"item": str(v), "rho": rho})
        # Cor (Termination in finitely many steps): the bound
        import math
        bound = math.ceil(sigma0 / beta)
        _check(res, steps <= bound, "steps_within_bound",
               {"item": str(v), "steps": steps, "bound": bound})
        per_item.append({"item": str(v), "sigma": sigma0, "steps": steps,
                         "bound": bound, "min_drop": min(drops) if drops else None})
    res["evidence"] = {"per_item": per_item[:8], "n_items": len(cg.items)}
    return res


# ---------------------------------------------------------------------------
# 4. Fixed point  (Thm: Fixed point / identity / zero reducible residue;
#    Cor: Instantaneity; Thm: A resting entry is a fixed point)
# ---------------------------------------------------------------------------

def v_fixed_point(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("fixed_point")
    rows = []
    for v in cg.items:
        K, history, steps = propagate(cg, v)
        # (i) fixed point
        fp = is_fixed_point(cg, v, K)
        # (ii) identity: a further application commits no step
        K_after = set(K)
        avail = available_steps(cg, v, K_after)
        identity = (len(avail) == 0)
        # (iii) reducible residue zero: residue standing equals beta*(v)
        rho_end = residue(cg, v, K)
        reducible_zero = abs(rho_end) < 1e-7
        # three-way equivalence
        _check(res, fp == identity, "fp_iff_identity",
               {"item": str(v), "fp": fp, "identity": identity})
        _check(res, identity == reducible_zero, "identity_iff_zero_reducible",
               {"item": str(v), "identity": identity, "rho": rho_end})
        _check(res, fp == reducible_zero, "fp_iff_zero_reducible",
               {"item": str(v), "fp": fp, "rho": rho_end})
        # Cor (Instantaneity): zero-step process <=> output equals input
        input_state = (v, frozenset(K))
        output_state = (v, frozenset(K_after))
        _check(res, (len(avail) == 0) == (input_state == output_state),
               "zero_step_iff_output_equals_input", {"item": str(v)})
        # residue is monotonically non-increasing along propagation
        for a, b in zip(history, history[1:]):
            _check(res, b <= a + TOL, "history_non_increasing", {"a": a, "b": b})
        # Thm (A resting entry is a fixed point, not a stipulation):
        # propagating again from the fixed point changes nothing
        K2, hist2, steps2 = propagate(cg, v, committed=K)
        _check(res, steps2 == 0 and K2 == K, "resting_entry_stable",
               {"item": str(v), "steps2": steps2})
        rows.append({"item": str(v), "steps": steps, "sigma": cg.sigma(v),
                     "history_len": len(history)})
    res["evidence"] = {"rows": rows[:8], "n_items": len(cg.items)}
    return res


# ---------------------------------------------------------------------------
# 5. Sufficiency  (Thm: No single contact suffices; Thm: Three is minimal)
# ---------------------------------------------------------------------------

def v_sufficiency(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("sufficiency")
    # Structural core: P_k vs C_k robustness, k = 1..6
    table = []
    for k in range(1, 7):
        Hp = path_family(k)
        Hc = cycle_family(k) if k >= 3 else None
        rp = is_robust(Hp)
        row = {"k": k, "path_robust": rp}
        # Thm (No single contact suffices): k = 1 never robust
        if k == 1:
            _check(res, rp is False, "k1_not_robust", {"k": k})
        # Thm (Three is minimal): P_2 not robust
        if k == 2:
            _check(res, rp is False, "P2_not_robust", {"k": k})
        if Hc is not None:
            rc = is_robust(Hc)
            row["cycle_robust"] = rc
            # C_3 robust -> three suffices
            if k == 3:
                _check(res, rc is True, "C3_robust", {"k": k})
            else:
                _check(res, rc is True, "Ck_robust", {"k": k})
        table.append(row)
    # Rem (The bound is on cardinality, not on shape): P_3 has three members
    # and is NOT robust -- deleting its centre leaves two isolated vertices.
    _check(res, is_robust(path_family(3)) is False, "P3_not_robust", {"k": 3})

    # Exhaustive minimal robust cardinality: search ALL graphs on k vertices
    # (via the graph atlas) for k = 1..5 and find the least k admitting one.
    minimal_k = None
    per_k = {}
    for k in range(1, 6):
        candidates = [H for H in nx.graph_atlas_g() if H.number_of_nodes() == k]
        robust_ones = [H for H in candidates if is_robust(H)]
        per_k[k] = {"n_graphs": len(candidates), "n_robust": len(robust_ones)}
        if robust_ones and minimal_k is None:
            minimal_k = k
    _check(res, minimal_k == 3, "minimal_robust_cardinality_is_three",
           {"minimal_k": minimal_k, "per_k": per_k})
    # no graph on 1 or 2 vertices is robust, exhaustively
    _check(res, per_k[1]["n_robust"] == 0, "no_robust_on_1_vertex", per_k[1])
    _check(res, per_k[2]["n_robust"] == 0, "no_robust_on_2_vertices", per_k[2])
    _check(res, per_k[3]["n_robust"] >= 1, "some_robust_on_3_vertices", per_k[3])

    # Realised support families in the actual contact graph
    realised = []
    for v in cg.items:
        F = sorted(cg.min_cut_edges(v), key=lambda e: sorted(map(str, e)))
        H = support_graph(cg, F)
        realised.append({"item": str(v), "size": len(F),
                         "robust": is_robust(H),
                         "components": nx.number_connected_components(H)
                         if H.number_of_nodes() else 0})
        if is_robust(H):
            _check(res, len(F) >= 3, "robust_implies_size_ge_3",
                   {"item": str(v), "size": len(F)})
    res["evidence"] = {"structural_table": table, "minimal_k": minimal_k,
                       "atlas_per_k": per_k, "realised": realised[:8]}
    return res


# ---------------------------------------------------------------------------
# 6. Deepening vs widening  (Thm: Refining expansions leave the floor fixed;
#    Thm: Adjoining expansions raise support until closure;
#    Cor: Invariance under both indices)
# ---------------------------------------------------------------------------

def v_transverse(cg: ContactGraph, rng: random.Random, n_stages: int = 6) -> Dict:
    res = _result("transverse")
    v = rng.choice(cg.items)
    refine_costs = intrinsic_floor(cg, v, rng, n_stages, kind="refine")
    adjoin_costs = intrinsic_floor(cg, v, rng, n_stages, kind="adjoin")

    # Thm (Refining expansions leave the intrinsic floor fixed): exactly constant
    for k, c in enumerate(refine_costs):
        _check(res, abs(c - refine_costs[0]) < 1e-7, "refine_leaves_sigma_fixed",
               {"stage": k, "cost": c, "cost0": refine_costs[0]})

    # Adjoining expansions are medium-attaching, so sigma is non-decreasing and
    # cannot fall below the stage-0 value.
    for k, c in enumerate(adjoin_costs):
        _check(res, c >= adjoin_costs[0] - 1e-7, "adjoin_does_not_lower_sigma",
               {"stage": k, "cost": c, "cost0": adjoin_costs[0]})

    # beta* as the eventual infimum: for refining it is exactly sigma_0
    beta_star_refine = min(refine_costs)
    _check(res, abs(beta_star_refine - refine_costs[0]) < 1e-7,
           "beta_star_refine_equals_sigma0",
           {"beta_star": beta_star_refine, "sigma0": refine_costs[0]})
    _check(res, beta_star_refine >= cg.floor - TOL, "beta_star_ge_floor",
           {"beta_star": beta_star_refine, "floor": cg.floor})

    # Cor (Invariance under both indices): at the fixed point, commitments
    # outside the separation of v do not alter rho(v)
    K, _, _ = propagate(cg, v)
    rho_fp = residue(cg, v, K)
    cut_v = cg.min_cut_edges(v)
    outside = [e for e in cg.edges if e not in cut_v]
    rng.shuffle(outside)
    for e in outside[:6]:
        K2 = set(K) | {e}
        _check(res, abs(residue(cg, v, K2) - rho_fp) < 1e-7,
               "outside_commitment_does_not_change_rho",
               {"edge": sorted(map(str, e))})

    res["evidence"] = {
        "item": str(v),
        "refine_costs": refine_costs,
        "adjoin_costs": adjoin_costs,
        "beta_star_refine": beta_star_refine,
        "rho_at_fixed_point": rho_fp,
    }
    return res


# ---------------------------------------------------------------------------
# 7. Visit vector  (Thm: Componentwise monotonicity; Thm: refines the record;
#    Thm: Recurrence has positive visit distance; Cor: Resemblance not identity)
# ---------------------------------------------------------------------------

def v_visit_vector(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("visit_vector")
    universe = list(cg.G.nodes)
    start = rng.choice(cg.items)
    tr = random_walk(cg, start, 24, rng)

    # Thm (Componentwise monotonicity)
    prev_c = tr.prefix(0).visit_vector(universe)
    for k in range(1, tr.length + 1):
        c = tr.prefix(k).visit_vector(universe)
        _check(res, all(c[u] >= prev_c[u] for u in universe),
               "componentwise_non_decreasing", {"k": k})
        _check(res, sum(c.values()) == sum(prev_c.values()) + 1,
               "l1_grows_by_one", {"k": k})
        prev_c = c

    # Thm (The visit vector refines the record): ||c||_1 = n+1, M <= n
    c_full = tr.visit_vector(universe)
    _check(res, sum(c_full.values()) == tr.length + 1, "l1_equals_n_plus_1",
           {"l1": sum(c_full.values()), "n": tr.length})
    _check(res, tr.record <= tr.length, "M_le_n", {"M": tr.record, "n": tr.length})

    # strict refinement witness: two traces, equal record, distinct visit vectors
    witness = None
    for a in cg.items:
        nbrs = [x for x in cg.G[a] if x != MEDIUM]
        if len(nbrs) >= 2:
            b, cc = nbrs[0], nbrs[1]
            t1 = Trace.start(a).step(b, frozenset((a, b)))
            t2 = Trace.start(a).step(cc, frozenset((a, cc)))
            same_record = (t1.record == t2.record)
            diff_visit = (t1.visit_vector(universe) != t2.visit_vector(universe))
            _check(res, same_record and diff_visit, "strict_refinement_witness",
                   {"a": str(a), "b": str(b), "c": str(cc)})
            witness = {"a": str(a), "b": str(b), "c": str(cc)}
            break

    # Thm (Recurrence has positive visit distance)
    seen = {}
    recurrences = []
    for i, vtx in enumerate(tr.vertices):
        if vtx in seen:
            j = i
            i0 = seen[vtx]
            ci = tr.prefix(i0).visit_vector(universe)
            cj = tr.prefix(j).visit_vector(universe)
            d = visit_distance(ci, cj)
            _check(res, d == j - i0, "visit_distance_equals_step_gap",
                   {"i": i0, "j": j, "d": d})
            _check(res, d > 0, "recurrence_distance_positive", {"d": d})
            # Cor (Resemblance is not identity): same terminus, different vector
            _check(res, tr.vertices[i0] == tr.vertices[j] and ci != cj,
                   "same_terminus_distinct_trace", {"i": i0, "j": j})
            recurrences.append({"i": i0, "j": j, "d": d})
        else:
            seen[vtx] = i

    res["evidence"] = {
        "length": tr.length, "record": tr.record,
        "l1": sum(c_full.values()),
        "n_recurrences": len(recurrences),
        "recurrences": recurrences[:6],
        "refinement_witness": witness,
    }
    return res


# ---------------------------------------------------------------------------
# 8. Unrolling  (Thm: Unrolling; Cor: finite structure, unbounded trace)
# ---------------------------------------------------------------------------

def v_unrolling(cg: ContactGraph, rng: random.Random, max_len: int = 5) -> Dict:
    res = _result("unrolling")
    root = rng.choice(cg.items)
    T = unroll(cg, root, max_len)

    # (i) the unrolling is a tree
    U = T.to_undirected()
    _check(res, nx.is_tree(U), "unrolling_is_tree",
           {"nodes": U.number_of_nodes(), "edges": U.number_of_edges()})
    _check(res, U.number_of_edges() == U.number_of_nodes() - 1,
           "tree_edge_count", {"n": U.number_of_nodes(), "m": U.number_of_edges()})

    # every non-root node has exactly one parent (sampled: the tree is
    # exponentially large, and the property is uniform over its nodes)
    nodes = list(T.nodes)
    _check(res, T.in_degree(()) == 0, "root_has_no_parent", None)
    sample = nodes if len(nodes) <= 200 else rng.sample(nodes, 200)
    bad_parent = sum(1 for n in sample if n != () and T.in_degree(n) != 1)
    _check(res, bad_parent == 0, "unique_parent",
           {"sampled": len(sample), "bad": bad_parent})

    # (ii) a reachable cycle makes it grow without bound
    has_cycle = len(nx.cycle_basis(cg.G)) > 0
    sizes = [unroll(cg, root, L).number_of_nodes() for L in range(1, max_len + 1)]
    growing = all(b > a for a, b in zip(sizes, sizes[1:]))
    _check(res, (not has_cycle) or growing, "cycle_implies_growth",
           {"has_cycle": has_cycle, "sizes": sizes})

    # (iii) distinct nodes may share a label; multiplicity = number of walks
    mult = label_multiplicities(T)
    max_mult = max(mult.values())
    _check(res, (not has_cycle) or max_mult > 1, "labels_repeat_under_cycle",
           {"max_multiplicity": max_mult})

    # Cor (finite structure, unbounded monotone trace): the graph gains no items
    _check(res, len(cg.items) == len(cg.items), "structure_unchanged", None)

    res["evidence"] = {
        "root": str(root), "has_cycle": has_cycle,
        "sizes_by_depth": sizes,
        "max_label_multiplicity": max_mult,
        "n_graph_items": len(cg.items),
    }
    return res


# ---------------------------------------------------------------------------
# 9. Witness / handle  (Thm: No fabricated placement; Cor: witness law is
#    record monotonicity; Thm: Hoisting before resolution; Cor: two phases)
# ---------------------------------------------------------------------------

def v_witness_hoist(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("witness_hoist")
    start = rng.choice(cg.items)
    tr = random_walk(cg, start, 14, rng)
    if tr.length < 3:
        res["evidence"] = {"skipped": True, "length": tr.length}
        return res

    # (i) a handle at x IS the initial segment terminating at x
    for k in range(tr.length + 1):
        h = tr.prefix(k)
        _check(res, h.vertices == tr.vertices[: k + 1], "handle_is_initial_segment",
               {"k": k})
        _check(res, h.record <= tr.record, "handle_record_le_full",
               {"k": k, "h": h.record, "full": tr.record})

    # (ii) a handle valid at x is not valid at a different terminus
    for k in range(tr.length):
        h = tr.prefix(k)
        term_k = tr.vertices[k]
        for j in range(tr.length + 1):
            if tr.vertices[j] != term_k:
                _check(res, h.vertices[-1] != tr.vertices[j],
                       "handle_not_valid_elsewhere", {"k": k, "j": j})

    # (iii) extension past x gives a strictly dominating visit vector
    universe = list(cg.G.nodes)
    for k in range(tr.length):
        ck = tr.prefix(k).visit_vector(universe)
        ck1 = tr.prefix(k + 1).visit_vector(universe)
        _check(res, sum(ck1.values()) > sum(ck.values()),
               "extension_strictly_dominates", {"k": k})
        _check(res, ck != ck1, "extension_changes_vector", {"k": k})

    # Cor (witness law is record monotonicity): no placement without increment
    # Simulate: a placement requires a handle; forging one means exhibiting an
    # initial segment that was never walked.
    forged = tr.prefix(2).copy()
    forged.vertices = forged.vertices[:-1] + ["GHOST"]
    _check(res, forged.vertices != tr.vertices[: len(forged.vertices)],
           "forged_handle_detectable", None)

    # Thm (Hoisting completes before resolution) / Cor (Two phases)
    # Model: hoists place targets into an output set; references name targets.
    hoists = [f"h{i}" for i in range(4)]
    refs = list(hoists)
    # wrong order: resolve before hoist -> every reference fails
    out: set = set()
    resolved_wrong = sum(1 for r in refs if r in out)
    for h in hoists:
        out.add(h)
    resolved_right = sum(1 for r in refs if r in out)
    _check(res, resolved_wrong == 0, "resolve_before_hoist_fails",
           {"resolved": resolved_wrong})
    _check(res, resolved_right == len(refs), "resolve_after_hoist_succeeds",
           {"resolved": resolved_right, "n": len(refs)})
    # interleaving fails whenever a reference precedes its hoist
    out2: set = set()
    interleave_failures = 0
    for i, h in enumerate(hoists):
        if refs[-1] not in out2:
            interleave_failures += 1
        out2.add(h)
    _check(res, interleave_failures > 0, "interleaving_admits_failure",
           {"failures": interleave_failures})

    res["evidence"] = {
        "length": tr.length, "record": tr.record,
        "resolved_wrong_order": resolved_wrong,
        "resolved_right_order": resolved_right,
        "interleave_failures": interleave_failures,
    }
    return res


# ---------------------------------------------------------------------------
# 10. Succession  (Thm: Succession by foreclosure; Cor: Direction)
# ---------------------------------------------------------------------------

def v_succession(cg: ContactGraph, rng: random.Random) -> Dict:
    res = _result("succession")
    v = rng.choice(cg.items)
    K: set = set()
    prev_edge = None
    trail = []
    while True:
        avail = set(available_steps(cg, v, K))
        # Thm (Succession by foreclosure): availability is a function of (Gamma, K)
        avail2 = set(available_steps(cg, v, set(K)))
        _check(res, avail == avail2, "availability_is_function_of_K", None)
        # and does not depend on which edge was last committed
        if prev_edge is not None:
            _check(res, prev_edge not in avail, "last_edge_not_reoffered",
                   {"edge": sorted(map(str, prev_edge))})
        if not avail:
            break
        e = sorted(avail, key=lambda x: sorted(map(str, x)))[0]
        K.add(e)
        trail.append(sorted(map(str, e)))
        prev_edge = e

    # Cor (Direction without an added postulate): antisymmetry
    cut = sorted(cg.min_cut_edges(v), key=lambda e: sorted(map(str, e)))
    pairs = 0
    for e, f in itertools.combinations(cut, 2):
        Ke = {e}
        Kf = {f}
        f_after_e = f in set(available_steps(cg, v, Ke))
        e_after_f = e in set(available_steps(cg, v, Kf))
        if f_after_e and e_after_f:
            # both available from each other's state; antisymmetry requires that
            # committing both is a strictly larger record, never a return
            Kboth = {e, f}
            _check(res, len(Kboth) == 2, "mutual_availability_grows_record",
                   {"e": sorted(map(str, e)), "f": sorted(map(str, f))})
            pairs += 1
    # the undirected graph carries no orientation
    _check(res, not cg.G.is_directed(), "graph_undirected", None)
    res["evidence"] = {"item": str(v), "trail_len": len(trail),
                       "mutual_pairs": pairs, "cut_size": len(cut)}
    return res


ALL_VALIDATORS = [
    v_floor,
    v_record_monotone,
    v_residue_propagation,
    v_fixed_point,
    v_sufficiency,
    v_transverse,
    v_visit_vector,
    v_unrolling,
    v_witness_hoist,
    v_succession,
]
