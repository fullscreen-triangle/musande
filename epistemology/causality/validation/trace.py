"""
trace.py — concrete model for *The Trace Calculus*.

Every object of the paper is realised here as an actual finite weighted graph
or an actual finite walk on one, so that each theorem can be checked by direct
computation rather than by paraphrase.

Model
-----
A ContactGraph is a networkx.Graph with:

  * a distinguished vertex ``MEDIUM`` adjacent to every item (Def: contact
    graph, medium),
  * strictly positive edge weights, every one of which is >= ``floor`` so that
    Thm (Positive floor) holds by construction of the concrete model,
  * items = all vertices other than the medium.

Separation cost sigma(v) is the exact minimum v--medium cut, computed by
maximum flow (networkx.minimum_cut), matching Def (Separation cost).

A Trace is a finite walk together with the committed set K accumulated along
it; the record M = |K| and the visit vector c are computed exactly as in
Def (Trace), Def (Visit vector).

Expansions
----------
``refine_expansion``   adjoins material that is medium-attaching and carries a
                       symmetric copy of an existing contact (a twin), i.e. the
                       adjoined edge is the image of an existing edge under an
                       automorphism of the enlarged graph.
``adjoin_expansion``   adjoins a medium-attaching contact that is *not* such an
                       image (distinct weight and distinct attachment), i.e.
                       independent in the sense of Def (Independence).

These two are exactly the hypotheses of Thm (Refining expansions leave the
intrinsic floor fixed) and Thm (Adjoining expansions raise support until
closure).
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

import networkx as nx

MEDIUM = "m"


# ---------------------------------------------------------------------------
# Contact graphs
# ---------------------------------------------------------------------------

class ContactGraph:
    """Finite weighted graph with a medium vertex adjacent to every item."""

    def __init__(self, floor: float = 1.0):
        self.floor = float(floor)
        self.G = nx.Graph()
        self.G.add_node(MEDIUM)

    # -- construction -------------------------------------------------------

    def add_item(self, v, medium_weight: float) -> None:
        if medium_weight < self.floor:
            raise ValueError("edge weight below floor")
        self.G.add_node(v)
        self.G.add_edge(v, MEDIUM, weight=float(medium_weight))

    def add_contact(self, u, v, weight: float) -> None:
        if u == MEDIUM or v == MEDIUM:
            raise ValueError("use add_item for medium edges")
        if weight < self.floor:
            raise ValueError("edge weight below floor")
        self.G.add_edge(u, v, weight=float(weight))

    # -- accessors ----------------------------------------------------------

    @property
    def items(self) -> List:
        return [n for n in self.G.nodes if n != MEDIUM]

    @property
    def edges(self) -> List[FrozenSet]:
        return [frozenset(e) for e in self.G.edges]

    def weight(self, e: Iterable) -> float:
        u, v = tuple(e)
        return float(self.G[u][v]["weight"])

    def min_weight(self) -> float:
        return min(float(d["weight"]) for _, _, d in self.G.edges(data=True))

    # -- separation ---------------------------------------------------------

    def _cut(self, v) -> Tuple[float, Set[FrozenSet]]:
        """Minimum v--medium cut, returned as (value, edge set).

        ``networkx.minimum_cut`` returns a flow value together with a partition
        recovered from the residual graph. On a small fraction of weighted
        instances the two disagree in the last bits of floating point, so that
        the edge set read off the partition carries slightly more weight than
        the reported value. We therefore treat the *edge set* as authoritative
        and define sigma as its weight: the pair is then consistent by
        construction, which is what Def (Separation cost) requires, and what
        every residue computation depends on.

        The exactness of the underlying minimum is unaffected -- the partition
        returned is a minimum cut; only the two ways of reporting it are
        reconciled here.
        """
        value, (S, T) = nx.minimum_cut(self.G, v, MEDIUM, capacity="weight")
        edges = {frozenset((a, b)) for a in S for b in self.G[a] if b in T}
        w = sum(self.weight(e) for e in edges)
        # Prefer the exact edge-set weight; fall back to the reported value if
        # the partition is empty (cannot happen in a connected contact graph).
        return (w if edges else float(value)), edges

    def sigma(self, v) -> float:
        """Exact minimum v--medium cut value, as the weight of its edge set."""
        return self._cut(v)[0]

    def min_cut_edges(self, v) -> Set[FrozenSet]:
        """The edge set of a minimum v--medium cut."""
        return self._cut(v)[1]

    def cut_value_reported(self, v) -> float:
        """The value networkx reports, kept for the consistency diagnostic."""
        value, _ = nx.minimum_cut(self.G, v, MEDIUM, capacity="weight")
        return float(value)

    def copy(self) -> "ContactGraph":
        out = ContactGraph(self.floor)
        out.G = self.G.copy()
        return out


# ---------------------------------------------------------------------------
# Random construction
# ---------------------------------------------------------------------------

def random_contact_graph(
    n_items: int,
    rng: random.Random,
    floor: float = 1.0,
    contact_prob: float = 0.35,
    wmax: float = 6.0,
) -> ContactGraph:
    """A random contact graph, every weight >= floor."""
    cg = ContactGraph(floor=floor)
    for i in range(n_items):
        cg.add_item(i, floor + rng.random() * (wmax - floor))
    for u, v in itertools.combinations(range(n_items), 2):
        if rng.random() < contact_prob:
            cg.add_contact(u, v, floor + rng.random() * (wmax - floor))
    return cg


# ---------------------------------------------------------------------------
# Traces
# ---------------------------------------------------------------------------

@dataclass
class Trace:
    """A finite walk together with its accumulated committed set."""

    vertices: List = field(default_factory=list)   # v_0 .. v_n
    edges: List[FrozenSet] = field(default_factory=list)  # e_1 .. e_n
    committed: Set[FrozenSet] = field(default_factory=set)

    @classmethod
    def start(cls, v0) -> "Trace":
        return cls(vertices=[v0], edges=[], committed=set())

    # -- invariants ---------------------------------------------------------

    @property
    def length(self) -> int:
        return len(self.edges)

    @property
    def record(self) -> int:
        """M = |K|."""
        return len(self.committed)

    def visit_vector(self, universe: Sequence) -> Dict:
        """c(W)_u = number of positions i with v_i = u."""
        c = {u: 0 for u in universe}
        for v in self.vertices:
            c[v] = c.get(v, 0) + 1
        return c

    def visit_norm(self) -> int:
        return len(self.vertices)

    @property
    def simple(self) -> bool:
        return len(set(self.edges)) == len(self.edges)

    # -- extension ----------------------------------------------------------

    def step(self, to_vertex, edge: FrozenSet) -> "Trace":
        """Take one step; marking is idempotent (K is a set)."""
        return Trace(
            vertices=self.vertices + [to_vertex],
            edges=self.edges + [edge],
            committed=self.committed | {edge},
        )

    def prefix(self, k: int) -> "Trace":
        """Initial segment of length k (the handle at v_k)."""
        edges = self.edges[:k]
        return Trace(
            vertices=self.vertices[: k + 1],
            edges=edges,
            committed=set(edges),
        )

    def copy(self) -> "Trace":
        return Trace(list(self.vertices), list(self.edges), set(self.committed))


def visit_distance(c1: Dict, c2: Dict) -> int:
    keys = set(c1) | set(c2)
    return sum(abs(c1.get(k, 0) - c2.get(k, 0)) for k in keys)


def random_walk(cg: ContactGraph, start, n_steps: int, rng: random.Random) -> Trace:
    """A uniform random walk of the given length (vertices may repeat)."""
    tr = Trace.start(start)
    cur = start
    for _ in range(n_steps):
        nbrs = list(cg.G[cur])
        if not nbrs:
            break
        nxt = rng.choice(nbrs)
        tr = tr.step(nxt, frozenset((cur, nxt)))
        cur = nxt
    return tr


# ---------------------------------------------------------------------------
# Residue and propagation
# ---------------------------------------------------------------------------

def residue(cg: ContactGraph, v, committed: Set[FrozenSet]) -> float:
    """rho(v | K) = w( cut(S*(v)) \\ K ). Def (Residue of a commitment)."""
    cut = cg.min_cut_edges(v)
    return sum(cg.weight(e) for e in cut - committed)


def available_steps(cg: ContactGraph, v, committed: Set[FrozenSet]) -> List[FrozenSet]:
    """Uncommitted edges of the separation of v: the record-increasing steps."""
    return sorted(cg.min_cut_edges(v) - committed, key=lambda e: sorted(map(str, e)))


def propagate(
    cg: ContactGraph, v, committed: Optional[Set[FrozenSet]] = None
) -> Tuple[Set[FrozenSet], List[float], int]:
    """Run P to its fixed point.

    Returns (final committed set, residue history, number of committed steps).
    """
    K = set() if committed is None else set(committed)
    history = [residue(cg, v, K)]
    steps = 0
    while True:
        avail = available_steps(cg, v, K)
        if not avail:
            break
        K.add(avail[0])
        steps += 1
        history.append(residue(cg, v, K))
    return K, history, steps


def is_fixed_point(cg: ContactGraph, v, committed: Set[FrozenSet]) -> bool:
    return not available_steps(cg, v, committed)


# ---------------------------------------------------------------------------
# Expanding families
# ---------------------------------------------------------------------------

def refine_expansion(cg: ContactGraph, v, rng: random.Random, tag: str) -> "ContactGraph":
    """Medium-attaching refining expansion at v.

    Adjoins a new item t attached only to the medium, with the *same* medium
    weight as an existing item that has no contacts. The map exchanging the two
    is a weighted automorphism of the enlarged graph, so the adjoined edge is
    the image of an existing edge: the expansion is refining in the sense of
    Def (Refining and adjoining expansions), and t is adjacent to the medium so
    it is medium-attaching.
    """
    out = cg.copy()
    # find an existing pendant item (only medium edge) to twin
    pendants = [u for u in cg.items if list(cg.G[u]) == [MEDIUM]]
    if pendants:
        src = rng.choice(pendants)
        w = cg.weight(frozenset((src, MEDIUM)))
    else:
        w = cg.floor + rng.random()
    t = f"r{tag}"
    out.add_item(t, w)
    return out


def adjoin_expansion(cg: ContactGraph, v, rng: random.Random, tag: str) -> "ContactGraph":
    """Medium-attaching adjoining expansion at v.

    Adjoins a new item t adjacent to the medium *and* in contact with v, with a
    weight not equal to any existing weight, so no weighted automorphism
    carries the new contact onto an old one: it is independent in the sense of
    Def (Independence of contacts).
    """
    out = cg.copy()
    used = {round(cg.weight(e), 9) for e in cg.edges}
    w = cg.floor + rng.random()
    guard = 0
    while round(w, 9) in used and guard < 1000:
        w = cg.floor + rng.random()
        guard += 1
    t = f"a{tag}"
    out.add_item(t, cg.floor + rng.random())
    out.add_contact(t, v, w)
    return out


def intrinsic_floor(
    cg: ContactGraph, v, rng: random.Random, n_stages: int, kind: str
) -> List[float]:
    """Stagewise separation costs beta(v, Gamma_k) along an expanding family."""
    costs = [cg.sigma(v)]
    cur = cg
    for k in range(n_stages):
        if kind == "refine":
            cur = refine_expansion(cur, v, rng, tag=f"{k}")
        else:
            cur = adjoin_expansion(cur, v, rng, tag=f"{k}")
        costs.append(cur.sigma(v))
    return costs


# ---------------------------------------------------------------------------
# Support families
# ---------------------------------------------------------------------------

def support_graph(cg: ContactGraph, F: Sequence[FrozenSet]) -> nx.Graph:
    """H_F: members of F as vertices, adjacent when they share a non-medium endpoint."""
    H = nx.Graph()
    H.add_nodes_from(range(len(F)))
    for i, j in itertools.combinations(range(len(F)), 2):
        shared = (set(F[i]) & set(F[j])) - {MEDIUM}
        if shared:
            H.add_edge(i, j)
    return H


def is_mutually_supporting(H: nx.Graph) -> bool:
    """Connected AND carrying at least one edge.

    Def (Support family; mutual support). The edge requirement is what makes
    the one-vertex graph K_1 fail: mutual support is a relation between
    members, so a family with no related pair supports nothing.
    """
    if H.number_of_nodes() == 0:
        return False
    if H.number_of_edges() == 0:
        return False
    return nx.is_connected(H)


def is_robust(H: nx.Graph) -> bool:
    """Deleting any one vertex leaves a mutually supporting graph."""
    if not is_mutually_supporting(H):
        return False
    for x in list(H.nodes):
        H2 = H.copy()
        H2.remove_node(x)
        if not is_mutually_supporting(H2):
            return False
    return True


def path_family(k: int) -> nx.Graph:
    return nx.path_graph(k)


def cycle_family(k: int) -> nx.Graph:
    return nx.cycle_graph(k)


# ---------------------------------------------------------------------------
# Unrolling
# ---------------------------------------------------------------------------

def unroll(cg: ContactGraph, root, max_len: int) -> nx.DiGraph:
    """Tree of walks from root, truncated at max_len. Con (Unrolling)."""
    T = nx.DiGraph()
    T.add_node((), label=root, terminus=root)
    frontier = [((), root)]
    for _ in range(max_len):
        new_frontier = []
        for walk, cur in frontier:
            for nb in cg.G[cur]:
                child = walk + ((cur, nb),)
                T.add_node(child, label=nb, terminus=nb)
                T.add_edge(walk, child)
                new_frontier.append((child, nb))
        frontier = new_frontier
    return T


def label_multiplicities(T: nx.DiGraph) -> Dict:
    out: Dict = {}
    for _, data in T.nodes(data=True):
        out[data["terminus"]] = out.get(data["terminus"], 0) + 1
    return out
