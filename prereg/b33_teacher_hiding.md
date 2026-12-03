# Batch 33: a learner taught only by what it can sense; selection vs drift on the learning rate; a powered hiding test. PRE-REGISTRATION
(written from 09:37:17 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b33_teacher_hiding.sha256)

**Why.** Paper 12 red-team review 1 found four problems:
- **M2:** batch 19's learner is taught by the hidden toxicity map, which agents cannot perceive, so it is closer to
  an oracle than to learning.
- **M4:** "lr evolves" is not separated from drift.
- **M1:** the hiding test was underpowered and outlier-driven.
- **m2:** the cross-host check never exercised the learning code.

The lead (12-03) set paper 12's headline on arm (e), a learner taught by a signal the agent actually has, compared
with a low-mutation gene. The privileged-teacher arms become an upper bound.

**G25.** As batches 19 and 23 (Hinton & Nowlan 1987; Mayley 1996, 1997). No new literature claim.

## Simulator and launcher
- **sim2_b7.py = sim2_b6.py + Config2.sd_teacher:**
  - **"quality"** (default): sim2_b6 exactly.
  - **"bite":** the offset updates only for agents that bit a plant this step.
    - The teaching signal is the UNDELAYED type sign of the bitten cell's plant: what the agent tastes. The type
      sign is a signal the agent has; its own percept channel F[0] under st_mask is exactly that sign.
    - The prediction is the agent's DELAYED type-sign percept plane, sampled at x − s·k (sd_k steps old). The update
      rule is otherwise as batch 19.
    - It runs once per world step, before the pending move, so the agent stands on the cell it sensed. No random
      numbers are drawn.
  - **"none":** the offset is never updated, so the lr gene evolves neutrally (the drift reference).
- **j2b12.py = j2b11.py on sim2_b7, plus three arms:**
  - sd4v_lrnB: bite teacher; s0 fixed 0; lr evolvable from 0 with mutation SD 0.01.
  - sd4v_lrnull: teacher none; otherwise as sd4v_lrn.
  - sd4v_m01: genetic s with mutation SD 0.01, founders 0; otherwise sd4v.
  - j2b12.py is registered in remote_pool's J2S, and the batch runs in FRESH pools. cfg_guard is installed.
- **Verified before freezing:**
  - j2b11 vs j2b12, sd4v_lrng and sd4v, _smk, 600 steps: log.csv cmp-identical.
  - Config echo for every arm: mut_mask, sd_teacher and sd_learn are as intended.
- **Disclosure (smoke, _smk, 600 steps; the only new-arm output seen before freezing):**

  | Arm | se | se_sd | lr | ill |
  |---|---|---|---|---|
  | lrnB | 0.30 | 0.47 | 0.017 | 0.239 |
  | lrnull | 0 (offset never moves) | 0 | 0.008 | 0.287 |
  | m01 | s −0.01 | 0.04 | – | 0.289 |

## Arms and runs (k 4, drift +1 cell / 4 steps; 100 generations, generation-matched; FRESH seeds)
| Arm | What | Seeds |
|---|---|---|
| sd4v | genetic s, mutation SD 0.1 (paper 5) | _b33s00..29 |
| sd4v_lrng | genetic s0 + learned offset, quality teacher (batch 23) | _b33s00..29 |
| sd4v_lrn | learned only, quality teacher (privileged upper bound) | _b33s00..09 |
| sd4v_lrnB | learned only, BITE teacher (arm e) | _b33s00..09 |
| sd4v_lrnull | lr gene evolving, no learning (neutral reference) | _b33s00..09 |
| sd4v_m01 | genetic s, mutation SD 0.01, founders 0 (arm c) | _b33s00..09 |
| sd4v_f0 / sd4v_fv | s fixed 0 / 0.25 (gap references) | _b33s00..09 |

**Hosts:** PIT and nucbox, both j2 amd class; runs/b33_queue_pit.json and runs/b33_queue_nuc.json, disjoint.

**Registered byte checks:**
- sd4v_lrn_b19s7 (a batch 19 learning-arm run made on PIT) is re-run on nucbox with j2b9 as
  sd4v_lrn_b19s7_nucchk.
- sd4v_lrnB_b33s00 (nucbox) is re-run on PIT as sd4v_lrnB_b33s00_pitchk.
- Both must be byte-identical. If either differs, the batch is reported per host.

## Readouts (b33_score.py; late = t ≥ t_end/2)
ill; s_sd_late (the within-population SD of the gene s0); lr_late; s_end.

## Predictions (bootstrap over seeds, B 10000, seed 12345; HIT = registered direction with the 95% CI excluding 0)
| ID | Prediction | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | MEDIAN paired s_sd_late: lrng − sd4v > 0 (n 30; bootstrap CI of the median) | learning hides genetic variation (outlier-robust, powered) | 0.60 |
| **P-2 (primary)** | ill: f0 − lrnB > 0 | learning from bite taste reduces the delay's cost | 0.65 |
| **P-3 (primary)** | ill: m01 − lrnB > 0 | bite-taste learning beats a low-mutation gene evolving from 0 | 0.40 |
| P-4 | lr_late: lrnB − lrnull > 0 | selection, not drift, raises lr (realistic teacher) | 0.55 |
| P-5 | lr_late: lrn − lrnull > 0 | the same with the privileged teacher | 0.75 |

**Reported, not predicted:**
- gap shares (f0 → fv) for every arm;
- s_end of m01 (does a low-mutation gene reach the drift speed from 0 in 100 generations?);
- the mean paired hiding difference;
- extinctions.

**Interpretation, fixed now:**
- Paper 12's headline rests on lrnB vs m01 (P-2, P-3). The quality-teacher arms are an upper bound.
- If P-2 misses, the paper says that learning from a signal the agent has did not work in this model.

## Manipulation check (designs/mancheck_b33.json)
- **Fields:** mut_mask, sd_k 4, sd_learn and sd_teacher per arm.
- **Differ pairs:** sd4v vs lrng, lrn vs lrnB, lrnB vs lrnull, sd4v vs m01.
- **Smoke (600 steps, one run per arm): PASSED** (22 field checks, 0 identical pairs).
- The gate is repeated, strict, on all scored runs.
