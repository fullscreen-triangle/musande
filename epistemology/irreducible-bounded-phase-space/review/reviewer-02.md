# Response to Reviewer 2

**Manuscript.** *The Irreducible Boundary of a Bounded Resolvable Space:
Individuation, Boundary Thickness, and the Resolution Floor*
**Journal.** International Journal of Topology
**Submitted.** 01 July 2026 · **Review received.** 17 August 2026
**Recommendation.** Minor revision

---

We thank the reviewer for an unusually precise report. Every one of the six
issues raised was reproducible, and each has been fixed. We are grateful in
particular for the page-and-theorem specificity, which made the typographic
defects straightforward to locate and confirm in the build log.

We note with appreciation the reviewer's remark that *"the distinction between
unconditional results and those depending on the self-applicability/closure
hypothesis is properly identified."* That distinction was the point we were most
concerned to get right, and we took care to preserve it when shortening the
abstract at the other reviewer's request.

---

## 1. Definition 3.1 — formula exceeds the column width

> *"On page 6, Definition 3.1, the displayed formula defining
> $\Sigma_{\mathcal P}(A)$ exceeds the column width and overlaps the text in the
> adjacent column. It should be reformatted."*

**Confirmed and fixed.** The defect was real and we had not detected it. The
build log records `Overfull \hbox (88.34984pt too wide) detected at line 433`;
extracting the text layer of the submitted PDF shows the two columns
overprinting one another, e.g. the string `cl(c)∩mecal(sur\eA)` — the formula
and the neighbouring column interleaved.

*Why it escaped us:* LaTeX reports an oversized `\[...\]` display as
`detected at line N` rather than the usual `in paragraph at lines N--M`, and it
does not halt the build. A compile that looks clean can still carry them.

**Change made.** The definition has been split into two displays: the separator
is now defined as a union over cells that *straddle* $A$, with the straddling
condition given as a separate short display on the following line. Both fit
comfortably within the column.

$$\Sigma_{\mathcal P}(A) = \bigcup\{\,c\in\mathcal P : c \text{ straddles } A\,\}$$

where a cell $c$ straddles $A$ when $\mathrm{cl}(c)\cap\mathrm{cl}(A)\neq\emptyset$
and $\mathrm{cl}(c)\cap\mathrm{cl}(\Omega\setminus A)\neq\emptyset$.

The content is unchanged. The definition now appears on page 5 rather than
page 6, the front matter having shortened; its number is unchanged.

---

## 2. Theorem 6.3 — displayed equivalence too long for the column

> *"On page 12, Theorem 6.3, the displayed equivalence is too long for the
> column and should be split or aligned differently."*

**Confirmed and fixed.** `Overfull \hbox (136.24637pt too wide) detected at
line 1004` — the largest of the three overflows.

**Change made.** The single-line chain
`A distinguishable ⟺ σ(A) > β_P(A), equivalently τ_P(A) < 1`
has been recast as an `aligned` environment with the two equivalences on
separate lines, aligned on `⟺`:

$$\begin{aligned}
A \text{ distinguishable} &\iff \sigma(A) > \beta_{\mathcal P}(A)\\
&\iff \tau_{\mathcal P}(A) < 1 .
\end{aligned}$$

This also reads better, since the two characterisations are now visibly
parallel rather than separated by an inline "equivalently".

---

## 3. Definition 9.1 — committed record extends into the neighbouring column

> *"On page 22, Definition 9.1, the definition of the committed record $M$
> extends into the neighbouring column and should be reformatted."*

**Confirmed and fixed.** `Overfull \hbox (85.69589pt too wide) detected at
line 1664`. The cause was a long `\text{...}` phrase inside the set-builder.

**Change made.** The prose has been lifted out of the display. The record is now
defined as $M := \#\,\mathcal C$ where $\mathcal C = \bigcup_i \mathcal C_i$,
with $\mathcal C_i$ the set of separator cells committed at step $i$ identified
in the following line of text. The display is now short, and the definition is
if anything more precise, since the union over steps is now explicit rather
than carried by the phrase "across all steps so far".

---

## 4. Inconsistent use of the boxed formula in Theorem 3.6

> *"Mathematical typography should be more homogeneous. In particular, the boxed
> inequality in Theorem 3.6 should either be presented without a box or the same
> convention should be used consistently for comparable central formulas."*

