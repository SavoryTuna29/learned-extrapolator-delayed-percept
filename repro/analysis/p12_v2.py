"""Paper 12 version 2: post hoc numbers added after the v2 red-team pass (not pre-registered; batch 40 runs).
  hiding_mean_bite   P-4's paired MEAN (sd4v_lrngB - sd4v late gene spread, 30 tags) with a bootstrap CI
  k4_ill_bite        illness, sd4v_lrngB - sd4v, paired over the 30 tags: mean, CI, count of tags where it is lower
  k8_priv_vs_ctrl    cross-batch: batch 32's privileged learners' illness cells next to batch 40's k 8 controls
                     (different seeds and batches; gap share = (f0 - x) / (f0 - fv) on the cell means)
Bootstrap B 10000, seed 12345.  python analysis/p12_v2.py"""
import json
import os
import sys

import numpy as np

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, H)
from b40_score import Data, T33  # noqa: E402

d = Data(os.path.join(H, "runs", "j2live"))
rng = np.random.default_rng(12345)


def ci(x):
    idx = rng.integers(0, len(x), (10000, len(x)))
    bs = x[idx].mean(1)
    return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])


g = lambda a, k: np.array([d.vals(a, k)[t] for t in T33])  # noqa: E731
out = {"hiding_mean_bite": ci(g("sd4v_lrngB", "s_sd_late") - g("sd4v", "s_sd_late"))}
dk = g("sd4v_lrngB", "ill") - g("sd4v", "ill")
out["k4_ill_bite"] = dict(ci(dk), lower_in=int((dk < 0).sum()), n=len(dk))
b32 = json.load(open(os.path.join(H, "runs", "b32_score.json")))
f0 = float(np.mean(list(d.vals("sd8v_f0", "ill").values()))); fv = float(np.mean(list(d.vals("sd8v_fv", "ill").values())))
cells = b32.get("cells", {}).get("ill", {})
out["k8_priv_vs_ctrl"] = {a: dict(ill=cells[a], gap_share=(f0 - cells[a]) / (f0 - fv)) for a in ("sd8v", "sd8v_lrn", "sd8v_lrng") if a in cells}
json.dump(out, open(os.path.join(H, "runs", "p12_v2.json"), "w"), indent=1)
