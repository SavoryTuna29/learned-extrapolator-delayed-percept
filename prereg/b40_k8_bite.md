# Batch 40: the bite-taste teacher at k 8, and a k 4 vs k 8 hiding contrast for it. PRE-REGISTRATION (addendum to batch 33)
(written from 15:05:14 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b40_k8_bite.sha256)

**Why.** Paper 12 reports that at k 8 learning concentrates the gene rather than hiding it (batch 32). That result
used the privileged quality-map teacher, so paper 12 makes no k 4 vs k 8 claim. Batch 33 showed the bite-taste
teacher works at k 4. The lead (12-03) approved this run on these terms:
- it does not hold paper 12;
- if it misses or is indeterminate, paper 12 says so and still makes no k-contrast claim for the bite teacher;
- nothing is reworded after the result.

**G25.** As batches 19, 23, 32 and 33 (Hinton & Nowlan 1987; Mayley 1996, 1997). No new literature claim.

## Launcher: j2b13.py = j2b12.py (frozen in batch 33) + 5 arms
- **New arms:**
  - sd4v_lrngB: k 4, genetic s0 + bite learning;
  - sd8v_lrnB: k 8, bite learning only, s0 fixed 0;
  - sd8v_lrngB: k 8, genetic s0 + bite learning;
  - sd8v_f0 and sd8v_fv: k 8, s fixed at 0 and at 0.25.
  - Each is batch 32's or batch 33's arm with sd_teacher = "bite" and/or sd_k = 8.
- **Verified before freezing (PIT, _smk, 600 steps):** j2b13 vs j2b12, arms sd8v_lrng and sd4v_lrnB: log.csv
  cmp-identical. sd4v_lrnB was re-checked after the last edit.
- **Config echo:** sd_k, sd_teacher and mut_mask are as intended for all 7 arms.

## Runs (nucbox only, j2 amd class as batch 33; 100 generations, generation-matched; 80 jobs)
| Arm | Seeds | Notes |
|---|---|---|
| sd8v, sd8v_lrnB, sd8v_lrngB, sd8v_f0, sd8v_fv | _b40s00..09 (10, FRESH) | as batch 32's n |
| sd4v_lrngB | _b33s00..29 (30) | paired with batch 33's sd4v runs on the same tags |

- sd4v_lrngB is paired with batch 33's sd4v (same launcher path; j2b13 = j2b12 for sd4v). Batch 33's cross-host
  checks were byte-identical, and those runs are reused, not re-run.

## Readouts (b40_score.py; as batch 33: late = t ≥ t_end / 2; ill, s_sd_late, lr_late, s_end)

## Predictions (bootstrap over seeds, B 10000, seed 12345; HIT = registered direction with the 95% CI excluding 0)
| ID | Prediction | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | ill: sd8v_f0 − sd8v_lrnB > 0 (n 10) | taste learning reduces the delay's cost at k 8 | 0.55 |
| **P-2 (primary)** | s_sd_late: sd8v_lrngB − sd8v < 0 (n 10) | with the taste teacher, learning concentrates the gene at k 8 (as batch 32) | 0.55 |
| P-3 | ill: sd8v − sd8v_lrngB > 0 (n 10) | taste learning + gene beats the gene alone at k 8 | 0.60 |
| P-4 | MEDIAN paired s_sd_late: sd4v_lrngB − sd4v > 0 (n 30) | with the taste teacher, learning hides genetic variation at k 4 | 0.45 |

**K-contrast rule, fixed now:**
- Paper 12 may state "with the taste teacher, learning hides genetic variation at k 4 and concentrates it at k 8"
  ONLY if P-2 and P-4 both HIT. The scorer prints K_CONTRAST = claim / no claim.
- Otherwise the paper reports the verdicts and makes no k-contrast claim for the bite teacher.
- P-1 or P-3 missing means the paper says the taste teacher did not reduce illness at k 8.

**Reported, not predicted:** all cells, the gap shares at k 8 (f0 → fv), lr_late and extinctions.

## Manipulation check (designs/mancheck_b40.json)
- **Fields:** mut_mask, sd_k, sd_learn and sd_teacher, per arm.
- **Differ pairs:** sd8v vs lrngB; lrnB vs f0; lrnB vs lrngB; f0 vs fv; sd4v vs sd4v_lrngB.
- **Smoke: PASSED** (600 steps, one run per arm; 20 field checks, 5 pairs, 0 identical).
- **Scorer smoke:** run on those smoke runs with one tag per arm. It prints only "written". Its output keys were
  checked; no verdict or value was read.
- No smoke readout was inspected.
- The gate is repeated, strict, on all scored runs.
