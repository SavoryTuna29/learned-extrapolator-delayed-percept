# Batch 32 results (scored 2026-12-03 10:05:03 PIT clock): at delay 8, learning compensates and lowers illness, and the gene's spread SHRINKS rather than hides

- **Gates:** all registered hashes OK; 30 of 30 jobs done on nucbox; none extinct. Manipulation gate PASSED (0
  identical pairs).
- **P-1 HIT:** corr(s0, d) among old agents (lrng) = −0.60 [−0.66, −0.56].
- **P-2 HIT:** |s0 − 0.25| − |se − 0.25| = +0.052 [+0.045, +0.058].
- **P-3 miss, reversed:** gene spread lrng − sd8v = −0.28 [−0.33, −0.24], 0/10 positive. The gene's spread is HALF as
  large with learning (0.25 vs 0.54).
- **P-4 HIT:** illness lrng − sd8v = −0.057 [−0.063, −0.051].
- **Cells:**

  | | sd8v | sd8v_lrng | sd8v_lrn |
  |---|---|---|---|
  | illness | 0.293 | 0.236 | 0.264 |
  | gene SD | 0.536 | 0.252 | – (fixed) |

- **Reading:**
  - At the harder delay the genetic-only arm is far noisier (gene SD 0.54) than at k 4 (0.22).
  - Adding learning both lowers illness and makes the gene much more CONCENTRATED: the opposite of hiding.
  - With the gene free, learners do better than learners whose gene is fixed at 0 (0.236 vs 0.264). The gene and
    learning cooperate here.
  - The compensation correlation (−0.60) is weaker than at k 4 (−0.79). Note paper 12's coupling caveat: its size
    depends on the relative spreads of s0 and se.
- **Exploratory and untested:** a hypothesis that, at k 8, learning is too slow to reach 0.25 alone (lrn ill 0.264).
  It would then pay to carry a good gene, which selection can now see because learning reduces noise in the
  phenotype–fitness map. This is a Baldwin-type assimilation pattern.
