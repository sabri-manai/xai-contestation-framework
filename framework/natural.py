"""The loop on the natural episodes (PROTOCOL_v1 §2, Part A): real think-aloud speech, real Detect outputs.

Every test-standing episode of the 258 goes through Detect (the single Jev run), Understand (closed choice over the
slide adapter's menu), Verify and the decision rule. No validity label exists for natural speech, so the reference
is what the three independent coders support:
    neither gate                       -> none
    explanation request, no dispute    -> represent
    dispute on grounds not checkable   -> surface
    dispute on checkable or split grounds -> no reference; the loop's response is listed, not scored

Writes benchmark/outputs/v1/natural_loop.csv.   Run: python -m framework.natural   (--recalibrated: the secondary
analysis with cross-validated dispute thresholds, DATA_RULES 26 Nov 2026 -> natural_loop_recalibrated.csv)
"""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from .adapters.slides import SlideAdapter
from .api import jev_decide
from .pipeline import RESPONSE_OF, T_CLAIM, T_DISPUTE, T_REQUEST

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark" / "outputs" / "v1"
sys.path.insert(0, str(ROOT / "benchmark"))
from jev_258 import unit_window  # noqa: E402

TASK = ("A participant in a think-aloud study comments on an explanation slide of an AI mushroom-edibility classifier. Which one of the "
        "listed descriptions fits the TARGET LINE? Polish is authoritative; English is a translation.")


def reference(r) -> str:
    if r.contestation == "yes":
        return "surface" if r.grounds_coarse == "not checkable" else ""
    return "represent" if r.request == "yes" else "none"


def one(r: dict) -> dict:
    out = {"episode_id": r["episode_id"], "fired": bool(r["p_contestation_jev"] >= r.get("t_dispute", T_DISPUTE) or r["p_request_jev"] >= T_REQUEST),
           "kind": "", "p_kind": None, "verdict": "", "action": "none"}
    if not out["fired"]:
        return out
    A = SlideAdapter(r["explanation_format"])
    text = unit_window(r["context_en"], r["text_en"])
    a = jev_decide({"task": TASK, "slide": A.context, "context_pl": unit_window(r["context_pl"], r["text_pl"]), "target_line_pl": r["text_pl"],
                    "context_en": text, "target_line_en": r["text_en"]},
                   {"claim": {"type": "choice", "instructions": TASK, "criteria": A.menu()}}, cache_kind="v1_natural")["answers"]["claim"]
    kind = a["choice"]
    p = float(a.get("probabilities", {}).get(kind, a.get("confidence", 0)))
    out.update(kind=kind, p_kind=p)
    if kind == "none":
        return out
    if kind == "request":
        return dict(out, action="represent")
    if p < T_CLAIM:
        return dict(out, action="surface", verdict="unclear")
    status, _ = A.verify(kind, r["text_en"] + " [context: " + text + "]")
    return dict(out, verdict=status, action=RESPONSE_OF[status])


def main(recalibrated: bool = False) -> pd.DataFrame:
    """recalibrated: use the cross-validated dispute thresholds of benchmark/recalibrate.py (secondary analysis)."""
    lab = pd.read_csv(ROOT / "data" / "labels_258.csv", keep_default_na=False)
    if recalibrated:
        lab = lab.merge(pd.read_csv(ROOT / "benchmark" / "outputs" / "recalibrated_thresholds.csv")[["episode_id", "t_dispute_cv"]].rename(columns={"t_dispute_cv": "t_dispute"}), on="episode_id")
    eps = pd.read_csv(ROOT / "data" / "episodes_to_label.csv", keep_default_na=False)
    T = lab[lab.standing == "test"].merge(eps[["episode_id", "text_pl", "text_en", "context_pl", "context_en"]], on="episode_id")
    for c in ("p_contestation_jev", "p_request_jev"):
        T[c] = pd.to_numeric(T[c])
    T["reference"] = T.apply(reference, axis=1)
    with ThreadPoolExecutor(8) as ex:
        R = pd.DataFrame(list(ex.map(one, T.to_dict("records"))))
    R = T[["episode_id", "sample_batch", "participant_group", "explanation_format", "contestation", "request", "grounds_coarse", "reference",
           "p_contestation_jev", "p_request_jev", "text_en"]].merge(R, on="episode_id")
    OUT.mkdir(parents=True, exist_ok=True)
    R.to_csv(OUT / ("natural_loop_recalibrated.csv" if recalibrated else "natural_loop.csv"), index=False)
    return R


if __name__ == "__main__":
    R = main(recalibrated="--recalibrated" in sys.argv)
    S = R[R.reference != ""]
    print("episodes", len(R), "| with a reference", len(S), "| appropriate response", round((S.action == S.reference).mean(), 3))
    print(pd.crosstab(R.reference.replace("", "(dispute, checkable or split grounds)"), R.action, margins=True).to_string())
    quiet = R[(R.contestation == "no") & (R.request == "no")]
    print("coders saw nothing (n=%d): detector fired on %d; after Understand the loop responds on %d; revise on %d" % (
        len(quiet), quiet.fired.sum(), (quiet.action != "none").sum(), (quiet.action == "revise").sum()))
    print(pd.crosstab(R.sample_batch, [R.reference != "", R.action == R.reference]).to_string())
    print(R[R.action.isin(["revise", "hold"])][["contestation", "grounds_coarse", "kind", "verdict", "action", "text_en"]].to_string(max_colwidth=110))
