# Red-team review 2 (second and final pass): paper 12, draft 3

Scope: the whole of draft 3, with the focus on §6 (batch 33), the responses to review 1, consistency and labels.

## How I checked

- **No simulator was run.** I only read `sim2_b7.py` (and its diff against `sim2_b6.py`) and `j2b12.py` (and its diff against `j2b11.py`).
- **Authors' pipeline.** I ran `reproduce_numbers.py` from a scratch copy of `repro/` + `prereg/`. Its output equals the shipped `numbers.txt` line for line, ignoring only the hash `match` field (raw/lf).
- **Independent re-derivation.** My own numpy/csv scripts re-derived batch 33 from `repro/runs/j2live/*_b33s*`. They use a different bootstrap seed and do not import the authors' scorer. The scripts are in `helpers/`:
  - `rederive_b33.py`: P-1..P-5, cells, gap shares and gap-share CIs;
  - `trajectories.py`: lr and s by generation;
  - `probe2.py`: early-window lr, a population-size check on hiding, byte checks, m01 take-off generations.

## Re-derivation result (task 2a)

**Every batch 33 number reproduces:**
- the five contrasts, with their CIs and positive-seed counts;
- all cells;
- all gap shares;
- the extinctions (none: minimum late population is 120, in f0).

All runs end at mean generation 100.0–100.23. My independent bootstrap CIs agree with the registered ones to ±0.0002.

| | Registered (numbers.txt) | My re-derivation |
|---|---|---|
| P-1 median, lrng − sd4v s_sd | +0.0217 [+0.0063, +0.0407], 22/30 | +0.0217 [+0.0065, +0.0407], 22/30 |
| P-2 ill, f0 − lrnB | +0.0972 [+0.0944, +0.0997], 10/10 | same ([+0.0944, +0.0997]) |
| P-3 ill, m01 − lrnB | +0.0507 [+0.0160, +0.0845], 6/10 | +0.0507 [+0.0162, +0.0843], 6/10 |
| P-4 lr, lrnB − lrnull | −0.0139 [−0.0254, −0.0033], 3/10 | −0.0139 [−0.0257, −0.0032], 3/10 |
| P-5 lr, lrn − lrnull | +0.0387 [+0.0255, +0.0502], 9/10 | +0.0387 [+0.0255, +0.0500], 9/10 |

**Prereg compliance (`prereg/b33_teacher_hiding.md`): followed.**
- All 7 registered files match their hashes.
- Arms, seeds and hosts are as registered: 64 scored jobs on nucbox and 56 on PIT, from disjoint queues. No job was started twice, and none failed.
- The first run (09:57:46) comes after the freeze (09:37:18).
- Readouts: late = t ≥ t_end/2. Bootstrap B 10000, seed 12345. P-1 uses the median with a bootstrap CI of the median, as registered.
- The strict mancheck passed (4 differ pairs, 0 identical).
- **Both registered byte checks are identical.** I checked `diag.csv` as well as `log.csv`; the scorer compares only `log.csv`.
- The verdicts follow the registered HIT rule.
- The "reported, not predicted" items are reported, but the mean hiding difference is given without its CI (see m2).
- No deviations.

---

## MAJOR

### M1. P-4 is misread. "Selection holds lr low; it does not push it up" is contradicted by the shipped trajectories, and "a random walk reflected at 0 rises" is the wrong mechanism.

**Where:**
- Abstract, lines 82–85 ("Selection holds lr low; it does not push it up");
- §6, lines 345–350 ("drifts upward to 0.031, because a random walk reflected at 0 rises", "selection holds the rate down").

**Evidence:**

1. **The gene is not reflected; its readout is censored.**
   - The raw lr gene `hebb2[2,12,5]` is never clamped in storage. `_mask_and_marker` (sim2_b7.py ≈ l.2642) adds `sd·N(0,1)` and clamps only `traits`.
   - Only the readout is clamped: `lr = clamp(raw, 0, 0.1)`, both in `_sd_learn_step` (l.988) and in the logged column (`j2b12.py` l.421).
   - So in lrnull the raw gene is an *unbiased* walk with mean about 0. Its logged mean of 0.031 is E[max(0, raw)], i.e. the **within-population spread** of the raw gene censored at 0. It is not an upward drift of the gene. Raw values below 0 are invisible to the readout, and phenotypically identical to lr = 0.
