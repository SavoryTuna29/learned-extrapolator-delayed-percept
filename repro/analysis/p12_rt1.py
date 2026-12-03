"""Paper 12: exploratory numbers added in response to red-team review 1 (not pre-registered). Reads shipped logs only.
  hiding.b23.per_seed        paired gene-SD differences lrng - sd4v per seed (batch 23 P-1), and the same without the
                             seed whose control drifted (largest |difference|), bootstrap CI (M1; post hoc)
  hiding.b23.mde80           minimum detectable mean difference at 80% power (two-sided 5%, paired, n = 10)
  hiding.b19                 the same contrast in batch 19 (gene SD s_sd: lrng - sd4v), bootstrap CI and seeds > 0
  coupling.b23               old agents, lrng: observed corr(s0, d), the corr expected if effective se were independent of
                             s0 (-s0_sd / sqrt(s0_sd^2 + se_sd^2), per row, averaged as the observed), and the implied
                             corr(s0, se) (M3); n_old share of the population
  lr_trend                   learning rate, mean over the 3rd vs the 4th quarter of each run, and seeds rising (M4)
  run_steps                  t_end range per arm, batch 19 (runs stop at mean generation 100) (m1)
  lrn_minus_fv               illness lrn - fv, batch 19, bootstrap CI (n4)
  spread_cut_share           (sp sd4v - sp lrn) / sp sd4v, batch 19 (m4)
Bootstrap B 10000, seed 12345.  python analysis/p12_rt1.py"""
import csv
import glob
import json
import math
import os

import numpy as np

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = os.path.join(H, "runs", "j2live")


def rows(arm, tag):
    return list(csv.DictReader(open(os.path.join(J, arm + tag, "log.csv"))))


def f(r, k):
    v = r.get(k, "")
    return float(v) if v not in ("", None) else math.nan


def late(rs, k):
    te = f(rs[-1], "t")
    return float(np.nanmean([f(r, k) for r in rs if f(r, "t") >= te / 2]))


def boot(x, rng):
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def main():
    rng = np.random.default_rng(12345)
    out = {}
    T23 = [f"_b23s{i}" for i in range(10)]
    T19 = [f"_b19s{i}" for i in range(10)]
    d = np.array([late(rows("sd4v_lrng", t), "s_sd") - late(rows("sd4v", t), "s_sd") for t in T23])
    i_out = int(np.argmax(np.abs(d)))
    keep = np.delete(d, i_out)
    sd = float(d.std(ddof=1))
    out["hiding.b23"] = dict(per_seed=[round(float(x), 3) for x in d], drifted_control_seed=T23[i_out],
                             control_s_sd_that_seed=round(late(rows("sd4v", T23[i_out]), "s_sd"), 3),
                             without_it=dict(mean=round(float(keep.mean()), 4), ci=boot(keep, rng), pos=int((keep > 0).sum()), n=len(keep)),
                             mde80=round((1.96 + 0.8416) * sd / math.sqrt(len(d)), 3), sd_paired=round(sd, 4),
                             control_cell_without_it=round(float(np.mean([late(rows("sd4v", t), "s_sd") for j, t in enumerate(T23) if j != i_out])), 3))
    d19 = np.array([late(rows("sd4v_lrng", t), "s_sd") - late(rows("sd4v", t), "s_sd") for t in T19])
    out["hiding.b19"] = dict(mean=round(float(d19.mean()), 4), ci=boot(d19, rng), pos=int((d19 > 0).sum()), n=len(d19),
                             lrng_gene_sd=round(float(np.mean([late(rows("sd4v_lrng", t), "s_sd") for t in T19])), 3),
                             sd4v_gene_sd=round(float(np.mean([late(rows("sd4v", t), "s_sd") for t in T19])), 3))
    obs, null, impl, share = [], [], [], []
    for t in T23:
        rs = rows("sd4v_lrng", t)
        te = f(rs[-1], "t")
        for r in rs:
            if f(r, "t") < te / 2:
                continue
            c, s0, se = f(r, "corr_s0_d_old"), f(r, "s0_sd_old"), f(r, "se_sd_old")
            if any(math.isnan(v) for v in (c, s0, se)) or s0 <= 0:
                continue
            obs.append(c)
            null.append(-s0 / math.sqrt(s0 ** 2 + se ** 2))
            sdd = math.sqrt(max(s0 ** 2 + se ** 2, 1e-12))  # first pass for sd(d) under the observed corr
            # solve corr = (cov - s0^2) / (s0 * sd_d), sd_d^2 = s0^2 + se^2 - 2 cov  for cov
            a, b = s0, se
            lo, hi = -a * b, a * b
            for _ in range(60):
                mid = (lo + hi) / 2
                sd_d = math.sqrt(max(a * a + b * b - 2 * mid, 1e-12))
                val = (mid - a * a) / (a * sd_d)
                lo, hi = (mid, hi) if val < c else (lo, mid)
            impl.append(((lo + hi) / 2) / (a * b) if a * b > 0 else math.nan)
            share.append(f(r, "n_old") / f(r, "n") if f(r, "n") > 0 else math.nan)
    out["coupling.b23"] = dict(observed_corr=round(float(np.mean(obs)), 3), null_corr_if_independent=round(float(np.mean(null)), 3),
                               implied_corr_s0_se=round(float(np.nanmean(impl)), 3), old_share=round(float(np.nanmean(share)), 3),
                               rows=len(obs))
    tr = {}
    for nm, arm, tags in (("b19_lrn", "sd4v_lrn", T19), ("b19_lrng", "sd4v_lrng", T19), ("b23_lrng", "sd4v_lrng", T23)):
        q3, q4 = [], []
        for t in tags:
            rs = rows(arm, t); n = len(rs)
            q3.append(np.nanmean([f(r, "lr") for r in rs[n // 2:3 * n // 4]])); q4.append(np.nanmean([f(r, "lr") for r in rs[3 * n // 4:]]))
        tr[nm] = dict(q3=round(float(np.mean(q3)), 4), q4=round(float(np.mean(q4)), 4), rising=int(sum(b > a for a, b in zip(q3, q4))), n=len(tags))
    out["lr_trend"] = tr
    steps = {}
    for arm in ("sd4v", "sd4v_lrn", "sd4v_lrng", "sd4v_lrnfix", "sd4v_fv", "sd4v_f0"):
        te = [f(rows(arm, t)[-1], "t") for t in T19]
        steps[arm] = [int(min(te)), int(max(te))]
    out["run_steps.b19"] = steps
    x = np.array([late(rows("sd4v_lrn", t), "ill") - late(rows("sd4v_fv", t), "ill") for t in T19])
    out["lrn_minus_fv"] = dict(mean=round(float(x.mean()), 4), ci=boot(x, rng), n=len(x))
    sp = lambda arm, k: float(np.mean([late(rows(arm, t), k) for t in T19]))  # noqa: E731
    out["spread_cut_share"] = round((sp("sd4v", "s_sd") - sp("sd4v_lrn", "se_sd")) / sp("sd4v", "s_sd"), 3)
    json.dump(out, open(os.path.join(H, "runs", "p12_rt1.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
