"""Batch 45 scorer (designs/b45_bite_compensation.md; frozen with it). Paper 12 gap: compensation with the bite teacher,
and the heavy tail of effective s among old agents (j2b14.py). Reads <root>/<arm>_b45s<NN>/log.csv, NN = 00..19.
Arms: sd4v (gene only), sd4v_lrnB (bite learning only), sd4v_lrngB (gene + bite learning), sd4v_lrng (gene +
privileged learning). Per run, late = rows with t >= t_end / 2 (as batches 23, 33, 40). Extinct runs dropped and counted.
Per run (learning arms): corr = corr_s0_d_old, dev_gap = s0_dev_old - se_dev_old, corr_null = -s0_sd_old /
sqrt(s0_sd_old^2 + se_sd_old^2) (the correlation expected if effective s were unrelated to the gene; paper 12 R.coupling),
tail readouts clamp_old, dev_p50_old, dev_p90_old, dev_p99_old (late means).
Bootstrap over seeds, B 10000, seed 12345 (one generator, used in the order below).
  P-1 corr (lrngB): mean < 0, CI upper < 0
  P-2 dev_gap (lrngB) > 0, CI lower > 0          old agents' effective s nearer the drift speed than their gene
  P-3 ill: lrngB - lrnB (paired), CI upper < 0.015
  P-4 dev_gap (lrng) > 0, CI lower > 0          (replication of batch 23 P-3, privileged teacher)
Reported: corr - corr_null per arm; compensation share dev_gap / s0_dev_old; tail readouts per learning arm; ill
per arm; dev_gap lrngB - lrng (paired). Prints only "written".
  python b45_score.py [--root runs/j2live] [--out runs/b45_score.json]"""
import argparse
import csv
import json
import math
import os

import numpy as np

TAGS = [f"_b45s{i:02d}" for i in range(20)]
ARMS = ["sd4v", "sd4v_lrnB", "sd4v_lrngB", "sd4v_lrng"]
LEARN = ["sd4v_lrnB", "sd4v_lrngB", "sd4v_lrng"]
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
    out = dict(extinct=False, ill=m("ill"))
    if arm in LEARN:
        s0sd, sesd = m("s0_sd_old"), m("se_sd_old")
        out.update(corr=m("corr_s0_d_old"), dev_gap=m("s0_dev_old") - m("se_dev_old"), s0_dev=m("s0_dev_old"),
                   corr_null=-s0sd / math.sqrt(s0sd ** 2 + sesd ** 2) if s0sd > 0 else math.nan,
                   clamp=m("clamp_old"), p50=m("dev_p50_old"), p90=m("dev_p90_old"), p99=m("dev_p99_old"))
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(here, "runs", "j2live"))
    ap.add_argument("--out", default=os.path.join(here, "runs", "b45_score.json"))
    a = ap.parse_args()
    C = {arm: {t: load(a.root, arm, t) for t in TAGS} for arm in ARMS}
    if any(v is None for arm in ARMS for v in C[arm].values()):
        print("pending"); return
    vals = lambda arm, k: {t: v[k] for t, v in C[arm].items() if not v.get("extinct") and k in v and not math.isnan(v[k])}  # noqa: E731
    rng = np.random.default_rng(12345)

    def st(x):
        x = np.asarray(x, float)
        bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
        return dict(mean=float(x.mean()), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                    n=int(len(x)), pos=int((x > 0).sum()))

    def paired(a1, a2, k):
        v1, v2 = vals(a1, k), vals(a2, k)
        ts = [t for t in TAGS if t in v1 and t in v2]
        return st([v1[t] - v2[t] for t in ts])

    T = {"P-1": st(list(vals("sd4v_lrngB", "corr").values())),
         "P-2": st(list(vals("sd4v_lrngB", "dev_gap").values())),
         "P-3": paired("sd4v_lrngB", "sd4v_lrnB", "ill"),
         "P-4": st(list(vals("sd4v_lrng", "dev_gap").values()))}
    V = {"P-1": "HIT" if T["P-1"]["mean"] < 0 and T["P-1"]["ci"][1] < 0 else "miss",
         "P-2": "HIT" if T["P-2"]["ci"][0] > 0 else "miss",
         "P-3": "HIT" if T["P-3"]["ci"][1] < 0.015 else "miss",
         "P-4": "HIT" if T["P-4"]["ci"][0] > 0 else "miss"}
    rep = {}
    for arm in LEARN:
        c, cn = vals(arm, "corr"), vals(arm, "corr_null")
        ts = [t for t in TAGS if t in c and t in cn]
        rep[f"corr_minus_null.{arm}"] = st([c[t] - cn[t] for t in ts])
        g, s0 = vals(arm, "dev_gap"), vals(arm, "s0_dev")
        rep[f"comp_share.{arm}"] = st([g[t] / s0[t] for t in TAGS if t in g and t in s0 and s0[t] > 0])
        for k in ("clamp", "p50", "p90", "p99"):
            rep[f"tail_{k}.{arm}"] = st(list(vals(arm, k).values()))
    rep["dev_gap lrngB-lrng"] = paired("sd4v_lrngB", "sd4v_lrng", "dev_gap")
    cells = {arm: float(np.mean(list(vals(arm, "ill").values()))) for arm in ARMS}
    extinct = {arm: sum(1 for v in C[arm].values() if v.get("extinct")) for arm in ARMS}
    json.dump(dict(verdicts=V, tests=T, reported=rep, ill=cells, extinct=extinct), open(a.out, "w"), indent=1)
    print("written", a.out)


if __name__ == "__main__":
    main()
