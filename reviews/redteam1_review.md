# Red-team review (first pass): "In evolving foragers with a delayed percept, a learned extrapolator evolves from zero, beats a genetic one, and cancels each agent's genetic error without hiding genetic variation"

Scope: batches 19 and 23 only. Batch 32 is a placeholder and was not reviewed.

How I checked:
- I ran nothing in `repro/sim/`. I only read `sim2_b6.py`, `j2b9.py` and `j2b10.py`.
- I re-derived every number independently from the shipped `log.csv` files, with my own scripts `./rederive.py` and `./probe.py` (numpy/csv only, no import of the authors' scorers).
- I also ran the authors' `reproduce_numbers.py` (which calls the scorers and `mancheck.py`) from a scratch copy of `repro/` + `prereg/`.

---

## Summary

**Re-derivation.** Every headline number reproduces exactly, and so do the verdicts:
- batch 19 P-1..P-5, the cells table and the gap shares;
- batch 23 P-1..P-4 and its cells.

The authors' pipeline output matches the shipped `numbers.txt` byte for byte. The only difference is the hash "match" field, which reads `lf` instead of `raw` because this is a Windows CRLF checkout.

**Interpretation.** The interpretive layer has problems:
- One title claim ("without hiding genetic variation") is not supported. Read correctly, the data lean the other way.
- A second title claim ("cancels each agent's genetic error") rests on a statistic that is largely fixed by construction. Its *size*, which the paper calls informative, is a mathematical-coupling artefact.
- The model description leaves out that the "plant-quality map" used as the teacher is the hidden toxicity ground truth itself.
- The registered P-1/P-5 threshold cannot tell selection from neutral drift.
- Runs are generation-matched (about 4,300–10,300 steps), not 40,000 steps as stated.

---

## MAJOR

### M1. "Without hiding genetic variation" / "does not detectably widen" is not supported. The batch 23 miss is driven by one outlier control seed, and batch 19 shows the opposite at 10/10.

**Location:**
- Title;
- Abstract ("This compensation does not detectably widen the gene distribution");
- Reading;
- §4 ("But the gene is not shielded… Batch 19's wide effective spread in lrng (0.27) is therefore mostly the gene's ordinary mutation spread. It is **not** an accumulation of variation hidden by learning").

**Evidence (my re-derivation):**
- **Registered P-1, all 10 seeds:** +0.0120 [−0.0450, +0.0481], 8/10 positive. This matches [H.contrasts.P-1].
- **Per-seed differences (lrng − sd4v):** +0.021, +0.061, +0.053, +0.009, +0.064, **−0.217**, +0.062, +0.030, −0.002, +0.038.
- **The −0.217 seed:** `sd4v_b23s5`, whose genetic-only *control* reaches a gene SD of 0.45–0.52 in the second half of the run (the population mean s wanders from 0.45 to 0.09). Its late-mean s_sd is 0.48, against 0.20–0.25 in the other nine sd4v seeds.
- **Without that seed:** +0.0374 [+0.0221, +0.0518], 8/9 positive.
- **Batch 19, same contrast on the gene s_sd (the basis disclosed in the b23 prereg):** +0.0372 [+0.0296, +0.0451], **10/10** positive.
- **The control-arm cell is inflated by that one seed.** H.cells sd4v s_sd = 0.250. Without s5 it is 0.224, which matches batch 19's 0.221.
- **Power.** The registered CI excludes only effects above +0.048, about 19% of the control SD. The batch 19-sized effect (+0.037, about 17%) lies well inside the CI. With a paired-difference SD of 0.0835 and n = 10, the minimum detectable effect at 80% power is about 0.08.
- **Summary of the data:** in 18 of 19 non-outlier seed pairs across the two batches, the gene SD is about 0.037 (15–17%) wider under learning. That is a modest hiding-type widening.

**Problem:**
- "Miss" is the correct registered verdict.
- But "does not detectably widen", "not shielded", "not an accumulation of variation hidden by learning" and the title phrase all turn an underpowered, outlier-driven null into evidence of absence.
- The batch 19 reinterpretation contradicts batch 19's own data. In lrng, the gene SD (0.258) *is* wider than sd4v's (0.221), 10/10.

**Fix:**
- Drop "without hiding genetic variation" from the title.
- Report P-1 as a registered miss that is **inconclusive**: give the CI, the outlier seed and the minimum detectable effect. Add the leave-one-out and batch 19 numbers, clearly labelled as exploratory/post hoc.
- Remove the sentence reinterpreting batch 19's lrng spread.
- Optionally pre-register a larger replication (n ≥ 30) with an outlier-robust readout.

### M2. The teaching signal is the hidden toxicity ground truth. This is not disclosed, and it qualifies "learning beats the gene".

**Location:**
- §2 ("q is the plant-quality map…");
- §6 Limitations ("an idealisation of a reliable error signal");
- Abstract and Reading ("per-life learning is a better extrapolator than a single evolving gene").

**Evidence:**
- `sim2_b6.py:1319` teaches from `self.quality`.
- `self.quality` is the boolean "True = nutritious" map (`:636`). The toxin dose on a bite is `take·stTox·(~good)` with `good = self.quality[c]` (`:2116–2118`). So q **is** the variable that decides whether a bite makes the agent ill.
- The agent has no sensor for it: `eye_qual` appears only via `newsense_at`, which is −1 (never) in these configs, and the near-plant percept is masked to the type sign (`st_mask`).
- `quality` is also **re-drawn every st_T = 150 steps** (`_st_new_epoch`, `:1880`). For k steps after each redraw, the "prediction error" reflects the redraw, not the drift. The paper does not mention this.

**Problem:**
- The learner gets per-step supervised feedback on the ground-truth label of the hidden variable it must predict. The genetic arm gets only selection.
- The genetic arm also carries a mutation SD of 0.1 on s, versus 0.01 on lr. The paper itself attributes the gene's shortfall to mutation load at exactly this SD (paper 5 v2 / batch 16).
- So "learning beats the gene" here means: a privileged-supervision tracker beats a single locus with a high mutation SD. That is not a general learned-vs-genetic comparison.

**Fix:**
- State plainly in §2 and in the Abstract that the teacher is the toxicity ground truth, unavailable to perception, and re-drawn every 150 steps.
- Qualify the headline claim with "in this model, with a privileged teaching signal and a gene mutation SD of 0.1".
- Cite batch 16 (the lower-mutation-SD gene arms) as context. Ideally compare against `sd4v_s25m01`/`m03`.

### M3. P-2's corr(s0, d) ≈ −0.79 is what mathematical coupling gives if the gene had *no* relation to effective s. Its size is not informative, and P-3 is close to tautological.

**Location:**
- Title ("cancels each agent's genetic error");
- Abstract;
- §4 ("almost one for one", in b23_RESULTS);
- §6 ("The informative results are its size…").

**Evidence:**
- Since d = se − s0, corr(s0, d) = (cov(s0, se) − σ0²) / (σ0·σd).
- If se were **independent** of s0, corr(s0, d) = −σ0 / √(σ0² + σe²). Using the logged old-agent SDs row by row, that null gives **−0.791**. The observed value is **−0.789**.
- Solving for the implied corr(s0, se) among old agents gives **+0.02**.
- So −0.79 means "the gene no longer predicts effective s" (complete erasure). Its distance from −1 is fixed by the residual spread of se, not by how closely each offset matches its gene error.
- That residual is heavy-tailed. The last rows show se_sd_old of 0.13, 0.19 and 0.40 alongside mean |se − 0.25| of only 0.018, 0.031 and 0.097. A minority of old agents therefore have se far from 0.25, plausibly runaway learners at the clamp. The b19 prereg disclosed that rates ≥ 0.1 overshoot to the clamp, and lr is evolving towards 0.1 (see M4).
- corr < 0 holds whenever cov(s0, se) < σ0², i.e. whenever se tracks the gene with slope < 1. Any learning that pulls towards a common target does this.
- P-3 (|s0 − 0.25| − |se − 0.25| > 0) follows directly once learning works, which batch 19 had already shown.
- **Old agents** (age ≥ 200 steps) are about **11%** of the population (mean n_old ≈ 115). With about 88 steps per generation in lrng, 200 steps is about 2.3 generation times. These are *survivors*, a group pre-selected for good effective s.

**Problem:**
- The limitation is half-acknowledged ("expected whenever learning works"), but the paper then claims the size is informative. It is not.
- "Each agent" generalises from the surviving 11%.

**Fix:**
- Report cov/slope of se on s0 (or corr(s0, se)) among old agents, with the coupling null alongside.
- Present P-2 and P-3 as manipulation-level confirmations rather than discoveries.
- State the old-agent fraction and the survivorship caveat.
- Characterise the heavy tail (the fraction of old agents at the clamp).

### M4. "A learning rate evolves from zero" / "selection builds it from nothing": the registered threshold (CI lower bound > 0.005) is crossed under neutral drift. The evolved value is still rising and bounded by a ceiling chosen after the smokes.

**Location:** Abstract; P-1 and P-5; Reading ("selection builds it from nothing"); §3.

**Evidence:**
- lr is clamped to [0, 0.1] with founders at 0. Any neutral spread of the raw gene therefore gives a positive clamped mean.
- **Neutral scale from the run's own marker loci:** the 16 neutral loci, mutation SD 0.05, end with population means that deviate from 1.0 with SD 0.241 (lrn runs, batch 19). Scaled to SD 0.01, that gives a population-mean drift SD of about 0.048.
- **Simulated clamped mean under that neutral scale:** E ≈ 0.018–0.025, with P(run > 0.005) = 0.45–0.82 per run. Over 10 seeds, a mean above 0.005 is near-certain. (This is a rough estimate; the mutation scheme may not scale exactly linearly.)
- The observed 0.069 is about 3× that rough neutral level, so selection is *plausible*. But the registered test does not show it.
- **lr is still rising at the end** (mean over the third quarter vs the fourth quarter of each run):
  - b19 lrn: 0.068 → 0.071, rising in 8/10 seeds;
  - b19 lrng: 0.079 → 0.087, 10/10;
  - b23 lrng: 0.081 → 0.086, 9/10.
- The values are approaching the 0.1 ceiling, which was set after the smokes showed that rates ≥ 0.1 overshoot.

**Fix:**
- Say that P-1/P-5 show lr > 0, not selection.
- Add the neutral comparison (an lr-evolvable arm with the learning effect switched off, or a scaled marker reference).
- Describe 0.069/0.083 as a non-equilibrium value under an imposed ceiling.
- Soften "selection builds it from nothing".

---

## MINOR

### m1. Run length is misstated: generation-matched runs of 4,271–10,338 steps, not "40000 steps"

**Location:** §3; b19 prereg.

**Evidence:**
- The queues pass `--gens 100 --steps 40000`, and the loop stops at mean gen ≥ 100 (`j2b9.py:489`). Every run ends at gen 100.0.
- t_end by arm: f0 4,271–5,025; sd4v 6,893–7,856; lrn 8,148–9,740; fv 8,475–10,338.
- No run reaches 40,000 steps. Steps per generation differ by arm (about 74 for sd4v vs 93 for lrn in batch 23), so "late" windows differ in length.

**Fix:** Write "100 generations (4.3k–10.3k steps; 40,000-step cap never reached)" and state that arms are generation-matched. Matching on generations was registered via the hashed queues, so this is a description error, not a deviation.

### m2. The batch 19 cross-host check does not exercise the learning code

**Evidence:**
- The re-run job is `sd4v_b19s8`, the genetic-only arm (`sd_learn` off). Its log.csv and diag.csv are byte-identical (verified).
- None of the six learning-arm runs on PIT (lrn/lrng/lrnfix for s7 and s8) are covered.
- The PIT runner log records no commit IDs.
- The reverse direction is disclosed (deviation A1) and fine.

**Fix:** Say what the check covers. Ideally re-run one learning-arm PIT job on nucbox.

### m3. "Frozen before runs" cannot be verified from the package

**Evidence:**
- Freeze time is defined as "the git commit that adds the .sha256", but no git history or freeze commit IDs are shipped.
- The timestamps are consistent:
  - b19: prereg written from 04:12:10, first run 04:35:26, scored 07:02:54;
  - b23: prereg from 07:06:16, first run 07:41:22, scored 09:10:05.
- All registered hashes match (after LF normalisation; see n1).
- Runs moved across many commits mid-batch (291cfbf6, 10d542dd, 2024bdeb…).

**Fix:** Ship the freeze commit hashes, the git log, and evidence that hashed files were unchanged across the run commits.

### m4. "Learning removes most of the spread" is an overstatement

**Location:** Abstract.

**Evidence:** The cut is 0.221 → 0.125, i.e. 0.096/0.221 = **43%**.

**Fix:** Write "cuts the spread by about 40%".

### m5. The batch 23 control cell is reported without the outlier

**Location:** §4 cells table.

**Evidence:** The sd4v gene SD of 0.250 is driven by seed 5 (0.48). Batch 19's same cell is 0.221.

**Fix:** Footnote the per-seed values (see M1).

### m6. Generality

**Problem:**
- The title and Reading are unqualified: there is no "in this model" in the title.
- Learning hyper-parameters (the teacher, the lr ceiling, the mutation SDs) were tuned in smokes; this is disclosed.
- One drift speed and one k are covered (k = 8 is pending).
- The gene's mutation SD, which drives its shortfall, is a single arbitrary value.

**Fix:** Qualify the title.

### m7. Labels

All bracketed labels exist in `numbers.txt` and support their numbers, except:
- **(a)** The Abstract gives "illness 0.173 vs 0.243" under [L.contrasts.P-2]. These are [L.cells.ill.*] values.
- **(b)** "60 runs": C.runs reports b19 = 61, because it counts `sd4v_b19s8_nucchk`.
- **(c)** Unlabelled numbers:
  - "about 60%" (paper 5);
  - the smoke correlations −0.99 and −0.77 (prereg only);
  - "spread 0" for fv/f0;
  - "age ≥ 200";
  - "0.25 cells per step".
  These are config or external values; label them or mark them as such.
- **(d)** The 100%/0% gap shares are true by definition. They are fine, but not labelled.

### m8. The learning-rule description is accurate but omits details

Checked against `sim2_b6.py:968–985`:
- The update d += lr·(q_now − q_pred)·(p1 − p0)·k is the correct gradient.
- The clamp keeps s0 + d in [−1, 2], matching the paper.
- lr = clamp(hebb2[2,12,5], 0, 0.1).
- No RNG is drawn.
- The old-agent definition in `j2b10.py` matches the paper (age ≥ 200, at least 3 old agents, otherwise NaN; NaN rows are silently dropped by `nanmean`).

**Omissions:** the teacher (M2), the 150-step redraws (M2), and the fact that `s0_dev_old` uses the *unclamped* s0 while s_sd uses the clamped s0 (negligible).

---

## NITS

- **n1.** Hash files match only after CRLF→LF on a Windows checkout. `reproduce_numbers.py` handles this (it reports "lf"). Add `.gitattributes` (`* -text` for registered files).
- **n2.** References:
  - Hinton & Nowlan (1987), *Complex Systems* 1, 495–502: **correct**.
  - Mayley (1996), *Evolutionary Computation* 4(3), 213–234: **correct**. DBLP lists the subtitle "…: Modeling the Evolution of Motivation"; optional.
  - Mayley (1997): complete it as **"Guiding or hiding: Explorations into the effects of learning on the rate of evolution. In P. Husbands & I. Harvey (Eds.), *Proceedings of the Fourth European Conference on Artificial Life (ECAL 97)*, pp. 135–144. MIT Press, Cambridge, MA."** Remove the "(to be checked by the red team)" note.
- **n3.** The b19 cells' "effective s, end" is the last log row only, not a late mean. Say so.
- **n4.** Learners remain sicker than perfect extrapolation: lrn − fv = +0.010 [+0.007, +0.014]. Worth one sentence next to "92%". The share CIs are sd4v [0.39, 0.43] and lrn [0.90, 0.95].

---

## Prereg compliance (task 2)

| Check | b19 | b23 |
|---|---|---|
| Hashes match (LF-normalised) | yes, all 11 | yes, all 5 (plus the shared files) |
| Frozen before runs | consistent with timestamps; not verifiable without git (m3) | same |
| Rules as registered (late window, bootstrap B 10000 / seed 12345, HIT rules, extinct handling) | yes | yes (P-4 as a bound; P-2 needs CI upper < 0) |
| Manipulation gate | PASSED, 0 identical pairs | PASSED |
| Deviations disclosed | A1 (reverse-direction check) and A2 (jobs moved hosts): adequate | none needed |
| Smoke/prior disclosure | adequate | adequate; the b19 basis (0.258 vs 0.221) is honestly disclosed |
| Cross-host check | byte-identical, but only the non-learning arm (m2) | n/a (single host) |

---

## Verdict

**Yes, there are MATERIAL problems.** No number is wrong: every value re-derives exactly. But:
- **M1:** the title's "without hiding genetic variation" is unsupported. The null is underpowered and driven by one outlier control seed. Without it, and in batch 19, the data show a consistent ~15–17% widening.
- **M2:** the model description hides that learning is supervised by the toxicity ground truth, which changes how "learning beats the gene" should be read.
- **M3:** the size of the "cancels each agent's genetic error" statistic is fixed by construction, and the paper explicitly (and wrongly) calls it informative.
- **M4:** the "evolves from zero by selection" claim needs a neutral comparison, because the registered threshold is crossed by drift.

The title, Abstract, Reading and §4/§6 need rewriting before publication. The registered verdicts themselves stand.

Sources for references:
- [Hinton & Nowlan, Toronto reprint](https://www.cs.toronto.edu/~hinton/absps/evolution.htm)
- [Complex Systems listing](https://www.complex-systems.com/?p=1656)
- [Mayley 1996, DBLP](https://dblp1.uni-trier.de/rec/journals/ec/Mayley96.html)
- [Mayley 1996, Scilit](https://www.scilit.net/publications/e7ce907edd70bdcdb802c73397d3e2d7)
- [Mayley 1997 citation (pp. 135–144), arXiv 1906.08854](https://arxiv.org/pdf/1906.08854)
- [Giles Mayley bibliography, York](https://www-users.york.ac.uk/~ss44//books/pages/m/GilesMayley.htm)
