# Red-team review: paper 12, version 3 (batch 45)

Scope: the changed material only. That is the version line, the provenance box, the abstract's batch 45 Reading
bullet, §6's last bullet, §6.2, §7, §9, the README, `prereg/b45_*`, `repro/b45_score.py`, `repro/sim/j2b14.py`
(read only) and the M.* entries of `reproduce_numbers.py`. No simulator was run. I copied `repo/repro` and
`repo/prereg` to a scratch directory and ran `reproduce_numbers.py` there; it ran `b45_score.py` and `mancheck.py`
itself. I also wrote an independent re-derivation script, `rederive_b45.py` (in this directory). It uses only
csv and numpy and shares no code with the scorer.

## What I verified (no problems)

- **Hashes.** Every batch 45 file matches its frozen hash, with the line-ending tolerance the README describes:
  - j2b14, b45_score, mancheck, mancheck_b45.json and b45_queue.json match as raw bytes;
  - j2b13, j2b12, sim2_b7, readout_guard and the prereg match after LF normalisation;
  - the shipped `prereg/b45_bite_compensation.md` matches the frozen `designs/…` hash (f3f89b…) in its LF form.
- **Run counts and commits.** The runner log (`prereg/runner_logs/b45_pool.out`) shows 80/80 jobs on nucbox, 0
  failed. The first job started at 19:26:10, after the 19:25:56 freeze. The per-arm commit counts match
  b45_RESULTS.md and the provenance box exactly: 2 jobs at 440f6790 and 78 at 4 later commits (375d0d2f, bb4b4581,
  f0204201, 8f76d9dd).
- **Re-derivation.** My script reproduces every registered and reported number to every printed digit:
  - P-1 −0.861 [−0.881, −0.842], 0/20;
  - P-2 +0.110 [+0.106, +0.113], 20/20;
  - P-3 +0.0075 [+0.0045, +0.0105/6], 16/20;
  - P-4 +0.146 [+0.140, +0.151], 20/20;
  - illness 0.247 / 0.201 / 0.209 / 0.180;
  - compensation shares 0.955 / 0.860 / 0.809, with their CIs;
  - clamp shares 0.50% / 0.43% / 1.32%;
  - the p50/p90/p99 triples;
  - dev_gap lrngB − lrng −0.037 [−0.043, −0.030].

  The only discrepancy is the rounding in m3.
- **Prereg rules followed.**
  - The verdict rules in `b45_score.py` match the prereg table: P-1 needs mean < 0 and CI upper < 0; P-2 and P-4
    need CI lower > 0; P-3 needs CI upper < 0.015.
  - late = t ≥ t_end/2; B = 10000; seed 12345.
  - A run is dropped as extinct if any late row has n = 0. There were none.
  - The strict mancheck passed: 3 pairs, 0 byte-identical.
  - The Readings in the paper are the ones fixed for a P-2 HIT.
- **j2b14 diff against j2b13 (both LF-normalised).** There are three changes:
  - a header comment;
  - four names appended to the end of the column list;
  - one block inside the existing `if int(old.sum()) >= 3:` branch.

  The block computes `clamp_old = mean((seo <= −0.999) | (seo >= 1.999))` and `torch.quantile` at 0.5, 0.9 and
  0.99 of `|seo − 0.25|`. Here `seo` is the old agents' effective s, after the clamp to [−1, 2] (the same `se_`
  that feeds se_dev_old). That is what §6.2 says.

  The block draws no random numbers and mutates no state, so the identity claim (existing columns and diag.csv
  unchanged) is plausible. I also checked that every b45 log header equals the b40 `sd4v_lrngB_b33s00` header plus
  exactly these four columns. The new columns are blank in the gene-only arm, as expected.
- **Labels.** In a fresh run, every M.* label cited in paper.md resolves (16 distinct labels/patterns), as do
  `C.runs` and `M.extinct.*`.
  - The fresh numbers.txt is identical to the shipped one, except for 22 `C.sha.*.match` strings ("raw" vs "lf").
    Those depend on the checkout's line endings, not on results.
  - So no version 1 or version 2 number has changed.
