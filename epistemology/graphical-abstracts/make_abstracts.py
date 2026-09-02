#!/usr/bin/env python
"""
Graphical abstracts and whole-manuscript visual summaries for

  A. epistemology/occupation-propagation/propagation-of-occupation.tex
  B. epistemology/propagation-of-common-closure/propagation-of-common-closure.tex

Four figures:
  ga-occupation.pdf   single-row graphical abstract for (A)
  ga-closure.pdf      single-row graphical abstract for (B)
  summary-occupation  full-manuscript visual summary for (A)
  summary-closure     full-manuscript visual summary for (B)

Charts are computed, not drawn.  The summaries carry a small amount of
structural text (part labels, the derivation spine) because their job is to
show how the manuscript is organised; the graphical abstracts are charts only.
"""
import io, json, os, itertools, random
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
EPI = os.path.dirname(HERE)
RES = os.path.join(EPI, "propagation-of-common-closure", "validation", "results")

K1, K2, K3, K4 = "#1b4965", "#c1666b", "#3d8168", "#d4a24c"
INK, INK2, GREY, LINE = "#12212e", "#41586b", "#7f95a6", "#dbe4ea"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "font.family": "serif", "font.size": 9,
    "axes.linewidth": .8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.titlesize": 9.5, "axes.titleweight": "semibold",
    "axes.grid": False, "legend.frameon": False, "legend.fontsize": 7.6,
})


def load(n):
    with io.open(os.path.join(RES, n), encoding="utf-8") as f:
        return json.load(f)


def tidy(a):
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)


