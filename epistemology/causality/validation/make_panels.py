"""
make_panels.py — render the three figure panels from figure_data.json.

Each panel is one row of four charts, at least one of which is 3D, on a white
background, with minimal text and no conceptual/table charts: every chart plots
numbers produced by the model.
"""

from __future__ import annotations

import json
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 10,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.5,
})

FIGSIZE = (18, 4.2)
DPI = 160

RED = "#c0392b"
BLUE = "#2c6fbb"
GREEN = "#1e8449"
ORANGE = "#d35400"
GREY = "#7f8c8d"


def load():
    with open("figure_data.json", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# PANEL 1 — floor and residue propagation
# ---------------------------------------------------------------------------

def panel1(d):
    p = d["panel1"]
    fig = plt.figure(figsize=FIGSIZE, dpi=DPI)

    # (A) 3D scatter: n_items x sigma x cut size, floor plane beneath
    ax = fig.add_subplot(1, 4, 1, projection="3d")
    sc = p["scatter"]
    x = np.array([r["n_items"] for r in sc])
    y = np.array([r["sigma"] for r in sc])
    z = np.array([r["cut_size"] for r in sc])
    fl = np.array([r["floor"] for r in sc])
    s = ax.scatter(x, y, z, c=y, cmap="viridis", s=9, alpha=0.8,
                   edgecolors="none")
    # floor surface at the smallest floor used
    xx, zz = np.meshgrid(np.linspace(x.min(), x.max(), 2),
                         np.linspace(z.min(), z.max(), 2))
    ax.plot_surface(xx, np.full_like(xx, fl.min()), zz, color=RED, alpha=0.22)
    ax.set_xlabel("items")
    ax.set_ylabel(r"$\sigma(v)$")
    ax.set_zlabel("cut size", labelpad=1)
    ax.set_title("A   separation cost above the floor")
    ax.view_init(elev=20, azim=-58)
    cb = fig.colorbar(s, ax=ax, shrink=0.6, pad=0.14)
    cb.set_label(r"$\sigma(v)$", fontsize=8)

    # (B) survival of sigma/floor
    ax = fig.add_subplot(1, 4, 2)
    sv = p["survival"]
    t = [r["t"] for r in sv]
    fr = [r["frac"] for r in sv]
    ax.plot(t, fr, color=BLUE, lw=1.8)
    ax.axvline(1.0, color=RED, ls="--", lw=1.2)
    ax.set_xlabel(r"threshold  $\sigma/\beta$")
    ax.set_ylabel("fraction at or above")
    ax.set_ylim(-0.03, 1.05)
    ax.set_title("B   no cut below the floor")

    # (C) residue descent curves
    ax = fig.add_subplot(1, 4, 3)
    for h in p["histories"]:
        ax.plot(h["t"], h["rho"], color=BLUE, lw=0.7, alpha=0.30)
    ax.axhline(0.0, color=RED, ls="--", lw=1.2)
    ax.set_xlabel("propagation step (normalised)")
    ax.set_ylabel(r"$\rho(v\mid K)\,/\,\sigma(v)$")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title("C   residue strictly decreases to zero")

    # (D) steps vs the ceil(sigma/beta) bound
    ax = fig.add_subplot(1, 4, 4)
    sb = p["steps_vs_bound"]
    bx = np.array([r["bound"] for r in sb], dtype=float)
    by = np.array([r["steps"] for r in sb], dtype=float)
    jit = (np.random.default_rng(0).random(len(bx)) - 0.5) * 0.28
    ax.scatter(bx + jit, by + jit, s=10, color=GREEN, alpha=0.55,
               edgecolors="none")
    lim = [0.7, max(bx.max(), by.max()) * 1.2]
    ax.plot(lim, lim, color=RED, ls="--", lw=1.2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel(r"bound  $\lceil \sigma/\beta \rceil$")
    ax.set_ylabel("committed steps")
    ax.set_title("D   termination within the bound")

    fig.tight_layout()
    fig.savefig("panel_1.png", bbox_inches="tight")
    plt.close(fig)
    print("panel_1.png")


# ---------------------------------------------------------------------------
# PANEL 2 — sufficiency, deepening vs widening
# ---------------------------------------------------------------------------

def panel2(d):
    p = d["panel2"]
    fig = plt.figure(figsize=FIGSIZE, dpi=DPI)

    # (A) exhaustive robustness census over the graph atlas
    ax = fig.add_subplot(1, 4, 1)
    ce = p["census"]
    ks = [r["k"] for r in ce]
    nr = [r["n_robust"] for r in ce]
    ng = [r["n_graphs"] for r in ce]
    ax.bar([k - 0.19 for k in ks], ng, width=0.38, color=GREY, label="all graphs")
    ax.bar([k + 0.19 for k in ks], nr, width=0.38, color=GREEN, label="robust")
    ax.axvline(2.5, color=RED, ls="--", lw=1.2)
    ax.set_xlabel("family size  k")
    ax.set_ylabel("number of graphs")
    ax.set_yscale("log")
    ax.set_xticks(ks)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("A   robustness first appears at k = 3")

    # (B) deepening vs widening, stagewise sigma
    ax = fig.add_subplot(1, 4, 2)
    for c in p["refine_curves"]:
        ax.plot(range(len(c)), c, color=BLUE, lw=0.6, alpha=0.22)
    for c in p["adjoin_curves"]:
        ax.plot(range(len(c)), c, color=ORANGE, lw=0.6, alpha=0.22)
    if p["refine_mean"]:
        ax.plot(range(len(p["refine_mean"])), p["refine_mean"], color=BLUE,
                lw=2.2, label="refining")
    if p["adjoin_mean"]:
        ax.plot(range(len(p["adjoin_mean"])), p["adjoin_mean"], color=ORANGE,
                lw=2.2, label="adjoining")
    ax.axhline(1.0, color=RED, ls="--", lw=1.2)
    ax.set_xlabel("expansion stage  k")
    ax.set_ylabel(r"$\sigma(v,\Gamma_k)\,/\,\sigma(v,\Gamma_0)$")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("B   refining is inert; adjoining is not")

    # (C) 3D: stage x curve index x normalised sigma, both kinds
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    for j, c in enumerate(p["refine_curves"][:40]):
        ax.plot(range(len(c)), [j] * len(c), c, color=BLUE, lw=0.8, alpha=0.65)
    for j, c in enumerate(p["adjoin_curves"][:40]):
        ax.plot(range(len(c)), [j] * len(c), c, color=ORANGE, lw=0.8, alpha=0.65)
    ax.set_xlabel("stage")
    ax.set_ylabel("instance")
    ax.set_zlabel(r"$\sigma_k/\sigma_0$")
    ax.set_title("C   the two expansion kinds")
    ax.view_init(elev=18, azim=-62)

    # (D) realised support-family sizes, robust vs not
    ax = fig.add_subplot(1, 4, 4)
    ss = p["support_sizes"]
    rob = Counter(r["size"] for r in ss if r["robust"])
    non = Counter(r["size"] for r in ss if not r["robust"])
    sizes = sorted(set(list(rob) + list(non)))
    ax.bar([s - 0.19 for s in sizes], [non.get(s, 0) for s in sizes],
           width=0.38, color=GREY, label="not robust")
    ax.bar([s + 0.19 for s in sizes], [rob.get(s, 0) for s in sizes],
           width=0.38, color=GREEN, label="robust")
    ax.axvline(2.5, color=RED, ls="--", lw=1.2)
    ax.set_xlabel("realised support family size")
    ax.set_ylabel("count")
    ax.set_xticks(sizes)
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("D   robust families start at three")

    fig.tight_layout()
    fig.savefig("panel_2.png", bbox_inches="tight")
    plt.close(fig)
    print("panel_2.png")


# ---------------------------------------------------------------------------
# PANEL 3 — the trace
# ---------------------------------------------------------------------------

def panel3(d):
    p = d["panel3"]
    fig = plt.figure(figsize=FIGSIZE, dpi=DPI)

    # (A) record vs length: M <= n, equality iff simple
    ax = fig.add_subplot(1, 4, 1)
    rv = p["record_vs_length"]
    rng = np.random.default_rng(1)
    n = np.array([r["n"] for r in rv], float)
    M = np.array([r["M"] for r in rv], float)
    simple = np.array([r["simple"] for r in rv])
    j1 = (rng.random(len(n)) - 0.5) * 0.5
    j2 = (rng.random(len(n)) - 0.5) * 0.5
    ax.scatter(n[~simple] + j1[~simple], M[~simple] + j2[~simple], s=11,
               color=BLUE, alpha=0.55, edgecolors="none", label="with reuse")
    if simple.any():
        ax.scatter(n[simple] + j1[simple], M[simple] + j2[simple], s=16,
                   color=GREEN, alpha=0.9, edgecolors="none", label="simple")
    lim = [0, n.max() + 1]
    ax.plot(lim, lim, color=RED, ls="--", lw=1.2)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("walk length  n")
    ax.set_ylabel("record  M")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("A   the record never exceeds the length")

    # (B) recurrence: visit distance equals the step gap
    ax = fig.add_subplot(1, 4, 2)
    rd = p["recurrence_dists"]
    g = np.array([r["gap"] for r in rd], float)
    dd = np.array([r["d"] for r in rd], float)
    jj = (rng.random(len(g)) - 0.5) * 0.45
    ax.scatter(g + jj, dd + jj, s=9, color=ORANGE, alpha=0.45,
               edgecolors="none")
    lim = [0, max(g.max(), dd.max()) + 1]
    ax.plot(lim, lim, color=RED, ls="--", lw=1.2)
    ax.axhline(0.0, color=GREY, lw=0.8)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("step gap  j - i")
    ax.set_ylabel(r"visit distance $\|c_j - c_i\|_1$")
    ax.set_title("B   recurrence has positive distance")

    # (C) 3D: per-item visit counts growing along a walk
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    pg = p["per_item_growth"]
    w0 = min(r["walk"] for r in pg)
    rows = [r for r in pg if r["walk"] in (w0, w0 + 1, w0 + 2)]
    xs = np.array([r["step"] for r in rows], float)
    ys = np.array([r["item"] for r in rows], float)
    zs = np.array([r["count"] for r in rows], float)
    s = ax.scatter(xs, ys, zs, c=zs, cmap="plasma", s=12, alpha=0.85,
                   edgecolors="none")
    ax.set_xlabel("step")
    ax.set_ylabel("item")
    ax.set_zlabel("visits")
    ax.set_title("C   the visit vector only grows")
    ax.view_init(elev=22, azim=-60)
    fig.colorbar(s, ax=ax, shrink=0.55, pad=0.10)

    # (D) unrolling growth by depth, coloured by cycle rank of the finite graph
    ax = fig.add_subplot(1, 4, 4)
    rows = p["unroll_rows"]
    ranks = np.array([r["cycle_rank"] for r in rows], float)
    norm = matplotlib.colors.Normalize(vmin=ranks.min(), vmax=ranks.max())
    cmap = matplotlib.colormaps["viridis"]
    for r in rows:
        ax.plot(range(1, len(r["sizes"]) + 1), r["sizes"],
                color=cmap(norm(r["cycle_rank"])), lw=1.1, alpha=0.85,
                marker="o", ms=2.5)
    ax.set_yscale("log")
    ax.set_xlabel("unrolling depth")
    ax.set_ylabel("nodes of the unrolling")
    ax.set_title("D   a finite structure, an unbounded trace")
    sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=ax, shrink=0.8, pad=0.02)
    cb.set_label("cycle rank of the graph", fontsize=8)

    fig.tight_layout()
    fig.savefig("panel_3.png", bbox_inches="tight")
    plt.close(fig)
    print("panel_3.png")


def main():
    d = load()
    panel1(d)
    panel2(d)
    panel3(d)


if __name__ == "__main__":
    main()