2. **A lower clamped mean need not mean a lower gene.** The registered readout mixes the location and the spread of the gene distribution.
   - A population tightly concentrated at a small *positive* raw value (e.g. 0.0175 ± small) has a clamped mean below that of a neutral population with mean 0 and SD of about 0.08.
   - So P-4's sign cannot by itself show that "selection does not push lr up".
3. **The trajectories show lr pushed up first, then held at an optimum.** This is post hoc (`helpers/probe2.py`, `trajectories.py`).
   - lrnB − lrnull is positive early: generations [2,5) +0.0022, 9/10 seeds; generations [5,10) **+0.0049, 10/10 seeds**; generations [10,20) +0.0014, 7/10.
   - It turns negative only after generation 20, as the neutral spread keeps growing.
   - The smoke run disclosed in the prereg already showed lrnB 0.017 against lrnull 0.008 at 600 steps.
4. **lrnB's late lr is nearly identical across seeds.** It lies between 0.0170 and 0.0178 in all 10 seeds and has been flat since about generation 10.
   - lrnull ranges from 0.004 to 0.070 across seeds and is still rising in most of them: the last window (generations 75–100) is above the [30,50) window in 6/10 seeds, with one tie.
   - Seed-to-seed agreement this tight cannot come from drift. It is the strongest evidence for selection in the batch, and the paper does not use it. It indicates **stabilising selection at a small positive rate**. The b33 RESULTS note says exactly "stabilising, not directional", but the paper drops this.
5. **The P-4 result depends on the horizon.** The neutral reference has not equilibrated (lrnull is still rising), so a longer run would widen the gap and a shorter one would flip its sign.

**What is justified:** "Under the taste teacher, lr rises from 0 faster than the neutral control at first, then settles at about 0.0175 in every seed. Meanwhile the neutral control's clamped mean keeps growing as its raw spread widens. The registered late-window contrast is therefore reversed (a registered miss). The readout cannot separate a lower rate from a narrower distribution."

**What is not justified:** "Selection holds lr low; it does not push it up", and "a random walk reflected at 0 rises".

**Fix:**
- Rewrite the abstract bullet and §6 as above. Keep the "registered miss (reversed)" verdict.
- Replace "reflected" with "clamped readout of an unbiased walk (raw values below 0 read as lr = 0)".
- Add the early-window comparison and the cross-seed range (0.0170–0.0178 against 0.004–0.070) as post hoc R-labelled numbers.
- In §7, state that the neutral reference is not at equilibrium at 100 generations.

### M2. The headline P-3 ("beats a low-mutation gene") is described wrongly and stated too strongly. The m01 arm is bimodal, and when the gene takes off it beats the taste learner.

**Where:**
- Title, line 1 ("beats a genetic one");
- Abstract, lines 77–80;
- Reading, lines 89–90 ("beats a gene evolving from the same start");
- §6, lines 339–344 ("It reaches only a third of the drift speed in 100 generations … From zero, within 100 generations, the learner wins").

**Evidence (per seed, m01 s00..s09):**

| | s00 | s01 | s02 | s03 | s04 | s05 | s06 | s07 | s08 | s09 |
|---|---|---|---|---|---|---|---|---|---|---|
| m01 s_end | −0.12 | −0.07 | −0.08 | 0.15 | 0.02 | 0.26 | 0.25 | −0.06 | 0.25 | 0.25 |
| m01 ill | 0.300 | 0.300 | 0.295 | 0.287 | 0.296 | **0.183** | **0.196** | 0.298 | **0.177** | **0.188** |
| lrnB ill | 0.196 | 0.203 | 0.197 | 0.201 | 0.198 | 0.198 | 0.202 | 0.211 | 0.200 | 0.209 |
| m01 − lrnB | +0.105 | +0.097 | +0.097 | +0.087 | +0.098 | **−0.015** | **−0.006** | +0.087 | **−0.022** | **−0.021** |

- **No seed is near "a third of the drift speed".** The mean s_end of 0.084 averages 4 seeds at about 0.25 with 5 seeds at or below about 0.
- In s05, s06, s08 and s09 the gene first exceeded s = 0.125 at generations 42, 59, 66 and 67 and then reached the drift speed. **In all four, the gene beats the taste learner.** It does so even though those late means include generations 50–66, before take-off.
- P-3's positive mean comes entirely from the 6 seeds whose gene had not left s ≈ 0 by generation 100.
- The m01 gap share is 34%, with a bootstrap CI of **[10%, 60%]**. lrnB's is 72% [70%, 74%].

