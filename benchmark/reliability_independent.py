"""Second coding round, re-reported for the three coders who are not authors (B, C, D).

`reliability_block.ipynb` (3 Nov 2026) reported the block for coders A, B and C. Coder A is an author, and since
the rule of 25 Nov 2026 (data/DATA_RULES.md) A's labels enter no majority and no reliability figure. This script
recomputes every statistic of that notebook, with the same definitions, for B, C and D, so that the Phase 1 paper
and the Phase 2 paper report the same coders. Nothing is chosen here: all pairs and all levels are printed.

Run: python benchmark/reliability_independent.py  ->  benchmark/outputs/reliability_independent.md
"""
from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, roc_auc_score

FW = Path(__file__).resolve().parents[1]
LAB = FW.parent / "xai-contestation-labelling" / "labels"
FILES = {"A": "c_433b209090", "B": "c_bf6244ebdc", "C": "c_01534ba437", "D": "c_b59a2c33e1"}
IND = "BCD"
PAIRS = list(combinations(IND, 2))
N_F, N_U = 330, 4614                      # participant lines on explanation slides: flagged pool, unflagged pool
T_DISPUTE = 0.17
B_SEED, B_N = 20261103, 2000
COARSE = {
    "target": {"prediction": "conclusion", "reasoning": "account", "evidence": "account", "input data": "account",
               "explanation representation": "form", "system competence": "authority"},
    "presence": {"explicit": "explicit", "implicit": "implicit", "ambiguous": "implicit"},
    "interaction_act": {"request for justification": "ask", "direct challenge": "assert wrong", "rejection": "assert wrong",
                        "counterexample": "assert wrong", "correction": "propose", "alternative proposal": "propose",
                        "request to acknowledge uncertainty": "uncertainty"},
    "grounds": {"presentation ambiguity": "checkable", "internal inconsistency": "checkable", "missing evidence": "checkable",
                "data-quality concern": "checkable", "causal implausibility": "checkable",
                "domain knowledge": "not checkable", "technical knowledge": "not checkable", "prior experience": "not checkable"},
    "expected_response": {"revise": "revise-type", "incorporate correction": "revise-type", "justify": "hold-type",
                          "expose conflicting evidence": "hold-type", "provide additional information": "hold-type",
                          "acknowledge uncertainty": "surface-type", "defer to human expertise": "surface-type"},
}
DIMS = list(COARSE)


def ac1(a, b) -> float:
    a, b = np.asarray(a), np.asarray(b)
    pa = (a == b).mean(); cats = np.union1d(a, b)
    pi = np.array([((a == k).mean() + (b == k).mean()) / 2 for k in cats])
    pe = (pi * (1 - pi)).sum() / (len(cats) - 1) if len(cats) > 1 else 1.0
    return (pa - pe) / (1 - pe) if pe < 1 else np.nan


def kappa(a, b) -> float:
    a, b = np.asarray(a), np.asarray(b)
    return cohen_kappa_score(a, b) if len(np.union1d(a, b)) > 1 else np.nan


def fleiss(cols) -> float:
    M = np.array([[sum(c[i] == "yes" for c in cols), sum(c[i] != "yes" for c in cols)] for i in range(len(cols[0]))])
    n = M.sum(1)[0]; P = ((M ** 2).sum(1) - n) / (n * (n - 1)); pj = M.sum(0) / M.sum()
    return (P.mean() - (pj ** 2).sum()) / (1 - (pj ** 2).sum())


def rng_(lo, hi, pct=False) -> str:
    return f"{lo:.0%}–{hi:.0%}" if pct else f"{lo:.2f}–{hi:.2f}"


def table(df: pd.DataFrame) -> list[str]:
    L = ["| " + " | ".join(str(c) for c in df.columns) + " |", "|" + "---|" * len(df.columns)]
    return L + ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)] + [""]


