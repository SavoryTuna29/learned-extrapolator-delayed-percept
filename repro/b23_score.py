"""Batch 23 scorer (designs/b23_learning_hides.md; frozen with it). Reads <root>/<arm>_b23s<i>/log.csv (j2b10.py);
arms sd4v (genetic s only), sd4v_lrng (genetic s0 + learned offset), sd4v_lrn (learned only, s0 fixed 0).
Per run, late = rows with t >= t_end / 2: s_sd_late (within-population SD of the GENE s0), ill, and (lrng) the
old-agent readouts corr_s0_d_old, s0_dev_old, se_dev_old (age >= 200 steps). Extinct runs dropped and counted.
Bootstrap over seeds, B 10000, seed 12345.
  P-1 s_sd_late: lrng - sd4v > 0 (paired; CI excludes 0)            learning hides genetic variation from selection
  P-2 corr_s0_d_old (lrng): mean < 0, CI upper < 0                   each agent's learned offset cancels its gene error
  P-3 s0_dev_old - se_dev_old (lrng) > 0 (CI excludes 0)             old agents' effective s is nearer v than their gene
  P-4 ill: lrng - lrn, CI upper < 0.015                              genetic spread costs little when learning is present
  python b23_score.py [--root runs/j2live] [--out runs/b23_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

TAGS = [f"_b23s{i}" for i in range(10)]
ARMS = ["sd4v", "sd4v_lrng", "sd4v_lrn"]
B = 10000


def load(root, arm, tag):
    d = os.path.join(root, arm + tag)
    try:
        if "minutes" not in json.load(open(os.path.join(d, "config.json"))):
            return None
    except Exception:
        return None
    rows = list(csv.DictReader(open(os.path.join(d, "log.csv"))))
    f = lambda r, k: float(r[k]) if r.get(k, "") not in ("", None) else math.nan  # noqa: E731
    t_end = f(rows[-1], "t")
    late = [r for r in rows if f(r, "t") >= t_end / 2]
    if not late or any(f(r, "n") == 0 for r in late):
        return dict(extinct=True)
    m = lambda k: float(np.nanmean([f(r, k) for r in late]))  # noqa: E731
    out = dict(extinct=False, ill=m("ill"), s_sd_late=m("s_sd"))
    if arm == "sd4v_lrng":
        out.update(corr=m("corr_s0_d_old"), dev_gap=m("s0_dev_old") - m("se_dev_old"))
    return out


class Data:
    def __init__(self, root):
        self.c = {a: {t: load(root, a, t) for t in TAGS} for a in ARMS}

    def cell(self, a):
        return self.c[a]

    def vals(self, a, k):
        return {t: v[k] for t, v in self.c[a].items() if v and not v.get("extinct") and k in v}


def ci(x, rng):
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b23_score.json"))
    a = ap.parse_args()
    d = Data(a.root)
    if not all(v is not None for arm in ARMS for v in d.cell(arm).values()):
        print("pending"); return
    require(d, ARMS, "ill"); require(d, ["sd4v", "sd4v_lrng"], "s_sd_late"); require(d, ["sd4v_lrng"], "corr")
    rng = np.random.default_rng(12345)

    def paired(a1, a2, k):
        v1, v2 = d.vals(a1, k), d.vals(a2, k); ts = sorted(set(v1) & set(v2))
        x = np.array([v1[t] - v2[t] for t in ts]); return dict(mean=float(x.mean()), ci=ci(x, rng), n=len(x), pos=int((x > 0).sum()))

    def one(arm, k):
        x = np.array(list(d.vals(arm, k).values())); return dict(mean=float(x.mean()), ci=ci(x, rng), n=len(x))
    C = {"P-1": paired("sd4v_lrng", "sd4v", "s_sd_late"), "P-2": one("sd4v_lrng", "corr"),
         "P-3": one("sd4v_lrng", "dev_gap"), "P-4": paired("sd4v_lrng", "sd4v_lrn", "ill")}
    V = {"P-1": C["P-1"]["mean"] > 0 and C["P-1"]["ci"][0] > 0, "P-2": C["P-2"]["mean"] < 0 and C["P-2"]["ci"][1] < 0,
         "P-3": C["P-3"]["mean"] > 0 and C["P-3"]["ci"][0] > 0, "P-4": C["P-4"]["ci"][1] < 0.015}
    cells = {k: {arm: float(np.mean(list(d.vals(arm, k).values()))) for arm in ARMS if d.vals(arm, k)} for k in ("ill", "s_sd_late")}
    ext = {arm: sum(1 for v in d.cell(arm).values() if v.get("extinct")) for arm in ARMS}
    out = dict(verdicts={k: ("HIT" if v else "miss") for k, v in V.items()}, contrasts=C, cells=cells, extinct=ext)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], ext)


if __name__ == "__main__":
    main()