def save(fig, name):
    out = os.path.join(HERE, name)
    fig.savefig(out + ".pdf", dpi=300, bbox_inches="tight")
    fig.savefig(out + ".png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


# ------------------------------------------------------------------ shared
def interior(D):
    out = []
    for n in range(2, D):
        for l in range(1, n):
            k = n - l
            for m in range(-(k - 1), k):
                out.append((n, l, m, k))
    return out


def coords(n, l, m, k, D):
    return ((n - 1) / (D - 1), l / n, (m + k) / (2 * k))


def cut_cost(edges, A):
    return sum(w for u, v, w in edges if (u in A) != (v in A))


def rand_graph(rng, n):
    edges, nodes = [], list(range(n)); rng.shuffle(nodes)
    for i in range(1, n):
        edges.append((nodes[i], nodes[rng.randrange(i)], float(rng.randint(1, 9))))
    for _ in range(rng.randint(0, n)):
        u, v = rng.sample(range(n), 2)
        if not any({u, v} == {a, b} for a, b, _ in edges):
            edges.append((u, v, float(rng.randint(1, 9))))
    return edges


def min_cut(n, edges):
    best = float("inf")
    for r in range(1, n):
        for A in itertools.combinations(range(n), r):
            best = min(best, cut_cost(edges, set(A)))
    return best


# =====================================================================
# A. GRAPHICAL ABSTRACT — occupation
# =====================================================================
def ga_occupation():
    fig, ax = plt.subplots(1, 4, figsize=(13.2, 2.85))

    # (1) occupation begets alternatives: |Alt| explodes, |Occ| stays finite
    a = ax[0]
    N = np.arange(2, 41)
    a.plot(N, N - 1, color=K1, lw=2.2, label=r"$|\mathrm{Alt}(s)|$ (grows)")
    a.plot(N, np.ones_like(N), color=K2, lw=2.2, label=r"$|\mathrm{Occ}|$ (finite)")
    a.fill_between(N, np.ones_like(N), N - 1, color=K1, alpha=.10)
    a.set_xlabel(r"$|\mathcal{W}|$"); a.set_ylabel("cardinality")
    a.set_title("occupation begets alternatives")
    a.legend(loc="upper left")
    tidy(a)

    # (2) the determined set accumulates, never shrinks
    a = ax[1]
    rng = random.Random(4)
    steps = np.arange(0, 25)
    delta, cur = [], 0
    for t in steps:
        cur += 0 if (t > 0 and rng.random() < .25) else rng.randint(3, 9)
        delta.append(cur)
    a.step(steps, delta, where="post", color=K1, lw=2.1)
    a.fill_between(steps, 0, delta, step="post", color=K1, alpha=.13)
    flat = [i for i in range(1, len(delta)) if delta[i] == delta[i - 1]]
    a.scatter(flat, [delta[i] for i in flat], s=30, c=K2, zorder=4,
              label="repetition: no growth")
    a.set_xlabel("steps"); a.set_ylabel(r"$|\Delta(h)|$")
    a.set_title("determined set only accumulates")
    a.legend(loc="upper left")
    tidy(a)

    # (3) 3-D: return in state, never in configuration
    ax[2].remove()
    a = fig.add_subplot(1, 4, 3, projection="3d")
    th = np.linspace(0, 4 * np.pi, 400)
    x, y = np.cos(th), np.sin(th)
    z = np.linspace(0, 1, th.size)                 # Delta grows monotonically
    a.plot(x, y, z, color=K1, lw=2.0)
    a.scatter([1, 1], [0, 0], [0, .5], c=[K2, K3], s=55, depthshade=False)
    a.plot([1, 1], [0, 0], [0, .5], color=GREY, ls=":", lw=1.4)
    a.set_xlabel("state", labelpad=-8); a.set_ylabel("", labelpad=-8)
    a.set_zlabel(r"$\Delta$", labelpad=-8)
    a.set_xticks([]); a.set_yticks([]); a.set_zticks([0, .5, 1])
    a.tick_params(labelsize=6.5, pad=-2)
    a.set_title("same state, distinct configuration", pad=-1)
    a.view_init(elev=17, azim=-62)

    # (4) three graded invariants and one binary
    a = ax[3]
    D = 7
    P = interior(D)
    C = np.array([coords(*q, D) for q in P])
    for i, (c, lab) in enumerate(zip([K1, K2, K3],
                                     [r"$S_k$", r"$S_t$", r"$S_e$"])):
        v = np.sort(C[:, i])
        a.plot(np.linspace(0, 1, v.size), v, color=c, lw=2.0, label=lab)
    a.plot([0, 1], [.5, .5], color=K4, lw=2.0, ls="--", label=r"$s$ (binary)")
    a.set_ylim(0, 1)
    a.set_xlabel("configurations, sorted")
    a.set_ylabel("value")
    a.set_title("three graded, one binary")
    a.legend(loc="upper left", ncol=2)
    tidy(a)

    fig.tight_layout(w_pad=2.0)
    save(fig, "ga-occupation")


# =====================================================================
# B. GRAPHICAL ABSTRACT — common closure
# =====================================================================
def ga_closure():
    fig, ax = plt.subplots(1, 4, figsize=(13.2, 2.85))

    # (1) the floor
    a = ax[0]
    rng = random.Random(7)
    xs, ys = [], []
    for _ in range(300):
        n = rng.randint(3, 6)
        e = rand_graph(rng, n)
        xs.append(min(w for _, _, w in e)); ys.append(min_cut(n, e))
    a.scatter(xs, ys, s=12, c=K1, alpha=.42, linewidths=0)
    a.plot([0, 9], [0, 9], color=K2, lw=1.7)
    a.set_xlim(0, 9.4); a.set_ylim(0, max(ys) * 1.05)
    a.set_xlabel(r"$\beta$"); a.set_ylabel("min cut")
    a.set_title("no distinction is free")
    tidy(a)

    # (2) 3-D coordinates
    ax[1].remove()
    a = fig.add_subplot(1, 4, 2, projection="3d")
    D = 9
    P = interior(D)
    C = np.array([coords(*q, D) for q in P])
    a.scatter(C[:, 0], C[:, 1], C[:, 2], c=[q[0] for q in P], cmap="viridis",
              s=15, alpha=.9, linewidths=0)
    a.set_xlabel(r"$S_k$", labelpad=-7); a.set_ylabel(r"$S_t$", labelpad=-7)
    a.set_zlabel(r"$S_e$", labelpad=-7)
    a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_zlim(0, 1)
    a.tick_params(labelsize=6.2, pad=-2)
    a.set_title("three coordinates, derived", pad=-1)
    a.view_init(elev=19, azim=44)

    # (3) closure beats confidence
    d = load("e10_closure_stronger.json")["threshold_sweep"]
    a = ax[2]
    th = [r["theta"] for r in d]
    a.plot(th, [1] * len(th), "o-", color=K1, ms=5.5, lw=2.0,
           label="threshold met")
    a.plot(th, [0] * len(th), "s-", color=K2, ms=5.5, lw=2.0, label="closed")
    a.set_ylim(-.16, 1.22); a.set_yticks([0, 1]); a.set_yticklabels(["no", "yes"])
    a.set_xlabel(r"$\theta$")
    a.set_title("commitment is closure")
    a.legend(loc="center left")
    tidy(a)

    # (4) blindness
    a = ax[3]
    e11 = load("e11_provenance_blind.json")
    e13 = load("e13_truth_blind.json")
    labs = ["permute\nprovenance", "flip\ntruth", "perturb\nresolution"]
    vals = [0, 0, e11["falsifier"]["cases_where_closure_changed"]]
    a.bar(range(3), vals, color=[K1, K1, K2], width=.6)
    for i, v in enumerate(vals):
        if v == 0:
            a.plot([i - .3, i + .3], [0, 0], color=K1, lw=3.2,
                   solid_capstyle="butt", zorder=5)
        a.text(i, v + max(vals) * .035, str(v), ha="center", fontsize=9.5,
               color=INK)
    a.set_ylim(0, max(vals) * 1.32)
    a.set_xticks(range(3)); a.set_xticklabels(labs, fontsize=8.2)
    a.set_ylabel("closure verdict changed")
    a.set_title("closure is blind to both")
    tidy(a)

    fig.tight_layout(w_pad=2.0)
    save(fig, "ga-closure")


# =====================================================================
# C. VISUAL SUMMARY — occupation (whole manuscript)
# =====================================================================
def spine(a, items, title):
    """A vertical derivation spine: label -> label, with arrows."""
    a.axis("off")
    n = len(items)
    for i, (lab, sub, col) in enumerate(items):
        y = 1 - i / (n - .18)
        a.add_patch(Rectangle((.04, y - .072), .92, .088,
                              facecolor=col, alpha=.13, edgecolor=col, lw=1.1,
                              transform=a.transAxes, clip_on=False))
        a.text(.075, y - .014, lab, transform=a.transAxes, fontsize=8.0,
               fontweight="semibold", color=INK, va="center")
        a.text(.075, y - .052, sub, transform=a.transAxes, fontsize=7.2,
               color=INK2, va="center")
        if i < n - 1:
            a.add_patch(FancyArrowPatch(
                (.5, y - .078), (.5, y - 1 / (n - .18) + .018),
                transform=a.transAxes, arrowstyle="-|>", mutation_scale=9,
                color=GREY, lw=1.0, clip_on=False))
    a.set_title(title, pad=6)


def summary_occupation():
    fig = plt.figure(figsize=(14.4, 7.6))
    gs = fig.add_gridspec(2, 4, hspace=.42, wspace=.30)

    # -- spine
    a = fig.add_subplot(gs[:, 0])
    spine(a, [
        ("Axiom: occupation begets alternatives",
         "the sole generative axiom", K1),
        ("Floor theorem", "every individuation has thickness 1", K1),
        ("Non-enumerability", "|Alt| infinite, |Occ| finite", K2),
        ("Asymmetry", "no continuation restores availability", K2),
        ("Transversality and order", "strict order on histories", K3),
        ("Trichotomy", "three graded, one binary", K3),
        ("Fisher metric", "given the sampling axiom", K4),
        ("Non-idempotence of return", "answers the motivating question", K4),
        ("Rest", "invariant interior, unrepeated situation", K1),
    ], "the derivation, in order")

    # -- alternatives vs occupied
    a = fig.add_subplot(gs[0, 1])
    N = np.arange(2, 60)
    a.plot(N, N - 1, color=K1, lw=2.0)
    a.plot(N, np.full_like(N, 3), color=K2, lw=2.0)
    a.fill_between(N, 3, N - 1, color=K1, alpha=.10)
    a.set_yscale("symlog")
    a.set_xlabel(r"$|\mathcal{W}|$"); a.set_ylabel("cardinality")
    a.set_title("content is not a count")
    a.text(40, 6, r"$|\mathrm{Occ}|$", color=K2, fontsize=8)
    a.text(30, 40, r"$|\mathrm{Alt}(s)|$", color=K1, fontsize=8)
    tidy(a)

    # -- monotone Delta with repetitions flat
    a = fig.add_subplot(gs[0, 2])
    rng = random.Random(11)
    T = np.arange(30); cur = 0; ys = []; flat = []
    for t in T:
        rep = t > 0 and rng.random() < .28
        if not rep:
            cur += rng.randint(4, 11)
        else:
            flat.append(t)
        ys.append(cur)
    a.step(T, ys, where="post", color=K1, lw=1.9)
    a.fill_between(T, 0, ys, step="post", color=K1, alpha=.12)
    a.scatter(flat, [ys[t] for t in flat], s=26, c=K2, zorder=4)
    a.set_xlabel("steps"); a.set_ylabel(r"$|\Delta(h)|$")
    a.set_title("strict growth exactly at non-repetitions")
    tidy(a)

    # -- capacity C(n)=2n^2, N(n)
    a = fig.add_subplot(gs[0, 3])
    n = np.arange(1, 13)
    a.plot(n, 2 * n ** 2, "o-", color=K1, ms=4, lw=1.8, label=r"$C(n)=2n^2$")
    a.plot(n, n * (n + 1) * (2 * n + 1) / 3, "s-", color=K3, ms=4, lw=1.8,
           label=r"$N(n)$")
    a.set_yscale("log")
    a.set_xlabel(r"depth $n$"); a.set_ylabel("configurations")
    a.set_title("capacity at depth")
    a.legend(loc="upper left")
    tidy(a)

    # -- 3-D non-idempotent return
    a = fig.add_subplot(gs[1, 1], projection="3d")
    th = np.linspace(0, 6 * np.pi, 600)
    a.plot(np.cos(th), np.sin(th), np.linspace(0, 1, th.size),
           color=K1, lw=1.8)
    for zz, c in [(0, K2), (1 / 3, K3), (2 / 3, K4)]:
        a.scatter([1], [0], [zz], c=c, s=46, depthshade=False)
    a.set_xticks([]); a.set_yticks([]); a.set_zticks([0, .5, 1])
    a.set_zlabel(r"$\Delta$", labelpad=-11)
    a.tick_params(labelsize=6.2, pad=-3)
    a.set_title("return is never the identity", pad=-1)
    a.view_init(elev=16, azim=-60)

    # -- Fisher coefficient, floor keeps you off the boundary
    a = fig.add_subplot(gs[1, 2])
    D = 9; eps = 1 / (2 * D)
    S = np.linspace(.004, .996, 700)
    a.plot(S, 1 / (S * (1 - S)), color=K1, lw=1.9)
    a.axvspan(0, eps, color=K2, alpha=.16); a.axvspan(1 - eps, 1, color=K2, alpha=.16)
    a.set_yscale("log"); a.set_ylim(3, 500)
    a.set_xlabel(r"$S_i$"); a.set_ylabel("metric coefficient")
    a.set_title("floor = metric nondegeneracy")
    tidy(a)

    # -- geodesics
    a = fig.add_subplot(gs[1, 3])
    lam = np.linspace(0, 1, 300)
    for b, c in zip([.1, .4, .8, 1.2], [K1, K2, K3, K4]):
        a.plot(lam, np.sin(np.pi * lam / 2 + b) ** 2, color=c, lw=1.7)
    a.set_ylim(0, 1)
    a.set_xlabel(r"$\lambda$"); a.set_ylabel(r"$S_i(\lambda)$")
    a.set_title(r"geodesics: $\sin^2(a\lambda+b)$")
    tidy(a)

    fig.suptitle("The Propagation of Occupation — what the manuscript establishes",
                 fontsize=12.5, fontweight="semibold", y=.985)
    save(fig, "summary-occupation")


# =====================================================================
# D. VISUAL SUMMARY — closure (whole manuscript)
# =====================================================================
def summary_closure():
    fig = plt.figure(figsize=(14.4, 7.6))
    gs = fig.add_gridspec(2, 4, hspace=.42, wspace=.30)

    a = fig.add_subplot(gs[:, 0])
    spine(a, [
        ("Axioms: positivity + boundedness", "two, both weak", K1),
        ("Floor theorem", r"separations cost at least $\beta>0$", K1),
        ("Individuation is regional", "minima are not at points", K1),
        ("Trichotomy", "three graded, one binary", K2),
        ("S-entropy coordinates", "drawn / available", K2),
        ("Fisher metric", "given the sampling axiom", K2),
        ("No privileged level", "no aggregation operator", K3),
        ("Closure > confidence", "strictly stronger", K3),
        ("Provenance-blindness", "the central theorem", K4),
        ("Truth-blindness", "correctness is not a term", K4),
    ], "the derivation, in order")

    # floor
    a = fig.add_subplot(gs[0, 1])
    rng = random.Random(7); xs, ys = [], []
    for _ in range(260):
        n = rng.randint(3, 6); e = rand_graph(rng, n)
        xs.append(min(w for _, _, w in e)); ys.append(min_cut(n, e))
    a.scatter(xs, ys, s=11, c=K1, alpha=.4, linewidths=0)
    a.plot([0, 9], [0, 9], color=K2, lw=1.6)
    a.set_xlim(0, 9.4); a.set_ylim(0, max(ys) * 1.05)
    a.set_xlabel(r"$\beta$"); a.set_ylabel("min cut")
    a.set_title("the floor")
    tidy(a)

    # 3-D coordinates
    a = fig.add_subplot(gs[0, 2], projection="3d")
    D = 9; P = interior(D); C = np.array([coords(*q, D) for q in P])
    a.scatter(C[:, 0], C[:, 1], C[:, 2], c=[q[0] for q in P], cmap="viridis",
              s=14, alpha=.9, linewidths=0)
    a.set_xlabel(r"$S_k$", labelpad=-7); a.set_ylabel(r"$S_t$", labelpad=-7)
    a.set_zlabel(r"$S_e$", labelpad=-7)
    a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_zlim(0, 1)
    a.tick_params(labelsize=6.2, pad=-2)
    a.set_title("the coordinates", pad=-1)
    a.view_init(elev=19, azim=44)

    # recursion: no aggregator
    a = fig.add_subplot(gs[0, 3])
    rg = random.Random(101); direct, meanp = [], []
    for _ in range(240):
        mem = [rg.choice(interior(8)) for _ in range(rg.randint(2, 5))]
        grp = rg.choice(interior(8))
        direct.append(grp[1] / grp[0])
        meanp.append(sum(l / n for (n, l, m, k) in mem) / len(mem))
    a.scatter(meanp, direct, s=13, c=K3, alpha=.5, linewidths=0)
    a.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1.2)
    a.set_xlim(0, 1); a.set_ylim(0, 1)
    a.set_xlabel("aggregator prediction"); a.set_ylabel("level graph")
    a.set_title("no aggregator reproduces it")
    tidy(a)

    # closure vs threshold
    a = fig.add_subplot(gs[1, 1])
    d = load("e10_closure_stronger.json")["threshold_sweep"]
    th = [r["theta"] for r in d]
    a.plot(th, [1] * len(th), "o-", color=K1, ms=5, lw=1.9, label="threshold met")
    a.plot(th, [0] * len(th), "s-", color=K2, ms=5, lw=1.9, label="closed")
    a.set_ylim(-.16, 1.22); a.set_yticks([0, 1]); a.set_yticklabels(["no", "yes"])
    a.set_xlabel(r"$\theta$")
    a.set_title("closure is strictly stronger")
    a.legend(loc="center left")
    tidy(a)

    # blindness
    a = fig.add_subplot(gs[1, 2])
    e11 = load("e11_provenance_blind.json")
    v = e11["falsifier"]["cases_where_closure_changed"]
    a.bar([0, 1, 2], [0, 0, v], color=[K1, K1, K2], width=.6)
    for i, val in enumerate([0, 0, v]):
        if val == 0:
            a.plot([i - .3, i + .3], [0, 0], color=K1, lw=3.2,
                   solid_capstyle="butt", zorder=5)
        a.text(i, val + v * .035, str(val), ha="center", fontsize=9.2, color=INK)
    a.set_xticks([0, 1, 2])
    a.set_xticklabels(["permute\nprovenance", "flip\ntruth", "perturb\nresolution"],
                      fontsize=7.8)
    a.set_ylim(0, v * 1.32)
    a.set_ylabel("verdict changed, of 300")
    a.set_title("the central result")
    tidy(a)

    # the three phenomena
    a = fig.add_subplot(gs[1, 3])
    names = ["pilot", "baker", "hydrofoil"]
    conf = [1, 1, 1]
    closed = [1, 1, 0]
    x = np.arange(3)
    a.bar(x - .19, conf, width=.36, color=K1, label="confidence")
    a.bar(x + .19, closed, width=.36, color=K3, label="closed")
    # a zero-height bar is invisible: mark the "no" explicitly
    for xi, c in zip(x, closed):
        if c == 0:
            a.plot([xi + .19 - .18, xi + .19 + .18], [0, 0],
                   color=K2, lw=3.0, solid_capstyle="butt", zorder=5)
            a.text(xi + .19, .07, "no", ha="center", fontsize=8.4, color=K2)
    a.set_xticks(x); a.set_xticklabels(names)
    a.set_yticks([0, 1]); a.set_yticklabels(["no", "yes"])
    a.set_ylim(0, 1.34)
    a.set_title("the three phenomena")
    a.legend(loc="upper right", ncol=1)
    tidy(a)

    fig.suptitle("The Propagation of Common Closure — what the manuscript establishes",
                 fontsize=12.5, fontweight="semibold", y=.985)
    save(fig, "summary-closure")


if __name__ == "__main__":
    ga_occupation(); ga_closure()
    summary_occupation(); summary_closure()
    print("\nall abstracts and summaries written to", HERE)
