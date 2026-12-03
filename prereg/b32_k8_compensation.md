# Batch 32: does per-life learning compensate gene error at the harder delay k = 8? PRE-REGISTRATION
(written from 09:14:21 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b32_k8_compensation.sha256)

**Why.** For paper 12 (candidate). Batch 23 (k 4) found strong individual compensation: corr(s0, d) among old
agents was −0.79. It found no population-level hiding of genetic variation. The lead (12-03) asked for a fresh-seed
replicate at another delay. k = 8 is paper 5's harder case (batch 1a addendum).

**G25.** As batch 23: Hinton & Nowlan 1987; Mayley 1997 (the hiding effect); the plasticity-masking literature. No
new literature claim.

## Launcher: j2b11.py = j2b10.py (frozen in batch 23) + two arms, nothing else
- **New arms:**
  - sd8v_lrn: learned extrapolation only, k 8, drift 0.25.
  - sd8v_lrng: genetic s0 plus learned offset.
  - Both use the batch 19 settings (sd_learn, sd_lr_max 0.1, M_LR) with sd_k 8.
- **sd8v** (genetic s only, k 8) is the existing arm.
- **Verified before freezing:**
  - j2b10 vs j2b11, sd4v_lrng, _smk, 600 steps: log.csv cmp-identical.
  - Config echo: sd8v_lrng has sd_k 8, sd_drift 4, sd_learn True, and 22 mut_mask entries; sd8v_lrn has 21 (M_LR);
    sd8v has 21 (M_SD) and no sd_learn.
  - cfg_guard is installed, as in j2b10.
  - j2b11.py is registered in remote_pool's J2S, and the batch runs in a FRESH pool.

**Disclosure (smoke _smk, 600 steps):** in sd8v_lrng, corr(s0, d) among 19 old agents was −0.999. The priors were
written after this.

## Arms and runs
- sd8v, sd8v_lrng and sd8v_lrn; 10 FRESH seeds (_b32s0..9); 30 runs.
- 40000 steps / 100 generations, worlds 1, as batch 23.
- **Host:** nucbox (j2 amd class), pinned (runs/b32_queue_nuc.json).

## Predictions (b32_score.py; late = t ≥ t_end/2; bootstrap over seeds, B 10000, seed 12345; extinct runs dropped and counted)
| ID | Prediction | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | corr(s0, d) among old agents (lrng) < 0, CI upper < 0 | compensation replicates at k 8 | 0.85 |
| **P-2 (primary)** | old agents: \|s0 − 0.25\| − \|se − 0.25\| > 0 (lrng) | effective extrapolation is nearer the drift speed than the gene | 0.80 |
| P-3 | gene spread s_sd: lrng − sd8v > 0 (paired) | hiding effect, re-tested at the harder delay | 0.35 |
| P-4 | illness: lrng − sd8v < 0 (paired) | learning lowers illness at k 8 | 0.75 |

## Manipulation check (designs/mancheck_b32.json)
- **Fields:** mut_mask per arm; sd_k 8; sd_learn in the learning arms.
- **Differ pairs:** sd8v vs sd8v_lrng, and sd8v_lrng vs sd8v_lrn.
- **Smoke (600 steps, one run per arm): PASSED** (8 field checks, 0 identical pairs).
- The gate is repeated, strict, on all 30 runs.