- **Leftover claims.** No "not tested with the bite teacher", "privileged teacher only" or "Not done" claim about
  compensation or the tail remains. §6's last bullet, §6.2 and §7 now say compensation is shown with both teachers.
- **Cross-batch consistency.**
  - lrnB illness 0.201 matches batch 33 (0.201).
  - lrngB 0.209 is consistent with batch 40's k = 4 arm (0.206).
  - lrng 0.180 and P-4 0.146 are consistent with batch 23 (0.182 and P-3 0.150).
  - The residual cost (P-3, +0.0075) is consistent with batch 23's P-4 (+0.008).

---

## MAJOR

### M1. The explanation for "a higher share with the bite teacher" is backwards
**Location:**
- §6.2, first bullet: "But a higher share of the gene's deviation is removed (86% vs 81%), because the bite arm's
  genes deviate less to start with";
- the same sentence in `prereg/b45_RESULTS.md`, Reading 1;
- the abstract juxtaposes "86% … against 81%".

**Problem.** The share is dev_gap / s0_dev = 1 − se_dev / s0_dev. A smaller gene deviation (s0_dev) with the same
residual *lowers* the share. It does not raise it.

**Evidence** (re-derived; old agents, late, means over 20 seeds):

| | s0_dev_old | se_dev_old | dev_gap | share |
|---|---|---|---|---|
| lrngB (bite) | 0.127 | 0.018 | 0.110 | 0.860 |
| lrng (privileged) | 0.180 | 0.034 | 0.146 | 0.809 |

- With lrng's residual of 0.034, the bite arm's share would be 1 − 0.034/0.127 ≈ 0.73, below 0.81.
- So the higher share comes from the bite arm's **smaller residual**. The paired difference is −0.016
  [−0.020, −0.014], 0/20 (post hoc).
- At least half of lrng's residual is the clamp tail: 1.32% of old agents × |2 − 0.25| = 1.75 gives ≥ 0.0165 of
  0.034 (see m2).
- The smaller gene deviation explains the *absolute* gap: s0_dev is 0.053 lower, partly offset by the 0.016 lower
  residual, which gives −0.037.
- Neither readout ranks the teachers by function. The bite arm with the higher share is the *more* ill arm (0.209
  vs 0.180).

**Fix.** Rewrite the bullet along these lines: "The absolute gap is smaller with the bite teacher (−0.037), because
its genes deviate less to start with. The share removed is higher (86% vs 81%), because its old agents' residual
deviation is about half the privileged arm's, much of which is the privileged arm's clamp tail. Neither number
ranks the teachers: the bite arm is more ill (0.209 vs 0.180)."

Make the same change in b45_RESULTS.md Reading 1, or add an erratum line there if the RESULTS file is treated as
frozen. In the abstract, either drop "against 81%" or add "(not a ranking of the teachers; §6.2)".

### M2. P-2 is described more strongly than §4 describes the same statistic, and it was nearly implied in advance
**Location:**
- §6.2: "The informative compensation readout is P-2";
- §7: "The informative results are the deviation gap (P-3 of batch 23, P-2 of batch 45), …";
- the abstract's bullet title "compensation also occurs with the bite teacher".

**Problem.**
- §4 says of the *same* statistic (batch 23 P-3) that "P-2 and P-3 confirm the manipulation; they are not
  discoveries … P-3 follows once learning works".
- v3 now calls the deviation gap "the informative" compensation readout, so §4 and §6.2/§7 disagree.
- Batch 45's own lrnB arm shows why P-2 was nearly guaranteed. With the gene fixed at 0, old agents start
  exactly 0.25 from the drift speed (s0_dev_old = 0.2500 in all 20 runs). Bite learning alone brings them to
  0.011.
- Given that, and P-1 sitting at its by-construction value (corr − corr_null +0.030), dev_gap > 0 in lrngB follows
  from "bite learning drives old agents' se to the drift speed whatever their gene". That is erasure, and it does
  not show offsets graded to each gene error.
- A survivor-selection caveat also applies, as in §4. Old agents are 8.7% (lrngB) vs 11.0% (lrng) of the
  population. They are pre-selected.

**Is the headline supported?** Yes, in the prereg's own defined sense: "old agents' effective extrapolation nearer
the drift speed than their genes" is the P-2 HIT Reading fixed before the runs. The sentence can stay. Its strength
cannot.

