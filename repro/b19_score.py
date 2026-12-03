"""Batch 19 scorer (designs/b19_learned_extrapolator.md; frozen with it). Reads <root>/<arm>_b19s<i>/log.csv (j2b9.py).
Arms: sd4v (genetic s, paper 5), sd4v_lrn (learned, lr evolvable from 0, s0 fixed 0), sd4v_lrng (learned + genetic s0),
sd4v_lrnfix (learned, lr fixed 0.02), sd4v_fv (s fixed 0.25), sd4v_f0 (s fixed 0). Per run (late = t >= t_end / 2):
  ill = mean illness onsets per agent-step over late rows;
  lr_late = mean population lr over late rows (learning arms);
  sp_late = within-population SD of the EFFECTIVE extrapolation over late rows (se_sd in learning arms, s_sd in sd4v);
  ef_end = effective extrapolation in the last row (se in learning arms, s in sd4v).
Extinct runs (no agents in a late row) are dropped and counted. Bootstrap over seeds, B 10000, seed 12345.
HIT: P-1, P-5 one-sample CI lower > 0.005; P-2, P-3, P-4 paired, registered direction with the CI excluding 0.
  python b19_score.py [--root runs/j2live] [--out runs/b19_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

from readout_guard import require

TAGS = [f"_b19s{i}" for i in range(10)]
B = 10000
ARMS = ["sd4v", "sd4v_lrn", "sd4v_lrng", "sd4v_lrnfix", "sd4v_fv", "sd4v_f0"]
LRN = ["sd4v_lrn", "sd4v_lrng", "sd4v_lrnfix"]


def load(root, arm, tag):
    d = os.path.join(root, arm + tag)
    try:
        cf = json.load(open(os.path.join(d, "config.json")))
    except Exception:
        return None
    if "minutes" not in cf:
        return None
    rows = list(csv.DictReader(open(os.path.join(d, "log.csv"))))
    f = lambda r, k: float(r[k]) if r.get(k, "") not in ("", None) else math.nan  # noqa: E731
    t_end = int(f(rows[-1], "t"))
    late = [r for r in rows if f(r, "t") >= t_end / 2]
    if not late or any(f(r, "n") == 0 for r in late):
        return dict(extinct=True)
    m = lambda k: float(np.nanmean([f(r, k) for r in late]))  # noqa: E731
    out = dict(extinct=False, ill=m("ill"))
    if arm in LRN:
        out.update(lr_late=m("lr"), sp_late=m("se_sd"), ef_end=f(rows[-1], "se"))
    elif arm == "sd4v":
        out.update(sp_late=m("s_sd"), ef_end=f(rows[-1], "s"))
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
    ap.add_argument("--out", default=os.path.join(here, "runs", "b19_score.json"))
    a = ap.parse_args()
    d = Data(a.root)
    if not all(v is not None for arm in ARMS for v in d.cell(arm).values()):
        print("pending"); return
    require(d, ARMS, "ill")
    require(d, LRN, "lr_late")
    require(d, LRN + ["sd4v"], "sp_late")
    rng = np.random.default_rng(12345)
    C = {}
    for pid, arm in (("P-1", "sd4v_lrn"), ("P-5", "sd4v_lrng")):
        x = np.array(list(d.vals(arm, "lr_late").values()))
        C[pid] = dict(mean=float(x.mean()), ci=ci(x, rng), n=len(x))
    for pid, (a1, a2, k) in {"P-2": ("sd4v", "sd4v_lrn", "ill"), "P-3": ("sd4v", "sd4v_lrnfix", "ill"),
                             "P-4": ("sd4v", "sd4v_lrn", "sp_late")}.items():
        v1, v2 = d.vals(a1, k), d.vals(a2, k)
        ts = sorted(set(v1) & set(v2))
        x = np.array([v1[t] - v2[t] for t in ts])
        C[pid] = dict(mean=float(x.mean()), ci=ci(x, rng), n=len(x), pos=int((x > 0).sum()))
    V = {"P-1": C["P-1"]["ci"][0] > 0.005, "P-5": C["P-5"]["ci"][0] > 0.005}
    V.update({p: C[p]["mean"] > 0 and C[p]["ci"][0] > 0 for p in ("P-2", "P-3", "P-4")})
    cells = {k: {arm: float(np.mean(list(d.vals(arm, k).values()))) for arm in ARMS if d.vals(arm, k)}
             for k in ("ill", "lr_late", "sp_late", "ef_end")}
    ill = cells["ill"]
    share = {arm: (ill["sd4v_f0"] - ill[arm]) / (ill["sd4v_f0"] - ill["sd4v_fv"]) for arm in ["sd4v"] + LRN}
    ext = {arm: sum(1 for v in d.cell(arm).values() if v.get("extinct")) for arm in ARMS}
    out = dict(verdicts={k: ("HIT" if V[k] else "miss") for k in sorted(V)}, contrasts=C, cells=cells,
               gap_share_exploratory=share, extinct=ext)
    json.dump(out, open(a.out, "w"), indent=1)
    print(out["verdicts"], {k: round(v, 3) for k, v in share.items()}, ext)


if __name__ == "__main__":
    main()
