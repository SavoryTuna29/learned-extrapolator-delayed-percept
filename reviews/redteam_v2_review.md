# Red-team review: paper 12, version 2 (batch 40)

Scope: the material changed in v2 (version line, provenance box, the abstract's last Reading bullet, §5's last
bullet, §6's last bullet and §6.1, §7's privileged-teacher bullet, §9, README, `prereg/b40_k8_bite.md`,
`prereg/b40_RESULTS.md`, `repro/b40_score.py`, and the Q.* / C.runs* entries of `repro/reproduce_numbers.py`).
No simulator was run. `repro/` and `prereg/` were copied to a scratch directory, and `reproduce_numbers.py` (which
runs every frozen scorer, `mancheck.py` and the two analysis scripts) was run there. Batch 40 was then re-derived
from the shipped `log.csv` / `config.json` with a separate script, `verify_b40.py`. Labels were checked with
`check_labels.py`. Both scripts are in this directory.

## What checks out

- **The batch 40 verdicts reproduce.** My own loader and bootstrap use a separate generator per test, B = 20000, and
  share no code with the scorer:

  | ID | scorer (Q.contrasts) | independent | verdict |
  |---|---|---|---|
  | P-1 ill f0 − lrnB | +0.00059 [−0.00039, +0.00163], 4/10 | +0.00059 [−0.00041, +0.00161], 4/10 | miss |
  | P-2 s_sd lrngB − sd8v | −0.0573 [−0.1199, +0.0065], 4/10 | −0.0573 [−0.1213, +0.0065], 4/10 | miss |
  | P-3 ill sd8v − lrngB | +0.00209 [−0.00029, +0.00451], 7/10 | +0.00209 [−0.00024, +0.00446], 7/10 | miss |
  | P-4 median s_sd lrngB − sd4v | −0.0177 [−0.0366, +0.0035], 11/30 | −0.0177 [−0.0366, +0.0035], 11/30 | miss |

  K_CONTRAST = "no claim" follows from the registered rule (it needs both P-2 and P-4 to HIT).
- **The prereg's rules were followed.**
  - Pairing is by tag, and the seeds really are paired: the `seed` in config.json is identical within each `_b40sNN`
    across all five k = 8 arms, and identical between `sd4v_b33sNN` and `sd4v_lrngB_b33sNN` for all 30 tags.
  - The 10 batch 40 seeds overlap no earlier run's seed, so they are fresh.
  - P-4 uses the median with a bootstrap CI of the median, as registered. P-1..P-3 use paired means.
  - The scorer bootstraps from one generator in the documented order.
  - The config echo is as described: sd_k is 8 or 4, sd_teacher is "bite" only on the lrnB/lrngB arms, mut_mask adds
    the lr locus (and the s0 locus only on the "g" arms), and io_lastbite is on in every arm.
- **The gates pass.**
  - Q.mancheck passes: 5 pairs, 0 byte-identical.
  - There are 80 runs, none extinct (C.runs.b40 = 50, C.runs_b40_k4 = 30).
  - All 9 registered b40 hashes match. sim2_b7, j2b12, readout_guard and mancheck have the same hash in the b33/b19
    files they are checked against.
  - The first run starts at 15:05:29, after the 15:05:15 freeze.
- **Cells and rounding are correct.**
  - Every number in the RESULTS table and in the changed paper text matches `numbers.json` and rounds correctly:
    0.298/0.299, 0.4%, 3%, −0.018 [−0.037, +0.004], −0.057 [−0.120, +0.007], 11/30, and the gap shares 0.4 / 3.2 /
    4.8%.
  - All 80 bracketed labels in paper.md resolve in a fresh numbers.json, including every Q.* and C.runs* label.
- **The v1 numbers are unchanged.**
  - A fresh `numbers.txt` differs from the shipped one only in `C.sha.*.match` ("lf" vs "raw"). This comes from
    line endings in the checkout and is documented in the README.
  - The B.*, G.*, W.* and L.* values quoted in the paper match.
  - C.runs.b33 is still 120, because the new `sd4v_lrngB_b33s*` directories are explicitly excluded.

