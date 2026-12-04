"""Batch 40 scorer (designs/b40_k8_bite.md; frozen with it). The batch 33 bite-taste teacher at k 8, and a k 4
genetic + bite-learning arm paired with batch 33's sd4v runs. Reads <root>/<arm><tag>/log.csv (j2b13.py; batch 33's
sd4v runs from j2b12.py). Per run, late = rows with t >= t_end / 2 (as batch 33): ill, s_sd_late, lr_late, s_end.
Extinct runs dropped and counted. Bootstrap over seeds, B 10000, seed 12345 (one generator, in the order below).
  P-1 ill: sd8v_f0 - sd8v_lrnB > 0 (paired, _b40s00..09)        mean, CI excludes 0
  P-2 s_sd_late: sd8v_lrngB - sd8v < 0 (paired, _b40s00..09)    mean, CI excludes 0
  P-3 ill: sd8v - sd8v_lrngB > 0 (paired, _b40s00..09)          mean, CI excludes 0
  P-4 MEDIAN paired s_sd_late: sd4v_lrngB - sd4v > 0 (_b33s00..29), bootstrap CI of the median excludes 0
  K-contrast rule (registered): the paper may state a k 4 vs k 8 contrast of hiding for the bite teacher ONLY if
  P-2 and P-4 both HIT. K_CONTRAST = "claim" / "no claim".
  Reported: cells, gap shares at k 8 (f0 -> fv), extinctions.
  python b40_score.py [--root runs/j2live] [--out runs/b40_score.json]"""
import argparse
import csv
import filecmp
import json
import math
import os

import numpy as np

from readout_guard import require

T33 = [f"_b33s{i:02d}" for i in range(30)]
T40 = [f"_b40s{i:02d}" for i in range(10)]
ARMS = {"sd4v": T33, "sd4v_lrngB": T33, "sd8v": T40, "sd8v_lrnB": T40, "sd8v_lrngB": T40, "sd8v_f0": T40, "sd8v_fv": T40}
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
    out = dict(extinct=False, ill=m("ill"), s_sd_late=m("s_sd"), s_end=f(rows[-1], "s"))
    if "lrn" in arm:
        out["lr_late"] = m("lr")
    return out


class Data:
    def __init__(self, root):
        self.c = {a: {t: load(root, a, t) for t in tags} for a, tags in ARMS.items()}

    def cell(self, a):
        return self.c[a]

    def vals(self, a, k):
        return {t: v[k] for t, v in self.c[a].items() if v and not v.get("extinct") and k in v}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b40_score.json"))
    a = ap.parse_args()
    d = Data(a.root)
    if not all(v is not None for arm in ARMS for v in d.cell(arm).values()):
        print("pending"); return
    require(d, list(ARMS), "ill"); require(d, ["sd4v", "sd4v_lrngB", "sd8v", "sd8v_lrngB"], "s_sd_late")
    rng = np.random.default_rng(12345)

    def pdiff(a1, a2, k):
        v1, v2 = d.vals(a1, k), d.vals(a2, k); ts = sorted(set(v1) & set(v2))
        return np.array([v1[t] - v2[t] for t in ts])

    def mean_ci(x):
        bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
        return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x), pos=int((x > 0).sum()))
    C = {"P-1": mean_ci(pdiff("sd8v_f0", "sd8v_lrnB", "ill")), "P-2": mean_ci(pdiff("sd8v_lrngB", "sd8v", "s_sd_late")),
         "P-3": mean_ci(pdiff("sd8v", "sd8v_lrngB", "ill"))}
    x = pdiff("sd4v_lrngB", "sd4v", "s_sd_late")
    bm = np.median(x[rng.integers(0, len(x), (B, len(x)))], axis=1)
    C["P-4"] = dict(median=float(np.median(x)), ci=[float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))], n=len(x),
                    pos=int((x > 0).sum()), mean=float(x.mean()))
    V = {"P-1": C["P-1"]["mean"] > 0 and C["P-1"]["ci"][0] > 0, "P-2": C["P-2"]["mean"] < 0 and C["P-2"]["ci"][1] < 0,
         "P-3": C["P-3"]["mean"] > 0 and C["P-3"]["ci"][0] > 0, "P-4": C["P-4"]["median"] > 0 and C["P-4"]["ci"][0] > 0}
    cells = {k: {arm: float(np.mean(list(d.vals(arm, k).values()))) for arm in ARMS if d.vals(arm, k)} for k in ("ill", "s_sd_late", "lr_late", "s_end")}
    i0, iv = cells["ill"]["sd8v_f0"], cells["ill"]["sd8v_fv"]
    gap = {arm: (i0 - v) / (i0 - iv) for arm, v in cells["ill"].items() if arm.startswith("sd8v") and arm not in ("sd8v_f0", "sd8v_fv")}
    ext = {arm: sum(1 for v in d.cell(arm).values() if v.get("extinct")) for arm in ARMS}
    out = dict(verdicts={k: ("HIT" if v else "miss") for k, v in V.items()},
               K_CONTRAST="claim" if V["P-2"] and V["P-4"] else "no claim", contrasts=C, cells=cells, gap_share_k8=gap, extinct=ext)
    json.dump(out, open(a.out, "w"), indent=1)
    print("written", a.out)


if __name__ == "__main__":
    main()
