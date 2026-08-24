"""
figure_data.py — derive the numbers the three panels plot.

Runs its own dedicated experiments (deterministic, seeded) rather than reading
the sweep report, so that each panel plots a quantity the corresponding
theorem is about, at a resolution chosen for the figure. Writes figure_data.json.
"""

from __future__ import annotations

import json
import math
import random
from typing import Dict, List

import networkx as nx

from trace import (
    MEDIUM,
    ContactGraph,
    Trace,
    available_steps,
    cycle_family,
    intrinsic_floor,
    is_robust,
    label_multiplicities,
    path_family,
    propagate,
    random_contact_graph,
    random_walk,
    residue,
    support_graph,
    unroll,
    visit_distance,
)

SEED = 42


# ---------------------------------------------------------------------------
# PANEL 1 — the floor and residue propagation
# ---------------------------------------------------------------------------

def panel1_data(n_graphs: int = 400) -> Dict:
    rng = random.Random(SEED)
    scatter = []          # (n_items, sigma, cut_size)
    sigmas = []
    histories = []        # residue descent curves
    steps_vs_bound = []

    for _ in range(n_graphs):
        n = rng.randint(4, 11)
        floor = rng.choice([0.5, 1.0, 1.5])
        cg = random_contact_graph(n, rng, floor=floor,
                                  contact_prob=rng.choice([0.25, 0.4, 0.55]),
                                  wmax=floor + 4.0)
        v = rng.choice(cg.items)
        s = cg.sigma(v)
        cut = cg.min_cut_edges(v)
        scatter.append({"n_items": n, "sigma": s, "cut_size": len(cut),
                        "floor": floor})
        sigmas.append({"sigma": s, "floor": floor})

        K, hist, steps = propagate(cg, v)
        # normalise the descent to [0,1] in both axes for overlay
        if len(hist) > 1 and hist[0] > 0:
            histories.append({
                "floor": floor,
                "t": [i / (len(hist) - 1) for i in range(len(hist))],
                "rho": [h / hist[0] for h in hist],
                "steps": steps,
            })
        steps_vs_bound.append({
            "steps": steps,
            "bound": math.ceil(s / floor),
            "sigma": s, "floor": floor,
        })

    # survival curve of sigma/floor  (sigma >= floor always => ratio >= 1)
    ratios = sorted(x["sigma"] / x["floor"] for x in sigmas)
    thresholds = [i * 0.25 for i in range(0, 41)]
    survival = [
        {"t": t, "frac": sum(1 for r in ratios if r >= t) / len(ratios)}
        for t in thresholds
    ]

    return {
        "scatter": scatter,
        "survival": survival,
        "histories": histories[:60],
        "steps_vs_bound": steps_vs_bound,
        "n_graphs": n_graphs,
    }


# ---------------------------------------------------------------------------
# PANEL 2 — sufficiency and the transverse/longitudinal asymmetry
# ---------------------------------------------------------------------------

def panel2_data(n_graphs: int = 300, n_stages: int = 8) -> Dict:
    rng = random.Random(SEED + 1)

    # (A) exhaustive robustness census over the graph atlas, k = 1..6
    census = []
    for k in range(1, 7):
        cands = [H for H in nx.graph_atlas_g() if H.number_of_nodes() == k]
        rob = [H for H in cands if is_robust(H)]
        census.append({"k": k, "n_graphs": len(cands), "n_robust": len(rob),
                       "frac": (len(rob) / len(cands)) if cands else 0.0})

    # (B) named families: P_k vs C_k robustness
    families = []
    for k in range(1, 7):
        row = {"k": k, "path": bool(is_robust(path_family(k)))}
        row["cycle"] = bool(is_robust(cycle_family(k))) if k >= 3 else None
        families.append(row)

    # (C) deepening vs widening: stagewise sigma along both expansion kinds
    refine_curves, adjoin_curves = [], []
    for _ in range(n_graphs):
        n = rng.randint(4, 9)
        floor = rng.choice([0.5, 1.0])
        cg = random_contact_graph(n, rng, floor=floor, contact_prob=0.4,
                                  wmax=floor + 4.0)
        v = rng.choice(cg.items)
        r = intrinsic_floor(cg, v, rng, n_stages, kind="refine")
        a = intrinsic_floor(cg, v, rng, n_stages, kind="adjoin")
        if r[0] > 0:
            refine_curves.append([x / r[0] for x in r])
        if a[0] > 0:
            adjoin_curves.append([x / a[0] for x in a])

    def mean_curve(curves: List[List[float]]) -> List[float]:
        if not curves:
            return []
        L = min(len(c) for c in curves)
        return [sum(c[i] for c in curves) / len(curves) for i in range(L)]

    # (D) realised support-family sizes and their robustness
    sizes = []
    for _ in range(n_graphs):
        n = rng.randint(5, 11)
        cg = random_contact_graph(n, rng, floor=1.0, contact_prob=0.5, wmax=5.0)
        for v in cg.items:
            F = sorted(cg.min_cut_edges(v), key=lambda e: sorted(map(str, e)))
            H = support_graph(cg, F)
            sizes.append({"size": len(F), "robust": bool(is_robust(H))})

    return {
        "census": census,
        "families": families,
        "refine_curves": refine_curves[:80],
        "adjoin_curves": adjoin_curves[:80],
        "refine_mean": mean_curve(refine_curves),
        "adjoin_mean": mean_curve(adjoin_curves),
        "support_sizes": sizes,
        "n_stages": n_stages,
    }


