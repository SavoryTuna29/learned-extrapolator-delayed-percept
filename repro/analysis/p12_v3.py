"""Paper 12 version 3: post hoc numbers added after the version 3 red-team pass (not pre-registered; batch 45 runs).
Late = t >= t_end / 2 (as the scorer); old = age >= 200 steps; means over the 20 seeds.
  dev.<arm>.s0_dev / se_dev / se_sd   old agents' mean |s0 - 0.25|, mean |se - 0.25| and SD of se
  resid_lrngB_minus_lrng              se_dev_old: lrngB - lrng, paired over seeds, with a bootstrap CI
  clamp_floor_share.<arm>             lower bound on the share of se_dev_old due to agents at a clamp:
                                      clamp_old * 1.25 / se_dev_old (an agent at a bound is >= 1.25 from 0.25)
  p99_rows.<arm>                      quantiles (10/25/50/75/90%) over late log rows of the per-row 99th percentile
Bootstrap B 10000, seed 12345.  python analysis/p12_v3.py"""
import csv
import json
import math
import os

import numpy as np

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = os.path.join(H, "runs", "j2live")
TAGS = [f"_b45s{i:02d}" for i in range(20)]
ARMS = ["sd4v_lrnB", "sd4v_lrngB", "sd4v_lrng"]


def late(arm, tag):
    rows = list(csv.DictReader(open(os.path.join(J, arm + tag, "log.csv"))))
    t_end = float(rows[-1]["t"])
    return [r for r in rows if float(r["t"]) >= t_end / 2]


def m(rows, k):
    v = [float(r[k]) for r in rows if r.get(k, "") not in ("", None)]
    return float(np.mean(v)) if v else math.nan


out = {"dev": {}, "clamp_floor_share": {}, "p99_rows": {}}
per = {}
for arm in ARMS:
    s0, se, sd, cl, p99 = [], [], [], [], []
    for t in TAGS:
        L = late(arm, t)
        s0.append(m(L, "s0_dev_old")); se.append(m(L, "se_dev_old")); sd.append(m(L, "se_sd_old")); cl.append(m(L, "clamp_old"))
        p99 += [float(r["dev_p99_old"]) for r in L if r.get("dev_p99_old", "") not in ("", None)]
    per[arm] = np.array(se)
    out["dev"][arm] = dict(s0_dev=float(np.mean(s0)), se_dev=float(np.mean(se)), se_sd=float(np.mean(sd)))
    out["clamp_floor_share"][arm] = float(np.mean(cl) * 1.25 / np.mean(se))
    out["p99_rows"][arm] = {str(q): float(np.percentile(p99, q)) for q in (10, 25, 50, 75, 90)}
d = per["sd4v_lrngB"] - per["sd4v_lrng"]
bs = d[np.random.default_rng(12345).integers(0, len(d), (10000, len(d)))].mean(1)
out["resid_lrngB_minus_lrng"] = dict(mean=float(d.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], pos=int((d > 0).sum()))
json.dump(out, open(os.path.join(H, "runs", "p12_v3.json"), "w"), indent=1)