**Accepted.** A check of the source confirmed that `\boxed` occurred exactly
once in the entire manuscript, at line 497. The reviewer is right that this is
an inconsistency.

**Change made.** The box has been removed and the inequality
$\beta_{\mathcal P}(A) \ge \mu_{\min} > 0$ is now set as an ordinary display, in
the same style as every other central formula in the paper. We chose removal
over propagation because several comparably central results — Theorem 6.3,
Theorem 7.7, Theorem 9.2 — would each have required a box, which would have
made the paper busier without adding information.

---

## 5. Figures are too small to read comfortably

> *"The figures are relevant, but many graphical details are too small to read
> comfortably. Figures 1–6 should be enlarged and/or some four-panel figures
> should be separated into larger components."*

**Accepted.** All six figures were $1\times4$ rows spanning `\textwidth`, so in
a two-column layout each subplot received roughly a quarter of the page width.
Axis labels and tick values were consequently near the limit of legibility.

**Change made.** All six panels have been **re-rendered as $2\times2$ grids**
rather than $1\times4$ rows. Concretely, in `validation/make_panels.py`:

- figure geometry changed from `figsize=(18, 4.5)` to `figsize=(13, 10)`;
- every `add_subplot(1, 4, n)` changed to `add_subplot(2, 2, n)`;
- base font size raised from 9 pt to 13 pt, with axis labels at 14 pt and tick
  labels at 12 pt, now that each axes occupies roughly four times the area;
- output remains 300 dpi.

Each subplot's linear dimension therefore roughly doubles at the same printed
width. The inclusion width was set to `0.93\textwidth` so that the taller floats
sit comfortably on the page.

The subpanel labels **(A)–(D)** are unchanged and are preserved in reading
order. To remove any ambiguity introduced by the new arrangement, a sentence has
been appended to each of the six captions:

> *Panels are arranged in a $2\times2$ grid and labelled (A)–(D) in reading
> order: top-left, top-right, bottom-left, bottom-right.*

No figure content, data, or caption text was otherwise altered; the underlying
numbers are the same validated model output as in the submitted version. The
previous $1\times4$ renderings and the previous generator have been retained in
the repository (`figures/panel_*.png.v1`, `validation/make_panels.py.v1`) should
the editor prefer the original layout.

---

## 6. Final check of displays, figures, and column breaks

> *"A final check of displayed equations, figures, and column breaks is
> recommended to ensure a more uniform presentation."*

**Done, and verified mechanically rather than by eye.** The submitted version
contained five horizontal overflows: the three the reviewer identified
(88.3 pt, 136.2 pt, 85.7 pt) and two marginal ones of 1.79 pt and 2.33 pt in
running text on page 18 that the reviewer did not flag. We repaired the latter
two as well, by minor rewording in the proof of Theorem 7.7 and in
Proposition 7.13 — no mathematical content was affected.

The revised manuscript now compiles with:

| Check | Submitted | Revised |
|---|---|---|
| Overfull `\hbox` (column overflow) | **5** | **0** |
| Undefined references | 0 | **0** |
| Undefined citations | 0 | **0** |
| Pages | 26 | 27 |

The one-page increase is the net of the new §11.3 and the extended Remark 6.7
(both requested by the other reviewer) against the shortened abstract and the
removed table of contents.

---

## Summary of changes

| # | Reviewer point | Location (revised) | Action |
|---|---|---|---|
| 1 | Def. 3.1 formula overflows column | Def. 3.1, p. 5 | Split into two displays via a *straddles* predicate |
| 2 | Thm 6.3 equivalence too long | Thm 6.3, p. 12 | Recast as `aligned`, two lines on `⟺` |
| 3 | Def. 9.1 record overflows column | Def. 9.1, p. 22 | Prose lifted out of the display; union over steps made explicit |
| 4 | Boxed formula inconsistent | Thm 3.6, p. 5 | `\boxed` removed (it was the only one in the paper) |
| 5 | Figures too small | Figs 1–6 | Re-rendered $1\times4 \to 2\times2$, fonts enlarged, reading order stated in captions |
| 6 | Final typographic check | throughout | All 5 overflows eliminated, including 2 the reviewer did not flag |

Theorem, definition, and section numbering is unchanged throughout, so all
cross-references in the report resolve against the revised manuscript. We
believe every point raised has been addressed and are grateful for the care the
report reflects.
