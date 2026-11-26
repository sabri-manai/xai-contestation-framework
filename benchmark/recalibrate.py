"""Cross-validated recalibration of the dispute threshold on the 258 (DATA_RULES, 26 Nov 2026; secondary analysis).

For each of the five participant folds the standing rule (lowest threshold with precision >= 0.75) is applied to the
test-standing episodes of the other four folds; that threshold is then used on the held-out fold. No episode is
scored with a threshold it helped to choose. Writes benchmark/outputs/recalibrated_thresholds.csv and recalibrate.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark" / "outputs"
FLOOR = 0.75


def by_rule(y, p):
    for t in np.round(np.arange(0.05, 0.96, 0.01), 2):
        pred = p >= t
        if pred.sum() and y[pred].mean() >= FLOOR:
            return float(t)
    return 0.5


def prf(y, pred):
    tp, fp, fn = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum()), int((~pred & (y == 1)).sum())
    return {"n": len(y), "yes": int(y.sum()), "flags": int(pred.sum()), "precision": round(tp / max(tp + fp, 1), 2), "recall": round(tp / max(tp + fn, 1), 2)}


if __name__ == "__main__":
    lab = pd.read_csv(ROOT / "data" / "labels_258.csv", keep_default_na=False)
    lab["p"] = pd.to_numeric(lab.p_contestation_jev, errors="coerce")
    tst = lab[lab.standing == "test"].copy()
    tst["y"] = (tst.contestation == "yes").astype(int)
    thr = {int(f): by_rule(tst[tst.fold != f].y, tst[tst.fold != f].p) for f in sorted(lab.fold.unique())}
    lab["t_dispute_cv"] = lab.fold.map(thr)
    lab[["episode_id", "fold", "t_dispute_cv"]].to_csv(OUT / "recalibrated_thresholds.csv", index=False)
    tst["t"] = tst.fold.map(thr)
    rows = []
    for name, sub in [("all test-standing", tst), ("keyword-selected sample", tst[tst.sample_batch == "flagged"]), ("random sample", tst[tst.sample_batch != "flagged"])]:
        rows.append({"sample": name, "threshold": "0.17 (fixed on gold)", **prf(sub.y, sub.p >= 0.17)})
        rows.append({"sample": name, "threshold": "cross-validated", **prf(sub.y, sub.p >= sub.t)})
    T = pd.DataFrame(rows)
    L = ["# Dispute gate: threshold fixed on gold against a cross-validated in-domain threshold", "",
         f"Thresholds per held-out fold: {thr}. Rule and status (secondary analysis): `data/DATA_RULES.md`, 26 Nov 2026.", "",
         "| " + " | ".join(T.columns) + " |", "|" + "---|" * len(T.columns)] + ["| " + " | ".join(str(v) for v in r) + " |" for r in T.values]
    (OUT / "recalibrate.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