def main() -> None:
    eps = pd.read_csv(FW / "data" / "episodes_to_label.csv", keep_default_na=False).set_index("episode_id")
    order = pd.read_csv(FW / "data" / "queue_order.csv").set_index("episode_id")
    block = list(order[order.queue_pos <= 100].index)
    frames = []
    for letter, code in FILES.items():
        d = pd.read_csv(LAB / f"{code}.csv", dtype=str, keep_default_na=False)
        d = d[pd.to_numeric(d.is_skipped).astype(int) == 0]
        frames.append(d.assign(coder=letter))
    lab = (pd.concat(frames).sort_values("created_at").drop_duplicates(["coder", "episode_id"], keep="last")
           .set_index(["coder", "episode_id"]))
    batch = eps.loc[block, "sample_batch"]
    flagged = [e for e in block if batch[e] == "flagged"]; rand = [e for e in block if batch[e] != "flagged"]
    con = {c: lab.loc[c].reindex(block).is_contestation for c in "ABCD"}
    req = {c: lab.loc[c].reindex(block).explanation_request for c in "ABCD"}
    anyp = {c: pd.Series(np.where((con[c] == "yes") | (req[c] == "yes"), "yes", "no"), index=block) for c in "ABCD"}
    L = ["# Second coding round: the three coders who are not authors (B, C, D)", "",
         f"Block: {len(block)} episodes ({len(flagged)} flagged, {len(rand)} random unflagged); every coder labelled all of them.", ""]

    # ---- 1. presence, request, any push-back
    rows = []
    for name, ids in [("block", block), ("flagged", flagged), ("random unflagged", rand)]:
        for label, d in [("contestation", con), ("request", req), ("any push-back", anyp)]:
            pw = [kappa(d[a][ids], d[b][ids]) for a, b in PAIRS]; ag = [(d[a][ids] == d[b][ids]).mean() for a, b in PAIRS]
            a1 = [ac1(d[a][ids], d[b][ids]) for a, b in PAIRS]
            una = int(sum(len({d[c][e] for c in IND}) == 1 for e in ids))
            rows.append({"set": name, "label": label, "n": len(ids), "Fleiss κ": f"{fleiss([d[c][ids].values for c in IND]):.2f}",
                         "pairwise κ": rng_(min(pw), max(pw)), "pairwise agreement": rng_(min(ag), max(ag), True),
                         "pairwise AC1": rng_(min(a1), max(a1)), "unanimous": una})
    L += ["## 1. Agreement on the block", ""] + table(pd.DataFrame(rows))
    tr = eps.loc[block, "transcript_id"].values
    rng = np.random.default_rng(B_SEED); idx = [np.flatnonzero(tr == t) for t in np.unique(tr)]
    bs = []
    for _ in range(B_N):
        r = np.concatenate([idx[i] for i in rng.integers(len(idx), size=len(idx))])
        bs.append(fleiss([con[c].values[r] for c in IND]))
    L += [f"Fleiss κ on contestation, 95% interval by bootstrap over participants: {np.percentile(bs, 2.5):.2f}–{np.percentile(bs, 97.5):.2f}.", ""]
    L += [f"Sensitivity, not used: coders A, B, C (the trio of the first report) Fleiss κ = {fleiss([con[c].values for c in 'ABC']):.2f}; "
          f"all four coders Fleiss κ = {fleiss([con[c].values for c in 'ABCD']):.2f}.", ""]
    for name, ids in [("block", block), ("flagged", flagged)]:
        tot = gate = 0
        for a, b in PAIRS:
            dis = [e for e in ids if con[a][e] != con[b][e]]; tot += len(dis)
            gate += sum(1 for e in dis if anyp[a][e] == "yes" and anyp[b][e] == "yes")
        L.append(f"{name}: contestation disagreements over the three pairs = {tot}; both coders saw push-back and differed only on dispute vs request in {gate} ({gate / max(tot, 1):.0%}).")
    L.append("")

    # ---- 2. structure dimensions, pairwise, on episodes both coders marked as contestation
    full = {c: lab.loc[c] for c in IND}
    rows = []
    for scope in ["block", "all overlap"]:
        for a, b in PAIRS:
            i = full[a].index.intersection(full[b].index)
            if scope == "block":
                i = i.intersection(block)
            A, B = full[a].loc[i], full[b].loc[i]
            yes = i[(A.is_contestation == "yes").values & (B.is_contestation == "yes").values]
            for d in DIMS:
                x, y = A.loc[yes, d].fillna(""), B.loc[yes, d].fillna("")
                cx, cy = x.map(COARSE[d]).fillna("?"), y.map(COARSE[d]).fillna("?")
                rows.append({"scope": scope, "pair": a + "–" + b, "n both yes": len(yes), "dimension": d, "fine κ": f"{kappa(x, y):.2f}",
                             "coarse agreement": f"{(cx.values == cy.values).mean():.2f}", "coarse κ": f"{kappa(cx, cy):.2f}", "coarse AC1": f"{ac1(cx, cy):.2f}"})
    D = pd.DataFrame(rows)
    L += ["## 2. Structure dimensions, pairwise, on episodes both coders marked as contestation", ""] + table(D)
    summ = []
    for scope in ["block", "all overlap"]:
        for d in DIMS:
            s = D[(D.scope == scope) & (D.dimension == d)]
            f = s["fine κ"].astype(float); c = s["coarse κ"].astype(float); a1 = s["coarse AC1"].astype(float)
            summ.append({"scope": scope, "dimension": d, "n both yes (pairs)": "/".join(str(v) for v in s["n both yes"]),
                         "fine κ range": rng_(f.min(), f.max()), "coarse κ range": rng_(c.min(), c.max()), "coarse AC1 range": rng_(a1.min(), a1.max())})
    L += ["Ranges over the three pairs:", ""] + table(pd.DataFrame(summ))

    # ---- 3. what is contested: form objection / content dispute / prediction dispute / none (n = 100)
    cat = {}
    rows = []
    for c in IND:
        X = full[c].reindex(block)
        form = (X.explanation_request == "yes") | ((X.is_contestation == "yes") & (X.target == "explanation representation"))
        pred = (X.is_contestation == "yes") & (X.target == "prediction")
        content = (X.is_contestation == "yes") & ~X.target.isin(["prediction", "explanation representation"])
        cat[c] = pd.Series(np.select([pred, form, content], ["prediction", "form", "content"], "none"), index=block)
        rows.append({"coder": c, "prediction dispute": int(pred.sum()), "form objection": int(form.sum()), "content dispute": int(content.sum()),
                     "random half: prediction": int(pred[rand].sum()), "random half: form": int(form[rand].sum()), "random half: content": int(content[rand].sum())})
    L += ["## 3. What is contested, per coder (block, n = 100; random half, n = 46)", ""] + table(pd.DataFrame(rows))
    pw = [kappa(cat[a], cat[b]) for a, b in PAIRS]
    L += [f"Four-way label (form / content / prediction / none), pairwise κ: {rng_(min(pw), max(pw))} "
          f"({', '.join(f'{a}–{b} {k:.2f}' for (a, b), k in zip(PAIRS, pw))}).", ""]

    # ---- 4. filter recall and the zero-shot detector, against the majority of B, C, D
    lab258 = pd.read_csv(FW / "data" / "labels_258.csv", keep_default_na=False).set_index("episode_id")
    test = lab258[lab258.standing == "test"]
    L += ["## 4. Lexical filter recall and zero-shot detection (labels: `data/labels_258.csv`, standing = test)", ""]
    rows = []
    for name, T in [("block (100)", test[test.index.isin(block)]), ("all agreed-label episodes (137)", test)]:
        y = (T.contestation == "yes").astype(int); p = pd.to_numeric(T.p_contestation_jev); f = (p >= T_DISPUTE).astype(int)
        fl = T.sample_batch == "flagged"
        rf, ru = y[fl].mean(), y[~fl].mean()
        tp_f, tp_u = (y & f)[fl].mean(), (y & f)[~fl].mean(); fr_f, fr_u = f[fl].mean(), f[~fl].mean()
        rows.append({"set": name, "n": len(T), "contestation": int(y.sum()), "flagged yes / n": f"{int(y[fl].sum())}/{int(fl.sum())}",
                     "random yes / n": f"{int(y[~fl].sum())}/{int((~fl).sum())}", "filter recall": f"{rf * N_F / (rf * N_F + ru * N_U):.2f}",
                     "AUC": f"{roc_auc_score(y, p):.2f}", "precision": f"{(y & f).sum() / f.sum():.2f}", "recall": f"{(y & f).sum() / y.sum():.2f}",
                     "κ": f"{cohen_kappa_score(y, f):.2f}",
                     "precision, pool-weighted": f"{(tp_f * N_F + tp_u * N_U) / (fr_f * N_F + fr_u * N_U):.2f}",
                     "recall, pool-weighted": f"{(tp_f * N_F + tp_u * N_U) / (rf * N_F + ru * N_U):.2f}",
                     "random half: flags / objections found": f"{int(f[~fl].sum())} / {int((y & f)[~fl].sum())} of {int(y[~fl].sum())}"})
    L += table(pd.DataFrame(rows))
    L += ["Detector: one Jev 1.14 run on the current text of all 258 episodes (`jev_258_v12.csv`), threshold 0.17 fixed on the Phase 1 audit sample.", ""]

    out = FW / "benchmark" / "outputs" / "reliability_independent.md"
    out.write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
