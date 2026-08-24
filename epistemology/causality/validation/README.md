# Validation suite — *The Trace Calculus*

Executable, numerical witnesses for every theorem-group of the paper. Each
abstract result is checked against **concrete contact graphs** — finite weighted
`networkx` graphs with a medium vertex adjacent to every item and all weights at
least the floor β, exactly the object the paper defines.

Separation cost σ(v) is the *exact* minimum v–medium cut (max-flow). A trace is
an actual finite walk together with the set of edges committed along it. The two
expansion kinds are constructed so that the refining one adjoins a
weighted-automorphic twin and the adjoining one adjoins a contact whose weight no
automorphism can match.

## Run

```bash
cd validation
python run_validation.py                          # 300 instances, seed 42
python run_validation.py --instances 500 --seed 7
python run_validation.py --out results.json

python figure_data.py     # runs the dedicated figure experiments -> figure_data.json
python make_panels.py     # figure_data.json -> panel_{1,2,3}.png
```

Exit code of `run_validation.py` is `0` iff every check on every instance passed.

## Latest result

**300 instances · 205,536 checks · 0 failures** (seed 42, ~280 s).

| Validator | Checks | Pass | Fail |
|---|---:|---:|---:|
| `fixed_point` | 20,251 | 300 | 0 |
| `floor` | 12,285 | 300 | 0 |
| `record_monotone` | 18,600 | 300 | 0 |
| `residue_propagation` | 36,168 | 300 | 0 |
| `succession` | 4,960 | 300 | 0 |
| `sufficiency` | 4,756 | 300 | 0 |
| `transverse` | 6,530 | 300 | 0 |
| `unrolling` | 2,100 | 300 | 0 |
| `visit_vector` | 30,885 | 300 | 0 |
| `witness_hoist` | 69,001 | 300 | 0 |

## Files

| File | Role |
|---|---|
| `trace.py` | `ContactGraph`, `Trace`, residue, propagation operator `P`, expansions, support graphs, unrolling |
| `validators.py` | one validator per theorem-group; each returns pass/fail + evidence |
| `run_validation.py` | randomized sweep, aggregation, JSON report, console summary |
| `validation_results.json` | latest report (overwritten per run) |
| `figure_data.py` | dedicated, seeded experiments for the three panels |
| `figure_data.json` | the numbers the panels plot |
| `make_panels.py` | renders `panel_1.png`, `panel_2.png`, `panel_3.png` |

## Theorem ↔ validator map

