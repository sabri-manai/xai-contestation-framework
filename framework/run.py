"""Run the loop and its ablations on one split of benchmark v1.   python -m framework.run dev | test

Writes benchmark/outputs/v1/<split>_loop.csv: one row per turn and system.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from .adapters.hpo import HPOAdapter
from .pipeline import decide_jev, run_turn

ROOT = Path(__file__).resolve().parent.parent
V1, OUT = ROOT / "data" / "v1", ROOT / "benchmark" / "outputs" / "v1"
TASK = ("A software assistant for tuning machine-learning models recommended configuration options to an operator: the request, a "
        "table of options with predicted quality, and a generated summary. The operator replies. Judge the operator's TURN.")
PUBLIC = ["context", "request_text", "quality_min", "parsed", "status_shown", "best_shown", "options", "meta"]   # what a deployed tool holds
SYSTEMS = {   # name: (track, understand, training tier, response by)
    "loop": ("decision", "choice", True, "rule"),
    "loop_lm": ("language", "choice", True, "rule"),
    "loop_no_training": ("decision", "choice", False, "rule"),
    "loop_generate": ("decision", "generate", True, "rule"),
    "loop_jev_decides": ("decision", "choice", True, "jev"),
}


def load(split: str):
    bank = pd.read_csv(V1 / "bank.csv")
    meta = json.loads((V1 / "settings.json").read_text())
    scenes = {s["scene_id"]: s for s in json.loads((V1 / "scenes.json").read_text())}
    logs = {s: pd.read_csv(V1 / f"log_{s}.csv") for s in meta["settings"]}
    T = pd.read_csv(V1 / f"turns_{split}.csv")
    return T[T.kept].reset_index(drop=True), scenes, bank, logs, meta


def adapter_for(scene: dict, bank, logs, meta, training: bool = True) -> HPOAdapter:
    return HPOAdapter({k: scene[k] for k in PUBLIC}, bank, logs[scene["setting"]], meta["glossary"], training=training)


def main(split: str) -> pd.DataFrame:
    T, scenes, bank, logs, meta = load(split)

    def one(job):
        r, name = job
        track, und, training, by = SYSTEMS[name]
        A = adapter_for(scenes[r["scene_id"]], bank, logs, meta, training)
        o = run_turn(A, TASK, r["text"], track=track, understand=und)
        if by == "jev" and o.get("verdict"):
            o["action"] = decide_jev(TASK, A.context, r["text"], o["evidence"])
        return {"turn_id": r["turn_id"], "system": name, "action": o["action"], "pred_kind": o["kind"], "p_kind": o["p_kind"],
                "p_dispute": o["p_dispute"], "p_request": o["p_request"], "fired": o["fired"], "clarify": o["clarify"],
                "pred_slots": json.dumps(o["slots"]), "verdict": o["verdict"], "reply": o["reply"], "n_train": sum(c[0] == "train" for c in A.calls)}

    jobs = [(r, n) for n in SYSTEMS for r in T.to_dict("records")]
    with ThreadPoolExecutor(12) as ex:
        rows = list(ex.map(one, jobs))
    R = pd.DataFrame(rows).merge(T[["turn_id", "scene_id", "setting", "kind", "slots", "cls", "gold", "style", "generator", "fault"]], on="turn_id")
    OUT.mkdir(parents=True, exist_ok=True)
    R.to_csv(OUT / f"{split}_loop.csv", index=False)
    return R


if __name__ == "__main__":
    R = main(sys.argv[1])
    R["ok"] = R.action == R.gold
    print(R.groupby("system").ok.mean().round(3).to_string())
    L = R[R.system == "loop"]
    print(pd.crosstab(L.cls, L.action, margins=True).to_string())
    print(pd.crosstab(L.kind, L.pred_kind).to_string())
    print("kind right:", (L.kind == L.pred_kind).mean().round(3), "| fired:", L.groupby("cls").fired.mean().round(2).to_dict(),
          "| clarify:", int(L.clarify.sum()))
    same = L[(L.kind == L.pred_kind) & ~L.clarify & L.fired]
    print("slots right when kind right:", (same.slots.map(json.loads) == same.pred_slots.map(json.loads)).groupby(same.kind).mean().round(2).to_dict())
