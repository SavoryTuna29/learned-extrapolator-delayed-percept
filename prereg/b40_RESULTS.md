# Batch 40 RESULTS: the taste (bite) teacher at k 8 — every prediction misses; K_CONTRAST "no claim"
(scored 18:12 PIT clock, 2026-12-03; prereg designs/b40_k8_bite.md, frozen 1113497 at 15:05:15)

**Gates.**
- Hashes OK (9 files).
- Strict mancheck PASSED: 5 pairs, 0 byte-identical.
- 80/80 jobs on nucbox, 0 failed, 0 extinctions.
- **Deviation (disclosed; corrected 12-03 after the paper 12 v2 red-team pass):** 5 jobs ran at the freeze commit
  (11134974) and 75 at 7 later descendant commits, which differ between arms:
  - sd8v: 11134974 ×5, 0d3386e4 ×5; sd8v_lrnB and sd8v_lrngB: 0d3386e4 ×10 each;
  - sd8v_f0: 124e51c2 ×3, 4b8b2dbe ×7; sd8v_fv: 4b8b2dbe ×10;
  - sd4v_lrngB: 4b8b2dbe ×14, a5aa9e49 ×8, b642c70e ×4, 9f693b79 ×3, f76f5d9b ×1 (its P-4 partner sd4v ran in
    batch 33).
  `git diff` from the freeze commit is empty, at every run commit, for every module j2b13 imports (j2b13, j2b12,
  sim2_b7, sim2, sim, expR, f1_crossing, cfg_guard, r9_arena, archive, h2h_posctl, tournament), b40_score,
  readout_guard and mancheck. So the commit differences between paired arms are harmless. The founder specimen is a
  local, unversioned archive file, and its identity on the run host was not recorded.

## Verdicts (bootstrap over seeds, B 10000, seed 12345)
| ID | Prediction | Result [95% CI], seeds > 0 | Verdict |
|---|---|---|---|
| **P-1 (primary)** | ill: sd8v_f0 − sd8v_lrnB > 0 (n 10) | +0.0006 [−0.0004, +0.0016], 4/10 | miss |
| **P-2 (primary)** | s_sd_late: sd8v_lrngB − sd8v < 0 (n 10) | −0.057 [−0.120, +0.007], 4/10 | miss |
| P-3 | ill: sd8v − sd8v_lrngB > 0 (n 10) | +0.0021 [−0.0003, +0.0045], 7/10 | miss |
| P-4 | median paired s_sd_late: sd4v_lrngB − sd4v > 0 (n 30) | −0.018 [−0.037, +0.004] (mean −0.021), 11/30 | miss |

**K_CONTRAST = "no claim"** (needs P-2 and P-4 both HIT).

**Cells**
| Arm | ill | s_sd_late | lr_late | s_end |
|---|---|---|---|---|
| sd8v_f0 (no learning, no gene) | 0.299 | 0 | – | 0 |
| sd8v_lrnB (taste learning) | 0.298 | 0 | 0.027 | 0 |
| sd8v (gene) | 0.295 | 0.592 | – | 0.224 |
| sd8v_lrngB (gene + taste learning) | 0.292 | 0.534 | 0.016 | 0.125 |
| sd8v_fv (privileged upper bound) | 0.162 | 0 | – | 0.25 |
| sd4v (b33) | 0.248 | 0.246 | – | 0.260 |
| sd4v_lrngB | 0.206 | 0.224 | 0.015 | 0.249 |

Gap shares at k 8 (f0 → fv): taste learning 0.4%, gene 3.2%, gene + taste learning 4.8%.

## Reading (as fixed in the prereg)
1. **The taste teacher did not reduce illness at k 8** (P-1 and P-3 miss). Taste learning closes 0.4% of the gap
   that the privileged teacher closes; at k 8, neither learning nor the gene does much.
2. **No k-contrast claim** for the bite teacher (P-2 and P-4 miss). Paper 12 reports these verdicts and makes no
   claim that learning hides variation at k 4 and concentrates it at k 8 with the taste teacher. P-4's point
   estimate is in the opposite direction (median −0.018).
3. **Reported (no verdict):** at k 4, gene + taste learning has lower illness than the gene alone (0.206 vs 0.248).
   This is the batch 33 k 4 setting and is consistent with it; it is not a new test.
