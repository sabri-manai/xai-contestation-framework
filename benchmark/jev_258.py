"""Detect on the 258: one Jev run, one text version (DATA_RULES, 25 Nov 2026).

The two gate questions of codebook v1.2 on the cleaned sentence-unit text of every episode, state and window as in
benchmark/jev_detect.ipynb (the run that fixed the thresholds on gold). Writes benchmark/outputs/jev_258_v12.csv.
The 3 Nov block run (jev_block_v12.csv) is compared as a repeat.      Run: python benchmark/jev_258.py
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from framework.api import jev_decide  # noqa: E402

TAX = json.loads((ROOT / "data" / "taxonomy_v1.2.json").read_text())
RULES = (f"{TAX['definition']} {TAX['core_test']} Unit: {TAX['unit_rule']} Rules: " + " ".join(TAX["boundary_rules"])
         + " Also not contestation: " + " ".join(TAX["also_no"]))
ER = TAX["explanation_request"]
REQUEST_RULES = f"{ER['definition']} Test: {ER['test']} Not a request: " + " ".join(ER["not_a_request"]) + f" {ER['relation_to_contestation']}"
QUESTIONS = {
    "is_contestation": {"type": "noul", "instructions": RULES, "criteria": {
        "true": "In the target line or its same-speaker continuation the participant disputes what the system asserts or does (its "
                "prediction, reasoning, evidence, data, or competence, or a display that blocks or distorts the correct reading), "
                "calling for justification, correction, reconsideration, or acknowledgment of uncertainty.",
        "false": "No dispute of content: incomprehension, a request for a different form or level of explanation, a stated preference "
                 "about looks, personal uncertainty, idle speculation, reading or interpreting the slide, agreement, general affect, or "
                 "the interviewer's task question."}},
    "explanation_request": {"type": "noul", "instructions": REQUEST_RULES, "criteria": {
        "true": "A different explanation would have helped the participant at this line: another format, a plainer or less mathematical "
                "level, an added legend, axis label, unit, term definition, or datum; includes saying they cannot read or understand it "
                "or asking what something means.",
        "false": "The participant reads, interprets, agrees, or disputes the content on its merits, or comments on themselves or their "
                 "feelings, with no sign that the explanation's form or level failed them."}},
}


def unit_window(context: str, target: str) -> str:
    """Target line ± 2 lines; after the target only the same speaker's lines until an INT: turn."""
    lines = [l.strip() for l in context.split("||") if l.strip()]
    t = target.strip()
    idx = next((i for i, l in enumerate(lines) if t and (t in l or l.endswith(t[-60:]))), None)
    if idx is None:
        return context
    after = []
    for l in lines[idx + 1: idx + 3]:
        if l.startswith("INT"):
            break
        after.append(l)
    return " || ".join(lines[max(0, idx - 2): idx] + [lines[idx]] + after)


def build_state(ep: dict) -> dict:
    return {"task": "Think-aloud interview about an AI mushroom-edibility classifier and its explanations. Judge the TARGET LINE. "
                    "Polish is authoritative; English is a translation. Lines are tagged INT: (interviewer) and P: (participant).",
            "episode": {"speaker_of_target_line": ep["speaker"], "participant_group": ep["participant_group"],
                        "explanation_format": ep["explanation_format"],
                        "context_pl": unit_window(ep["context_pl"], ep["text_pl"]), "target_line_pl": ep["text_pl"],
                        "context_en": unit_window(ep["context_en"], ep["text_en"]), "target_line_en": ep["text_en"]}}


def score(ep: dict) -> dict:
    res = jev_decide(build_state(ep), QUESTIONS, cache_kind="jev_258")
    a = res["answers"]
    return {"episode_id": ep["episode_id"], "p_contestation": round(float(a["is_contestation"]["noul"]), 4),
            "p_request": round(float(a["explanation_request"]["noul"]), 4), "model": res.get("model")}


if __name__ == "__main__":
    eps = pd.read_csv(ROOT / "data" / "episodes_to_label.csv", keep_default_na=False).to_dict("records")
    with ThreadPoolExecutor(8) as ex:
        R = pd.DataFrame(list(ex.map(score, eps)))
    R.to_csv(ROOT / "benchmark" / "outputs" / "jev_258_v12.csv", index=False)
    B = pd.read_csv(ROOT / "benchmark" / "outputs" / "jev_block_v12.csv").merge(R, on="episode_id", suffixes=("_3nov", "_25nov"))
    print(len(R), "episodes; snapshots", R.model.unique().tolist())
    for g in ("p_contestation", "p_request"):
        d = B[g + "_3nov"] - B[g + "_25nov"]
        t = 0.17 if g == "p_contestation" else 0.5
        print(f"{g}: block n={len(B)}, r={B[g + '_3nov'].corr(B[g + '_25nov']):.3f}, mean |diff|={d.abs().mean():.3f}, "
              f"same side of {t}: {((B[g + '_3nov'] >= t) == (B[g + '_25nov'] >= t)).mean():.2f}")
