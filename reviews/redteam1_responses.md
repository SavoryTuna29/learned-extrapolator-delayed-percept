# Responses to red-team review 1 (draft 1 → draft 2)

The review is `redteam1_review.md`. New exploratory labels R.* come from `repro/analysis/p12_rt1.py`.

## MAJOR
- **M1 (hiding): accepted.**
  - The title no longer claims "without hiding".
  - P-1 is reported as a registered miss that is inconclusive, with the minimum detectable effect (about 0.07).
  - The per-seed values are given, along with the seed whose control drifted.
  - The leave-one-out result and batch 19's +0.037 (10/10) are reported as post hoc, pointing to a modest
    widening.
  - The sentence reinterpreting batch 19's lrng spread is removed.
  - A powered replication (n = 30, robust readout) has been proposed to the lead as batch 33.
- **M2 (privileged teacher): accepted.**
  - §2 and the abstract state that the teacher is the hidden toxicity map, which agents cannot perceive, and that
    it is re-drawn every 150 steps.
  - The title and reading say "supervised" and "high-mutation gene".
  - Paper 5 v2's low-mutation gene (95% of the gap closed) is cited as context.
  - Batch 33 proposes a matched low-mutation gene arm.
- **M3 (coupling): accepted.**
  - The coupling null (−0.791 against −0.789 observed) and the implied corr(s0, se) are reported.
  - P-2 and P-3 are presented as manipulation confirmations. The claim is "erases the gene's effect".
  - The old-agent share (11%) and the survivorship caveat are stated.
- **M4 (lr vs drift): accepted.**
  - The text says that P-1 and P-5 show lr > 0, not selection.
  - lr is described as still rising towards an imposed ceiling.
  - Batch 33 proposes a neutral-lr control.

## MINOR
- **m1:** the run length is corrected: generation-matched, 4.3k–10.3k steps, labelled.
- **m2:** the paper says the cross-host check covered a genetic-only run. Batch 33 proposes a learning-arm re-run.
- **m3:** the freeze commits and times are listed in the provenance box. The git history is private.
- **m4:** "cuts the spread by about 40%".
- **m5:** the control cell without the drifted seed is given (0.224).
- **m6:** the title now says "in a model of".
- **m7:**
  - The illness label is fixed to L.cells.ill.*.
  - C.runs now excludes the cross-host re-run.
  - Config values are marked as such.
- **m8:** the teacher and the redraws are added.

## NITS
- **n1:** `.gitattributes` is added in the published snapshot.
- **n2:** the full Mayley (1997) reference is given.
- **n3:** "last log row".
- **n4:** lrn − fv = +0.010 is reported.

## Batch 33 outcome (draft 3)
Batch 33 ran the proposals above. It was pre-registered, frozen at 0e2a2cd, and is reported in §6.
- **M1:** the powered hiding test (n = 30, median; privileged teacher) is a HIT. The §4 heading now reads
  "compensation; hiding inconclusive". It is modest: +0.022 median, +0.015 mean, 22/30. The
  abstract and §4 now point to it.
- **M2:**
  - A taste teacher the agent can sense closes 72% of the gap; the privileged teacher closes 91%.
  - It beats a low-mutation gene evolving from the same founders, on the mean (6/10 seeds).
  - The title now rests on the taste teacher, and "supervised" has been dropped from it.
- **M4:** the neutral-lr control was run. With the privileged teacher, lr ends above it (P-5). With the bite
  teacher, the registered late contrast is reversed (P-4). Review 2 M1 corrected the reading of this; see
  `redteam2_responses.md`.
- **m2:** both registered cross-host checks are byte-identical, including a learning-arm run.
- **Not done:** a k = 8 run with the taste teacher. §5 says so, and no k = 4 vs k = 8 claim is made.