**Fix.**
- In §6.2, replace "The informative compensation readout is P-2" with: "As for batch 23 (§4), P-2 confirms that
  bite learning works on old agents whatever their gene. With P-1 at its by-construction value, it shows
  erasure-type compensation, not a graded match."
- In §7, make the deviation gap "confirms the manipulation", consistent with §4.
- Optionally, add "(as in batch 23: erasure, among surviving old agents)" to the abstract bullet.

---

## MINOR

### m1. The lrnB "share of the gene's deviation removed" (0.955) is not a compensation share
**Location:** the §6.2 table, row "share of the gene's deviation removed", lrnB column.

**Problem.** In lrnB the gene is fixed at 0, so s0_dev_old ≡ 0.25 exactly (verified in all 20 runs). The 0.955 is
1 − se_dev/0.25: how close bite learning alone brings agents to the drift speed. There is no genetic error to
compensate. Printed in the same row, it invites a reading of "bite learning alone compensates best".
b45_RESULTS.md caveats this, but the paper does not.

**Fix.** Print "– (gene fixed)", as the corr − corr_null row does. Or footnote it: "lrnB: distance from s = 0 to the
drift speed closed by learning (gene fixed); not comparable".

### m2. The tail summary averages a bimodal per-row quantile, and it leaves out the two facts that answer review 1
**Location:** §6.2 "The heavy tail …"; the abstract ("The 99th percentile … 0.80 with the privileged teacher").

**Evidence** (post hoc, late log rows, 20 seeds):
- **The reported p99 is a mean over log rows of a per-row quantile.**
  - Over 466 rows, lrng's per-row p99 has quantiles (10/25/50/75/90%) of 0.00 / 0.005 / 0.62 / 1.745 / 1.75.
    40% of rows are ≥ 1.2.
  - "0.80" therefore describes few rows. This is the same issue the paper itself flagged for m01's mean s.
  - With a median of 72–111 old agents per row, p99 is essentially the largest or second-largest agent.
- **The clamped agents are at the upper bound.** |se − 0.25| = 1.75 means s = 2. This directly confirms review 1's
  hypothesis of runaway learners at the clamp. lr late is 0.082 in lrng vs 0.015 with the bite teacher.
- **"Fewer than 1.5% at a clamp" understates the tail's weight.** Clamped agents contribute at least clamp share
  × 1.25 to the mean residual |se − 0.25|:
  - ≥ 48% in lrng (0.0165 of 0.034);
  - ≥ 30% in lrngB;
  - ≥ 56% in lrnB.
- **"The tail is widest with the privileged teacher" holds at p99 and for the clamp share, not at p90.** At p90,
  bite + gene is 0.027 and privileged is 0.010.

**Fix.**
- Say "mean over log rows of the per-row 99th percentile".
- Add, labelled post hoc:
  - the clamped agents sit at the upper bound s = 2;
  - they account for about half of the privileged arm's residual mean deviation.
- Qualify "widest" as "at the 99th percentile". The prereg's "no claim beyond the numbers" permits labelled post
  hoc description. The current wording risks implying that the tail is negligible.

### m3. A rounding error
**Location:** the §6.2 table, corr − corr_null for lrng, and the same cell in b45_RESULTS.md.

**Evidence.** `M.reported.corr_minus_null.sd4v_lrng` mean = 0.016456, which rounds to +0.016, not +0.017. Its CI
[0.011, 0.021] is printed correctly.

**Fix.** Print +0.016.

### m4. The provenance box's seed count is outdated
**Location:** the provenance box: "one world, one drift speed, 10 seeds per cell (30 for the hiding test)".

**Problem.** Batch 45 has 20 seeds per cell.

**Fix.** "10 seeds per cell in most batches (30 for the hiding test, 20 in batch 45)". §7's "Most cells have
n = 10" is still true.

### m5. The README misstates the version history
**Location:** README, "`paper.md` / `paper.pdf`: the paper (version 3: adds batches 40 and 45 …)".

**Problem.** Batch 40 was added in version 2.

**Fix.** "(version 3; version 2 added batch 40, version 3 batch 45; see its version line)".