**Problem:** "6/10 seeds, mixed" understates what the data show. The result is a race against the gene's waiting time to escape s ≈ 0 within an arbitrary 100-generation horizon. When the gene does escape, it wins. The title and Reading state "beats a genetic one" with no horizon. The registered HIT stands, but the supported claim is narrower.

**Fix:**
- Title and Reading: qualify, e.g. "…and, within 100 generations from founders at zero, outperforms a low-mutation gene on average…". Or drop "beats a genetic one" from the title. (The taste learner also beats the high-mutation sd4v gene, 0.201 vs 0.248, but that comparison is not registered.)
- §6 and the abstract: replace "reaches s 0.084 / a third of the drift speed" with the bimodal description, the 4/10 take-off count, and "in every seed where the gene reached the drift speed, it was less ill than the taste learner". Give the m01 gap-share CI.
- §7: say that the P-3 sign depends on the 100-generation horizon.

### M3. The hiding result (P-1) and the erasure result use the *privileged* teacher, but the abstract and the Reading present them as if they held for the taste learner.

**Where:**
- Abstract, lines 73–87: the P-1 bullet sits under "Batch 33 … removes the privileged teacher";
- Reading, lines 89–92: only the k = 8 sentence carries "with the privileged teacher";
- §6, lines 351–353;
- §7, line 360 ("Batch 33's taste teacher shows that the main result does not depend on it").

**Evidence:**
- P-1 contrasts `sd4v_lrng` with `sd4v`.
- In `j2b12.py`, `sd4v_lrng` uses `_SDL` with the default `sd_teacher = "quality"`. The prereg arm table says "quality teacher (batch 23)".
- No arm combines the taste teacher with a free gene (no "lrngB"). So both compensation/erasure (batch 23) and hiding (batch 33 P-1) are shown **only with the hidden-quality teacher**.

**Problem:**
- The Reading says the taste learner works and then continues "When both exist, learning makes the gene irrelevant… At delay 4 it lets a little genetic variation accumulate". It qualifies only the k = 8 sentence as privileged. A reader will take the k = 4 hiding and the erasure as results for the taste learner.
- §7's "the main result does not depend on it" is true only for "learning lowers illness" (and only partly: 72% vs 91%). It is not true for compensation or hiding.

**Fix:**
- Move the P-1 bullet out from under the "removes the privileged teacher" header, or tag it "(privileged teacher)".
- In the Reading, add "with the privileged teacher" to the erasure and k = 4 hiding sentences.
- In §6, line 351, write "Hiding at k = 4, with the privileged teacher, is supported…".
- Narrow §7 accordingly, and list "compensation and hiding untested with the taste teacher" as a limitation alongside k = 8.

---

## MINOR

### m1. Superseded readings are still in the text.

- **§4 heading, line 214: "Batch 23: compensation without hiding".** This is the very claim review 1 M1 rejected, and batch 33 P-1 is now a HIT. It contradicts §6 and the M1 response ("The title no longer claims 'without hiding'"). **Must fix:** e.g. "Batch 23: compensation; hiding inconclusive".
- **§5, line 299:** "At k = 4 the hiding contrast was inconclusive and leaned slightly positive (§4)" has no pointer to the batch 33 result. Add "(batch 33's powered test: a modest widening, §6; privileged teacher)".
- **Abstract, line 61:** "batch 33 **settles** it" is stronger than §6 ("supported", "modest") and than the data (see m2). Write "batch 33's powered test supports a modest widening".

### m2. P-1: the mean hiding difference is reported without its CI, and that CI includes 0.

- **Evidence:**
  - The registered median is +0.0217 [+0.0063, +0.0407], so the HIT stands.
  - The mean is +0.0146, with a bootstrap CI of **[−0.0025, +0.0304]** (my re-derivation, `helpers/rederive_b33.py`).
  - The one-sided sign test for 22/30 gives p = 0.008.
  - The per-seed differences include two large negatives (−0.118 and −0.092).
- **Fix:** In §6, line 353, report "mean +0.015 [−0.002, +0.030] (not registered)" alongside the median. This is consistent with "modest" and justifies dropping "settles".
- I also checked one alternative: a larger population under learning (lrng 1070 vs sd4v 598 agents) inflating standing variance. The data run the other way: corr(per-seed s_sd difference, population ratio) = −0.76. So this is not a confound of concern.

