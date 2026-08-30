"""
Generate the six validation panels.

Every chart plots computed data. No conceptual diagrams, no text-only axes, no
tables. Each panel is four charts in a row on a white background, with at least
one three-dimensional chart per panel.

Out: ../figures/panel_{1..6}_*.png
"""

from __future__ import annotations

import itertools
import os
import random
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.normpath(os.path.join(HERE, "..", "figures"))
os.makedirs(FIGS, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "font.size": 8.5,
    "axes.labelsize": 9,
    "axes.titlesize": 9.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "lines.linewidth": 1.6,
    "figure.dpi": 150,
})

C = ["#1b4965", "#c1666b", "#3d8168", "#d4a24c", "#6a5d8a", "#8a8f98"]


# ==========================================================================
# shared combinatorics
# ==========================================================================

def individuations(W):
    univ = tuple(sorted(W))
    out = []
    for r in range(1, len(univ)):
        for c in itertools.combinations(univ, r):
            A = frozenset(c)
            if A != W:
                out.append(A)
    return out


def Alt(s, W):
    return {A for A in individuations(W) if s not in A}


def Det(s, sp, W):
    return {A for A in individuations(W) if s not in A and sp not in A}


def Delta(h, W):
    d = set()
    for j in range(len(h) - 1):
        d |= Det(h[j], h[j + 1], W)
    return d


def step_pairs(h):
    return {frozenset({h[j], h[j + 1]}) for j in range(len(h) - 1)}


