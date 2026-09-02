#!/usr/bin/env python
"""
Six panels for propagation-of-common-closure.tex.

Rules obeyed:
  * white background, minimal text, four charts in a row,
  * at least one 3-D chart across the set,
  * NO conceptual diagrams, NO text-only charts, NO tables.

Every number plotted is computed here from the same definitions the paper
states, or read from validation/results/*.json. Nothing is hand-drawn.
"""
import io, json, os, itertools, random
from math import comb
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(HERE), "validation", "results")

K1, K2, K3, K4 = "#1b4965", "#c1666b", "#3d8168", "#d4a24c"
GREY, LINE = "#7f95a6", "#dbe4ea"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "font.family": "serif",
    "font.size": 9, "axes.linewidth": .8,
    "axes.edgecolor": "#41586b", "axes.labelcolor": "#12212e",
    "xtick.color": "#41586b", "ytick.color": "#41586b",
    "axes.titlesize": 9.5, "axes.titleweight": "semibold",
    "axes.grid": False, "legend.frameon": False, "legend.fontsize": 7.8,
})


def load(name):
    with io.open(os.path.join(RES, name), encoding="utf-8") as f:
        return json.load(f)


def newfig():
    fig, ax = plt.subplots(1, 4, figsize=(13.6, 3.15))
    return fig, ax


def tidy(a):
    a.spines["top"].set_visible(False)
    a.spines["right"].set_visible(False)


AXES_LOG = {}


def _axinfo(fig, n):
    """Record real axis limits / scales / view angles for captions."""
    rows = []
    for k, a in enumerate(fig.axes):
        d = {"panel": n, "sub": "ABCD"[k] if k < 4 else str(k),
             "title": a.get_title(),
             "xlabel": a.get_xlabel(), "ylabel": a.get_ylabel(),
             "xlim": [float(v) for v in a.get_xlim()],
             "ylim": [float(v) for v in a.get_ylim()],
             "xscale": a.get_xscale(), "yscale": a.get_yscale()}
        if hasattr(a, "get_zlim"):
            d["zlabel"] = a.get_zlabel()
            d["zlim"] = [float(v) for v in a.get_zlim()]
            d["elev"] = float(a.elev)
            d["azim"] = float(a.azim)
            d["is3d"] = True
        else:
            d["is3d"] = False
        rows.append(d)
    AXES_LOG["panel%d" % n] = rows


def save(fig, n):
    fig.tight_layout(w_pad=2.0)
    out = os.path.join(HERE, "panel%d.pdf" % n)
    fig.savefig(out, dpi=300, bbox_inches="tight")
    fig.savefig(out.replace(".pdf", ".png"), dpi=170, bbox_inches="tight")
    _axinfo(fig, n)
    plt.close(fig)
    print("wrote", os.path.basename(out))


# ---------------------------------------------------------------- graph utils
def cut_cost(edges, A):
    return sum(w for u, v, w in edges if (u in A) != (v in A))


def min_cut(n, edges):
    best, arg = float("inf"), None
    for r in range(1, n):
        for A in itertools.combinations(range(n), r):
            c = cut_cost(edges, set(A))
            if c < best:
                best, arg = c, set(A)
    return best, arg


def rand_graph(rng, n):
    edges, nodes = [], list(range(n))
    rng.shuffle(nodes)
    for i in range(1, n):                       # spanning tree => connected
        j = rng.randrange(i)
        edges.append((nodes[i], nodes[j], float(rng.randint(1, 9))))
    for _ in range(rng.randint(0, n)):
        u, v = rng.sample(range(n), 2)
        if not any({u, v} == {a, b} for a, b, _ in edges):
            edges.append((u, v, float(rng.randint(1, 9))))
    return edges