### m3. "Taught only by taste" is a misnomer by the model's own definitions. The teacher is legitimate (no leak), but §2 justifies it through the wrong channel.

- **Evidence:**
  - At the eating step (sim2_b7.py ≈ l.2126) the code says "R2: mimicry: the bite **tastes the same** (nutrient part identical)". Both plant types taste identical, and the toxin arrives 5–10 steps later.
  - The teaching target `(1 − 2·ptype_map)` at the bitten cell is the **visible type sign** of the bitten plant. This is exactly the agent's `io_lastbite` input (config: "visible type sign (+1/−1) of the plant bitten last step"; it is fed to the network at l.1367, and `io_lastbite = true` in every b33 config).
  - §2 (line 140) instead justifies the signal by "its percept channel for plant type". That channel (F[0]) is the *delayed* one. The undelayed sign reaches the agent through `lastbite`.
- **Leak check: none found.**
  - `quality = (ptype_map == good)`, where `good` is a 32×32 block map re-drawn every 150 steps. The teacher uses only `ptype_map`, which by itself carries no information about the good/bad assignment.
  - The mask `take > 0` depends on plant amount and the agent's own eat decision, not on quality.
  - The prediction plane `_sd_hist[0][0]` is the agent's own delayed type-sign percept (F[0] under `st_mask`), sampled exactly as `inp[:,0]` is.
  - The update gradient (p1 − p0)·k uses the same two cells the agent's own interpolated percept already reads.
  - No quality, toxin or illness term enters the bite update.
  - The lr locus has no other effect. Under `plast_rule = "rpe"`, the Hebbian path uses only `hebb2[:,0]` and returns before the ABCD path, and `brain_cost = 0`. So `lrnull` is a genuinely neutral reference.
- **Remaining caveat worth one sentence:** the learner pairs an *undelayed contact signal* with the delayed distance percept. The design is legitimate, but it is part of why the learner works.
- **Fix:**
  - Rename "taste" to "the visible type of the plant it bites (its last-bite sense)", or define "taste" once in §2 as that signal.
  - In §2, cite `io_lastbite`, not the delayed percept channel.
  - Ideally, revise the title wording to match.

### m4. The new text repeats the labelling error of review 1 m7(a).

- **Line 76:** "illness 0.201 vs 0.299" is labelled [B.contrasts.P-2, B.gap_share…]. These values are [B.cells.ill.sd4v_lrnB / sd4v_f0].
- **Line 84:** "0.017 vs 0.031" is labelled [B.contrasts.P-4]. These values are [B.cells.lr_late.sd4v_lrnB / sd4v_lrnull].
- **Line 353:** "a mean of +0.015" has no label; it is [B.contrasts.P-1] `mean`.
- **Line 312:** "120 runs" has no label; it is [C.runs].
- Every other bracketed label exists in `numbers.txt` and supports its number (all checked, §1–§7).

### m5. The taste learner's mechanism differs from the one the paper describes, and the relevant readout is not reported.

- **Evidence:**
  - The paper's account (§3, abstract) is that the gene loses because of scatter, and learning wins by cutting the scatter of effective s.
  - For lrnB, the late within-population SD of effective s is **0.38**. That is *larger* than the high-mutation gene's 0.25 and three times lrn's 0.13. Yet lrnB is less ill (0.201 vs 0.248).
  - Part of this is age structure: newborns start at d = 0.
- **Fix:** Report lrnB's se_sd (an R label). State that the spread-reduction account is shown only for the privileged learner, and that the taste learner wins despite a wide snapshot spread.

### m6. Residual items from review 1 that are only partly addressed.

- **M3 (heavy tail):** the response does not address review 1's request to characterise the heavy tail of se among old agents (the fraction at the clamp). Either add it or say it was not done.
- **M2 (gene comparator):** review 1 suggested comparing with the calibrated low-mutation arms (s25m01). Batch 33 chose a gene starting from 0. §7, line 363, discloses this correctly, but see M2 for the consequence.
- **n1:** the response says `.gitattributes` "is added in the published snapshot". It is not in this package. README.md documents the hash workaround, which is adequate. Either add the file or edit the response.
- **README:** it lists `paper.pdf`, which is not shipped.

---

## NITS

