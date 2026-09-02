# S-Entropy — presentation deck

Self-contained interactive deck. **No build step.** Open `index.html` in a
browser, or serve the folder:

    python -m http.server 8000

Requires internet on first load (D3 v7 from cdnjs).

## Controls

| Key | Action |
|---|---|
| `→` / `←` | next / previous slide |
| `space` | advance one reveal step within a slide |
| `backspace` | step back |
| `m` | contents menu |
| `esc` | close menu |

## The 17 slides

**Foundations** — nothing assumed
1. Title + roadmap
2. **The question** — pilot and passenger, disjoint evidence, identical action
3. **What is S-entropy?** — the plain answer, before any machinery
4. **Graph, cut, minimum cut** — the three words defined, with a live graph
5. **A pendulum, three ways** — oscillation = category = partition
6. **One entropy, three routes** — three formulas, one number (3.000, then 2.847)

**The derivation**
7. **The floor** — drag to try to make a separation cheap; you cannot
8. **Regional** — click nodes vs the bridge; cheapest cut is a region
9. **Why three** — four invariants; three graded, one binary
10. **Coordinates** — drawn ÷ available; rotatable cube, 140 points at D=9
11. **Floor = metric** — coordinates never reach the divergent boundary
12. **No privileged level, concretely** — the three-step proof, pendulum→factory
13. **Recursion** — zoom out; same formula, no aggregator

**The payload**
14. **Closure** — toggle catalysts; threshold met, not closed
15. **Blindness** — shuffle provenance, flip truth; verdict unchanged
16. **Society** — the three cases resolved
17. **Limits** — what is *not* claimed, plus falsifier evidence

## Presenting notes

- Slides 3, 4, 9, 10 are the ones to drive **live**. Let the audience
  suggest what to toggle — the verdict is computed, not scripted.
- Slide 10 is the payload. Flip truth values and let the "CLOSED → commits"
  line stay unchanged for a beat before speaking.
- Slide 12 exists to be shown, not skipped. The open questions
  (`ax:sampling`, availability) are the honest answer to "what don't you know?"

All chart mathematics is computed from the same definitions as the papers
(cut cost, branching data, coordinates, reach, closure) — nothing is drawn
by hand.
