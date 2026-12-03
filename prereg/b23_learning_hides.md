# Batch 23: does per-life learning hide and compensate genetic variation in the extrapolation gene? PRE-REGISTRATION
(written from 07:06:16 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b23_learning_hides.sha256)

For paper 12 (candidate). Lead (12-03): check batch 19's exploratory P-5 reading on fresh seeds before drafting.
**Batch 19 basis (disclosed, exploratory):** with both the gene and the learning rate evolvable (lrng), the GENE's
within-population SD was 0.258 against 0.221 with the gene only (sd4v). Illness stayed low (0.179 vs 0.243).

## G25 (standard web search, 2026-12-03)
- Hinton & Nowlan 1987: learning guides evolution (the Baldwin effect); the learning ability is easily selected.
- Mayley 1997: the "hiding effect". Strong learning can shield genotypic differences from selection and slow
  genetic convergence.
- Recent: plasticity masking genetic variation ("Mayr effect"); learning can change the course of evolution
  ("Baldwin veering"); stagnation of genetic assimilation once behaviour can be learned.
- Paenke et al. 2007 (influence of learning on evolution) was not found by this search.
- **Our test:** within-population compensation at the level of the individual (learned offset against own gene
  error), plus the population-level hiding, in an evolving simulation with a delayed percept.

## Launcher
j2b10.py = j2b9.py (frozen in batch 19) + log columns among OLD agents (age ≥ 200 steps), and nothing else:
- n_old;
- s0_dev_old = mean |s0 − 0.25|, se_dev_old = mean |se − 0.25|;
- corr_s0_d_old = corr(gene s0, learned offset d);
- s0_sd_old, se_sd_old.
Verified: every shared log column equals j2b9's (1200-step smoke).

**Disclosure (smoke, seed _smk / _b23s0, 1200 steps, about 15 generations):**
- corr(s0, d) among old agents −0.99 (_smk) and −0.77 (_b23s0);
- old agents' |se − 0.25| 0.005 vs |s0 − 0.25| 0.117 (_smk).
The priors were written after these.

## Arms and runs
- sd4v (genetic only), sd4v_lrng (gene + learned offset), sd4v_lrn (learned only, s0 fixed 0), as in batch 19.
- 10 FRESH seeds (_b23s0..9), 30 runs, k 4 with drift, 40000 steps / 100 generations.
- **Host:** nucbox (j2 amd class), pinned (runs/b23_queue_nuc.json).

## Predictions (b23_score.py; late = t ≥ t_end/2; bootstrap over seeds, B 10000, seed 12345)
| ID | Prediction | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | gene spread s_sd: lrng − sd4v > 0 | learning hides genetic variation from selection (hiding effect) | 0.7 |
| **P-2 (primary)** | corr(s0, d) among old agents (lrng) < 0, CI upper < 0 | each agent's learned offset cancels its own gene error | 0.9 |
| P-3 | old agents: |s0 − 0.25| − |se − 0.25| > 0 (lrng) | effective extrapolation is nearer the drift speed than the gene | 0.9 |
| P-4 | illness: lrng − lrn, CI upper < 0.015 | the extra genetic spread costs little when learning is present | 0.55 |
HIT = registered direction with the 95% CI excluding 0 (P-4 is a bound). Extinct runs are dropped and counted.

## Manipulation check (designs/mancheck_b23.json)
- **Smoke, before freezing:** PASSED (mut_mask per arm, sd_learn, sd_k; sd4v ≠ lrng ≠ lrn).
- **Gate, before scoring:** the same on all 30 runs, strict.