| Validator | Paper result | What is checked numerically |
|---|---|---|
| `floor` | Thm *Positive floor*; Cor *No sharp separation* | every edge weight ≥ β; every σ(v) ≥ β; every minimum cut non-empty and of positive weight |
| `record_monotone` | Thm *Monotonicity of the record*; Cor *One use* | M non-decreasing along every walk; a **new** edge increments M by exactly 1; a **re-traversed** edge leaves M fixed (idempotent marking); M ≤ n with equality **iff** the trace is simple |
| `residue_propagation` | Thm *Residue enables the next commitment*; Thm *Strict decrease*; Cor *Termination* | the **biconditional** ρ>0 ⟺ a record-increasing step exists, re-checked at every step; each commitment drops ρ by exactly w(e), hence ≥ β; propagation ends at ρ=0 within ⌈σ/β⌉ steps |
| `fixed_point` | Thm *Fixed point / identity / zero reducible residue*; Cor *Instantaneity*; Thm *A resting entry is a fixed point* | the **three-way equivalence** (i)⟺(ii)⟺(iii) checked pairwise; zero-step ⟺ output = input; residue history non-increasing; re-running P from the fixed point commits nothing |
| `sufficiency` | Thm *No single contact suffices*; Thm *Three is minimal*; Rem *bound is on cardinality, not shape* | K₁ and P₂ not robust; C₃ robust; **P₃ not robust**; exhaustive graph-atlas search confirms no robust graph on 1 or 2 vertices and at least one on 3; every realised robust family has size ≥ 3 |
| `transverse` | Thm *Refining expansions leave the floor fixed*; Thm *Adjoining raise support*; Cor *Invariance under both indices* | σ exactly constant across all refining stages; σ never falls under adjoining stages; β\* ≥ β; commitments **outside** cut(S\*(v)) leave ρ(v) unchanged |
| `visit_vector` | Thm *Componentwise monotonicity*; Thm *refines the record*; Thm *Recurrence*; Cor *Resemblance is not identity* | components never decrease and ‖c‖₁ grows by 1 per step; ‖c‖₁ = n+1; a **witness** pair with equal record and distinct visit vectors; at every recurrence d = j−i > 0 with equal terminus |
| `unrolling` | Con/Thm *Unrolling*; Cor *finite structure, unbounded trace* | the unrolling is a tree (checked by `nx.is_tree` and the edge count); unique parent; a reachable cycle forces strict growth with depth; labels repeat |
| `witness_hoist` | Thm *No fabricated placement*; Cor *witness law is record monotonicity*; Thm *Hoisting before resolution*; Cor *Two phases* | a handle **is** the initial segment; not valid at any other terminus; extension strictly dominates in ‖c‖₁; resolve-before-hoist resolves 0 references, hoist-then-resolve resolves all, interleaving admits failure |
| `succession` | Thm *Succession by foreclosure*; Cor *Direction* | availability is a function of (Γ, K) alone and not of the last edge committed; the last edge is never re-offered; mutual availability grows the record rather than returning; the graph carries no orientation |

## Notes on faithfulness

- **Biconditionals are checked both ways.** `residue_iff_next_step` is re-evaluated
  at *every* step of *every* propagation, not once per item; likewise the three-way
  equivalence in `fixed_point` is checked as three separate pairwise identities.

- **Minimality is checked by exhibiting failures, not asserted.** `sufficiency`
  searches the whole graph atlas for k = 1..5 and confirms the robust count is
  0, 0, ≥1 — so "three" is the least cardinality admitting robustness, rather
  than a number the code was told.

- **Mutual support requires an edge.** The first run of this suite *failed*
  `sufficiency` on every instance, because the paper's original definition said
  only "H_F remains connected after deleting any one vertex", and K₁ is connected
  — making P₂ robust and the minimal cardinality two. The definition in the paper
  was corrected (mutual support now requires connected **and at least one edge**),
  since mutual support is a relation between members and a family with no related
  pair supports nothing. `Rem (Why an edge is required)` records this.

- **σ is defined from the cut edge set.** `networkx.minimum_cut` returns a flow
  value together with a partition recovered from the residual graph; on ~0.02% of
  weighted instances the two disagree in the last bits of floating point. σ is
  therefore taken to be the weight of the returned edge set, so cut and value are
  consistent by construction — which is what every residue computation needs. The
  disagreement rate is recorded per instance as `solver_disagreements` (1 item
  across the 300-instance sweep) rather than hidden.

- **`unrolling` samples the parent check.** The unrolling is exponentially large;
  the unique-parent property is uniform over its nodes, so it is checked on a
  sample of 200 when the tree exceeds that size. Tree-ness itself is checked on
  the whole tree.

## Panels

| Panel | Charts |
|---|---|
| `panel_1.png` | **A** 3D σ vs items vs cut size with the floor plane · **B** survival of σ/β · **C** residue descent curves · **D** steps vs ⌈σ/β⌉ (log–log) |
| `panel_2.png` | **A** exhaustive robustness census by k · **B** refining vs adjoining stagewise σ · **C** the same in 3D, per instance · **D** realised support-family sizes, robust vs not |
| `panel_3.png` | **A** record vs walk length · **B** visit distance vs step gap at recurrences · **C** 3D per-item visit growth · **D** unrolling size vs depth, coloured by cycle rank |

The panel-2 **B** result is the sharpest: the refining mean is `1.000000` at every
one of nine stages, while the adjoining mean climbs to `2.27`.
