# Batch 45 RESULTS: compensation also occurs with the bite teacher; the heavy tail of effective s characterised (paper 12 gaps)
**Erratum (2026-12-03, paper 12 v3 red-team pass):** Reading 1's reason for the higher share is backwards. The share is higher because the bite arm's residual deviation is about half the privileged arm's (0.018 vs 0.034), not because its genes deviate less; the smaller gene deviation explains the smaller absolute gap. Reading 2 also applies to P-2: it is erasure-type compensation among surviving old agents (paper 12 §6.2). The corr − corr_null cell for lrng is +0.016 (printed +0.017). Numbers otherwise unchanged.
(scored 22:59 PIT clock, 2026-12-03; prereg designs/b45_bite_compensation.md, frozen 440f679 at 19:25:56)

**Gates.**
- Hashes OK (11 files).
- Strict mancheck PASSED: 13 fields, 3 pairs, 0 byte-identical.
- 80/80 jobs on nucbox (PIT stayed dropped by the heavy-game guard all night), 0 failed, 0 extinct.
- **Deviation (disclosed):** 2 jobs ran at the freeze commit 440f6790; 78 at 4 later descendant commits.
  - Per arm:
    - sd4v: 440f6790 ×1, 375d0d2f ×4, bb4b4581 ×5, f0204201 ×10;
    - sd4v_lrnB: 440f6790 ×1, 375d0d2f ×4, bb4b4581 ×4, f0204201 ×11;
    - sd4v_lrngB: 375d0d2f ×5, bb4b4581 ×4, f0204201 ×11;
    - sd4v_lrng: 375d0d2f ×4, 8f76d9dd ×1, bb4b4581 ×4, f0204201 ×11.
  - `git diff` from 440f679 is empty, at every run commit, for every module j2b14 imports (j2b14, j2b13, j2b12,
    sim2_b7, sim2, sim, expR, f1_crossing, cfg_guard, r9_arena, archive, h2h_posctl, tournament), b45_score and
    mancheck. The founder specimen is a local, unversioned file, as in batch 40.

## Verdicts (bootstrap over 20 fresh seeds, B 10000, seed 12345; late = t ≥ t_end / 2; old = age ≥ 200 steps)
| ID | Prediction | Result [95% CI], seeds > 0 | Verdict |
|---|---|---|---|
| **P-1 (primary)** | corr(s0, d) among old agents (lrngB) < 0 | −0.861 [−0.881, −0.842], 0/20 | HIT |
| **P-2 (primary)** | dev_gap = s0_dev_old − se_dev_old (lrngB) > 0 | +0.110 [+0.106, +0.113], 20/20 | **HIT** |
| P-3 | ill: lrngB − lrnB, CI upper < 0.015 | +0.0075 [+0.0045, +0.0106], 16/20 | HIT |
| P-4 | dev_gap (lrng, privileged) > 0 | +0.146 [+0.140, +0.151], 20/20 | HIT (replicates batch 23) |

**Reported (no verdicts)**
| | bite learning only (lrnB) | gene + bite learning (lrngB) | gene + privileged learning (lrng) |
|---|---|---|---|
| illness | 0.201 | 0.209 | 0.180 |
| corr − corr_null | – (s0 fixed) | +0.030 [+0.025, +0.036] | +0.017 [+0.011, +0.021] |
| compensation share dev_gap / s0_dev_old | 0.955 [0.948, 0.962] | 0.860 [0.847, 0.873] | 0.809 [0.793, 0.823] |
| share of old agents at a clamp | 0.50% [0.42, 0.59] | 0.43% [0.36, 0.50] | 1.32% [1.21, 1.45] |
| \|se − 0.25\| median / p90 / p99 | 0.000 / 0.001 / 0.247 | 0.000 / 0.027 / 0.318 | 0.000 / 0.010 / 0.804 |

- Gene-only sd4v illness is 0.247.
- dev_gap lrngB − lrng is −0.037 [−0.043, −0.030], 0/20: compensation is somewhat smaller with the bite teacher.
- For lrnB (s0 fixed at 0), the compensation share is the distance from the gene to the drift speed (0.25) closed
  by learning, not genetic error.

## Readings (as fixed in the prereg)
1. **Compensation occurs with the bite teacher (P-2 HIT).** Old agents' effective extrapolation is nearer the drift
   speed than their gene: dev_gap +0.110, 86% of the gene's deviation removed.
   - It is somewhat smaller than with the privileged teacher in absolute terms (−0.037), but the share removed is
     higher (86% vs 81%), because the bite arm's genes deviate less to start with.
   - Paper 12 may now say that compensation also occurs with the bite teacher at k = 4.
2. **P-1's correlation is near its by-construction value under erasure** (corr − corr_null +0.03), as paper 12
   says of batch 23. So it confirms near-erasure, not a graded match.
3. **The gene's spread costs little when bite learning is present (P-3):** the gene + bite arm is 0.0075 more ill
   than bite learning alone, within the registered 0.015.
4. **The heavy tail (review 1), described:**
   - Fewer than 1.5% of old agents sit at a clamp bound.
   - The median old agent is at the drift speed to within 0.001, with all learning arms.
   - The tail is wide at the 99th percentile, most with the privileged teacher: |se − 0.25| reaches 0.80 there
     (1.3% at a clamp), against 0.25–0.32 with the bite teacher.
