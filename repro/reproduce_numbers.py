"""Paper 12: re-derive every number quoted in paper.md from the shipped run outputs (numpy only; no simulator is run).
    python reproduce_numbers.py      # prints each number with its label and writes numbers.json
Label prefixes:
  C.  hash checks (accepting raw, LF-normalised or CRLF bytes; C.sha.*.match records which), run counts and the
      batch 19 cross-host byte check (C.b19_xhost_identical)
  L.  batch 19 (b19_score.py, frozen with prereg/b19_learned_extrapolator.md); L.mancheck = its registered gate
  H.  batch 23 (b23_score.py, prereg/b23_learning_hides.md); H.mancheck
  R.  exploratory numbers added after red-team review 1 (analysis/p12_rt1.py)
  G.  batch 32 (b32_score.py, prereg/b32_k8_compensation.md); G.mancheck
  B.  batch 33 (b33_score.py, prereg/b33_teacher_hiding.md); B.mancheck; B.xhost_identical = its two registered
      cross-host byte checks
  W.  exploratory numbers added after red-team review 2 (analysis/p12_rt2.py; post hoc, batch 33 runs)
  V.  post hoc numbers added after the version 2 red-team pass (analysis/p12_v2.py; batch 40 runs)
  Z.  post hoc numbers added after the version 3 red-team pass (analysis/p12_v3.py; batch 45 runs)
  M.  batch 45, compensation with the bite teacher and the heavy tail of effective s (b45_score.py, prereg/b45_bite_compensation.md;
      version 3); M.mancheck
  Q.  batch 40, the bite teacher at k 8 and a k 4 genetic + bite arm (b40_score.py, prereg/b40_k8_bite.md; version 2)
Interval values are {mean, ci: [2.5%, 97.5%], ...} (percentile bootstrap over seeds, B 10000, seed 12345)."""
import filecmp
import hashlib
import json
import os
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, "..", "prereg")
_R19, _R23, _R32 = "b19_learned_extrapolator.sha256", "b23_learning_hides.sha256", "b32_k8_compensation.sha256"
_R33 = "b33_teacher_hiding.sha256"
_R40 = "b40_k8_bite.sha256"
_R45 = "b45_bite_compensation.sha256"
REG = {"b19_score.py": _R19, "sim/j2b9.py": _R19, "sim/sim2_b6.py": _R19, "sim/cfg_guard.py": _R19, "sim/expR.py": _R19,
       "readout_guard.py": _R19, "mancheck.py": _R19, "../prereg/mancheck_b19.json": _R19, "runs/b19_queue_nuc.json": _R19,
       "runs/b19_queue_pit.json": _R19, "../prereg/b19_learned_extrapolator.md": _R19,
       "b23_score.py": _R23, "sim/j2b10.py": _R23, "../prereg/mancheck_b23.json": _R23, "runs/b23_queue_nuc.json": _R23,
       "../prereg/b23_learning_hides.md": _R23,
       "b32_score.py": _R32, "sim/j2b11.py": _R32, "../prereg/mancheck_b32.json": _R32, "runs/b32_queue_nuc.json": _R32,
       "../prereg/b32_k8_compensation.md": _R32,
       "b33_score.py": _R33, "sim/j2b12.py": _R33, "sim/sim2_b7.py": _R33, "../prereg/mancheck_b33.json": _R33,
       "runs/b33_queue_pit.json": _R33, "runs/b33_queue_nuc.json": _R33, "../prereg/b33_teacher_hiding.md": _R33,
       "b40_score.py": _R40, "sim/j2b13.py": _R40, "../prereg/mancheck_b40.json": _R40, "runs/b40_queue_nuc.json": _R40,
       "../prereg/b40_k8_bite.md": _R40,
       "b45_score.py": _R45, "sim/j2b14.py": _R45, "../prereg/mancheck_b45.json": _R45, "runs/b45_queue.json": _R45,
       "../prereg/b45_bite_compensation.md": _R45}
OUT = {}


def hash_match(path, reg_hash):
    raw = open(path, "rb").read()
    lf = raw.replace(b"\r\n", b"\n")
    for mode, b in (("raw", raw), ("lf", lf), ("crlf", lf.replace(b"\n", b"\r\n"))):
        if hashlib.sha256(b).hexdigest() == reg_hash:
            return mode
    return None


