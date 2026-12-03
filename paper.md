# In a model of evolving foragers with a delayed percept, a learned extrapolator evolves even when it is taught only by what the agent bites, and removes most of the delay's cost: pre-registered tests

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle)
**License:** CC BY 4.0 (text, data and code)
**Version:** draft 4, 2026-12-03 (batch 33 added; revised after red-team reviews 1 and 2; responses in `reviews/`)

> **Epistemic status and provenance.** AI-generated: written by Claude agents (Anthropic) under human direction.
> - **Four pre-registered batches,** each frozen and hashed before any of its scored runs:
>   - batch 19: the main test, with a privileged teacher;
>   - batch 23: individual compensation and population-level hiding, at delay 4;
>   - batch 32: the same at delay 8;
>   - batch 33: a learner taught only by what it bites, a neutral-lr control, a low-mutation gene, and a powered
>     hiding test.
> - **A registered manipulation check** (`repro/mancheck.py`) gated every batch.
> - **Freeze commits** (authors' research repository, not public; PIT clock, 2026-12-03): batch 19 d234290
>   (04:12:10), batch 23 6d8e301 (07:06:16), batch 32 da0e9e6 (09:14:22), batch 33 0e2a2cd (09:37:18). The first run of each batch follows its
>   freeze in the runner logs.
> - **Exploratory numbers added after red-team reviews** carry the label prefixes R (review 1) and W (review 2). All
>   are post hoc.
> - **Disclosure:** each prereg reports the smoke runs and design iterations made before freezing, and the priors
>   were written after them.
> - **Not peer-reviewed.** This is a **small artificial-life simulation**: one world, one drift speed, 10 seeds per
>   cell (30 for the hiding test). Statements about mechanism are hypotheses.
> - **Numbers:** every number is printed by `repro/reproduce_numbers.py` from the shipped run outputs. Bracketed
>   labels such as [L.contrasts.P-2] are keys of its output. If the text and the script disagree, the script is
>   right.
> - Anthropic was not involved in this work and does not endorse it; "Claude" names the model used.

## Abstract

A forager that sees its food late must aim ahead of what it sees. In an earlier pre-registered study (paper 5 of
this series), evolving agents with a 4-step delayed food percept on a drifting field tuned a single genetic
extrapolation gene s to the right population mean. Individuals still scattered around that mean, and the scatter
cost most of the illness the genetic extrapolator failed to remove (paper 5). A follow-up showed that the scatter is mutation load on that one
locus (paper 5, version 2). Here we let each agent **learn** an extrapolation offset during its life, at a learning
rate that is itself an evolving gene starting from zero.

**Batch 19 (pre-registered, 10 seeds per arm, 100 generations):**
**What the learner learns from.** The teaching signal is the plant-quality map. That map is the hidden ground truth
deciding which bites are toxic, and agents cannot perceive it. Learning here is therefore **privileged
supervision**, compared with a gene that has only selection and carries a high mutation SD (0.1).

- **A positive learning rate appears** from founders at 0: 0.069 [0.067, 0.072] [L.contrasts.P-1].
  - The registered test (CI lower > 0.005) does not separate selection from neutral drift, because lr is clamped
    at 0. Batch 33's neutral control does (below).
  - lr was still rising towards its imposed ceiling of 0.1 at the end [R.lr_trend.*].
- **Learners are much less ill than the high-mutation gene:** 0.173 vs 0.243 [L.cells.ill.*], a difference of
  +0.070 [+0.068, +0.071], 10/10 seeds [L.contrasts.P-2].
  - Learners close 92% of the gap between no extrapolation and perfect extrapolation; the gene closes 41%
    [L.gap_share_exploratory.*].
  - A gene with mutation SD 0.01 closed 95% in paper 5 v2, from calibrated founders. So the learner's advantage is
    over this gene's mutation load, not over genetic extrapolation as such.
- **Learning cuts the spread of effective extrapolation by about 43%:** +0.096 [+0.084, +0.108]
  [L.contrasts.P-4, R.spread_cut_share].
- **lr also becomes positive when the genetic locus is free:** 0.083 [0.080, 0.086] [L.contrasts.P-5].

**Batch 23 (pre-registered, fresh seeds) tests what learning does to the gene when both evolve:**
- **Among old agents, learning erases the gene's effect on behaviour.**
  - corr(gene, learned offset) = −0.79 [−0.80, −0.78] [H.contrasts.P-2]. This equals the value expected by
    construction if effective extrapolation were unrelated to the gene (−0.79) [R.coupling.b23.*].
  - So it confirms erasure, not a graded match. Its size is not informative.
  - Old agents' effective extrapolation is 0.15 nearer the drift speed than their genes [H.contrasts.P-3].
- **Whether learning hides genetic variation was unresolved here.** Batch 33's powered test, with the same privileged
  teacher, supports a modest widening (below).
  - The registered prediction missed: +0.012 [−0.045, +0.048] [H.contrasts.P-1]. The test could detect only
    effects above about 0.07 [R.hiding.b23.mde80].
  - The miss is driven by one seed whose control population drifted [R.hiding.b23.*]. Without it, and in batch 19,
    the gene's spread is about 17% wider under learning: +0.037, post hoc [R.hiding.b19].

**Batch 32 repeats batch 23 at the harder delay of 8 steps** (pre-registered; it uses the same privileged
quality-map teacher, so the caveat above applies):
- Learning again lowers illness, by −0.057 [−0.063, −0.051] [G.contrasts.P-4].
- The gene's spread is **half as large** with learning: 0.25 vs 0.54, a difference of −0.28 [−0.33, −0.24], 0/10
  seeds positive [G.contrasts.P-3]. This is the opposite of hiding.

**Batch 33 (pre-registered) removes the privileged teacher; it carries the paper's headline.** The learner is
taught only by what the agent bites: the visible type sign of the plant it bit, a sense the agent has (its last-bite
input). We call this the bite teacher.
- **It closes 72% of the delay gap:** illness 0.201 vs 0.299 with no extrapolation [B.cells.ill.sd4v_lrnB,
  B.cells.ill.sd4v_f0]. The difference is +0.097 [+0.094, +0.100], 10/10 seeds [B.contrasts.P-2], and the gap share
  is 72% [70%, 74%] [W.gap_ci.sd4v_lrnB].
- **The privileged teacher is the upper bound:** it closes 91% [B.gap_share.sd4v_lrn].
- **Against a low-mutation gene evolving from the same founders, the learner wins on average within 100
  generations:** +0.051 [+0.016, +0.084], 6/10 seeds [B.contrasts.P-3].
  - The gene's outcome is bimodal [W.m01.per_seed].
    - In 4 seeds it reached the drift speed (take-off at generations 42–67). In all 4 it ended LESS ill than the bite
      learner [W.m01.takeoff_beats_lrnB].
    - In the other 6 it was still at about s = 0 (one crossed 0.125 only at generation 99.8).
  - So the registered win is a race against the gene's waiting time within a 100-generation horizon, not a
    general superiority.
- **The learning rate is under stabilising selection with the bite teacher.**
  - It rises from 0 faster than a neutral-lr control at first: generations 5–10, +0.005, 10/10 seeds
    [W.lr_windows.g5_10].
  - It then settles at 0.017–0.018 in every seed [W.lr_late_range.sd4v_lrnB].
  - The neutral control's clamped mean keeps growing, 0.004–0.070 across seeds, as its unclamped spread widens.
  - So the registered late contrast is reversed: 0.017 vs 0.031 [B.cells.lr_late.sd4v_lrnB,
    B.cells.lr_late.sd4v_lrnull, B.contrasts.P-4]. This is a registered miss.
  - With the privileged teacher, lr ends above the neutral control [B.contrasts.P-5].
- **Hiding (privileged teacher; 30 seeds, outlier-robust median):** learning widens the gene's spread by a median
  of +0.022 [+0.006, +0.041], 22/30 seeds [B.contrasts.P-1].
  - The mean, +0.015 [−0.003, +0.031], is not registered, and its CI includes 0 [W.hiding_mean].

**Reading.**
- In this model, a learner taught only by what the agent bites evolves from founders that cannot learn and removes
  most of the cost of a sensory delay.
- Within 100 generations it does better on average than a low-mutation gene starting from the same place. Where
  that gene does take off, the gene does better.
- With the privileged teacher, learning makes the gene irrelevant to how old agents behave. It lets a little
  genetic variation accumulate at delay 4 (a modest hiding effect), and does the opposite at delay 8.
- Compensation and hiding have not yet been tested with the bite teacher.

## 1. Question

**The problem.** Sensory delays are unavoidable, so moving targets are seen where they were, not where they are.
Nervous systems are thought to compensate by predicting ahead (forward models; for perception, extrapolation
accounts of the flash-lag effect).

**Paper 5's result.** In an evolving population with a delayed food percept and a drifting food field:
- a genetic extrapolation gene evolved to the right mean;
- individual variation around that mean (the "spread") kept much of the delay's cost;
- its version 2 showed the spread is mutation load on the single locus.

**Questions here:**
1. Does a per-life learned extrapolator evolve from founders that cannot learn?
2. Does it beat the genetic extrapolator?
3. When both are available, does learning compensate each individual's genetic error?
4. Does it thereby shield the gene from selection, so that genetic variation accumulates (Mayley's "hiding
   effect")?

**Related theory.** Hinton & Nowlan (1987) showed that learning can guide evolution (the Baldwin effect). Mayley
(1997) showed that strong learning can also hide genotypic differences from selection and slow genetic
convergence.

## 2. Model (`repro/sim/`)

The world and agents are those of paper 5 (`sim2_b6.py`, launchers `j2b9.py`, `j2b10.py` and `j2b11.py`; batch 33 uses
`sim2_b7.py` and `j2b12.py`).
- **The world:** agents forage on a plant field that drifts by one cell every 4 steps (0.25 cells per step). The
  food percept is delayed by k steps (k = 4 in batches 19, 23 and 33; k = 8 in batch 32).
- **The extrapolation gene s0:** an agent samples its delayed percept at x − s·k, so s = 0.25 exactly cancels the
  drift. In paper 5, s was a single inherited gene.
- **The learned offset d:** here the agent's effective extrapolation is se = clamp(s0 + d, −1, 2), where d starts
  at 0 at birth.
- **How d is learned:** once per step, d moves to reduce the error between the current plant-quality value at the
  agent's cell and its delayed, extrapolated prediction:
  d += lr · (q_now − q_pred) · ∂q_pred/∂s.
  - q is the plant-quality map. It drifts with the field and is never eaten, which removes a bias from the agent's
    own eating (see the batch 19 prereg's design history).
  - **The teacher is privileged.** q is the hidden ground truth that decides whether a bite is toxic, and agents
    have no sensor for it. The learner therefore receives per-step supervised feedback on exactly the variable its
    percept is late about. The genetic arm gets only selection.
  - q is also re-drawn every 150 steps. For k steps after each redraw, the prediction error reflects the redraw,
    not the drift.
  - No random numbers are drawn.
- **The bite teacher (batch 33, `sim2_b7.py`, sd_teacher = "bite"):** d updates only for agents that bit a plant
  this step.
  - The target is the undelayed, visible type sign of the bitten plant. Both plant types taste the same, and the
    toxin arrives 5–10 steps later, so this is a visual contact signal, not taste.
  - The prediction is the agent's own delayed type-sign percept, sampled at x − s·k. The rule is otherwise as above.
  - The agent has this signal: it is exactly its last-bite input (`io_lastbite`, on in every batch 33 run). The
    learner pairs this undelayed contact signal with the delayed distance percept, which is part of why it works.
  - It uses neither the quality map, nor toxin, nor illness. No random numbers are drawn.
- **The learning rate lr** is an evolvable gene, clamped to [0, 0.1], with founders at 0 and mutation SD 0.01.
- **Run length:** runs stop when the population's mean generation reaches 100. In batch 19 this took 4,271–10,338
  steps depending on the arm [R.run_steps.b19.*]. The 40,000-step cap in the queues was never reached, so arms are
  matched on generations, not steps.
- **Reading:** illness is the population's mean toxin illness. It is the cost of the delay, since mis-aimed agents
  eat the wrong plants.

| Arm | Extrapolation |
|---|---|
| sd4v | genetic s only (paper 5): mutation SD 0.1, founders 0 |
| sd4v_lrn | learned only: s0 fixed 0, lr evolvable |
| sd4v_lrng | learned + genetic: s0 and lr both evolvable |
| sd4v_lrnfix | learned, lr fixed 0.02 (positive control) |
| sd4v_fv / sd4v_f0 | s fixed at 0.25 (perfect) / 0 (none) |
| sd8v, sd8v_lrn, sd8v_lrng | the same at delay k = 8 (batch 32) |
| sd4v_lrnB | learned only, taught by the bite teacher (batch 33) |
| sd4v_lrnull | lr gene mutating, learning switched off (neutral-lr reference; batch 33) |
| sd4v_m01 | genetic s only, mutation SD 0.01, founders 0 (batch 33) |

## 3. Batch 19: learning evolves and beats the gene (pre-registered)

`prereg/b19_learned_extrapolator.md`.
- 10 seeds per arm, 100 generations, 60 runs, none extinct [L.extinct.*].
- Gate passed [L.mancheck].
- **Hosts:** nucbox and PIT (the same verified determinism class).
  - One job was re-run on the other host and its log was byte-identical [C.b19_xhost_identical].
  - That job was a genetic-only run, so the check does not exercise the learning code.
- Deviations are in `prereg/b19_deviations.md`.
- **Readouts:**
  - ill: illness;
  - lr_late: the learning rate;
  - sp_late: the within-population SD of effective s;
  - "late" means the second half of the run.

| ID | Prediction | Result [95% CI], seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **P-1 (primary)** | lr_late(lrn): CI lower > 0.005 (a learning rate evolves) | 0.069 [0.067, 0.072] [L.contrasts.P-1] | 0.75 | HIT |
| **P-2 (primary)** | ill: sd4v − lrn > 0 (learning beats the gene) | +0.070 [+0.068, +0.071], 10/10 [L.contrasts.P-2] | 0.6 | HIT |
| P-3 | ill: sd4v − lrnfix > 0 | +0.071 [+0.068, +0.073], 10/10 [L.contrasts.P-3] | 0.8 | HIT |
| P-4 | spread: sd4v − lrn > 0 | +0.096 [+0.084, +0.108], 10/10 [L.contrasts.P-4] | 0.75 | HIT |
| P-5 | lr_late(lrng): CI lower > 0.005 | 0.083 [0.080, 0.086] [L.contrasts.P-5] | 0.5 | HIT |

| | genetic (sd4v) | learned (lrn) | learned + genetic (lrng) | learned, lr 0.02 | s = 0.25 | s = 0 |
|---|---|---|---|---|---|---|
| illness | 0.243 | 0.173 | 0.179 | 0.172 | 0.163 | 0.298 |
| share of f0 → fv gap closed (exploratory) | 41% | 92% | 88% | 93% | 100% | 0% |
| spread of effective s | 0.221 | 0.125 | 0.269 | 0.061 | 0 | 0 |
| effective s, last log row | 0.253 | 0.256 | 0.273 | 0.213 | – | – |
| learning rate | – | 0.069 | 0.083 | 0.02 | – | – |

Values: [L.cells.*, L.gap_share_exploratory.*].

- **Learning pays, with a privileged teacher.**
  - From founders with lr 0, the learning rate rises to about 0.07 within 100 generations. It was still rising
    (0.068 → 0.071 between the third and fourth quarters of the runs, 8/10 seeds) towards the 0.1 ceiling, which
    was set after the smoke runs [R.lr_trend.b19_lrn].
  - Because lr is clamped at 0, neutral drift alone would also give a positive mean. The registered test shows lr
    > 0, not selection for lr. Batch 33 adds the neutral-lr control (§6).
  - Learners close 92% of the illness gap between no extrapolation and perfect extrapolation; the genetic locus
    closes 41%.
  - Learners are still slightly sicker than perfect extrapolation: +0.010 [+0.007, +0.014] [R.lrn_minus_fv].
- **Why the gene does worse.** Its mean is right (0.253 vs 0.25), but individuals scatter: the within-population SD
  is 0.22.
  - Paper 5 v2 showed this scatter is mutation load at the gene's mutation SD of 0.1. At SD 0.01, from calibrated
    founders, the gene closed 95% of the gap.
  - So the comparison here is a supervised learner against a high-mutation gene, not learning against genetic
    extrapolation in general.
  - Learning pulls each individual towards the drift speed during its life, so the scatter of effective s falls to
    0.12.
- **An open point that batch 19 raised.** With both loci free (lrng), the gene's spread was wider than in the
  gene-only arm, 0.258 vs 0.221 in 10/10 seeds [R.hiding.b19], yet illness stayed low (0.179). That suggested
  learning compensates genetic variation, and perhaps hides it from selection. Batch 23 tests both.

## 4. Batch 23: compensation; hiding inconclusive (pre-registered)

`prereg/b23_learning_hides.md`.
- **Arms:** sd4v, sd4v_lrng and sd4v_lrn; 10 fresh seeds each; 30 runs on nucbox; none extinct [H.extinct.*].
- Gate passed [H.mancheck].
- **Launcher:** j2b10.py = j2b9.py plus log columns among OLD agents (age ≥ 200 steps, so that learning has had
  time to act):
  - corr(s0, d), the correlation between an agent's gene and its learned offset;
  - |s0 − 0.25| and |se − 0.25|, the gene's and the effective value's distance from the drift speed.
- **Disclosure:** the smoke runs (corr −0.99 and −0.77, reported in the prereg) were seen before the priors were
  written.
- **Old agents** are about 11% of the population [R.coupling.b23.old_share]. They are survivors, a group
  pre-selected for good effective s.

| ID | Prediction | Result [95% CI] | Prior | Verdict |
|---|---|---|---|---|
| **P-1 (primary)** | gene spread s_sd: lrng − sd4v > 0 (learning hides genetic variation) | +0.012 [−0.045, +0.048], 8/10 [H.contrasts.P-1] | 0.7 | miss |
| **P-2 (primary)** | corr(s0, d) among old agents (lrng) < 0 | −0.789 [−0.799, −0.778] [H.contrasts.P-2] | 0.9 | HIT |
| P-3 | old agents: \|s0 − 0.25\| − \|se − 0.25\| > 0 (lrng) | +0.150 [+0.144, +0.156] [H.contrasts.P-3] | 0.9 | HIT |
| P-4 | illness: lrng − lrn, CI upper < 0.015 | +0.008 [+0.005, +0.011] [H.contrasts.P-4] | 0.55 | HIT |

| | genetic (sd4v) | learned + genetic (lrng) | learned only (lrn) |
|---|---|---|---|
| illness | 0.246 | 0.182 | 0.174 |
| within-population SD of the gene s0 | 0.250 | 0.262 | – (fixed) |

Values: [H.cells.*].

- **P-2 and P-3 confirm the manipulation; they are not discoveries.**
  - Since d = se − s0, corr(s0, d) is mathematically coupled to the gene's own spread. If effective extrapolation
    were completely unrelated to the gene, the expected value from the logged spreads is −0.791. The observed
    value is −0.789, so the implied corr(s0, se) among old agents is about 0.1 [R.coupling.b23.*].
  - The right reading is that among old agents learning **erases** the gene's effect on behaviour. The size of
    the correlation measures the residual spread of se, not how precisely each offset matches its gene error.
  - P-3 follows once learning works, which batch 19 had already shown.
- **Hiding: unresolved in this batch (registered miss; the explanation below is post hoc). Batch 33's powered test supports it (§6).**
  - The registered contrast is +0.012 [−0.045, +0.048]. With n = 10 and a paired SD of 0.084, it could detect
    only effects above about 0.07 [R.hiding.b23.mde80, R.hiding.b23.sd_paired].
  - The per-seed differences are +0.02, +0.06, +0.05, +0.01, +0.06, **−0.22**, +0.06, +0.03, −0.00 and +0.04
    [R.hiding.b23.per_seed].
  - The negative seed's genetic-only control drifted to a gene SD of 0.48 [R.hiding.b23.control_s_sd_that_seed].
    Without that seed the cell is 0.224, not 0.250, and the difference is +0.037 [+0.022, +0.052], 8/9
    [R.hiding.b23.without_it, R.hiding.b23.control_cell_without_it].
  - Batch 19 gives the same +0.037 [+0.029, +0.045], 10/10 [R.hiding.b19].
  - Together these point to a modest widening of the gene's spread under learning (about 17%), i.e. a weak hiding
    effect. This was not shown by the registered test.
- **The residual cost is small.** With a free gene added, learners are 0.008 sicker than learners with the gene
  fixed at 0. The bound registered in advance (< 0.015) holds.
- **Why any hiding would be modest (hypothesis):** young agents, before learning has acted, still pay for a bad
  gene, which keeps some selection on it. We did not test this.

## 5. Batch 32: the same at delay 8 (pre-registered; privileged teacher)

`prereg/b32_k8_compensation.md`.
- **Setup:** j2b11.py = j2b10.py plus the k = 8 learning arms. 10 fresh seeds per arm, on nucbox.
- **Disclosure:** the smoke corr was −0.999, seen before the priors.
- **Predictions:**
  - P-1: compensation, corr < 0;
  - P-2: effective s nearer the drift speed than the gene;
  - P-3: hiding, gene spread lrng − sd8v > 0 (prior 0.35);
  - P-4: learning lowers illness relative to the gene at k = 8.

| ID | Prediction | Result [95% CI] | Prior | Verdict |
|---|---|---|---|---|
| **P-1 (primary)** | corr(s0, d) among old agents (lrng) < 0 | −0.603 [−0.655, −0.555] [G.contrasts.P-1] | 0.85 | HIT |
| **P-2 (primary)** | old agents: \|s0 − 0.25\| − \|se − 0.25\| > 0 | +0.052 [+0.045, +0.058] [G.contrasts.P-2] | 0.80 | HIT |
| P-3 | gene spread: lrng − sd8v > 0 (hiding) | −0.284 [−0.329, −0.242], 0/10 [G.contrasts.P-3] | 0.35 | miss (reversed) |
| P-4 | illness: lrng − sd8v < 0 | −0.057 [−0.063, −0.051], 0/10 positive [G.contrasts.P-4] | 0.75 | HIT |

| | genetic (sd8v) | learned + genetic (lrng) | learned only (lrn) |
|---|---|---|---|
| illness | 0.293 | 0.236 | 0.264 |
| within-population SD of the gene s0 | 0.536 | 0.252 | – (fixed) |

Values: [G.cells.*]. 30 runs, none extinct [G.extinct.*]. Gate passed [G.mancheck].

- **At the harder delay the gene-only population is far noisier.** Its gene SD is 0.54, against 0.22 at k = 4.
- **Learning concentrates the gene instead of hiding its variation.** The gene's spread halves when learning is
  available. P-1 and P-2 are again manipulation-level confirmations (§4): the correlation is weaker here because
  the gene's spread is smaller relative to the spread of effective s.
- **Gene and learning cooperate at k = 8.** Learners with a free gene are healthier than learners with the gene
  fixed at 0 (0.236 vs 0.264).
- **A hypothesis for this, Baldwin-like and untested:** learning alone is too slow to reach the drift speed at this
  delay. It then pays to carry a good gene, and learning reduces the noise between gene and fitness, so selection
  on the gene works better.
- **Hiding at the two delays.** At k = 4, batch 23's contrast was inconclusive (§4), and batch 33's powered test
  supports a modest widening (§6). At k = 8 it is clearly reversed.
  - Both batches use the privileged quality-map teacher (§2).
  - We therefore do not claim a k = 4 vs k = 8 contrast for learning in general.
  - Whether it holds with a teacher the agent can actually sense is untested. The bite teacher works at k = 4
    (§6), but it was not run at k = 8.

## 6. Batch 33: a learner taught only by what it bites (pre-registered; the headline)

`prereg/b33_teacher_hiding.md`, written in response to red-team review 1. In the prereg and the code the bite
teacher is called "bite-taste"; it is the visible type sign of the bitten plant (§2).
- **Arms:** k = 4, fresh seeds.
  - sd4v and sd4v_lrng (privileged teacher): 30 seeds each, for the hiding test.
  - lrn, lrnB, lrnull, m01, f0 and fv: 10 seeds each.
  - 120 runs on PIT and nucbox [C.runs]; none extinct [B.extinct.*]; gate passed [B.mancheck].
- **Launcher:** j2b12.py = j2b11.py on sim2_b7.py. Without the new arms, its output is identical to j2b11's
  (checked on two arms at 600 steps; prereg).
- **Registered cross-host checks:** both are byte-identical in log.csv [B.xhost_identical.*]. Red-team review 2
  also found diag.csv identical.
  - a batch 19 learning run, re-run on the other host;
  - a bite-teacher run, re-run on the other host.
  - This time the check exercises the learning code.
- **Disclosure:** one smoke run per new arm (600 steps) was seen before the priors and is reported in the prereg.

| ID | Prediction | Result [95% CI], seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **P-1 (primary)** | median gene spread s_sd: lrng − sd4v > 0 (hiding, privileged teacher; n = 30) | +0.022 [+0.006, +0.041], 22/30 [B.contrasts.P-1] | 0.60 | HIT |
| **P-2 (primary)** | illness: f0 − lrnB > 0 (bite learning reduces the delay's cost) | +0.097 [+0.094, +0.100], 10/10 [B.contrasts.P-2] | 0.65 | HIT |
| **P-3 (primary)** | illness: m01 − lrnB > 0 (bite learning beats a low-mutation gene from 0) | +0.051 [+0.016, +0.084], 6/10 [B.contrasts.P-3] | 0.40 | HIT |
| P-4 | lr_late: lrnB − lrnull > 0 (selection raises lr, bite teacher) | −0.014 [−0.025, −0.003], 3/10 [B.contrasts.P-4] | 0.55 | miss (reversed) |
| P-5 | lr_late: lrn − lrnull > 0 (the same, privileged teacher) | +0.039 [+0.025, +0.050], 9/10 [B.contrasts.P-5] | 0.75 | HIT |

| | s = 0 | gene SD 0.1 | gene SD 0.01 | bite learner | privileged learner | learned + genetic | lr neutral | s = 0.25 |
|---|---|---|---|---|---|---|---|---|
| illness | 0.299 | 0.248 | 0.252 | 0.201 | 0.175 | 0.179 | 0.298 | 0.163 |
| share of gap closed | 0% | 37% | 34% | 72% | 91% | 88% | 0% | 100% |
| learning rate (late) | – | – | – | 0.017 | 0.070 | 0.082 | 0.031 | – |

Values: [B.cells.*, B.gap_share.*]. Gap-share CIs: bite learner 72% [70%, 74%]; gene SD 0.01 34% [10%, 60%]
[W.gap_ci.*].

- **Learning from a signal the agent has works.**
  - The bite learner closes 72% of the gap, against 91% for the privileged teacher. The ground-truth supervision
    of batches 19, 23 and 32 is therefore worth about 20 points, not the whole effect.
  - **It works by a different route from the privileged learner (post hoc).** Its late within-population spread
    of effective s is 0.38, wider than the privileged learner's 0.13 and than the high-mutation gene's 0.25 (§3)
    [W.se_sd_late.*]. Part of this is age structure: newborns start at d = 0.
  - So the spread-reduction account of §3 is shown only for the privileged learner. The bite learner is less ill
    despite a wide snapshot spread.
- **The comparison with a low-mutation gene is a race against the gene's waiting time.**
  - Both start at zero: s 0 for the gene, lr 0 for the learner. The registered contrast favours the learner on
    the mean, in 6/10 seeds.
  - Per seed, the gene is bimodal [W.m01.per_seed]:
    - in 4 seeds it took off (s > 0.125 at generations 42, 59, 66 and 67) and reached the drift speed. In all 4
      it ended less ill than the bite learner, by 0.006–0.022 [W.m01.takeoff_beats_lrnB];
    - in the other 6 it was still near s = 0 at generation 100. One of these crossed 0.125 only at generation
      99.8.
  - The arm's mean s of 0.084 [B.cells.s_end.sd4v_m01] therefore describes no seed.
  - The registered HIT stands. The supported claim is narrower: within 100 generations from founders at 0, the
    learner does better on average, because the gene often has not yet escaped s ≈ 0. Where it has, the gene does
    better. Paper 5 v2's low-mutation gene from calibrated founders closed 95%.
- **The learning rate: stabilising selection with the bite teacher (P-4 reversed; reading post hoc).**
  - lr is a gene stored unclamped; only its use and its logged value are clamped to [0, 0.1].
  - In the neutral control the gene is an unbiased walk. Its logged mean (0.031) is the mean of max(0, gene),
    which grows with the population's spread of the gene.
  - The bite learner's lr rises above the neutral control early: generations 2–5 +0.002, 9/10 seeds; generations
    5–10 +0.005, 10/10 [W.lr_windows.*].
  - It then settles at 0.017–0.018 in every seed. The neutral control ranges from 0.004 to 0.070 across seeds
    [W.lr_late_range.*], and is still rising in 7/10 seeds (generations 75–100 vs 30–50) [W.lrnull_rising].
  - Seed-to-seed agreement this tight is not drift. It indicates stabilising selection at a small positive rate.
  - The registered late contrast is reversed because the neutral reference keeps spreading. The readout mixes the
    gene's level with its spread, and the sign of this contrast depends on the horizon.
  - With the privileged teacher, lr ends above the neutral control (P-5). Hypothesis, not tested: the noisier
    bite signal favours a small rate.
- **Hiding at k = 4 (privileged teacher) is supported by the powered test.**
  - The median gene spread is wider under learning in 22 of 30 paired seeds. This replaces batch 23's
    inconclusive result (§4).
  - The effect is modest. The mean is +0.015 [−0.003, +0.031] (not registered; its CI includes 0)
    [B.contrasts.P-1, W.hiding_mean].
  - Hiding and compensation have not been tested with the bite teacher. Batch 40 (pre-registered, frozen; in a
    later version) runs a genetic + bite-learning arm at k = 4 and k = 8.

## 7. Limitations

- **One world.** One drift speed, two learning rules and one clamp on the learning rate. The batch 19 prereg reports
  that an earlier rule, taught from food at the agent's own cell, failed.
- **Batches 19, 23 and 32 use a privileged teacher.** The quality map drifts with the field and is never depleted.
  - Batch 33's bite teacher shows that learning lowers illness without it (72% vs 91% of the gap).
  - Compensation, hiding and the k = 8 result are shown only with the privileged teacher.
- **The horizon is 100 generations.**
  - The gene comparisons are made at that horizon, from founders at 0. The sign of P-3 depends on it: in every
    seed where the low-mutation gene reached the drift speed, it beat the bite learner.
  - A gene started calibrated does about as well as the learner (paper 5 v2).
  - The neutral-lr reference is not at equilibrium at 100 generations, so P-4's sign is horizon-dependent too.
- **The compensation statistic is fixed by construction** (§4). The informative results are the residual cost and
  hiding.
- **Not done.** Review 1 asked for the heavy tail of effective s among old agents (the share at the clamp) to be
  characterised. That was not done.
- **Seeds.** Most cells have n = 10.
- **Hosts.** All runs come from one determinism class (j2 amd, two hosts). The registered cross-host checks are
  byte-identical, including the learning code.

## 8. Related work

- Hinton & Nowlan (1987, *Complex Systems*): how learning can guide evolution (the Baldwin effect).
- Mayley (1996, *Evolutionary Computation*): learning costs and genetic assimilation.
- Mayley (1997, ECAL): learning can guide or hide genotypic differences from selection; the source of the term
  "hiding effect".
- Paper 5 of this series: an evolved genetic extrapolation gene under a sensory delay; its version 2 shows that
  the spread is mutation load.

## 9. Data and code

- **`repro/sim/`:**
  - the simulators `sim2_b6.py` and `sim2_b7.py` (batch 33);
  - the launchers `j2b9.py` (batch 19), `j2b10.py` (batch 23), `j2b11.py` (batch 32) and `j2b12.py` (batch 33,
    on `sim2_b7.py`);
  - their dependencies, and the founder archive.
  - The simulator needs torch. The shipped files reproduce the research repository's output byte for byte (checked
    on one 400-step run of j2b9 and one of j2b12's bite-teacher arm).
- **`repro/`:**
  - the frozen scorers `b19_score.py`, `b23_score.py`, `b32_score.py` and `b33_score.py`;
  - `mancheck.py` and `readout_guard.py`;
  - `reproduce_numbers.py` (numpy only) and its output `numbers.txt`.
- **`repro/runs/j2live/`:** every scored run's `log.csv`, `diag.csv` and `config.json`.
- **`prereg/`:** the pre-registrations, hash files, manipulation-check specs, results notes, deviations and runner
  logs.

## References

- Hinton, G. E. & Nowlan, S. J. (1987). How learning can guide evolution. *Complex Systems* 1, 495–502.
- Mayley, G. (1996). Landscapes, learning costs, and genetic assimilation. *Evolutionary Computation* 4(3), 213–234.
- Mayley, G. (1997). Guiding or hiding: explorations into the effects of learning on the rate of evolution. In
  P. Husbands & I. Harvey (Eds.), *Proceedings of the Fourth European Conference on Artificial Life (ECAL 97)*,
  pp. 135–144. MIT Press.