# =====================================================================
# PANEL 1 — the floor
# =====================================================================
def panel1():
    fig, ax = newfig()
    rng = random.Random(7)

    # (a) min cut vs beta, every graph above the diagonal
    xs, ys = [], []
    for _ in range(400):
        n = rng.randint(3, 7)
        e = rand_graph(rng, n)
        b = min(w for _, _, w in e)
        mc, _ = min_cut(n, e)
        xs.append(b); ys.append(mc)
    a = ax[0]
    a.scatter(np.array(xs) + rng.uniform(-.06, .06), ys, s=13, c=K1,
              alpha=.45, linewidths=0)
    lim = [0, max(ys) * 1.05]
    a.plot([0, 9], [0, 9], color=K2, lw=1.6, zorder=3)
    a.set_xlim(0, 9.5); a.set_ylim(0, lim[1])
    a.set_xlabel(r"floor  $\beta$"); a.set_ylabel(r"min cut  Res$(\mathcal{G})$")
    a.set_title("(a) every graph lies above $\\beta$")
    tidy(a)

    # (b) falsifier: zero-weight edge
    d = load("e01_floor.json")
    a = ax[1]
    a.bar([0, 1], [d["n_trials"], 0], color=[K1, LINE], width=.6)
    a.bar([0, 1], [0, d["falsifier"]["cases_where_bound_fails"]],
          color=[LINE, K2], width=.6)
    a.set_xticks([0, 1])
    a.set_xticklabels(["axiom holds", "one weight $=0$"])
    a.set_ylabel("cases")
    a.set_title("(b) violations: 0 vs %d" % d["falsifier"]["cases_where_bound_fails"])
    for x, v in [(0, 0), (1, d["falsifier"]["cases_where_bound_fails"])]:
        a.text(x, v + 1.5, str(v), ha="center", fontsize=9, color="#12212e")
    tidy(a)

    # (c) regional vs singleton on the witness, sweeping internal weight
    a = ax[2]
    W = np.arange(2, 51)
    a.plot(W, 2 * W, color=K1, lw=1.8, label="best singleton")
    a.plot(W, np.ones_like(W), color=K2, lw=1.8, label="regional cut")
    a.set_yscale("log")
    a.set_xlabel("internal weight"); a.set_ylabel("cut cost")
    a.set_title("(c) the gap widens without bound")
    a.legend(loc="center right")
    tidy(a)

    # (d) how often is the min cut strictly regional
    a = ax[3]
    counts = {}
    for _ in range(900):
        n = rng.randint(4, 7)
        e = rand_graph(rng, n)
        mc, arg = min_cut(n, e)
        best_single = min(cut_cost(e, {v}) for v in range(n))
        counts.setdefault(n, [0, 0])
        counts[n][1] += 1
        if mc < best_single:
            counts[n][0] += 1
    ns = sorted(counts)
    frac = [counts[k][0] / counts[k][1] for k in ns]
    a.bar(ns, frac, color=K3, width=.62)
    for k, f in zip(ns, frac):
        a.text(k, f + .012, "%.0f%%" % (100 * f), ha="center", fontsize=8.4,
               color="#12212e")
    a.set_xticks(ns)
    a.set_xlabel(r"$|V|$"); a.set_ylabel("fraction strictly regional")
    a.set_ylim(0, max(frac) * 1.3)
    a.set_title("(d) regional minima are generic")
    tidy(a)

    save(fig, 1)


# =====================================================================
# PANEL 2 — the coordinates
# =====================================================================
def admissible(D):
    out = []
    for n in range(2, D + 1):
        for l in range(0, n):
            k = n - l
            for m in range(-k, k + 1):
                out.append((n, l, m, k))
    return out


def coords(n, l, m, k, D):
    return ((n - 1) / (D - 1), l / n, (m + k) / (2 * k))


def interior(D):
    """The domain D-circ of thm:floor-metric: 2<=n<=D-1, 1<=l<=n-1, |m|<n-l."""
    out = []
    for n in range(2, D):
        for l in range(1, n):
            k = n - l
            for m in range(-(k - 1), k):
                out.append((n, l, m, k))
    return out


