# Batch 33 RESULTS: a learner taught only by bite taste closes 72% of the gap and beats a low-mutation gene; lr is held BELOW drift
(scored 14:56:29 PIT clock, 2026-12-03; prereg designs/b33_teacher_hiding.md, frozen 0e2a2cd at 09:37:18)

**Gates.**
- Hashes OK.
- Strict mancheck PASSED.
- Registered byte checks both identical: sd4v_lrn_b19s7 (PIT) = _nucchk (nucbox); sd4v_lrnB_b33s00 (nucbox) = _pitchk
  (PIT). So the learning code is host-independent within the amd class.
- 0 extinctions in any arm.
- No deviations.

## Verdicts (bootstrap B 10000, seed 12345)
| ID | Contrast | Result | Positive seeds | Verdict |
|---|---|---|---|---|
| P-1 (primary) | MEDIAN paired s_sd_late, lrng − sd4v | +0.0217 [+0.0063, +0.0407] | 22/30 | **HIT** (mean +0.0146) |
| P-2 (primary) | ill, f0 − lrnB | +0.0972 [+0.0944, +0.0997] | 10/10 | **HIT** |
| P-3 (primary) | ill, m01 − lrnB | +0.0507 [+0.0160, +0.0845] | 6/10 | **HIT** |
| P-4 | lr_late, lrnB − lrnull | −0.0139 [−0.0254, −0.0033] | 3/10 | **miss (reversed)** |
| P-5 | lr_late, lrn − lrnull | +0.0387 [+0.0255, +0.0502] | 9/10 | HIT |

## Cells
| Arm | ill | gap share (f0 → fv) | lr_late | s_end | s_sd_late |
|---|---|---|---|---|---|
| f0 (s 0) | 0.2986 | 0 | – | 0 | 0 |
| fv (s 0.25) | 0.1630 | 1 | – | 0.25 | 0 |
| sd4v (genetic, SD 0.1) | 0.2483 | 0.371 | – | 0.260 | 0.246 |
| m01 (genetic, SD 0.01, from 0) | 0.2521 | 0.343 | – | 0.084 | 0.061 |
| lrnB (bite teacher) | 0.2014 | **0.717** | 0.0175 | 0 | 0 |
| lrn (quality teacher, upper bound) | 0.1747 | 0.913 | 0.0701 | 0 | 0 |
| lrng (genetic s0 + quality learning) | 0.1792 | 0.881 | 0.0818 | 0.235 | 0.260 |
| lrnull (no learning, lr drifts) | 0.2980 | 0.005 | 0.0314 | 0 | 0 |

## Reading
1. **Paper 12's headline holds with a realistic teacher (P-2, P-3).**
   - A learner taught only by what it tastes when it bites (no privileged map) closes 72% of the delay gap.
   - A gene evolving from 0 with mutation SD 0.01 closes 34%, and reaches s 0.084 of the 0.25 needed in 100
     generations.
   - The privileged quality teacher (91%) is an upper bound, about 20 points above the bite teacher.
   - P-3 is a clear HIT on the mean, but the per-seed picture is mixed (6/10 positive). State both.
2. **The learning rate is under selection, but toward SMALL values, not up (P-4 reversed).**
   - Under the bite teacher, lr_late (0.0175) is BELOW the neutral reference (0.031; a reflected random walk from 0
     drifts upward).
   - Under the privileged teacher, lr rises above drift (P-5).
   - Reading: the noisier taste signal favours a small learning rate. Selection holds lr down against drift. That
     is selection, but stabilising, not directional.
   - Paper 12 must not say "lr evolves upward" for the realistic teacher.
3. **Hiding is now supported with a powered, outlier-robust test (P-1).**
   - With learning, the within-population SD of the genetic s0 is larger than without it: median paired +0.022,
     22/30.
   - Batch 23's underpowered test is superseded. State the mean (+0.015) alongside.
4. **Cross-host check.** The learning code is byte-identical across PIT and nucbox (red team 1's m2 is closed).
5. **k 8:** no bite-teacher run at k 8 exists. Paper 12 makes no k 4 vs k 8 claim for the bite teacher (as 73ba68a).
