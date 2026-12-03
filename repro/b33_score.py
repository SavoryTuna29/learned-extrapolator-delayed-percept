"""Batch 33 scorer (designs/b33_teacher_hiding.md; frozen with it). Reads <root>/<arm>_b33s<ii>/log.csv (j2b12.py).
Per run, late = rows with t >= t_end / 2: ill, s_sd_late (within-population SD of the GENE s0), lr_late. Extinct runs
dropped and counted. Bootstrap over seeds, B 10000, seed 12345.
  P-1 hiding: MEDIAN of paired s_sd_late(sd4v_lrng) - s_sd_late(sd4v) over _b33s00..29 > 0, bootstrap CI of the median
      excluding 0
  P-2 ill: sd4v_f0 - sd4v_lrnB > 0 (paired, _b33s00..09): learning from bite taste reduces illness
  P-3 ill: sd4v_m01 - sd4v_lrnB > 0 (paired): bite-taste learning beats a low-mutation gene from founders 0
  P-4 lr_late: sd4v_lrnB - sd4v_lrnull > 0 (paired): selection on lr with the realistic teacher
  P-5 lr_late: sd4v_lrn - sd4v_lrnull > 0 (paired): selection on lr with the privileged teacher
  Reported: cells (ill, s_sd_late, lr_late, s_end of sd4v_m01), gap shares (f0 -> fv), the mean paired hiding difference.
  Registered byte checks (reported): sd4v_lrn_b19s7 (PIT) vs sd4v_lrn_b19s7_nucchk; sd4v_lrnB_b33s00 vs its _pitchk.
  python b33_score.py [--root runs/j2live] [--out runs/b33_score.json]"""
import argparse
import csv
import filecmp
import json
import math
import os

import numpy as np

from readout_guard import require

T30 = [f"_b33s{i:02d}" for i in range(30)]
T10 = T30[:10]
ARMS = {"sd4v": T30, "sd4v_lrng": T30, "sd4v_lrn": T10, "sd4v_lrnB": T10, "sd4v_lrnull": T10, "sd4v_m01": T10,
        "sd4v_f0": T10, "sd4v_fv": T10}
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
    if arm in ("sd4v_lrn", "sd4v_lrnB", "sd4v_lrnull", "sd4v_lrng"):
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
    ap.add_argument("--out", default=os.path.join(here, "runs", "b33_score.json"))
    a = ap.parse_args()
    d = Data(a.root)
    if not all(v is not None for arm in ARMS for v in d.cell(arm).values()):
        print("pending"); return
    require(d, list(ARMS), "ill"); require(d, ["sd4v", "sd4v_lrng"], "s_sd_late")
    rng = np.random.default_rng(12345)

    def pdiff(a1, a2, k):
        v1, v2 = d.vals(a1, k), d.vals(a2, k); ts = sorted(set(v1) & set(v2))
        return np.array([v1[t] - v2[t] for t in ts])

    def mean_ci(x):
        bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
        return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=len(x), pos=int((x > 0).sum()))
    x = pdiff("sd4v_lrng", "sd4v", "s_sd_late")
    bm = np.median(x[rng.integers(0, len(x), (B, len(x)))], axis=1)
    C = {"P-1": dict(median=float(np.median(x)), ci=[float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))], n=len(x),
                     pos=int((x > 0).sum()), mean=float(x.mean()))}
    for pid, (a1, a2, k) in {"P-2": ("sd4v_f0", "sd4v_lrnB", "ill"), "P-3": ("sd4v_m01", "sd4v_lrnB", "ill"),
                             "P-4": ("sd4v_lrnB", "sd4v_lrnull", "lr_late"), "P-5": ("sd4v_lrn", "sd4v_lrnull", "lr_late")}.items():
        C[pid] = mean_ci(pdiff(a1, a2, k))
    V = {"P-1": C["P-1"]["median"] > 0 and C["P-1"]["ci"][0] > 0}
    V.update({p: C[p]["mean"] > 0 and C[p]["ci"][0] > 0 for p in ("P-2", "P-3", "P-4", "P-5")})
    cells = {k: {arm: float(np.mean(list(d.vals(arm, k).values()))) for arm in ARMS if d.vals(arm, k)} for k in ("ill", "s_sd_late", "lr_late", "s_end")}
    i0, iv = cells["ill"]["sd4v_f0"], cells["ill"]["sd4v_fv"]
    gap = {arm: (i0 - v) / (i0 - iv) for arm, v in cells["ill"].items() if arm not in ("sd4v_f0", "sd4v_fv")}
    ext = {arm: sum(1 for v in d.cell(arm).values() if v.get("extinct")) for arm in ARMS}
    chk = {}
    for x1, x2 in (("sd4v_lrn_b19s7", "sd4v_lrn_b19s7_nucchk"), ("sd4v_lrnB_b33s00", "sd4v_lrnB_b33s00_pitchk")):
        p1, p2 = os.path.join(a.root, x1, "log.csv"), os.path.join(a.root, x2, "log.csv")
        chk[x2] = filecmp.cmp(p1, p2, shallow=False) if os.path.exists(p1) and os.path.exists(p2) else None
    out = dict(verdicts={k: ("HIT" if v else "miss") for k, v in V.items()}, contrasts=C, cells=cells, gap_share=gap,
               extinct=ext, xhost_identical=chk)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], ext, chk)


if __name__ == "__main__":
    main()
