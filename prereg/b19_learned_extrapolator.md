# Batch 19: does a LEARNED extrapolator evolve to compensate a sensory delay, and does it beat the genetic one? PRE-REGISTRATION
(written from 04:12:10 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b19_learned_extrapolator.sha256)

Lead's queue item 5. Paper 5: with a 4-step delay on the food percept and a drifting field, a single genetic
extrapolation gene s evolves to the right mean (0.264 vs the drift speed 0.25), but individuals spread around it (SD
0.26). That spread costs illness ("spread load"; batch 16 tests its mutation origin). Here s is replaced by a
per-life LEARNED offset, with an evolvable learning rate.

**Disclosure (design iterations before freezing, all smoke runs on tag _smk / _b19s0, 1200–4000 steps).**
- A first rule taught from "food now at my cell". It drove s to the clamp (1.93): agents' own eating makes current
  food systematically lower than the delayed view, so the rule chased depleted cells.
- Teaching from the plant QUALITY map (drifts with the field, never eaten) removes that confound. Rates ≥ 0.1 still
  overshoot to the clamp.
- A fixed rate sweep (4000 steps): lr 0.001 → se 0.06; 0.005 → 0.16; 0.02 → 0.22 (SD 0.06, illness ≈ fv). So the
  rate is clamped to [0, 0.1], founders 0, mutation SD 0.01.
- The final smoke (1200 steps, seed _b19s0): lrn lr 0.038, spread 0.09, ill 0.217 vs sd4v spread 0.29, ill 0.264.
- The priors below were written after these smokes.

## G25
- Learned vs genetic compensation of sensorimotor delay: a known theme (predictive coding / forward models;
  the Baldwin effect: Hinton & Nowlan 1987).
- The specific test here: in an evolving population with a costly delay, does selection favour a learning rate,
  and does learned extrapolation remove the genetic spread load paper 5 found?

## Simulator and launcher
- sim2_b6.py = sim2_b5.py (frozen) + sd_learn. Effective s = clamp(s0 + d, −1, 2), where s0 is the inherited
  extrapolation gene. d starts at 0 at birth and is updated once per world step:
  d += lr·(q_now − q_pred)·∂q_pred/∂s at the agent's own cell.
  - q is the plant-quality map; q_pred is its sd_k-step-old value sampled at x − s·sd_k, linearly interpolated (as
    the food percept).
  - lr = gene hebb2[2,12,5] clamped [0, sd_lr_max 0.1].
  - No random numbers are drawn.
- j2b9.py = j2b8.py (frozen in batch 16) on sim2_b6 + arms + log columns se, se_sd (effective s), lr. cfg_guard
  installed.
- **Verified:** with sd_learn off, j2b9 sd4v_fv and sd4v equal j2b8 on every shared log column (1200 and 2400 steps).

## Arms (k 4, drift +1 cell / 4 steps, as paper 5; 10 seeds _b19s0..9, 40000 steps / 100 generations)
| Arm | Extrapolation |
|---|---|
| sd4v | genetic s only (paper 5; mutation SD 0.1, founders 0) |
| sd4v_lrn | learned only: s0 fixed 0, lr evolvable (founders 0, SD 0.01) |
| sd4v_lrng | learned + genetic: s0 and lr both evolvable |
| sd4v_lrnfix | learned, lr fixed 0.02 (positive control) |
| sd4v_fv / sd4v_f0 | s fixed 0.25 / 0 (paper 5's controls) |
**Hosts:**
- seeds 0–6 on nucbox (runs/b19_queue_nuc.json);
- seeds 7–9 on PIT after batch 16 (runs/b19_queue_pit.json).
The queues are disjoint. Both hosts are the j2 amd class, verified for j2b7 (b10b A2). Before scoring, one nucbox
job is re-run on PIT and byte-compared.

## Readouts (b19_score.py; late = t ≥ t_end/2)
ill; lr_late; sp_late (within-population SD of effective s: se_sd, or s_sd for sd4v); ef_end.

## Predictions (bootstrap over seeds, B 10000, seed 12345)
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | lr_late(lrn): CI lower > 0.005 | a learning rate evolves from 0 | 0.75 |
| **P-2 (primary)** | ill: sd4v − lrn > 0 | evolved learning beats the genetic extrapolator | 0.6 |
| P-3 | ill: sd4v − lrnfix > 0 | learning at a good fixed rate beats genes | 0.8 |
| P-4 | sp_late: sd4v − lrn > 0 | learning removes the spread | 0.75 |
| P-5 | lr_late(lrng): CI lower > 0.005 | learning still evolves when a genetic s is also available | 0.5 |
- Exploratory: the share of the f0 → fv illness gap closed per arm, and ef_end.
- Extinct runs are dropped and counted.

## Manipulation check (designs/mancheck_b19.json)
- **Smoke, before freezing** (1200 steps, seed _b19s0, all 6 arms): PASSED.
  - Each arm's full mut_mask is recorded (lr locus with SD 0.01 where evolvable).
  - sd_learn and sd_lr_max 0.1 in the learning arms; sd_k 4, sd_drift 4, sd_gene everywhere.
  - sd4v vs lrn, lrn vs lrng, lrn vs lrnfix, lrnfix vs f0: not identical.
- **Gate, before scoring:** the same on all 60 runs, strict.
