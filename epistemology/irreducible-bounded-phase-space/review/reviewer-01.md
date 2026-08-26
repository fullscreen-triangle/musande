# Response to Reviewer 1

**Manuscript.** *The Irreducible Boundary of a Bounded Resolvable Space:
Individuation, Boundary Thickness, and the Resolution Floor*
**Journal.** International Journal of Topology
**Submitted.** 01 July 2026 · **Review received.** 17 August 2026

---

We thank the reviewer for a careful and generous assessment, and in particular
for the observation about compactness variants, which has led to a new
subsection and which we regard as the most valuable suggestion we received. All
four comments are addressed below. Changes are keyed to the revised manuscript.

---

## 1. Compactness and paracompactness as research directions

> *"the first axiom played a vital and influential role in the work, from here,
> it can be developed into multiple types of compactness, as well as various
> types of paracompactness, in order to be advanced research paths for this
> topic."*

**Accepted, and acted upon.** This is a genuinely useful observation: the paper
uses compactness only through a single consequence, and the reviewer is right
that the surrounding hierarchy of covering properties is where the work
naturally continues.

**Change made.** Added **§11.3 "Directions"** (`sec:directions`), a new
subsection between Scope and Conclusion, setting out three concrete
continuations:

1. **Covering variants.** Compactness enters the paper only via the existence
   of a finite realisable partition at each resolution. The new text isolates
   the substantive question — under which covering hypothesis a minimum cell
   measure $\mu_{\min}>0$ remains available — and notes that Lindelöf and
   $\sigma$-compact settings are expected to distinguish a *local* floor,
   valid on each member of a cover, from the *global* floor obtained here.
2. **Paracompactness and refinement chains.** Axiom 1(BRS3) currently *posits* a
   refining chain of partitions. We note that paracompactness supplies locally
   finite open refinements of arbitrary covers, raising the question of whether
   a paracompact space admits a canonical such chain — which would demote BRS3
   from hypothesis to consequence. We further observe that a partition of unity
   subordinate to such a refinement would furnish a graded assignment on the
   separator, connecting this direction to item 3 below.
3. **Uniformity classes.** Countable compactness, sequential compactness, and
   uniformities with a countable base will in general yield different floors;
   classifying which results of §3, §6 and §8 are stable across that hierarchy
   would delimit the exact topological strength of the resolution floor.

We state explicitly in the new subsection that we regard this as the most
promising continuation of the present work and do not pursue it here.

---

## 2. The abstract is too verbose

> *"the abstract needs to be reviewed because it is too verbose."*

**Accepted.** The abstract was a single 493-word block, which is excessive.

**Change made.** Rewritten and shortened to **339 words** (a 31% reduction) and
broken into four paragraphs corresponding to the paper's four movements:
individuation and the floor; the three named theorems and the sorites; the
locating/visiting asymmetry and the self-reference obstruction; the two closing
theorems.

Nothing was dropped that a reader needs. All six named theorems are retained by
name, as is the explicit statement that the residue result depends on the
closure hypothesis while the positivity of the floor does not — a distinction
the second reviewer specifically commended, so we were careful not to lose it
in compression.

---

## 3. The table of contents should be folded into the introduction

> *"i believe there is no need to list the contents in the research paper;
> rather, they should be briefly incorporated into the introduction."*

**Accepted.** The reviewer is correct that the table of contents was redundant.

**Change made.** `\tableofcontents` removed. No replacement prose was required,
because the introduction already contained the material: **§1.2 "Summary of
results"** states each theorem with a forward cross-reference to its section,
and **§1.4 "Organisation"** already gives a prose roadmap naming every section in
order. The removal therefore eliminated a duplicate rather than losing a
navigational aid. A comment marking the deletion and pointing to §1.4 has been
left in the source.

---

## 4. Fuzzy sets and the work of Zadeh

> *"i did not notice the use of fuzzy sets and their effects as described by
> Zadeh; this should be clarified."*

**Clarified, with new text added.** We note respectfully that Zadeh (1965) was
cited in the original submission, in the two places where it is relevant:

- **§1.3 (Relation to existing work)**, listing degree and fuzzy theories among
  the responses to the sorites, alongside supervaluation (Fine; Keefe),
  epistemicism (Williamson), and Black's classical analysis;
- **Remark 6.7 (Relation to theories of vagueness)**, which positions the
  paper's account against degree theories explicitly: *"no many-valued truth
  (against degree theories)."*

The reference `zadeh1965` is present in the bibliography of the submitted
version. We therefore take the reviewer's request to be for a fuller
*clarification* of the relationship rather than for the addition of a missing
citation, and we have supplied one.

**Change made.** Remark 6.7 has been extended with a new passage stating
precisely why the fuzzy-set apparatus is not employed. In summary:

- A fuzzy set replaces the characteristic function $\chi_A\colon\Omega\to\{0,1\}$
  by a membership grade $m_A\colon\Omega\to[0,1]$, so indeterminacy is carried
  by the **values** a membership function takes at a point.
- Here membership remains **two-valued** — every region considered is
  $\mathcal{P}$-realisable, hence a union of cells, and a cell either belongs to
  a region or does not — and indeterminacy is carried instead by the
  **granularity of the domain** on which membership can be declared at all.
- The two devices are therefore not variants of one another. A graded membership
  function is defined pointwise and presupposes points as available arguments;
  Axiom 1(BRS2) denies exactly that, since an agent of finite resolution cannot
  name sub-cell sets (Definition 3.1).
- Our floor $\beta>0$ is a lower bound on the **measure** of a separator
  (Theorem 3.6), not on any membership grade, and is obtained by counting cells
  rather than by aggregating values.
- We add, in fairness to the suggestion, that a graded reformulation *is*
  available: the relative thickness $\tau_{\mathcal P}(A) =
  \beta_{\mathcal P}(A)/\sigma(A)$ of Theorem 6.3 can be read as a degree of
  indistinctness, with $\tau\ge1$ marking engulfment. We note this explicitly
  but do not adopt it, since nothing in the results requires it and doing so
  would obscure the paper's central point — that the obstruction is
  measure-theoretic rather than semantic.

We hope this addresses the reviewer's concern. We have not added a fuzzy-set
section as such, because the paper's thesis is that the sorites dissolves
*geometrically*; recasting it in graded terms would misrepresent the result.

---

## Summary of changes

| # | Reviewer point | Action | Location |
|---|---|---|---|
| 1 | Compactness / paracompactness directions | New subsection with three research directions | §11.3 `sec:directions` |
| 2 | Abstract too verbose | Rewritten, 493 → 339 words, four paragraphs | Abstract |
| 3 | Drop the table of contents | `\tableofcontents` removed; §1.4 already serves the purpose | Front matter |
| 4 | Clarify fuzzy sets / Zadeh | Remark 6.7 extended with an explicit comparison | §6, `rem:vagueness` (Remark 6.7) |

The manuscript now compiles with **0 undefined references, 0 undefined
citations, and 0 overfull boxes**. Length is 27 pages.
