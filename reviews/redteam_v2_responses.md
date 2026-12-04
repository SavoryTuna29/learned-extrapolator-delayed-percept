# Responses to the version 2 red-team pass (changed sections only)

- **M1 (title and abstract unqualified): fixed.**
  - The title and the README title now read "… removes most of the cost of a 4-step delay (but not of an 8-step
    one)".
  - The abstract's batch 33 paragraph is marked "delay k = 4". Reading bullet 1 adds "At 8 steps it removed almost
    none (§6.1)". The last bullet reads "shown at k = 4, and absent at k = 8 within 100 generations".
- **m1 (deviation statement): fixed.**
  - The provenance box and `prereg/b40_RESULTS.md` now say: 5 jobs at the freeze commit and 75 at 7 later
    descendant commits, listed per arm in RESULTS.
  - The diff is now stated over every module j2b13 imports, plus the scorer, readout_guard and mancheck. It is
    empty at every run commit, which is what makes the per-arm commit differences harmless.
  - Also stated:
    - the founder specimen is an unversioned local file whose identity on the run host was not recorded;
    - readers cannot check the private diff.
- **m2 (wording strength): fixed.** "no detectable effect / benefit" in the abstract, §5 and §7. The §6.1 heading is
  now "does not detectably help within 100 generations". §5 says "makes no k-contrast claim", and P-3 is called a
  borderline miss.
- **m3 (cross-batch sentence): fixed.** §6.1 now quotes §5's illness cells (0.264, 0.236 vs 0.293), and gives the
  cross-batch gap shares (26%, 46%) as post hoc under [V.k8_priv_vs_ctrl.*], marked as different seeds and batches.
- **m4 (P-4 mean): added.** The unregistered mean is −0.021 [−0.038, −0.007] [V.hiding_mean_bite], marked post hoc
  and explicitly not read as reversed hiding.
- **m5 (§2 and the version line): fixed.** §2 names j2b13 and k for batch 40, the arm table has the batch 40 arms,
  and the version line lists every changed section.
- **n1:** P-3 is now given as +0.0021 [−0.0003, +0.0045].
- **n2:** this review and these responses are in `reviews/`.
- **n3:** §9 says j2b13 matches its hash but was not separately re-run byte for byte.
- **n4:** not changed. The four shared files' hashes are identical across the b19, b33 and b40 hash files, as the
  reviewer notes.
- **n5:** not changed. [C.runs] resolves; its b40 entry is the value quoted.
- **n6:** added to §6.1. The k = 4 genetic + bite-learning arm is less ill than the gene in 30/30 paired tags
  [V.k4_ill_bite], reported as not a new test.
