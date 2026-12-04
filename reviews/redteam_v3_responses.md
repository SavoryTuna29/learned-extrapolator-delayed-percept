# Responses to the version 3 red-team pass (changed sections)

- **M1 (reason for the higher share was backwards): fixed in the paper and the abstract.**
  - The absolute gap is smaller because the bite arm's genes deviate less (0.127 vs 0.180).
  - The share is higher because its residual is about half (0.018 vs 0.034; paired −0.016 [−0.020, −0.014], post
    hoc [Z.resid_lrngB_minus_lrng]), much of which is the privileged clamp tail.
  - The text says neither figure ranks the teachers, and that the bite arm is more ill. The abstract drops "against
    81%" and says "not a ranking".
  - `prereg/b45_RESULTS.md` is a dated record. It gets an erratum line (below), not a rewrite.
- **M2 (P-2 stated more strongly than §4): fixed.**
  - §6.2 now says, as for batch 23, that P-2 confirms bite learning works on old agents whatever their gene.
  - The lrnB arm shows it was close to implied (0.25 → 0.011).
  - With P-1 at its by-construction value, it is erasure-type compensation among surviving old agents, not a graded
    match.
  - §7 now says the compensation statistics confirm the manipulation, consistent with §4.
  - The abstract bullet adds "(as in batch 23: erasure, among surviving old agents)".
- **m1:** the lrnB cell of the share row now reads "– (gene fixed at 0; learning closes 0.955 of the distance to the
  drift speed)".
- **m2:**
  - The p99 is labelled as a mean over late log rows of per-row quantiles, with its bimodal row distribution
    [Z.p99_rows.*].
  - Added, post hoc: the clamped privileged agents are at s = 2; they account for at least 48% / 30% / 56% of the
    residual [Z.clamp_floor_share.*]; at p90 the order reverses.
- **m3:** corrected to +0.016.
- **m4:** the provenance box now says "10 seeds per cell in most batches (30 for the hiding test, 20 in batch 45)".
- **m5:** the README now reads "version 3; version 2 added batch 40, version 3 batch 45".
- **m6:** the abstract gives 0.25–0.32 for the bite teacher.
- **n1:** not reproduced. The shipped `prereg/b45_bite_compensation.sha256` has exactly the 11 frozen lines. The
  12th line was probably added in the reviewer's own copy or checkout.
- **n2:** §9 now says j2b14 was not separately re-run byte for byte, and that its identity-check outputs are not
  shipped.
- **n3:** a Prior column is added to the §6.2 table.
- **n4:** the provenance box says all 80 jobs ran on nucbox (PIT was dropped by the game guard).
- **n5:** left as is (the scorer is frozen).
- **n6:** added to §6.2 (se SD among old agents 0.087 vs 0.179 [Z.dev.*]).
- **n7:** this review and these responses are now shipped.
- **n8:** noted; the results are unaffected.
