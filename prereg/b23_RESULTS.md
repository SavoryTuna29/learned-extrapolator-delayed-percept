# Batch 23 results (scored 2026-12-03 09:10:05 PIT clock): learning compensates individual gene errors but does not hide genetic variation

- **Gates:** all registered hashes OK; 30 of 30 jobs done on nucbox. Manipulation gate PASSED (0 identical pairs).
  0 extinct runs.
- **P-1 miss (primary):** gene spread s_sd, lrng − sd4v = +0.012 [−0.045, +0.048], 8/10 positive. No detectable
  hiding effect.
- **P-2 HIT (primary):** corr(s0, d) among old agents (lrng) = −0.79 [−0.80, −0.78]. Each agent's learned offset
  cancels its own gene error almost one for one.
- **P-3 HIT:** |s0 − 0.25| − |se − 0.25| = +0.150 [+0.144, +0.156]. Effective extrapolation is much nearer the
  drift speed than the gene.
- **P-4 HIT (bound):** illness lrng − lrn = +0.008 [+0.005, +0.011]. The upper bound is below 0.015, so the extra
  genetic spread costs little.
- **Cells:**

  | | sd4v | sd4v_lrng | sd4v_lrn |
  |---|---|---|---|
  | illness | 0.246 | 0.182 | 0.174 |
  | s_sd_late | 0.250 | 0.262 | 0 (gene fixed) |

- **Reading for paper 12 (b19):**
  - The learned extrapolator does compensate at the level of the individual (P-2, P-3).
  - That compensation does not relax selection enough to widen the gene distribution within this horizon (P-1).
  - So "learning hides genetic variation" is not supported. "Learning cancels each agent's genetic error" is.