### m6. The abstract's p99 figure for the bite teacher is incomplete
**Location:** the abstract: "The 99th percentile of |se − 0.25| is 0.32 with the bite teacher".

**Problem.** 0.32 is lrngB only. lrnB is 0.25. §6.2 correctly says "0.25–0.32".

**Fix.** Use "0.25–0.32".

---

## NITS

- **n1. The frozen hash file was changed after the freeze.** `prereg/b45_bite_compensation.sha256` has a 12th
  line, the CRLF hash of the shipped `prereg/…md` copy, while b45_RESULTS says "Hashes OK (11 files)". This is
  harmless: `reproduce_numbers.py` takes the first basename match, the frozen `designs/` entry, and the copy
  matches it in LF form. Still, the shipped .sha256 is not the frozen file. Note this in the README or move the
  line to a separate file. A second point: j2b14, b45_score and mancheck were frozen as CRLF bytes, while earlier
  batches were frozen as LF. The README covers this.
- **n2. The j2b14 identity check outputs are not shipped.** §9 says "j2b13.py matches its registered hash, but was
  not separately re-run". Add the same caveat for j2b14. Also say that the 600-step identity check outputs
  (`_smk45`) are not shipped. The diff (above) makes the claim plausible.
- **n3. The §6.2 verdict table has no Prior column,** unlike the other batch tables. The priors are 0.85 / 0.65 /
  0.60 / 0.90.
- **n4. The planned PIT jobs all ran on nucbox.** The prereg planned nucbox and PIT; all 80 ran on nucbox (PIT was
  dropped). This is disclosed in RESULTS, not in the paper's provenance box. It is harmless (same class), but
  could be one clause.
- **n5. The label `M.reported.dev_gap lrngB-lrng` contains a space.** It resolves, but it is awkward to grep or
  cite. Consider renaming it in a later version. Do not change it now if the scorer is frozen.
- **n6. A cross-reference worth adding.** Old bite-teacher agents have a *narrower* effective-s spread than
  privileged ones (se_sd_old 0.087 vs 0.179). This supports §6's age-structure reading of the bite learner's wide
  all-agent spread (0.38).
- **n7. The version line lists files not yet shipped.** It lists `reviews/redteam_v3_*`, which does not exist yet.
  Ship this review and its responses before the snapshot, or drop the item.
- **n8. The shipped numbers.txt depends on line endings.** Its `C.sha.*.match` fields say "raw" where a CRLF
  checkout gives "lf", so numbers.txt is not byte-reproducible across checkouts. The results are unaffected.

## Version line (task 6)

I had no copy of the v2 paper.md to diff. From `reviews/redteam2_responses.md` (§7 listed compensation as
privileged-only and the heavy tail as "Not done") and the current text, the listed changes account for everything
I found changed:
- the provenance box ("Six pre-registered batches", the batch 45 bullet, the freeze time, the deviation, label
  prefix M);
- the abstract's Reading;
- §6's last bullet and §6.2;
- §7's teacher and statistic bullets, with "Not done" removed;
- §9;
- the README.

I found no unlisted change. Two caveats:
- the README entry is itself wrong (m5);
- `reviews/redteam_v3_*` is listed but not present (n7).

## Verdict

**MATERIAL: yes, but text-only. Version 3 is not ready to snapshot until M1 and M2 are fixed.**

- Every batch 45 number reproduces independently from the shipped logs. The prereg's rules, gates and disclosed
  deviation check out. j2b14's new columns compute what §6.2 says. No version 1 or 2 number changed. No re-run or
  re-scoring is needed.
- **M1** is a factual error in the new §6.2 (and in RESULTS). The stated reason the bite teacher removes a higher
  share is the opposite of the arithmetic.
- **M2** states P-2 more strongly than §4 states the identical statistic. "Compensation occurs with the bite
  teacher" is licensed by the pre-registered Reading, but only as erasure-type compensation that the lrnB arm
  nearly implied. It is not an informative graded result.
- m1, m3, m4, m5 and m6 are one-line edits and should go in the same pass.
- m2 is recommended: it is what actually answers review 1.

Once those edits are made, version 3 is ready to snapshot.