- **n1. Rounding.** L.contrasts.P-5's CI upper bound is 0.08646, which rounds to **0.086**, not 0.087. It appears in the abstract (line 53) and in the §3 table (line 181).
- **n2. Shares.** "About 15% wider" (abstract line 65; §4 line 258) is really 17%: 0.037/0.221 and 0.0374/0.224. "Cuts the spread by about 40%" [R.spread_cut_share 0.435] is better written as "about 45%" or "43%".
- **n3. §2 omits batch 33.**
  - Line 118 lists only `sim2_b6.py` and j2b9–j2b11.
  - Line 120 says "k = 4 in batches 19 and 23" (add 33).
  - §9, line 381, says "the simulator `sim2_b6.py`" (add `sim2_b7.py`).
- **n4.** §6, line 313: "Without the new arms, its output is identical to j2b11's" was checked on two arms at 600 steps (prereg). Say so.
- **n5.** §6, line 314: say that both byte checks cover `log.csv` and `diag.csv`. I verified both; the scorer tests only `log.csv`.
- **n6.** The README title lacks the paper's ": pre-registered tests" suffix. This is cosmetic.

---

## Response-by-response status (task 1)

| Item | Status in draft 3 |
|---|---|
| M1 (hiding) | **Partly.** Title, P-1 reporting, MDE, per-seed values, leave-one-out and the powered replication are all done. But the §4 heading still says "without hiding", §5 lacks a pointer, and the abstract overstates with "settles" (m1, m2). |
| M2 (privileged teacher) | **Mostly.** §2 discloses the teacher and the redraws, and the taste arm was run. New problems arise in the m01 description (M2), the attribution of hiding (M3) and the "taste" naming (m3). |
| M3 (coupling) | **Mostly.** Null, implied corr, manipulation framing and survivorship are done. The heavy tail is not addressed (m6). |
| M4 (lr vs drift) | **Done, but over-corrected.** The neutral control was run and "lr evolves upward" is gone, but the new reading is unsupported (M1). |
| m1 run length | Fixed. |
| m2 cross-host | Fixed (both checks identical, learning code included). |
| m3 freeze | Fixed as far as possible (commits and times listed; git history private). |
| m4 "about 40%" | Fixed (see n2). |
| m5 control cell | Fixed (0.224). |
| m6 "in a model of" | Fixed. |
| m7 labels | Fixed for batch 19; the same error recurs in the new text (m4). |
| m8 rule details | Fixed. |
| n1 .gitattributes | Not in the package (m6). |
| n2 Mayley 1997 reference | Fixed. |
| n3 "last log row" | Fixed. |
| n4 lrn − fv | Fixed. |
| Batch 33 outcome section | Accurate as a summary of verdicts. Its M4 line repeats the M1 misreading; its M1 line omits the §4 heading. |

## Consistency (task 3)

- **Title, README and abstract agree with each other.** All three carry the over-strong "beats a genetic one" (M2) and "taste" (m3).
- **Abstract and Reading vs §6/§7:** the hiding and erasure results are not attributed to the privileged teacher (M3).
- **Superseded readings:**
  - "compensation without hiding" (§4 heading);
  - "inconclusive" with no pointer (§5);
  - "settles" vs "supported" (abstract vs §6).
- **"lr evolves upward" is gone.** It has been replaced by an equally unsupported "it does not push it up" (M1).

---

## Verdict

**Yes, there are MATERIAL problems. Draft 3 is not ready to snapshot as is.**

Every number re-derives exactly and batch 33 followed its pre-registration, so the registered verdicts stand. The problems are interpretive, and two of them sit on the new headline:

1. **M1.** The P-4 reading ("selection holds lr low; it does not push it up"; "a reflected random walk rises") is contradicted by the code, where the readout is censored rather than reflected, and by the shipped trajectories. lrnB's lr exceeds the neutral control in 10/10 seeds at generations 5–10, then settles at 0.017–0.018 in every seed.
2. **M2.** The headline "beats a low-mutation gene" rests on m01 seeds that had not yet taken off. "Reaches a third of the drift speed" describes no seed, and in all 4 seeds where the gene reached the drift speed it beat the taste learner. The title needs a horizon qualifier.
3. **M3.** Hiding (P-1) and erasure are shown only with the privileged teacher, but the abstract and Reading present them under the "taste learner" framing.

All three can be fixed by editing text; no new runs are needed. With M1–M3, m1 (above all the §4 heading) and m4 fixed, the paper would be ready to snapshot.
