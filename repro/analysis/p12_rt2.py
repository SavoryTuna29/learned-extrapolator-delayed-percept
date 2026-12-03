"""Paper 12: exploratory numbers added in response to red-team review 2 (post hoc; not pre-registered). Batch 33 runs
only; reads shipped logs. Bootstrap B 10000, seed 12345. late = rows with t >= t_end / 2 (as b33_score.py).
  lr_windows.<w>        lr (clamped readout): lrnB - lrnull by generation window, paired mean and seeds > 0 (M1)
  lr_late_range.<arm>   min and max over seeds of late lr, lrnB and lrnull (M1)
  lrnull_rising         seeds whose lrnull mean lr over generations [75, 100] exceeds that over [30, 50) (M1)
  m01.per_seed          per seed: s_end, take-off generation (first log row with mean s > 0.125, else null), late ill of
                        m01 and lrnB, and their difference (M2)
  m01.takeoff_n         seeds whose gene took off; m01.takeoff_beats_lrnB = of those, seeds with m01 ill < lrnB ill
  gap_ci.<arm>          gap share (f0 -> fv) with a bootstrap CI over that arm's seeds (f0, fv cell means fixed) (M2)
  hiding_mean           P-1's paired mean (lrng - sd4v gene SD) with a bootstrap CI (m2)
  se_sd_late.<arm>      late within-population SD of effective s (m5)
  python analysis/p12_rt2.py"""
import csv
import json
import math
import os

import numpy as np

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = os.path.join(H, "runs", "j2live")
T30 = [f"_b33s{i:02d}" for i in range(30)]
T10 = T30[:10]
B = 10000


def rows(arm, tag):
    return list(csv.DictReader(open(os.path.join(J, arm + tag, "log.csv"))))


def f(r, k):
    v = r.get(k, "")
    return float(v) if v not in ("", None) else math.nan


def late(rs, k):
    te = f(rs[-1], "t")
    return float(np.nanmean([f(r, k) for r in rs if f(r, "t") >= te / 2]))


def win(rs, k, g0, g1):
    v = [f(r, k) for r in rs if g0 <= f(r, "gen") < g1]
    return float(np.nanmean(v)) if v else math.nan


def ci(x, rng):
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x), pos=int((x > 0).sum()))


def main():
    rng = np.random.default_rng(12345)
    R = {a: {t: rows(a, t) for t in T10} for a in ("sd4v_lrnB", "sd4v_lrnull", "sd4v_lrn", "sd4v_m01", "sd4v_f0", "sd4v_fv")}
    out = {"lr_windows": {}}
    for g0, g1 in ((2, 5), (5, 10), (10, 20), (20, 50), (50, 101)):
        d = [win(R["sd4v_lrnB"][t], "lr", g0, g1) - win(R["sd4v_lrnull"][t], "lr", g0, g1) for t in T10]
        out["lr_windows"][f"g{g0}_{g1}"] = ci(d, rng)
    out["lr_late_range"] = {a: [min(late(R[a][t], "lr") for t in T10), max(late(R[a][t], "lr") for t in T10)] for a in ("sd4v_lrnB", "sd4v_lrnull")}
    out["lrnull_rising"] = sum(win(R["sd4v_lrnull"][t], "lr", 75, 101) > win(R["sd4v_lrnull"][t], "lr", 30, 50) for t in T10)
    ps = {}
    for t in T10:
        rs = R["sd4v_m01"][t]
        to = next((f(r, "gen") for r in rs if f(r, "s") > 0.125), None)
        im, il = late(rs, "ill"), late(R["sd4v_lrnB"][t], "ill")
        ps[t] = dict(s_end=f(rs[-1], "s"), takeoff_gen=to, ill_m01=im, ill_lrnB=il, diff=im - il)
    out["m01"] = dict(per_seed=ps, takeoff_n=sum(v["takeoff_gen"] is not None for v in ps.values()),
                      takeoff_beats_lrnB=sum(v["takeoff_gen"] is not None and v["diff"] < 0 for v in ps.values()))
    i0 = np.mean([late(R["sd4v_f0"][t], "ill") for t in T10]); iv = np.mean([late(R["sd4v_fv"][t], "ill") for t in T10])
    out["gap_ci"] = {}
    for a in ("sd4v_m01", "sd4v_lrnB"):
        x = np.array([late(R[a][t], "ill") for t in T10])
        bs = (i0 - x[rng.integers(0, 10, (B, 10))].mean(1)) / (i0 - iv)
        out["gap_ci"][a] = dict(mean=float((i0 - x.mean()) / (i0 - iv)), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
    d = [late(rows("sd4v_lrng", t), "s_sd") - late(rows("sd4v", t), "s_sd") for t in T30]
    out["hiding_mean"] = ci(d, rng)
    out["se_sd_late"] = {a: float(np.mean([late(R[a][t], "se_sd") for t in T10])) for a in ("sd4v_lrnB", "sd4v_lrn")}
    json.dump(out, open(os.path.join(H, "runs", "p12_rt2.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