# ---------------------------------------------------------------------------
# PANEL 3 — the trace: visit vector, recurrence, unrolling
# ---------------------------------------------------------------------------

def panel3_data(n_walks: int = 300, walk_len: int = 30) -> Dict:
    rng = random.Random(SEED + 2)

    record_vs_length = []     # M vs n, showing M <= n
    recurrence_dists = []     # visit distances at recurrences
    l1_curves = []            # ||c||_1 growth (exactly n+1)
    per_item_growth = []      # 3D: (step, item index, visit count)

    for w in range(n_walks):
        n = rng.randint(5, 10)
        cg = random_contact_graph(n, rng, floor=1.0, contact_prob=0.45, wmax=5.0)
        start = rng.choice(cg.items)
        # vary the walk length so that M vs n is a scatter, not one column
        this_len = rng.randint(3, walk_len)
        tr = random_walk(cg, start, this_len, rng)
        universe = list(cg.G.nodes)

        record_vs_length.append({"n": tr.length, "M": tr.record,
                                 "simple": bool(tr.simple)})
        l1_curves.append([tr.prefix(k).visit_norm() for k in range(tr.length + 1)])

        seen = {}
        for i, vtx in enumerate(tr.vertices):
            if vtx in seen:
                i0 = seen[vtx]
                ci = tr.prefix(i0).visit_vector(universe)
                cj = tr.prefix(i).visit_vector(universe)
                recurrence_dists.append({"gap": i - i0,
                                         "d": visit_distance(ci, cj)})
            else:
                seen[vtx] = i

        if w < 12:   # a handful of walks for the 3D surface
            items = sorted(cg.items, key=str)
            idx = {u: j for j, u in enumerate(items)}
            for k in range(0, tr.length + 1, 2):
                c = tr.prefix(k).visit_vector(universe)
                for u in items:
                    per_item_growth.append({"walk": w, "step": k,
                                            "item": idx[u], "count": c[u]})

    # Unrolling growth by depth, as a function of how much cycle structure the
    # graph carries. Note a contact graph ALWAYS has cycles once it has two
    # items, since the medium is adjacent to every item; so the comparison is
    # made against the cycle rank (first Betti number) m - n + 1, which counts
    # independent cycles, rather than against an acyclic case that cannot occur.
    unroll_rows = []
    for trial in range(30):
        n = rng.randint(3, 7)
        cp = rng.choice([0.0, 0.15, 0.35, 0.6])
        cg = random_contact_graph(n, rng, floor=1.0, contact_prob=cp, wmax=5.0)
        root = rng.choice(cg.items)
        G = cg.G
        cycle_rank = G.number_of_edges() - G.number_of_nodes() + 1
        sizes = [unroll(cg, root, L).number_of_nodes() for L in range(1, 6)]
        T = unroll(cg, root, 4)
        mult = label_multiplicities(T)
        # growth ratio between successive depths
        ratios = [b / a for a, b in zip(sizes, sizes[1:]) if a > 0]
        unroll_rows.append({
            "trial": trial,
            "cycle_rank": int(cycle_rank),
            "contact_prob": cp,
            "sizes": sizes,
            "n_items": len(cg.items),
            "n_graph_nodes": G.number_of_nodes(),
            "max_multiplicity": max(mult.values()),
            "mean_growth_ratio": (sum(ratios) / len(ratios)) if ratios else 0.0,
        })

    return {
        "record_vs_length": record_vs_length,
        "recurrence_dists": recurrence_dists,
        "l1_curves": l1_curves[:60],
        "per_item_growth": per_item_growth,
        "unroll_rows": unroll_rows,
        "walk_len": walk_len,
    }


def main() -> None:
    data = {
        "meta": {"seed": SEED,
                 "paper": "The Trace Calculus"},
        "panel1": panel1_data(),
        "panel2": panel2_data(),
        "panel3": panel3_data(),
    }
    with open("figure_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("wrote figure_data.json")
    for k in ("panel1", "panel2", "panel3"):
        print(f"  {k}: {list(data[k].keys())}")


if __name__ == "__main__":
    main()