def registered(regfile, path):
    base = os.path.basename(path)
    if isinstance(regfile, tuple):  # (hash file, registered name): the batch 20 simulator, shipped as k3_sim_b20.py
        regfile, base = regfile
    for line in open(os.path.join(P, regfile), encoding="utf-8"):
        p = line.split()
        if len(p) == 2 and os.path.basename(p[1].lstrip("*")) == base:
            return p[0]
    raise SystemExit(f"{path} not in {regfile}")


def run(args, check=True, capture=False):
    return subprocess.run([sys.executable] + args, cwd=H, check=check, text=True,
                          stdout=subprocess.PIPE if capture else subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          env=dict(os.environ, PYTHONIOENCODING="utf-8"))


def mancheck(spec):
    r = run(["mancheck.py", spec, "--root", "runs/j2live"], check=False, capture=True)
    return dict(passed=r.returncode == 0, lines=[ln for ln in r.stdout.splitlines() if not ln.startswith("PASS field")])


def flat(prefix, d, depth=0):
    for k, v in d.items():
        key = f"{prefix}.{k}"
        if isinstance(v, dict) and not ({"mean", "ci"} <= set(v)) and depth < 3:
            flat(key, v, depth + 1)
        else:
            OUT[key] = v


def main():
    for path, reg in REG.items():
        mode = hash_match(os.path.join(H, path), registered(reg, path))
        OUT[f"C.sha.{os.path.basename(path)}.{reg.split('.')[0]}"] = dict(matches_registered=mode is not None, match=mode)
        if mode is None:
            raise SystemExit(f"{path} does not match its registered hash in {reg}")
    for key, spec, score, out in (("L", "mancheck_b19.json", "b19_score.py", "b19_score.json"),
                                  ("H", "mancheck_b23.json", "b23_score.py", "b23_score.json"),
                                  ("G", "mancheck_b32.json", "b32_score.py", "b32_score.json"),
                                  ("B", "mancheck_b33.json", "b33_score.py", "b33_score.json"),
                                  ("Q", "mancheck_b40.json", "b40_score.py", "b40_score.json"),
                                  ("M", "mancheck_b45.json", "b45_score.py", "b45_score.json")):
        OUT[f"{key}.mancheck"] = mancheck(os.path.join("..", "prereg", spec))
        run([score])
        f = os.path.join(H, "runs", out)
        if os.path.exists(f):
            flat(key, json.load(open(f)))
    run(["analysis/p12_rt1.py"])
    flat("R", json.load(open(os.path.join(H, "runs", "p12_rt1.json"))))
    run(["analysis/p12_rt2.py"])
    flat("W", json.load(open(os.path.join(H, "runs", "p12_rt2.json"))))
    run(["analysis/p12_v2.py"])
    flat("V", json.load(open(os.path.join(H, "runs", "p12_v2.json"))))
    run(["analysis/p12_v3.py"])
    flat("Z", json.load(open(os.path.join(H, "runs", "p12_v3.json"))))
    jd = os.path.join(H, "runs", "j2live")
    a, b = os.path.join(jd, "sd4v_b19s8", "log.csv"), os.path.join(jd, "sd4v_b19s8_nucchk", "log.csv")
    OUT["C.b19_xhost_identical"] = filecmp.cmp(a, b, shallow=False)
    OUT["C.runs"] = {bt: sum(1 for d in os.listdir(jd) if f"_{bt}s" in d and not d.endswith(("_nucchk", "_pitchk")) and not d.startswith("sd4v_lrngB_b33s")) for bt in ("b19", "b23", "b32", "b33", "b40", "b45")}
    OUT["C.runs_b40_k4"] = sum(1 for d in os.listdir(jd) if d.startswith("sd4v_lrngB_b33s"))
    json.dump(OUT, open(os.path.join(H, "numbers.json"), "w"), indent=1, default=float)
    for k, v in OUT.items():
        print(k, json.dumps(v, default=float))


if __name__ == "__main__":
    main()