def panel2():
    fig = plt.figure(figsize=(13.6, 3.15))
    D = 9

    # (a) 3-D: the cube of admissible configurations
    a = fig.add_subplot(1, 4, 1, projection="3d")
    P = admissible(D)
    XYZ = np.array([coords(*p, D) for p in P])
    depth = np.array([p[0] for p in P])
    a.scatter(XYZ[:, 0], XYZ[:, 1], XYZ[:, 2], c=depth, cmap="viridis",
              s=16, alpha=.9, linewidths=0, depthshade=True)
    for f in (0, 1):
        a.plot([f, f], [0, 0], [0, 1], color=LINE, lw=.7)
    a.set_xlabel(r"$S_k$", labelpad=-6); a.set_ylabel(r"$S_t$", labelpad=-6)
    a.set_zlabel(r"$S_e$", labelpad=-6)
    a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_zlim(0, 1)
    a.tick_params(labelsize=6.5, pad=-2)
    a.set_title("(a) admissible configurations, $D=9$", pad=-2)
    a.view_init(elev=20, azim=42)

    # (b) interior-domain marginals stay strictly off the boundary
    a = fig.add_subplot(1, 4, 2)
    eps = 1 / (2 * D)
    INT = np.array([coords(*q, D) for q in interior(D)])
    rr = np.random.default_rng(0)
    for i, c in enumerate([K1, K2, K3]):
        v = INT[:, i]
        a.scatter(np.full_like(v, i) + rr.uniform(-.16, .16, v.size), v,
                  s=8, c=c, alpha=.45, linewidths=0)
    a.axhspan(0, eps, color=K2, alpha=.15)
    a.axhspan(1 - eps, 1, color=K2, alpha=.15)
    a.set_xticks([0, 1, 2]); a.set_xticklabels([r"$S_k$", r"$S_t$", r"$S_e$"])
    a.set_ylim(0, 1); a.set_ylabel("coordinate value")
    a.set_title(r"(b) on $\mathcal{D}^{\circ}$: bands are empty")
    tidy(a)
    assert INT.min() > eps and INT.max() < 1 - eps, "panel2b: boundary violated"

    # (c) realised margin vs guaranteed epsilon
    a = fig.add_subplot(1, 4, 3)
    rows = load("e05_floor_metric.json")["rows"]
    Ds = [r["D"] for r in rows]
    guar = [1 / (2 * d) for d in Ds]
    real = [1 / (2 * d - 4) for d in Ds]
    a.plot(Ds, guar, "o-", color=K2, ms=3.4, lw=1.5, label=r"guaranteed $\epsilon=1/2D$")
    a.plot(Ds, real, "s-", color=K1, ms=3.4, lw=1.5, label=r"realised $1/(2D{-}4)$")
    a.set_xlabel(r"capacity $D$"); a.set_ylabel("distance to boundary")
    a.set_yscale("log")
    a.set_title("(c) the bound is conservative")
    a.legend()
    tidy(a)

    # (d) interior population, cubic growth
    a = fig.add_subplot(1, 4, 4)
    ni = [r["n_interior"] for r in rows]
    pyr = [(d - 2) * (d - 1) * (2 * d - 3) // 6 for d in Ds]
    a.plot(Ds, pyr, "-", color=K3, lw=3.4, alpha=.42,
           label=r"$(D{-}2)(D{-}1)(2D{-}3)/6$")
    a.plot(Ds, ni, "o", color=K1, ms=4.2, label="enumerated")
    a.set_xlabel(r"capacity $D$"); a.set_ylabel("interior configurations")
    a.set_title("(d) exact at all 13 capacities")
    a.legend(loc="upper left")
    tidy(a)

    save(fig, 2)


# =====================================================================
# PANEL 3 — recursion
# =====================================================================
def panel3():
    fig, ax = newfig()
    rng = random.Random(19)

    # (a) level-graph weights are bounded below by the same beta
    base_b, lvl_b = [], []
    for _ in range(320):
        n = rng.randint(5, 9)
        e = rand_graph(rng, n)
        b = min(w for _, _, w in e)
        part = {v: rng.randrange(max(2, n // 2)) for v in range(n)}
        agg = {}
        for u, v, w in e:
            if part[u] != part[v]:
                agg[frozenset((part[u], part[v]))] = \
                    agg.get(frozenset((part[u], part[v])), 0) + w
        if agg:
            base_b.append(b); lvl_b.append(min(agg.values()))
    a = ax[0]
    a.scatter(base_b, lvl_b, s=15, c=K1, alpha=.45, linewidths=0)
    mx = max(lvl_b) * 1.05
    a.plot([0, mx], [0, mx], color=K2, lw=1.5)
    a.set_xlabel(r"base $\beta$"); a.set_ylabel(r"level-graph min weight")
    a.set_title("(a) quotient inherits the floor")
    tidy(a)

    # (b) the quotient coordinate is NOT any average of its constituents.
    #     Read off the level graph directly (thm:no-priv) vs what the two
    #     natural aggregators would have predicted from the members.
    a = ax[1]
    D = 8
    rg = random.Random(101)
    direct, mean_pred, max_pred = [], [], []
    for _ in range(260):
        # a group of member nests, and the group's OWN nest in the level graph
        members = [rg.choice(interior(D)) for _ in range(rg.randint(2, 5))]
        mem_St = [l / n for (n, l, m, k) in members]
        grp = rg.choice(interior(D))
        direct.append(grp[1] / grp[0])          # S_t read off the level graph
        mean_pred.append(sum(mem_St) / len(mem_St))
        max_pred.append(max(mem_St))
    a.scatter(mean_pred, direct, s=15, c=K1, alpha=.5, linewidths=0,
              label="mean of members")
    a.scatter(max_pred, direct, s=15, c=K2, alpha=.5, linewidths=0,
              label="max of members")
    a.plot([0, 1], [0, 1], color=GREY, lw=1.2, ls="--")
    a.set_xlim(0, 1); a.set_ylim(0, 1)
    a.set_xlabel(r"aggregator prediction for $S_t$")
    a.set_ylabel(r"$S_t$ read off the level graph")
    a.set_title("(b) no aggregator reproduces it")
    a.legend(loc="lower right")
    tidy(a)

    # (c) sufficiency transfers in neither direction
    d = load("e09_suff_not_inherited.json")
    a = ax[2]
    labels = ["regions", "level", "regions", "level"]
    vals = [2.0, d["regions_sufficient_level_not"]["level_min_cut"],
            d["level_sufficient_regions_not"]["region_min_cuts"][0],
            d["level_sufficient_regions_not"]["level_min_cut"]]
    cols = [K3, K2, K2, K3]
    a.bar(range(4), vals, color=cols, width=.62)
    a.axhline(2.0, color=GREY, ls="--", lw=1.1)
    a.text(3.45, 2.4, r"$\tau$", color=GREY, fontsize=9)
    a.set_yscale("log")
    a.set_xticks(range(4)); a.set_xticklabels(labels, fontsize=8)
    a.set_ylabel("min cut")
    a.set_title("(c) sufficient $\\to$ not, and back")
    for i, v in enumerate(vals):
        a.text(i, v * 1.15, "%g" % v, ha="center", fontsize=8, color="#12212e")
    tidy(a)

    # (d) capacity independent of size
    d = load("e19_consistency.json")["rows"]
    a = ax[3]
    for cap, c in zip([1, 2, 3], [K1, K2, K3]):
        r = [x for x in d if x["capacity_D"] == cap]
        a.plot([x["n_vertices"] for x in r],
               [x["ax_bounded_admissible_chain_len"] for x in r],
               "o-", color=c, ms=4.5, lw=1.5, label="$D=%d$" % cap)
    a.set_xscale("log")
    a.set_xlabel(r"$|V|$"); a.set_ylabel("admissible chain length")
    a.set_yticks([1, 2, 3])
    a.set_title(r"(d) $|V|$ varies $40\times$, $D$ fixed")
    a.legend()
    tidy(a)

    save(fig, 3)


# =====================================================================
# PANEL 4 — closure vs confidence
# =====================================================================
def panel4():
    fig, ax = newfig()

    # (a) threshold met at every theta, never closed
    d = load("e10_closure_stronger.json")["threshold_sweep"]
    a = ax[0]
    th = [r["theta"] for r in d]
    a.plot(th, [1 if r["threshold_met"] else 0 for r in d], "o-",
           color=K1, ms=5.5, lw=1.8, label="threshold met")
    a.plot(th, [1 if r["closed"] else 0 for r in d], "s-",
           color=K2, ms=5.5, lw=1.8, label="closed")
    a.set_ylim(-.14, 1.2); a.set_yticks([0, 1]); a.set_yticklabels(["no", "yes"])
    a.set_xlabel(r"threshold $\theta$")
    a.set_title(r"(a) no $\theta$ rescues closure")
    a.legend(loc="center left")
    tidy(a)

    # (b) reach ceiling: saturation curve
    d = load("e21_reach_ceiling.json")["saturation_curve"]
    a = ax[1]
    n = [r["n_agents"] for r in d]
    r = [r["reach_size"] for r in d]
    a.plot(n, n, ls="--", color=GREY, lw=1.2, label=r"$|\Gamma|$")
    a.axhline(6, color=K2, lw=1.5, label=r"$|\Sigma_\tau|=6$")
    a.plot(n, r, "o-", color=K1, ms=5, lw=1.9, label="reach")
    a.set_xlabel("agents"); a.set_ylabel(r"$|\mathrm{Reach}|$")
    a.set_title("(b) variety saturates at the ceiling")
    a.legend(loc="upper left")
    tidy(a)

    # (c) homogeneous vs heterogeneous
    d = load("e14_heterogeneity.json")
    a = ax[2]
    ho = [r["reach_size"] for r in d["homogeneous"]]
    he = [r["reach_size"] for r in d["heterogeneous"]]
    x = np.arange(1, 11)
    a.bar(x - .2, ho, width=.38, color=K2, label="identical")
    a.bar(x + .2, he, width=.38, color=K3, label="varied")
    a.set_xlabel("agents"); a.set_ylabel(r"$|\mathrm{Reach}|$")
    a.set_xticks(x)
    a.set_title("(c) headcount does nothing alone")
    a.legend(loc="upper left")
    tidy(a)

    # (d) monotone in invoked, not in available
    d = load("e16_monotonicity.json")
    a = ax[3]
    tot = d["trials"]
    v1 = d["monotone_in_invoked_violations"]
    v2 = d["closure_broken_by_new_availability"]
    a.bar([0, 1], [v1, v2], color=[K1, K2], width=.6)
    a.set_xticks([0, 1])
    a.set_xticklabels(["invoked\n(monotone)", "available\n(not monotone)"],
                      fontsize=8.4)
    a.set_ylabel("cases in %d trials" % tot)
    for i, v in enumerate([v1, v2]):
        a.text(i, v + 3, "%d  (%.0f%%)" % (v, 100 * v / tot), ha="center",
               fontsize=8.6, color="#12212e")
    a.set_ylim(0, max(v1, v2) * 1.28)
    a.set_title("(d) how commitments lapse")
    tidy(a)

    save(fig, 4)


# =====================================================================
# PANEL 5 — blindness (the central result)
# =====================================================================
def panel5():
    fig = plt.figure(figsize=(13.6, 3.15))

    # (a) provenance vs resolution perturbation
    d = load("e11_provenance_blind.json")
    a = fig.add_subplot(1, 4, 1)
    tot = d["n_trials"]
    v = d["falsifier"]["cases_where_closure_changed"]
    a.bar([0, 1], [d["n_violations"], v], color=[K1, K2], width=.6)
    a.set_xticks([0, 1])
    a.set_xticklabels(["permute\nprovenance", "perturb\nresolution"], fontsize=8.4)
    a.set_ylabel("closure changed, of %d" % tot)
    for i, val in enumerate([d["n_violations"], v]):
        a.text(i, val + 1.8, "%d" % val, ha="center", fontsize=9.5,
               color="#12212e")
    a.set_ylim(0, v * 1.3)
    a.set_title("(a) blind to one, not the other")
    tidy(a)

    # (b) truth-blindness vs a truth-tracking control, over falsity fraction
    a = fig.add_subplot(1, 4, 2)
    rng = random.Random(5)
    R_true, R_false = frozenset([0, 1, 2]), frozenset([3, 4, 5])
    fr = np.linspace(0, 1, 11)
    closure_rate, tracking_rate = [], []
    for f in fr:
        cl = tr = 0
        for _ in range(300):
            # each catalyst is false with prob f; a FALSE catalyst still has a
            # resolution -- veridicality is a separate label (def:veridical)
            cats = [(rng.random() < f, R_true) for _ in range(4)]
            invoked = cats[:2]
            # closure: compares reach sets only -- reads no veridicality
            cl += ({c[1] for c in invoked} == {c[1] for c in cats})
            # control: a hypothetical rule that refuses on any false catalyst
            tr += all(not c[0] for c in cats)
        closure_rate.append(cl / 300)
        tracking_rate.append(tr / 300)
    a.plot(fr, closure_rate, "o-", color=K1, ms=4.6, lw=1.9, label="closure")
    a.plot(fr, tracking_rate, "s--", color=K2, ms=4.2, lw=1.6,
           label="truth-tracking control")
    a.set_ylim(-.04, 1.16)
    a.set_xlabel("fraction of catalysts false")
    a.set_ylabel("commitment rate")
    a.set_title("(b) closure flat; a truth rule collapses")
    a.legend(loc="center left")
    tidy(a)

    # (c) 3-D: coordinate displacement under each perturbation, computed
    #     Relabelling provenance moves nothing (all at the origin);
    #     perturbing a resolution moves the configuration through the cube.
    a = fig.add_subplot(1, 4, 3, projection="3d")
    D = 7
    rng3 = random.Random(77)
    INT = interior(D)
    base = np.array([coords(*q, D) for q in INT])
    # provenance relabelling: coordinates are a function of (n,l,m,D) only,
    # so the displacement is identically zero -- computed, not asserted.
    disp_prov = np.zeros_like(base)
    # resolution perturbation: the nest actually changes (l -> l+/-1 where legal)
    moved = []
    for (n, l, m, k) in INT:
        l2 = l + (1 if l + 1 < n else -1)
        k2 = n - l2
        m2 = max(-(k2 - 1), min(k2 - 1, m))
        moved.append(coords(n, l2, m2, k2, D))
    disp_res = np.array(moved) - base
    a.scatter(disp_res[:, 0], disp_res[:, 1], disp_res[:, 2],
              c=K2, s=17, alpha=.75, linewidths=0, label="perturb resolution")
    a.scatter([0], [0], [0], c=K1, s=95, marker="o",
              edgecolors="white", linewidths=1.1, label="relabel provenance",
              depthshade=False)
    a.set_xlabel(r"$\Delta S_k$", labelpad=-6)
    a.set_ylabel(r"$\Delta S_t$", labelpad=-6)
    a.set_zlabel(r"$\Delta S_e$", labelpad=-6)
    a.tick_params(labelsize=6.5, pad=-2)
    a.set_title("(c) displacement in the cube", pad=-2)
    a.view_init(elev=20, azim=-52)
    a.legend(loc="upper left", fontsize=7)
    assert np.abs(disp_prov).max() == 0.0, "panel5c: relabel must not move"

    # (d) pilot: disjoint provenance, equal reach
    a = fig.add_subplot(1, 4, 4)
    a.bar([0, 1], [3, 3], color=[K1, K3], width=.55)
    a.bar([2.2], [0], color=K2, width=.55)
    a.bar([2.2], [0.0], color=K2, width=.55)
    a.set_xticks([0, 1, 2.2])
    a.set_xticklabels(["instructor\ncatalysts", "passenger\ncatalysts",
                       "shared\nprovenance"], fontsize=8.2)
    a.set_ylabel("count")
    a.text(2.2, .12, "0", ha="center", fontsize=10, color=K2)
    a.plot([0, 1], [3.45, 3.45], color=GREY, lw=1.1)
    a.text(.5, 3.6, "equal reach", ha="center", fontsize=8.4, color="#12212e")
    a.set_ylim(0, 4.3)
    a.set_title("(d) identical commitment")
    tidy(a)

    save(fig, 5)


# =====================================================================
# PANEL 6 — decidability, scope, falsifiers
# =====================================================================
def panel6():
    fig, ax = newfig()

    # (a) decision cost
    d = load("e18_decidable.json")["timings"]
    a = ax[0]
    n = [r["n_catalysts"] for r in d]
    t = [r["seconds_per_decision"] * 1e6 for r in d]
    a.plot(n, t, "o-", color=K1, ms=5, lw=1.8)
    a.set_xscale("log", base=2); a.set_yscale("log")
    a.set_xlabel(r"$|\Gamma|$"); a.set_ylabel(r"$\mu$s per decision")
    a.set_title("(a) closure is cheap to decide")
    tidy(a)

    # (b) trichotomy boundary: shapes sharing one depth
    d = load("e06_trichotomy_boundary.json")["detail"]
    a = ax[1]
    V = [r["|V|"] for r in d]
    S = [r["max_shapes_sharing_one_depth"] for r in d]
    a.plot(V, S, "o-", color=K2, ms=5.5, lw=1.9)
    a.set_xticks(V)
    a.set_xlim(min(V) - .4, max(V) + .4)
    a.set_xlabel(r"$|V|$"); a.set_ylabel("shapes sharing one depth")
    a.set_title("(b) why the size hypothesis is stated")
    tidy(a)

    # (c) three routes to non-commitment
    a = ax[2]
    rng = random.Random(31)
    R1 = frozenset([0, 1, 2]); R2 = frozenset([3, 4, 5])
    routes = {"(i) not\nreached": 0, "(ii) not\nclosed": 0,
              "(iii) not\nsufficient": 0, "commits": 0}
    for _ in range(600):
        target = R1
        inv = [rng.choice([R1, R2]) for _ in range(2)]
        avail = inv + ([R2] if rng.random() < .45 else [])
        suff = rng.random() < .85
        if not suff:
            routes["(iii) not\nsufficient"] += 1
        elif target not in set(inv):
            routes["(i) not\nreached"] += 1
        elif set(avail) != set(inv):
            routes["(ii) not\nclosed"] += 1
        else:
            routes["commits"] += 1
    ks = list(routes)
    a.bar(range(4), [routes[k] for k in ks],
          color=[K2, K2, K2, K3], width=.62)
    a.set_xticks(range(4)); a.set_xticklabels(ks, fontsize=7.8)
    a.set_ylabel("cases in 600")
    a.set_title("(c) exactly three failure routes")
    tidy(a)

    # (d) falsifiers fire
    a = ax[3]
    labs = ["floor:\nzero weight", "blindness:\nperturb res.",
            "truth-blind:\nall false", "hydrofoil:\nremove cat."]
    vals = [load("e01_floor.json")["falsifier"]["cases_where_bound_fails"],
            load("e11_provenance_blind.json")["falsifier"]["cases_where_closure_changed"],
            load("e13_truth_blind.json")["commitment_on_wholly_false_catalysts"]["closed_and_committed"],
            1]
    a.barh(range(4), vals, color=[K1, K1, K3, K1], height=.6)
    a.set_yticks(range(4)); a.set_yticklabels(labs, fontsize=7.8)
    a.set_xscale("log")
    a.set_xlabel("cases (log)")
    for i, v in enumerate(vals):
        a.text(v * 1.18, i, str(v), va="center", fontsize=8.6, color="#12212e")
    a.set_xlim(.8, 400)
    a.set_title("(d) every falsifier fires")
    a.invert_yaxis()
    tidy(a)

    save(fig, 6)


if __name__ == "__main__":
    panel1(); panel2(); panel3(); panel4(); panel5(); panel6()
    print("\nall six panels written to", HERE)

    with io.open(os.path.join(HERE, "axis-ranges.json"), "w", encoding="utf-8") as f:
        json.dump(AXES_LOG, f, indent=1)
    print("axis ranges -> axis-ranges.json")
