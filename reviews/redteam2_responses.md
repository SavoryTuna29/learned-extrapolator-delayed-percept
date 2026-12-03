# Responses to red-team review 2 (draft 3 → draft 4)

The review is `redteam2_review.md`. New post hoc labels W.* come from `repro/analysis/p12_rt2.py`. Every registered
verdict is unchanged.

## MAJOR
- **M1 (P-4 reading): accepted.**
  - "Selection holds lr low; it does not push it up" and "a random walk reflected at 0 rises" are withdrawn.
  - §6 now explains that the lr gene is unclamped and only its readout is clamped, so the neutral control's logged
    mean measures the gene's spread.
  - Added: the bite learner's lr above the neutral control early (generations 5–10, 10/10 seeds), and the
    cross-seed range (0.017–0.018 against 0.004–0.070). The neutral control is still rising in 7/10 seeds.
  - The reading is now "stabilising selection at a small positive rate"; the verdict stays a registered miss.
  - §7 states that the neutral reference is not at equilibrium, so P-4's sign depends on the horizon.
- **M2 (m01 bimodal): accepted.**
  - The title no longer says "beats a genetic one".
  - The abstract, §6 and Reading give the bimodal per-seed picture: 4 seeds took off, and in all 4 the gene was
    less ill than the bite learner.
  - The win is stated as "within 100 generations from founders at 0, on average".
  - "A third of the drift speed" is removed, the m01 gap-share CI [10%, 60%] is given, and §7 says that P-3's sign
    depends on the horizon.
- **M3 (attribution): accepted.**
  - Hiding (P-1) and erasure are tagged "privileged teacher" in the abstract, Reading and §6.
  - §7 lists compensation, hiding and the k = 8 result as shown only with the privileged teacher.
  - Batch 40 (pre-registered and frozen before this review was read) adds bite-teacher genetic + learning arms at
    k = 4 and k = 8. It will be reported in a later version.

## MINOR
- **m1:**
  - The §4 heading now reads "Batch 23: compensation; hiding inconclusive".
  - §5 points to batch 33.
  - "settles" is replaced by "supports a modest widening".
- **m2:** the mean hiding difference is reported with its CI, +0.015 [−0.003, +0.031], marked as not registered.
- **m3:**
  - "Taste" is replaced by "the bite teacher", defined in §2 as the visible type sign of the bitten plant.
  - The justification now cites `io_lastbite`, and the undelayed-contact caveat is added. The leak check is noted
    as passed.
  - The prereg's "bite-taste" name is explained in §6.
- **m4:** the labels are corrected (B.cells.*), and C.runs and the mean hiding label are added.
- **m5:** the bite learner's se_sd (0.38) is reported. The spread-reduction account is limited to the privileged
  learner.
- **m6:**
  - The heavy tail of review 1 is listed as not done (§7).
  - `.gitattributes` is added in the published snapshot, as before; the review saw the working repository.
  - The README no longer lists `paper.pdf`.

## NITS
- **n1:** L.contrasts.P-5's upper bound is now 0.086.
- **n2:** "about 17%" and "about 43%".
- **n3:** §2 and §9 now name `sim2_b7.py`, `j2b12.py` and batch 33.
- **n4:** "checked on two arms at 600 steps" is added.
- **n5:** "diag.csv identical (review 2)" is added.
- **n6:** the README title now includes ": pre-registered tests".