## Findings, ranked

### MAJOR

**M1. The title, README title and the abstract's first Reading bullet still state the bite teacher's benefit
without a delay qualifier, and §6.1 now contradicts them.**
- **Location:** paper.md line 1 (title); README.md line 1; abstract "Reading" bullet 1 (lines 111–112: "removes most
  of the cost of a sensory delay"); the abstract's batch 33 paragraph ("It closes 72% of the delay gap"), which never
  says k = 4.
- **Problem:** v2's one new result is that the same bite learner removes about 0.4% of the delay's cost at k = 8
  (P-1 upper CI 0.0016, i.e. at most about 1.2% of the f0 → fv gap). The title says the learner "removes most of the
  delay's cost", which a reader takes as general. The new last bullet ("the bite teacher's benefit is shown at
  k = 4 only") corrects this four bullets later, but the title and the first bullet now assert in general what v2
  shows fails at the other tested delay. This is exactly the over-generalisation that batch 40's "say so" clause
  was meant to prevent.
- **Fix:**
  - Qualify the title, e.g. "…taught only by what the agent bites, and removes most of the cost of a 4-step delay
    (but not of an 8-step one)…". Change the README title the same way.
  - Reading bullet 1: "…removes most of the cost of a 4-step sensory delay; at 8 steps it removed almost none
    (§6.1)."
  - Add "(k = 4)" to the batch 33 paragraph header or its first bullet.
  - Optionally strengthen the last bullet from "shown at k = 4 only" to "shown at k = 4, and absent at k = 8".
    Batch 40 tested k = 8, so the claim is no longer merely unshown there.

### MINOR

**m1. The deviation statement overstates what was checked, and does not mention that commits are confounded with
arms.**
- **Location:** provenance box lines 22–24; `prereg/b40_RESULTS.md` "Gates".
- **Problem:**
  1. The paper says `git diff` from the freeze is empty "for every simulator, launcher and scorer file the batch
     uses". RESULTS lists only five files: j2b13.py, j2b12.py, sim2_b7.py, readout_guard.py and b40_score.py.
     j2b13.py also imports expR.py, sim2.py (via expR), f1_crossing.py, cfg_guard.py, r9_arena.py and archive.py,
     and it loads the founder archive. None of these is in the stated diff list, so the paper's sentence is broader
     than the evidence shown.
  2. "Ran at 8 later commits" is inaccurate. The runner log shows 8 distinct commits, but the first is the freeze
     commit itself (11134974): 5 sd8v jobs ran at the freeze, and the other 75 jobs ran at 7 later commits.
  3. The deviation is not neutral across arms:
     - all sd8v_lrnB and sd8v_lrngB jobs ran at 0d3386e4;
     - sd8v_f0 ran at 124e51c2 and 4b8b2dbe, and sd8v_fv at 4b8b2dbe;
     - sd4v_lrngB ran at five later commits, while its P-4 partner (sd4v) ran in batch 33.

     Any code change between those commits would be confounded with every registered contrast.
  4. The research repository is not public, so the git-diff claim cannot be checked by a reader. The shipped
     hashes only verify the shipped copies.
- **Mitigation (worth stating):**
  - Bite learning is demonstrably active in the batch 40 code: sd8v_lrnB has lr_late 0.027, and the mancheck
    differ-pairs are non-identical.
  - In the j2b13 runs at later commits, sd4v_lrngB is less ill than sd4v in 30/30 paired seeds (0.206 vs 0.248).
  - So the k = 8 nulls are not obviously caused by a broken teacher.
- **Fix:**
  - Either extend the stated `git diff` to every module j2b13 imports, plus the founder archive, or narrow the paper
    sentence to the five files actually listed.
  - Say "5 jobs at the freeze commit, 75 at 7 later descendant commits".
  - Add one sentence noting that commits differ between paired arms and that the empty diff is what makes this
    harmless.
  - Optionally list the 8 commits with their job counts, for example in RESULTS.

**m2. "No effect", "no benefit" and "does nothing" are slightly stronger than some of the misses support.**
- **Location:** §5 last bullet ("found no effect at k = 8 and no hiding at k = 4 … so there is no k-contrast for the
  bite teacher either"); §6.1 heading ("does nothing"); §7 ("found no benefit at k = 8 and no hiding at k = 4");
  abstract ("found nothing").
- **Problem:**
  - P-1 is a tight null and supports "no material effect" for bite learning alone (≤ 1.2% of the gap). The other
    misses are less tight:
    - P-3 (gene + bite learning vs gene) is +0.0021 [−0.0003, +0.0045], 7/10 seeds positive, a borderline miss;
    - P-2 is −0.057 [−0.120, +0.007], a miss with a sizeable point estimate in the predicted direction.
  - "No effect" misstates these, and §6.1's own body correctly says "did not detectably concentrate".
  - "There is no k-contrast" asserts absence. The registered consequence is that the paper makes no k-contrast
    claim, as the abstract correctly words it.
  - All results are within a 100-generation horizon, and the §6.1 heading drops that qualifier.
- **Fix:**
  - §5: "batch 40 found no detectable benefit of bite learning at k = 8 and did not support hiding at k = 4 (§6.1),
    so the paper makes no k-contrast claim for the bite teacher either."
  - §7: "no detectable benefit at k = 8 … hiding not supported at k = 4".
  - §6.1 heading: "…the bite teacher at delay 8 does not detectably help within 100 generations…".
  - Abstract: "…and found no detectable effect" in place of "found nothing".

**m3. §6.1's final sentence makes an unlabelled cross-batch comparison.**
- **Location:** §6.1 last sentence: "…neither learning nor the gene closes much of the gap…; only the privileged
  teacher did (§5)."
- **Problem:**
  - Batch 32 had no k = 8 f0/fv controls, so §5 contains no k = 8 gap share for the privileged learner. The claim
    rests on combining batch 32 cells with batch 40 controls.
  - I computed it post hoc: privileged lrn closes about 26% and lrng about 46% of the batch 40 f0 → fv gap. The
    batch 32 gene closes 4%, which agrees with batch 40's 3%.
  - The direction is right, but the number is unlabelled and comes from different seeds and batches.
- **Fix:** Either add a post hoc label (e.g. Q-x or W-style: privileged lrn/lrng gap share at k = 8 against batch
  40's controls, marked cross-batch), or reword to cite §5's illness cells directly: 0.264 / 0.236 vs the gene's
  0.293.

**m4. P-4's direction is under-reported compared with how v1 reported the batch 33 hiding mean.**
- **Location:** §6.1 ("if anything, narrower under learning, not wider"); RESULTS reading 2 gives the mean −0.021
  without a CI.
- **Problem:**
  - For batch 33 P-1, v1 reported the unregistered mean and its CI [W.hiding_mean].
  - For P-4, the unregistered paired mean is −0.021 with bootstrap CI ≈ [−0.038, −0.007] (my computation, B 20000),
    which excludes 0 in the reversed direction.
  - The text "if anything, narrower" is honest and is not over-read. Showing the mean with its CI, marked post hoc,
    would be symmetric with v1.
- **Fix:** Add one clause, e.g. "(the unregistered mean, −0.021 [−0.038, −0.007], post hoc, points the same way)",
  under a post hoc label emitted by `reproduce_numbers.py`. Do not upgrade this to a "reversed hiding" claim.

**m5. §2 and the version line were not updated for batch 40.**
- **Location:** §2 lines 147–150 and the arm table; the version line (lines 5–8).
- **Problem:**
  - §2 still says "k = 4 in batches 19, 23 and 33; k = 8 in batch 32" and "batch 33 uses sim2_b7.py and j2b12.py".
    The arm table lacks sd8v_lrnB, sd8v_lrngB, sd4v_lrngB and sd8v_f0/fv.
  - The version line says only the abstract's last reading, §5, §7 and §9 were updated. §6's last bullet, the
    provenance box, §6.1 and C.runs (now a dict that includes b40) also changed.
- **Fix:**
  - Add "k = 8 and k = 4 in batch 40 (j2b13.py on sim2_b7.py)" to §2.
  - Add the five arms to the table, or add one row: "sd8v_lrnB / sd8v_lrngB / sd4v_lrngB: bite teacher, learned
    only / learned + genetic (batch 40); sd8v_f0 / sd8v_fv (batch 40)".
  - Complete the list of changed sections in the version line.

### NIT

- **n1.** §6.1 gives P-3 as "0.002 [−0.0003, +0.0045]", mixing precisions. Use +0.0021 [−0.0003, +0.0045].
- **n2.** The version line cites `reviews/redteam_v2_*`, which does not exist yet. Add this review and its response
  before the snapshot.
- **n3.** §9's byte-for-byte check of shipped vs research output covers j2b9 and j2b12 only. State that j2b13 was
  not separately checked, or check it. Its hash matches the frozen copy, but that is a different check.
- **n4.** `reproduce_numbers.py` checks the b40 hash file only for b40_score.py, j2b13.py, the mancheck spec, the
  queue and the prereg. sim2_b7, j2b12, readout_guard and mancheck are checked against the b33/b19 hash files. The
  hashes are identical, so the outcome is the same, but RESULTS' "Hashes OK (9 files)" is not literally what the
  script records. Optionally add the four b40 entries.
- **n5.** §6.1 cites "[C.runs, C.runs_b40_k4]". C.runs is a dict, so "[C.runs.b40, C.runs_b40_k4]" would point at
  the exact value. This requires `flat()` to emit it, or just say "C.runs (b40 entry)".
- **n6.** Optional: §6.1 could report the RESULTS "reported, not predicted" k = 4 cell (gene + bite learning 0.206
  vs gene 0.248). It is lower in 30/30 paired seeds, and it is the one place batch 40 shows the bite teacher
  working. It should be marked as not a new test.

## Answers to the five questions

1. **Re-derivation.** P-1..P-4 and K_CONTRAST reproduce independently, and the pairing, the P-4 median and the
   K-contrast rule were followed as registered.
2. **Strength of §6.1.** The body is stated at about the right strength:
   - it says the bite teacher did not lower illness at k = 8;
   - it makes no k-contrast claim;
   - it says bite-teacher hiding is unsupported;
   - it uses "did not detectably" for P-2 and "if anything, narrower" for P-4.

   The heading ("does nothing") and the echoes in §5, §7 and the abstract ("no effect", "no benefit", "found
   nothing") are a notch too strong for P-2 and P-3 (m2).
3. **Consistency.** Yes, there is a contradiction: the title, README title and Reading bullet 1 still state an
   unqualified "removes most of the delay's cost" (M1). Everything else in §5–§7 is consistent with §6.1, apart
   from §2 not being updated (m5).
4. **Labels and numbers.** All labels resolve, the rounding is correct, and the v1 numbers are unchanged.
5. **The run-commit deviation.** It is disclosed, but the paper's sentence covers more files than the stated diff.
   "8 later commits" is inaccurate, and the commit-by-arm confound is not mentioned (m1).

## Verdict

**There is one MATERIAL item: M1.** The title, README title and abstract Reading bullet 1 still claim, without
qualification, that the bite-taught learner "removes most of the delay's cost". v2's own registered result is that
at k = 8 it removes about 0.4%. Fix it before the snapshot. It is a wording change: no new analysis and no change to
any registered result.

m1 should also be fixed before the snapshot, because it is a provenance accuracy issue and costs one or two
sentences. m2–m5 and the nits are recommended but not blocking.

The batch 40 analysis itself is sound: correctly scored, rules followed, numbers reproducible. With M1 (and
preferably m1) fixed, version 2 is ready to snapshot.
