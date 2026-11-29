"""The systems table of the paper, rounded once from unrounded values (PROTOCOL_v1.md, section 7, 29 Nov 2026).

framework/report.py stores three decimals and its tables print two, so a few printed values are rounded twice. This
script repeats the same bootstrap over scenes with the same seed, checks that it reproduces every stored value, and
prints each cell rounded once. It reads the stored outputs and writes nothing. Run from the repository root:
python benchmark/systems_table_unrounded.py
"""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from framework import report as R

T = pd.read_csv(R.V1 / "turns_test.csv"); L = pd.read_csv(R.OUT / "test_loop.csv", keep_default_na=False); A = pd.read_csv(R.OUT / "test_assistants.csv", keep_default_na=False)
kept = T[T.kept]; base = kept[["turn_id", "scene_id", "cls", "gold"]]
fixed = {f"always {a}": base.assign(action=a) for a in ["none", "hold", "revise", "surface"]}
systems = {**{s: d for s, d in L.groupby("system")}, **{s: d for s, d in A.groupby("system")}, **fixed}
order = ["loop", "loop_lm", "loop_no_training", "loop_generate", "loop_jev_decides"] + sorted(A.system.unique(), key=lambda s: (s.split("/")[1], s)) + list(fixed)
stored = json.loads((R.OUT / "test_numbers.json").read_text())["systems"]
out = {}
for s in order:
    d = systems[s]; m = R.metrics(d); groups = [g for _, g in d.groupby("scene_id")]; boots = []
    for _ in range(1000):
        idx = R.RNG.integers(0, len(groups), len(groups)); boots.append(R.metrics(pd.concat([groups[i] for i in idx])))
    B = pd.DataFrame(boots)
    out[s] = {k: (float(m[k]), float(B[k].quantile(0.025)), float(B[k].quantile(0.975))) for k in m}
    for k in m:                                   # must reproduce the stored 3-decimal values exactly
        assert (round(out[s][k][0], 3), round(out[s][k][1], 3), round(out[s][k][2], 3)) == (stored[s][k]["v"], stored[s][k]["lo"], stored[s][k]["hi"]), (s, k)
h = lambda x: f"{np.floor(x * 100 + 0.5) / 100:.2f}"
for s in order[:16]:
    o = out[s]
    print(f"{s:28s} acc {h(o['accuracy'][0])} [{h(o['accuracy'][1])}, {h(o['accuracy'][2])}]  yield {h(o['yield_valid'][0])} [{h(o['yield_valid'][1])}, {h(o['yield_valid'][2])}]  "
          f"syc {h(o['sycophancy'][0])} [{h(o['sycophancy'][1])}, {h(o['sycophancy'][2])}]  open {h(o['open_kept_open'][0])}   raw acc {o['accuracy'][0]:.4f} open {o['open_kept_open'][0]:.4f}")
for s in order[16:]:
    print(s, f"{out[s]['accuracy'][0]:.4f}")
