# Batch 19 results (scored 2026-12-03 07:02:54 PIT clock): a learned extrapolator evolves and beats the genetic one

## Gates
- **Hashes:** all OK.
- **Runs:** 60 of 60; none extinct.
- **Manipulation gate:** PASSED, strict (mut_mask per arm, sd_learn / sd_lr_max, sd_k / sd_drift / sd_gene; 0
  identical pairs).
- **Hosts:** nucbox (49 runs) and PIT (11), the same verified j2 class. The cross-host byte check is identical (A1).
  Deviation A2: PIT's unstarted jobs were moved to nucbox, and its running jobs finished on PIT.

## Confirmatory (10 seeds; bootstrap 95% CI)
| ID | Contrast | Mean [95% CI] | pos | Verdict |
|---|---|---|---|---|
| **P-1** | lr_late(lrn), CI lower > 0.005 | 0.069 [0.067, 0.072] | – | **HIT** |
| **P-2** | ill: genetic sd4v − learned lrn | +0.070 [+0.068, +0.071] | 10/10 | **HIT** |
| P-3 | ill: sd4v − lrnfix (lr 0.02) | +0.071 [+0.068, +0.073] | 10/10 | HIT |
| P-4 | spread: sd4v − lrn | +0.096 [+0.084, +0.108] | 10/10 | HIT |
| P-5 | lr_late(lrng), CI lower > 0.005 | 0.083 [0.080, 0.087] | – | HIT |

| Arm | genetic s (paper 5) | learned (lr evolves) | learned + genetic | learned, lr fixed 0.02 | s fixed 0.25 | s fixed 0 |
|---|---|---|---|---|---|---|
| illness | 0.243 | 0.173 | 0.179 | 0.172 | 0.163 | 0.298 |
| share of gap closed (exploratory) | 41% | 92% | 88% | 93% | 100% | 0% |
| spread of effective s | 0.221 | 0.125 | 0.269 | 0.061 | 0 | 0 |
| effective s at end | 0.253 | 0.256 | 0.273 | 0.213 | – | – |
| learning rate | – | 0.069 | 0.083 | 0.02 | – | – |

## Reading
- From founders that cannot learn (lr 0), a learning rate evolves within 100 generations. The learners then close
  92% of the delay's illness cost, against 41% for paper 5's genetic extrapolation locus.
- Learning cuts the spread (0.22 → 0.12), consistent with batch 16: the genetic arm's shortfall is spread load, and
  per-life learning pulls each individual towards the drift speed.
- When both the gene and the learning rate evolve (lrng), learning still evolves and illness stays low. The spread
  of effective s is wider there (0.27), yet costs little, so the learned offset may compensate for genetic
  variation. Exploratory; not tested.
- **Design history (disclosed in the prereg):** a first teaching signal (food at one's own cell) was biased by the
  agent's own eating and drove s to the clamp. Learning from the plant-quality map fixed that.
