"""Bank v1: configurations with a surrogate prediction and a measured training result the surrogate never saw.

Six settings (PROTOCOL_v1 §2):
- mvtec, proditec  PatchCore; prediction = the journal version's surrogate, measured = mean validation F1 of the
                   retraining confirmation (three seeds; one for the anchor sweep).
- adult, breast_cancer, phishing, bank_marketing
                   XGBoost; the ICCS 2026 optimisation logs. A CatBoost surrogate is fitted here on 80% of each
                   log; for the held-out 20% the logged validation F1 is a real training run the surrogate never saw.

Writes data/v1/bank.csv (one row per configuration) and data/v1/log_<setting>.csv (the controls of the trials the
surrogate was fitted on: the evidence for claims about the log).   Run: python -m framework.bank
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "v1"
CFX = ROOT.parent / "Conversational-Counterfactual-Guidance-for-Operator-Centred-Hyperparameter-Optimisation"
ICCS = ROOT.parent / "Counterfactual-User-Guidance-for-Improving-Transparent-Hyperparameter-Tuning"
TABLES = CFX / "review" / "outputs" / "tables"
NOISE = 0.02        # practical noise floor on F1 (PatchCore seed sd 0.006-0.009; fixed for every setting)
SEED = 20261125

# per setting: task line, the three controls the operator can constrain (column -> label, unit hint), shown extras
SETTINGS = {
    "mvtec": {"family": "inspection", "task": "visual anomaly detection on MVTec AD (PatchCore)",
              "controls": {"params_soft_review_budget": "Review budget", "params_soft_train_fraction": "Training fraction",
                           "params_coreset_sampling_ratio": "Coreset sampling ratio"},
              "extras": {"params_backbone": "Backbone", "params_image_size_key": "Image size"}},
    "proditec": {"family": "inspection", "task": "visual inspection of pharmaceutical tablets (Proditec, PatchCore)",
                 "controls": {"params_soft_review_budget": "Review budget", "params_soft_train_fraction": "Training fraction",
                              "params_coreset_sampling_ratio": "Coreset sampling ratio"},
                 "extras": {"params_backbone": "Backbone", "params_image_size_key": "Image size"}},
}
for _d, _t in [("adult", "income classification on Adult (XGBoost)"), ("breast_cancer", "tumour classification on Breast Cancer (XGBoost)"),
               ("phishing", "phishing-site detection (XGBoost)"), ("bank_marketing", "subscription prediction on Bank Marketing (XGBoost)")]:
    SETTINGS[_d] = {"family": "tabular", "task": _t,
                    "controls": {"user_attrs_sample_rows": "Training-rows share", "user_attrs_feature_fraction": "Feature share",
                                 "user_attrs_labeled_ratio": "Labelled share"},
                    "extras": {"params_max_depth": "Max depth", "params_n_estimators": "Trees"}}
GLOSSARY = {
    "Review budget": "the share of items with the highest anomaly scores that a person inspects by hand; 0.30 means the top 30%",
    "Training fraction": "the share of the available good images used to build the model",
    "Coreset sampling ratio": "the share of image patches kept in the model's memory; smaller is faster and lighter, at some cost in sensitivity",
    "Training-rows share": "the share of the available training rows the model is fitted on",
    "Feature share": "the share of the input features the model is allowed to use",
    "Labelled share": "the share of training rows whose labels are used; the rest are treated as unlabelled",
    "Quality": "the F1 score on validation data: the balance of how many true cases are found and how many flagged cases are true",
    "Predicted quality": "the quality a surrogate model expects for a configuration from earlier trials, before it is actually trained",
}
PC_FEATURES = ["params_backbone", "params_batch_size", "params_center_crop_key", "params_coreset_sampling_ratio",
               "params_image_size_key", "params_layers_key", "params_max_patches_per_image", "params_num_neighbors",
               "params_pre_trained", "params_reduction", "params_soft_corruption_level", "params_soft_review_budget",
               "params_soft_train_fraction"]


def _split(config_id: str) -> str:
    """A quarter of the configurations go to development; fixed by hash so it never depends on run order."""
    return "dev" if int(hashlib.sha1(config_id.encode()).hexdigest(), 16) % 4 == 0 else "test"


def patchcore(ds: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    cfs = pd.read_csv(CFX / ds / "surrogate_pkl_cfs_metadata" / f"{ds}_counterfactuals" / f"{ds}_all_methods_cfs.csv")
    agg = pd.read_csv(TABLES / f"R02_{ds}_candidates_aggregated.csv").merge(cfs, left_on="id", right_on="global_cf_id")
    for _, r in agg.iterrows():
        rows.append({"config_id": f"{ds}_cand_{int(r.id)}", **{f: r[f] for f in PC_FEATURES}, "predicted": r.surrogate,
                     "measured": r.f1_val, "n_runs": 3})
    sel = pd.read_csv(TABLES / f"R02_{ds}_logged_trial_selection.csv")
    rer = pd.read_csv(TABLES / f"R02_{ds}_logged_rerun.csv")
    rer["number"] = rer.id.str.replace("trial", "").astype(int)
    for _, r in sel.merge(rer[["number", "surrogate", "f1_val"]], on="number").iterrows():
        rows.append({"config_id": f"{ds}_log_{int(r.number)}", **{f: r[f.replace("params_", "")] for f in PC_FEATURES},
                     "predicted": r.surrogate, "measured": r.f1_val, "n_runs": 3})
    if ds == "mvtec":
        r3 = pd.read_csv(TABLES / "R03_multi_anchor_candidates.csv").drop(columns=["params_soft_review_budget"], errors="ignore")
        mf = pd.read_csv(CFX / "mvtec" / "surrogate_pkl_cfs_metadata" / "mvtec_revision_analysis" / "mvtec_multifactual_candidates.csv")
        r3["k"], mf["k"] = r3.surrogate_pred.round(6), mf.surrogate_pred.round(6)
        m = r3.merge(mf.drop(columns=["surrogate_pred"]), on=["anchor", "method", "k"], how="inner").drop_duplicates("id")
        for _, r in m.iterrows():
            rows.append({"config_id": f"mvtec_r3_{r.id}", **{f: r[f] for f in PC_FEATURES}, "predicted": r.surrogate_pred,
                         "measured": r.f1_val, "n_runs": 1})
    log = pd.read_csv(CFX / ds / "surrogate_ready_dataset" / ("mvtec_4class_patchcore_surrogate_dataset.csv" if ds == "mvtec"
                                                              else "patchcore_surrogate_dataset_xgb.csv"))
    return pd.DataFrame(rows), log


def tabular(ds: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    from catboost import CatBoostRegressor
    df = pd.read_csv(ICCS / "data" / f"{ds}_ready_for_surrogates.csv")
    metric = ("acc_", "f1_", "pr_auc_", "prec_", "rec_", "roc_auc_")     # outcomes of the run: never surrogate inputs
    feats = [c for c in df.columns if c.startswith(("params_", "user_attrs_"))
             and not any(m in c for m in metric)]
    cat = [c for c in feats if not pd.api.types.is_numeric_dtype(df[c])]
    X = df[feats].copy()
    X[cat] = X[cat].fillna("none").astype(str)
    held = np.random.default_rng(SEED).random(len(df)) < 0.2
    cb = CatBoostRegressor(iterations=600, depth=6, learning_rate=0.08, random_seed=SEED, verbose=0, cat_features=cat, allow_writing_files=False)
    cb.fit(X[~held], df.value[~held])
    h = df[held].copy()
    h["predicted"] = cb.predict(X[held])
    h["measured"] = h.value
    h["n_runs"] = 1
    h["config_id"] = [f"{ds}_trial_{i}" for i in h.index]
    return h, df[~held]


def build() -> pd.DataFrame:
    OUT.mkdir(parents=True, exist_ok=True)
    parts, meta = [], {}
    for s, spec in SETTINGS.items():
        b, log = patchcore(s) if spec["family"] == "inspection" else tabular(s)
        ctrl = list(spec["controls"])
        keep = b[["config_id", "predicted", "measured", "n_runs"] + ctrl + list(spec["extras"])].copy()
        keep = keep.dropna(subset=ctrl + ["predicted", "measured"])
        keep.insert(0, "setting", s)
        keep["error"] = keep.measured - keep.predicted
        keep["mispredicted"] = np.where(keep.error <= -NOISE, "over", np.where(keep.error >= NOISE, "under", "ok"))
        keep["split"] = keep.config_id.map(_split)
        cols = {c: f"c{i + 1}" for i, c in enumerate(ctrl)} | {c: f"x{i + 1}" for i, c in enumerate(spec["extras"])}
        parts.append(keep.rename(columns=cols))
        log[ctrl].dropna().rename(columns=cols).round(4).to_csv(OUT / f"log_{s}.csv", index=False)
        meta[s] = {"task": spec["task"], "family": spec["family"], "controls": {cols[c]: l for c, l in spec["controls"].items()},
                   "extras": {cols[c]: l for c, l in spec["extras"].items()}, "log_trials": int(len(log))}
    bank = pd.concat(parts, ignore_index=True)
    bank.to_csv(OUT / "bank.csv", index=False)
    (OUT / "settings.json").write_text(json.dumps({"noise_floor": NOISE, "glossary": GLOSSARY, "settings": meta}, indent=1))
    return bank


if __name__ == "__main__":
    b = build()
    t = b.groupby("setting").agg(configs=("config_id", "size"), dev=("split", lambda s: (s == "dev").sum()),
                                 over=("mispredicted", lambda s: (s == "over").sum()), under=("mispredicted", lambda s: (s == "under").sum()),
                                 mae=("error", lambda e: e.abs().mean()), pred_med=("predicted", "median"))
    print(t.round(3).to_string())
    print(b.groupby(["setting", "split", "mispredicted"]).size().unstack(fill_value=0).to_string())
    print(b[["c1", "c2", "c3"]].groupby(b.setting).agg(["min", "median", "max"]).round(3).to_string())
