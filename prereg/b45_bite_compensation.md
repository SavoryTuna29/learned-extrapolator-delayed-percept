# Batch 45: compensation with the bite teacher, and the heavy tail of effective s (paper 12 gaps). PRE-REGISTRATION
(freeze time = the git commit that adds designs/b45_bite_compensation.sha256; PIT clock, 2026-12-03)

**Why.** Paper 12 v2 (published 2026-12-03) names two open gaps:
- §6 and §7: "compensation has not been tested with the bite teacher";
- §7: review 1 asked for the heavy tail of effective s among old agents (the share at the clamp) to be
  characterised.

The lead (12-03, overnight) pre-approved follow-ups that close gaps in published papers. This batch closes both with
fresh seeds. It is an addendum to paper 12, not a new line.

## G25
As paper 12: Hinton & Nowlan (1987); Mayley (1996, 1997). No new literature claim.

## Launcher: j2b14.py = j2b13.py (frozen in batch 40) + 4 log columns among old agents (age ≥ 200 steps)
- **New columns:**
  - clamp_old: the share with effective s at a clamp bound (se ≤ −0.999 or ≥ 1.999);
  - dev_p50_old, dev_p90_old, dev_p99_old: quantiles of |se − 0.25|.
- They are appended after the existing columns. Nothing else changes.
- **Identity check (PIT, before freezing):** arm sd4v_lrngB, tag _smk45, 600 steps. j2b14's log.csv equals j2b13's
  in every existing column, and diag.csv is byte-identical.

## Design
- **Arms (k = 4):**
  - sd4v: gene only;
  - sd4v_lrnB: bite learning only;
  - sd4v_lrngB: gene + bite learning;
  - sd4v_lrng: gene + privileged learning (replication anchor for batch 23).
- **Seeds:** fresh _b45s00..19 (20 per arm), paired across arms.
- **Run:** 100 generations, generation-matched, the 40,000-step cap as before.
- **Jobs:** 80 (runs/b45_queue.json), on nucbox and PIT. Both are j2 amd class, and batch 33's cross-host checks
  were byte-identical.
- **Readouts (b45_score.py, as batch 23):** late = t ≥ t_end / 2.
  - corr = corr_s0_d_old;
  - dev_gap = s0_dev_old − se_dev_old;
  - ill;
  - tail readouts as above;
  - corr_null = −s0_sd_old / √(s0_sd_old² + se_sd_old²), the correlation expected if effective s were unrelated to
    the gene (paper 12 R.coupling).

## Predictions (bootstrap over seeds, B 10000, seed 12345)
| ID | Prediction | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | corr (lrngB) mean < 0, CI upper < 0 | with the bite teacher, each old agent's learned offset counters its gene error | 0.85 |
| **P-2 (primary)** | dev_gap (lrngB) > 0, CI lower > 0 | old agents' effective s is nearer the drift speed than their gene: compensation with a sensed teacher | 0.65 |
| P-3 | ill: lrngB − lrnB (paired), CI upper < 0.015 | the gene's spread costs little when bite learning is present | 0.60 |
| P-4 | dev_gap (lrng) > 0, CI lower > 0 | replication of batch 23 P-3 (privileged teacher) | 0.90 |

- **Reported, no verdict:**
  - corr − corr_null per learning arm. As paper 12 notes, corr alone is near its by-construction value under
    erasure, so P-1 alone does not show graded compensation.
  - The compensation share dev_gap / s0_dev_old.
  - The tail readouts (clamp_old and the |se − 0.25| quantiles) per learning arm.
  - dev_gap lrngB − lrng; illness per arm; extinctions.

## Readings (fixed now)
- **P-2 HIT:** paper 12 may say that compensation (old agents' effective extrapolation nearer the drift speed than
  their genes) also occurs with the bite teacher at k = 4.
- **P-2 miss:** paper 12 says compensation was not shown with the bite teacher.
- **The heavy tail** is reported descriptively, answering review 1, with no claim beyond the numbers.

## Manipulation check (designs/mancheck_b45.json; strict, before scoring)
- **Fields per arm:** mut_mask, sd_k, plus sd_learn and sd_teacher where the arm sets them (13 fields).
- **Pairs that must differ:** sd4v vs lrngB, lrnB vs lrngB, lrngB vs lrng (0 byte-identical allowed).
- **Smoke (PIT; unscored tags _smk45a/b, 600 steps, copied into the scored directory names in a scratch root):**
  mancheck PASSED (13 fields, 3 pairs, 0 identical). The scorer ran end to end. No verdict or value was read.

## Deviations policy
Any deviation is recorded in b45_RESULTS.md. Run commits are recorded per arm, and `git diff` from the freeze is
checked for every imported module.