def finish(fig, name):
    fig.tight_layout(w_pad=1.9)
    path = os.path.join(FIGS, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  wrote", name)


# ==========================================================================
# PANEL 1 -- individuation, thickness, alternative content
# ==========================================================================

def panel1():
    fig = plt.figure(figsize=(17, 3.9))

    # (A) |Alt(s)| exact vs 2^(n-1)-1
    ax = fig.add_subplot(1, 4, 1)
    ns = list(range(2, 13))
    alt = []
    for n in ns:
        W = frozenset(range(n))
        alt.append(len(Alt(0, W)))
    pred = [2 ** (n - 1) - 1 for n in ns]
    ax.semilogy(ns, pred, "-", color=C[0], label=r"$2^{|W|-1}-1$")
    ax.semilogy(ns, alt, "o", color=C[1], ms=5, mfc="white", mew=1.4,
                label="enumerated")
    ax.plot(ns, [n - 1 for n in ns], "--", color=C[5], lw=1.2,
            label=r"injection size $|W|-1$")
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel(r"$|\mathrm{Alt}(s)|$")
    ax.set_title("A  alternative content")
    ax.legend(frameon=False, loc="upper left")

    # (B) number of individuations containing a fixed state (regionality)
    ax = fig.add_subplot(1, 4, 2)
    ns2 = list(range(2, 11))
    cont, tot = [], []
    for n in ns2:
        W = frozenset(range(n))
        inds = individuations(W)
        cont.append(sum(1 for A in inds if 0 in A))
        tot.append(len(inds))
    ax.plot(ns2, tot, "s-", color=C[0], ms=4, label="all individuations")
    ax.plot(ns2, cont, "o-", color=C[2], ms=4, label=r"containing a fixed $s$")
    ax.axhline(1, color=C[1], ls=":", lw=1.4)
    ax.set_yscale("log")
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel("count")
    ax.set_title("B  regionality")
    ax.legend(frameon=False, loc="upper left")

    # (C) 3D: thickness surface over (|A|, |W|)
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    Wn = np.arange(3, 11)
    xs3, ys3, zs3, cols = [], [], [], []
    for w in Wn:
        for a in range(0, int(w) + 1):
            t = 1.0 if (0 < a < w) else 0.0
            xs3.append(a); ys3.append(w); zs3.append(t)
            cols.append(C[2] if t > 0 else C[1])
    ax.bar3d(np.array(xs3) - 0.34, np.array(ys3) - 0.34,
             np.zeros(len(xs3)), 0.68, 0.68, np.array(zs3),
             color=cols, shade=True, alpha=0.95)
    ax.set_xlabel(r"$|A|$", labelpad=-2)
    ax.set_ylabel(r"$|\mathcal{W}|$", labelpad=-2)
    ax.set_zlabel(r"$\mathrm{thk}(A)$", labelpad=-4)
    ax.set_zlim(0, 1.15)
    ax.set_zticks([0, 1])
    ax.set_title("C  thickness is quantal")
    ax.view_init(elev=22, azim=-60)
    ax.tick_params(pad=-1)

    # (D) fraction of subsets that are individuated
    ax = fig.add_subplot(1, 4, 4)
    ns3 = list(range(2, 15))
    frac = [(2 ** n - 2) / 2 ** n for n in ns3]
    ax.plot(ns3, frac, "o-", color=C[0], ms=4)
    ax.axhline(1.0, color=C[5], ls="--", lw=1.1)
    ax.set_ylim(0, 1.06)
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel("individuated fraction")
    ax.set_title("D  admissible subsets")

    finish(fig, "panel_1_floor_individuation.png")


# ==========================================================================
# PANEL 2 -- accumulation and irreversibility
# ==========================================================================

def panel2():
    fig = plt.figure(figsize=(17, 3.9))
    rng = random.Random(2024)

    # (A) |Delta| along a history, several |W|
    ax = fig.add_subplot(1, 4, 1)
    for k, n in enumerate([6, 7, 8, 9]):
        W = frozenset(range(n))
        h = [0]
        xs, ys = [0], [0]
        for t in range(1, 8):
            nxt = (h[-1] + 1 + (t % (n - 2))) % n
            if nxt == h[-1]:
                nxt = (nxt + 1) % n
            h.append(nxt)
            xs.append(t)
            ys.append(len(Delta(h, W)))
        ax.plot(xs, ys, "o-", color=C[k], ms=3.5, label=rf"$|W|={n}$")
    ax.set_xlabel("steps taken")
    ax.set_ylabel(r"$|\Delta(h)|$")
    ax.set_title("A  accumulation")
    ax.legend(frameon=False, loc="lower right")

    # (B) restorations: union vs symmetric difference (falsifier)
    ax = fig.add_subplot(1, 4, 2)
    ns = list(range(4, 9))
    un, sym = [], []
    for n in ns:
        W = frozenset(range(n))
        u_rest, s_rest = 0, 0
        for _ in range(120):
            L = rng.randint(3, 4)
            h = [rng.choice(sorted(W))]
            while len(h) < L:
                h.append(rng.choice([x for x in sorted(W) if x != h[-1]]))
            d_union = Delta(h, W)
            d_sym = set()
            for j in range(len(h) - 1):
                d_sym ^= Det(h[j], h[j + 1], W)
            d0 = Det(h[0], h[1], W)
            u_rest += len(d0 - d_union)
            s_rest += len(d0 - d_sym)
        un.append(u_rest)
        sym.append(s_rest)
    x = np.arange(len(ns))
    ax.bar(x - 0.19, un, 0.38, color=C[0], label="union (as defined)")
    ax.bar(x + 0.19, sym, 0.38, color=C[1], label="symmetric difference")
    ax.set_xticks(x)
    ax.set_xticklabels(ns)
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel("restored individuations")
    ax.set_title("B  falsifier")
    ax.legend(frameon=False, loc="upper left")

    # (C) 3D: |Delta| surface over (steps, |W|)
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    Wn = np.arange(5, 11)
    Ts = np.arange(1, 8)
    Z = np.zeros((len(Wn), len(Ts)))
    for i, n in enumerate(Wn):
        W = frozenset(range(int(n)))
        h = [0]
        for t in Ts:
            nxt = (h[-1] + 1) % int(n)
            if nxt == h[-1]:
                nxt = (nxt + 1) % int(n)
            h.append(nxt)
            Z[i, t - 1] = len(Delta(h, W))
    Xg, Yg = np.meshgrid(Ts, Wn)
    ax.plot_surface(Xg, Yg, Z, cmap="magma", edgecolor="none", alpha=0.93,
                    rstride=1, cstride=1)
    ax.set_xlabel("steps", labelpad=-2)
    ax.set_ylabel(r"$|\mathcal{W}|$", labelpad=-2)
    ax.set_zlabel(r"$|\Delta|$", labelpad=-4)
    ax.set_title("C  accumulation surface")
    ax.view_init(elev=26, azim=-62)
    ax.tick_params(pad=-1)

    # (D) availability shrinks
    ax = fig.add_subplot(1, 4, 4)
    for k, n in enumerate([7, 8, 9]):
        W = frozenset(range(n))
        h = [0]
        xs, ys = [], []
        for t in range(1, 8):
            nxt = (h[-1] + 1) % n
            if nxt == h[-1]:
                nxt = (nxt + 1) % n
            h.append(nxt)
            av = Alt(h[-1], W) - Delta(h, W)
            xs.append(t)
            ys.append(len(av))
        ax.plot(xs, ys, "o-", color=C[k], ms=4, label=rf"$|W|={n}$")
    ax.set_xlabel("steps taken")
    ax.set_ylabel(r"$|\mathrm{Av}(h)|$")
    ax.set_title("D  availability")
    ax.legend(frameon=False)

    finish(fig, "panel_2_accumulation.png")


# ==========================================================================
# PANEL 3 -- transversal characterisation, repetition dichotomy
# ==========================================================================

def panel3():
    fig = plt.figure(figsize=(17, 3.9))
    rng = random.Random(31415)

    # (A) fresh count: repetition vs non-repetition
    ax = fig.add_subplot(1, 4, 1)
    ns = list(range(5, 11))
    rep_vals, non_vals = [], []
    for n in ns:
        W = frozenset(range(n))
        r_acc, nr_acc = [], []
        for _ in range(150):
            L = rng.randint(3, 4)
            h = [rng.choice(sorted(W))]
            while len(h) < L:
                h.append(rng.choice([x for x in sorted(W) if x != h[-1]]))
            sp = rng.choice([x for x in sorted(W) if x != h[-1]])
            fresh = len(Det(h[-1], sp, W) - Delta(h, W))
            if frozenset({h[-1], sp}) in step_pairs(h):
                r_acc.append(fresh)
            else:
                nr_acc.append(fresh)
        rep_vals.append(np.mean(r_acc) if r_acc else 0.0)
        non_vals.append(np.mean(nr_acc) if nr_acc else 0.0)
    x = np.arange(len(ns))
    ax.bar(x - 0.19, rep_vals, 0.38, color=C[1], label="repetition")
    ax.bar(x + 0.19, non_vals, 0.38, color=C[2], label="non-repetition")
    ax.plot(x - 0.19, np.zeros(len(x)), "_", color=C[1], ms=13, mew=2.4)
    ax.set_xticks(x); ax.set_xticklabels(ns)
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel("mean fresh determinations")
    ax.set_title("A  repetition dichotomy")
    ax.legend(frameon=False, loc="upper left")

    # (B) fresh count vs transversal count (agreement, y=x)
    ax = fig.add_subplot(1, 4, 2)
    fx, fy = [], []
    for n in range(4, 9):
        W = frozenset(range(n))
        for _ in range(90):
            L = rng.randint(2, 4)
            h = [rng.choice(sorted(W))]
            while len(h) < L:
                h.append(rng.choice([x for x in sorted(W) if x != h[-1]]))
            sp = rng.choice([x for x in sorted(W) if x != h[-1]])
            fresh = Det(h[-1], sp, W) - Delta(h, W)
            E = step_pairs(h)
            blocked = {h[-1], sp}
            trans = {A for A in individuations(W)
                     if not (A & blocked) and all(A & e for e in E)}
            fx.append(len(fresh)); fy.append(len(trans))
    lim = max(max(fx), max(fy)) * 1.05 + 1
    ax.plot([0, lim], [0, lim], "--", color=C[5], lw=1.2)
    ax.scatter(fx, fy, s=13, color=C[0], alpha=0.45, edgecolors="none")
    ax.set_xlim(-1, lim); ax.set_ylim(-1, lim)
    ax.set_xlabel("fresh determinations")
    ax.set_ylabel("transversals")
    ax.set_title("B  transversal identity")

    # (C) 3D: fresh count over (history length, |W|)
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    Wn = np.arange(5, 11)
    Ls = np.arange(2, 7)
    Z = np.zeros((len(Wn), len(Ls)))
    for i, n in enumerate(Wn):
        W = frozenset(range(int(n)))
        for j, L in enumerate(Ls):
            acc = []
            for _ in range(40):
                h = [rng.choice(sorted(W))]
                while len(h) < int(L):
                    h.append(rng.choice([x for x in sorted(W) if x != h[-1]]))
                cand = [x for x in sorted(W)
                        if x != h[-1] and frozenset({h[-1], x}) not in step_pairs(h)]
                if not cand:
                    continue
                sp = rng.choice(cand)
                acc.append(len(Det(h[-1], sp, W) - Delta(h, W)))
            Z[i, j] = np.mean(acc) if acc else 0.0
    Xg, Yg = np.meshgrid(Ls, Wn)
    ax.plot_wireframe(Xg, Yg, Z, color=C[0], lw=1.0, rstride=1, cstride=1)
    ax.scatter(Xg.ravel(), Yg.ravel(), Z.ravel(), s=9, color=C[1])
    ax.set_xlabel("history length", labelpad=-2)
    ax.set_ylabel(r"$|\mathcal{W}|$", labelpad=-2)
    ax.set_zlabel("fresh", labelpad=-4)
    ax.set_title("C  fresh determinations")
    ax.view_init(elev=25, azim=-58)
    ax.tick_params(pad=-1)

    # (D) proportion of next states that are repetitions
    ax = fig.add_subplot(1, 4, 4)
    for k, L in enumerate([2, 3, 4, 5]):
        ns4 = list(range(4, 13))
        props = []
        for n in ns4:
            W = frozenset(range(n))
            acc = []
            for _ in range(200):
                h = [rng.choice(sorted(W))]
                while len(h) < L:
                    h.append(rng.choice([x for x in sorted(W) if x != h[-1]]))
                cands = [x for x in sorted(W) if x != h[-1]]
                reps = sum(1 for x in cands
                           if frozenset({h[-1], x}) in step_pairs(h))
                acc.append(reps / len(cands))
            props.append(np.mean(acc))
        ax.plot(ns4, props, "o-", color=C[k], ms=3.5, label=f"len {L}")
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel("repeating fraction")
    ax.set_title("D  repetition frequency")
    ax.legend(frameon=False)

    finish(fig, "panel_3_transversal.png")


# ==========================================================================
# PANEL 4 -- coordinates, capacity, boundary bound
# ==========================================================================

def panel4():
    fig = plt.figure(figsize=(17, 3.9))

    # (A) capacity C(n)=2n^2 and cumulative
    ax = fig.add_subplot(1, 4, 1)
    ns = list(range(1, 21))
    enum = []
    for n in ns:
        c = sum(1 for l in range(0, n) for m in range(-l, l + 1) for _ in (0, 1))
        enum.append(c)
    ax.plot(ns, [2 * n * n for n in ns], "-", color=C[0], label=r"$2n^{2}$")
    ax.plot(ns, enum, "o", color=C[1], ms=4.5, mfc="white", mew=1.3,
            label="enumerated")
    cum = np.cumsum(enum)
    ax.plot(ns, cum, "-", color=C[2], label=r"$\sum C(k)$")
    ax.plot(ns, [n * (n + 1) * (2 * n + 1) / 3 for n in ns], "s", color=C[3],
            ms=3.2, label=r"$n(n{+}1)(2n{+}1)/3$")
    ax.set_yscale("log")
    ax.set_xlabel(r"$n$")
    ax.set_ylabel("configurations")
    ax.set_title("A  capacity")
    ax.legend(frameon=False, loc="upper left")

    # (B) distance to boundary vs epsilon = 1/(2D)
    ax = fig.add_subplot(1, 4, 2)
    Ds = list(range(3, 15))
    worst, eps = [], []
    for D in Ds:
        w = None
        for n in range(2, D):
            for l in range(1, n):
                k = n - l
                for m in range(-(k - 1), k):
                    for v in (Fraction(n - 1, D - 1), Fraction(l, n),
                              Fraction(m + k, 2 * k)):
                        d = float(min(v, 1 - v))
                        if w is None or d < w:
                            w = d
        worst.append(w if w is not None else np.nan)
        eps.append(1.0 / (2 * D))
    ax.semilogy(Ds, worst, "o-", color=C[0], ms=4, label="min distance")
    ax.semilogy(Ds, eps, "--", color=C[1], label=r"$\varepsilon=1/(2D)$")
    ax.fill_between(Ds, eps, worst, color=C[2], alpha=0.16)
    ax.set_xlabel(r"$D$")
    ax.set_ylabel("distance to cube boundary")
    ax.set_title("B  boundary bound")
    ax.legend(frameon=False)

    # (C) 3D scatter of the coordinate cloud in the cube
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    D = 9
    xs, ys, zs, cs = [], [], [], []
    for n in range(2, D):
        for l in range(1, n):
            k = n - l
            for m in range(-(k - 1), k):
                xs.append(float(Fraction(n - 1, D - 1)))
                ys.append(float(Fraction(l, n)))
                zs.append(float(Fraction(m + k, 2 * k)))
                cs.append(n)
    sc = ax.scatter(xs, ys, zs, c=cs, cmap="viridis", s=17, alpha=0.85,
                    edgecolors="none")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_zlim(0, 1)
    ax.set_xlabel(r"$S_k$", labelpad=-3)
    ax.set_ylabel(r"$S_t$", labelpad=-3)
    ax.set_zlabel(r"$S_e$", labelpad=-4)
    ax.set_title(r"C  cube occupancy ($D=9$)")
    ax.view_init(elev=22, azim=-56)
    ax.tick_params(pad=-2)
    cb = fig.colorbar(sc, ax=ax, shrink=0.55, pad=0.10)
    cb.set_label(r"$n$", fontsize=8)
    cb.ax.tick_params(labelsize=7)

    # (D) marginal distributions of the three coordinates
    ax = fig.add_subplot(1, 4, 4)
    ax.hist(xs, bins=18, alpha=0.62, color=C[0], label=r"$S_k$")
    ax.hist(ys, bins=18, alpha=0.62, color=C[1], label=r"$S_t$")
    ax.hist(zs, bins=18, alpha=0.62, color=C[2], label=r"$S_e$")
    ax.set_xlim(0, 1)
    ax.set_xlabel("coordinate value")
    ax.set_ylabel("configurations")
    ax.set_title("D  marginals")
    ax.legend(frameon=False)

    finish(fig, "panel_4_coordinates.png")


# ==========================================================================
# PANEL 5 -- Fisher metric, geodesics, divergence
# ==========================================================================

def panel5():
    fig = plt.figure(figsize=(17, 3.9))

    # (A) metric coefficient
    ax = fig.add_subplot(1, 4, 1)
    S = np.linspace(0.005, 0.995, 700)
    g = 1.0 / (S * (1 - S))
    ax.semilogy(S, g, color=C[0])
    for D in (3, 6, 12):
        e = 1.0 / (2 * D)
        ax.axvline(e, color=C[1], ls=":", lw=1.1)
        ax.axvline(1 - e, color=C[1], ls=":", lw=1.1)
    ax.set_xlabel(r"$S_i$")
    ax.set_ylabel(r"$1/\,[S_i(1-S_i)]$")
    ax.set_title("A  metric coefficient")

    # (B) geodesics: sin^2 solutions
    ax = fig.add_subplot(1, 4, 2)
    lam = np.linspace(0, 1, 400)
    for k, (a, b) in enumerate([(np.pi / 2, 0.20), (np.pi / 2, 0.55),
                               (np.pi, 0.10), (np.pi * 0.75, 0.35)]):
        ax.plot(lam, np.sin(a * lam + b) ** 2, color=C[k], lw=1.5)
    ax.set_ylim(0, 1)
    ax.set_xlabel(r"$\lambda$")
    ax.set_ylabel(r"$S_i(\lambda)$")
    ax.set_title(r"B  geodesics $\sin^{2}(a\lambda+b)$")

    # (C) 3D surface of the two-coordinate metric density
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    u = np.linspace(0.06, 0.94, 55)
    v = np.linspace(0.06, 0.94, 55)
    U, V = np.meshgrid(u, v)
    Zg = np.log10(1.0 / (U * (1 - U)) + 1.0 / (V * (1 - V)))
    surf = ax.plot_surface(U, V, Zg, cmap="plasma", edgecolor="none",
                           alpha=0.95, rstride=1, cstride=1)
    ax.set_xlabel(r"$S_k$", labelpad=-3)
    ax.set_ylabel(r"$S_t$", labelpad=-3)
    ax.set_zlabel(r"$\log_{10} g$", labelpad=-4)
    ax.set_title("C  metric density")
    ax.view_init(elev=27, azim=-53)
    ax.tick_params(pad=-2)

    # (D) geodesic arc length vs euclidean, along a diagonal
    ax = fig.add_subplot(1, 4, 4)
    t = np.linspace(0.02, 0.98, 400)
    fisher = 2 * np.arcsin(np.sqrt(t))          # antiderivative of 1/sqrt(S(1-S))
    fisher = fisher - fisher[0]
    ax.plot(t, fisher, color=C[0], label="Fisher arclength")
    ax.plot(t, (t - t[0]) * fisher[-1] / (t[-1] - t[0]), "--", color=C[5],
            label="Euclidean (scaled)")
    ax.set_xlabel(r"$S_i$")
    ax.set_ylabel("arclength from 0.02")
    ax.set_title("D  arclength")
    ax.legend(frameon=False, loc="upper left")

    finish(fig, "panel_5_metric.png")


# ==========================================================================
# PANEL 6 -- rest, maintenance, ground standing
# ==========================================================================

def panel6():
    fig = plt.figure(figsize=(17, 3.9))
    rng = random.Random(6060)

    # (A) maintenance dichotomy: 0 at repetitions, growing otherwise
    ax = fig.add_subplot(1, 4, 1)
    ns = list(range(5, 14))
    nonrep, rep = [], []
    for n in ns:
        W = frozenset(range(n))
        h = [0, 1, 2]
        nonrep.append(len(Det(h[-1], 3, W) - Delta(h, W)))
        h2 = [0, 1, 0]
        rep.append(len(Det(h2[-1], 1, W) - Delta(h2, W)))
    ax.plot(ns, nonrep, "o-", color=C[2], ms=4, label="non-repetition")
    ax.plot(ns, rep, "s-", color=C[1], ms=5, label="repetition")
    ax.set_yscale("symlog", linthresh=1.0)
    ax.set_ylim(-0.35, max(nonrep) * 2.2)
    ax.axhline(0, color=C[5], lw=0.9, ls=":")
    ax.set_xlabel(r"$|\mathcal{W}|$")
    ax.set_ylabel("maintenance")
    ax.set_title("A  maintenance dichotomy")
    ax.legend(frameon=False, loc="upper left")

    # (B) standing novelty for a non-participant
    ax = fig.add_subplot(1, 4, 2)
    for k, n in enumerate([6, 7, 8]):
        W = frozenset(range(n))
        h = [0, 1, 2]
        xs, sit, inter = [], [], []
        for t in range(1, 7):
            nxt = (h[-1] + 1) % n
            if nxt == h[-1]:
                nxt = (nxt + 1) % n
            h = h + [nxt]
            xs.append(t)
            sit.append(len(Delta(h, W)))
            inter.append(1.0)  # thickness of the fixed non-participant
        ax.plot(xs, sit, "o-", color=C[k], ms=4, label=rf"situation $|W|={n}$")
    ax.plot(xs, [1] * len(xs), "--", color=C[1], lw=1.8, label="interior (thk)")
    ax.set_yscale("log")
    ax.set_xlabel("steps")
    ax.set_ylabel("size")
    ax.set_title("B  invariant interior, novel situation")
    ax.legend(frameon=False, loc="center right")

    # (C) 3D: maintenance surface over (|W|, history length)
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    Wn = np.arange(6, 13)
    Ls = np.arange(2, 7)
    Z = np.zeros((len(Wn), len(Ls)))
    for i, n in enumerate(Wn):
        W = frozenset(range(int(n)))
        for j, L in enumerate(Ls):
            acc = []
            for _ in range(30):
                h = [rng.choice(sorted(W))]
                while len(h) < int(L):
                    h.append(rng.choice([x for x in sorted(W) if x != h[-1]]))
                cand = [x for x in sorted(W)
                        if x != h[-1] and frozenset({h[-1], x}) not in step_pairs(h)]
                if not cand:
                    continue
                acc.append(len(Det(h[-1], rng.choice(cand), W) - Delta(h, W)))
            Z[i, j] = np.mean(acc) if acc else 0.0
    Xg, Yg = np.meshgrid(Ls, Wn)
    ax.plot_surface(Xg, Yg, np.log10(Z + 1), cmap="cividis", edgecolor="none",
                    alpha=0.94, rstride=1, cstride=1)
    ax.set_xlabel("history length", labelpad=-2)
    ax.set_ylabel(r"$|\mathcal{W}|$", labelpad=-2)
    ax.set_zlabel(r"$\log_{10}(\mathrm{mnt}+1)$", labelpad=-4)
    ax.set_title("C  maintenance surface")
    ax.view_init(elev=26, azim=-60)
    ax.tick_params(pad=-1)

    # (D) static history: Delta stationary
    ax = fig.add_subplot(1, 4, 4)
    for k, n in enumerate([6, 8, 10]):
        W = frozenset(range(n))
        h = [0, 1]
        xs, ys = [0], [len(Delta(h, W))]
        for t in range(1, 9):
            h = h + [0] if h[-1] == 1 else h + [1]
            xs.append(t)
            ys.append(len(Delta(h, W)))
        ax.plot(xs, ys, "o-", color=C[k], ms=4, label=rf"$|W|={n}$")
    ax.set_xlabel("steps (all repetitions)")
    ax.set_ylabel(r"$|\Delta(h)|$")
    ax.set_title("D  stationary history")
    ax.legend(frameon=False)

    finish(fig, "panel_6_rest.png")


if __name__ == "__main__":
    print("generating panels ->", FIGS)
    panel1(); panel2(); panel3(); panel4(); panel5(); panel6()
    print("done")
