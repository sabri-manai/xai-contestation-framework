"""Stronger detectors, chosen on gold (DATA_RULES, 26 Nov 2026).

Candidates: Jev (as run) and three larger language models with the coding-guide prompt of the gpt-4o-mini baseline.
The detector and its dispute threshold are chosen on the 70 evaluated gold episodes; every candidate is then scored
once on the 258. Writes benchmark/outputs/detect_stronger.md and detect_stronger_scores.csv.
Run: python benchmark/detect_stronger.py
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmark"))
from framework.api import chat, parse_json  # noqa: E402
from framework.pipeline import RULES, REQUEST_RULES  # noqa: E402
from jev_258 import unit_window  # noqa: E402

OUT = ROOT / "benchmark" / "outputs"
MODELS = {"gpt-4.1": "openai/gpt-4.1", "claude-sonnet-4.5": "anthropic/claude-sonnet-4.5", "gemini-2.5-pro": "google/gemini-2.5-pro"}
PRECISION_FLOOR = 0.75
SYSTEM = ("You apply a coding guide to one line of a Polish think-aloud transcript about an AI mushroom classifier's explanations. "
          "Polish is authoritative, English is a translation. Lines are tagged INT: (interviewer) and P: (participant). "
          "Output one JSON object: {\"p_contestation\": <0-1>, \"p_request\": <0-1>}.\n"
          f"CONTESTATION: {RULES}\nEXPLANATION REQUEST: {REQUEST_RULES}")       # the prompt of the gpt-4o-mini baseline, unchanged


def score(model: str, ep: dict) -> dict:
    user = json.dumps({"participant_group": ep["participant_group"], "explanation_format": ep["explanation_format"],
                       "context_pl": unit_window(ep["context_pl"], ep["text_pl"]), "target_pl": ep["text_pl"],
                       "context_en": unit_window(ep["context_en"], ep["text_en"]), "target_en": ep["text_en"]}, ensure_ascii=False)
    try:
        out = chat(MODELS[model], [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                   max_tokens=3000 if "gemini" in model else 80, cache_kind="detect_stronger")
        j = parse_json(out["text"] or "")
        return {"episode_id": ep["episode_id"], "p_c": float(j["p_contestation"]), "p_r": float(j["p_request"])}
    except Exception:
        return {"episode_id": ep["episode_id"], "p_c": np.nan, "p_r": np.nan}


def run(model: str, eps: pd.DataFrame) -> pd.DataFrame:
    with ThreadPoolExecutor(12) as ex:
        return pd.DataFrame(list(ex.map(lambda e: score(model, e), eps.to_dict("records")))).set_index("episode_id")


def threshold_by_rule(y: pd.Series, p: pd.Series) -> float:
    for t in np.round(np.arange(0.05, 0.96, 0.01), 2):
        pred = p >= t
        if pred.sum() and (y[pred] == 1).mean() >= PRECISION_FLOOR:
            return float(t)
    return 0.5


def prf(y: pd.Series, p: pd.Series, t: float) -> dict:
    pred = p >= t
    tp, fp, fn = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum()), int((~pred & (y == 1)).sum())
    return {"AUC": round(roc_auc_score(y, p), 2) if y.nunique() > 1 else np.nan, "threshold": t, "flags": int(pred.sum()),
            "precision": round(tp / max(tp + fp, 1), 2), "recall": round(tp / max(tp + fn, 1), 2)}


def md(df: pd.DataFrame) -> str:
    return "\n".join(["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)] + ["| " + " | ".join(str(v) for v in r) + " |" for r in df.values])


if __name__ == "__main__":
    gold = pd.read_csv(ROOT / "data" / "gold_standard.csv", keep_default_na=False)
    tiers = pd.read_csv(ROOT / "data" / "gold_tiers.csv", keep_default_na=False)
    gold = gold[~gold.episode_id.isin(tiers[tiers.in_guide.astype(str).str.lower() == "true"].episode_id)].reset_index(drop=True)
    yg = (gold.set_index("episode_id").is_contestation == "yes").astype(int)
    cache = pd.read_csv(OUT / "jev_detect_cache.csv", keep_default_na=False)
    jg = cache[(cache.split == "gold") & (cache.window == "unit")].assign(p=lambda d: pd.to_numeric(d.p_contestation)).groupby("episode_id").p.mean()
    G = {"Jev 1.14": jg.reindex(yg.index)}
    for m in MODELS:
        G[m] = run(m, gold).p_c.reindex(yg.index)
    rows, thr = [], {}
    for name, p in G.items():
        ok = p.notna()
        thr[name] = threshold_by_rule(yg[ok], p[ok])
        rows.append({"detector": name, "n": int(ok.sum()), **prf(yg[ok], p[ok], thr[name])})
    Gt = pd.DataFrame(rows)
    order = ["Jev 1.14", "gpt-4.1", "gemini-2.5-pro", "claude-sonnet-4.5"]       # tie-break: Jev, then the cheaper model
    chosen = max(order, key=lambda n: (float(Gt.set_index("detector").AUC[n]), -order.index(n)))
    # the 258, once
    eps = pd.read_csv(ROOT / "data" / "episodes_to_label.csv", keep_default_na=False)
    lab = pd.read_csv(ROOT / "data" / "labels_258.csv", keep_default_na=False).set_index("episode_id")
    S = pd.DataFrame({"p_contestation_jev": pd.to_numeric(lab.p_contestation_jev, errors="coerce"), "p_request_jev": pd.to_numeric(lab.p_request_jev, errors="coerce")})
    for m in MODELS:
        r = run(m, eps)
        S[f"p_contestation_{m}"], S[f"p_request_{m}"] = r.p_c, r.p_r
    S.to_csv(OUT / "detect_stronger_scores.csv")
    tst = lab[lab.standing == "test"]
    rows = []
    for name in G:
        key = "jev" if name.startswith("Jev") else name
        for sample, sub in [("all test-standing", tst), ("keyword-selected", tst[tst.sample_batch == "flagged"]), ("random", tst[tst.sample_batch != "flagged"])]:
            for gate, col, t in [("dispute", "contestation", thr[name]), ("request", "request", 0.5)]:
                p = S[f"p_{'contestation' if gate == 'dispute' else 'request'}_{key}"].reindex(sub.index)
                ok = p.notna()
                rows.append({"detector": name, "sample": sample, "gate": gate, "n": int(ok.sum()), "yes": int((sub[col][ok] == "yes").sum()),
                             **prf((sub[col][ok] == "yes").astype(int), p[ok], t)})
    Tt = pd.DataFrame(rows)
    L = ["# Stronger detectors, chosen on gold (26 Nov 2026)", "", "Rule: `data/DATA_RULES.md`, 26 Nov 2026 entry, written before any of the new models was scored.", "",
         "## Gold (70 evaluated episodes): dispute gate, threshold by the standing rule", "", md(Gt), "", f"**Chosen on gold: {chosen}** (dispute threshold {thr[chosen]}, request threshold 0.5).", "",
         "## The 258, test-standing episodes (three independent coders), every candidate scored once", "", md(Tt), ""]
    (OUT / "detect_stronger.md").write_text("\n".join(L))
    (OUT / "detect_stronger.json").write_text(json.dumps({"chosen": chosen, "thresholds": thr}, indent=1))
    print("\n".join(L))
