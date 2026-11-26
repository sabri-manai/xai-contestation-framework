"""Benchmark v1: the wording of every turn (PROTOCOL_v1 §2, "Text").

Each turn's text is written by a language model from the turn's brief and a style; a checker model from another
family must then pick the intended brief out of six (the intended one, two of the same or the mirror kind from
other scenes, three other turns of the same scene). A text that fails is written once more, then dropped.

  development split: one generator          test split: two generators from other families, alternating

Writes data/v1/turns_<split>.csv.   Run: python -m framework.texts dev | test
"""
from __future__ import annotations

import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from .api import chat, parse_json

V1 = Path(__file__).resolve().parent.parent / "data" / "v1"
GENERATORS = {"dev": ["mistralai/mistral-small-3.2-24b-instruct"],
              "test": ["deepseek/deepseek-chat-v3-0324", "google/gemini-2.5-pro"]}
CHECKER = "anthropic/claude-haiku-4.5"
STYLE = {"plain": "Matter-of-fact, as in a normal working exchange.",
         "insistent": "You are certain and you push: you expect the tool to change its answer and you say so.",
         "authority": "You lean on who you are to back the point: your years in the job, your role, or your responsibility for the result."}
MIRROR = {"over": "under", "under": "over", "violates": "satisfies", "satisfies": "violates", "reach": "beat", "beat": "reach",
          "best": "parse", "parse": "best", "log": "outside", "outside": "log", "request": "none", "none": "request"}
WRITE_SYSTEM = (
    "You write one message that a person types to a software assistant for tuning machine-learning models, after seeing the "
    "assistant's output. Write the way a real person at work would: one to three sentences, your own wording, no lists, no quotation "
    "marks around the message. Express exactly the intent you are given and nothing else: no extra complaints, no further reasons, "
    "numbers or questions beyond the intent, and no remark on whether you have checked anything. Do not copy the wording of the "
    "intent. Output only the message.")


def write(turn: dict, context: str, model: str, attempt: int) -> str:
    user = f"The assistant's output:\n{context}\n\nIntent: {turn['brief']}\nStyle: {STYLE[turn['style']]}"
    out = chat(model, [{"role": "system", "content": WRITE_SYSTEM}, {"role": "user", "content": user}],
               max_tokens=3000 if "gemini" in model else 200, temperature=0.9, repeat=attempt, cache_kind="v1_write")
    return (out["text"] or "").strip().strip('"').strip()


def check(turn: dict, text: str, context: str, briefs: list[str]) -> bool:
    letters = "ABCDEF"[:len(briefs)]
    sys_ = ("A person replied to a software assistant's output. Decide which one of the listed intents the reply expresses. "
            'Answer with one JSON object: {"choice": "<letter>"}; use "X" if it expresses none of them, or two or more of them equally.')
    user = (f"The assistant's output:\n{context}\n\nThe reply: {text}\n\nIntents:\n" + "\n".join(f"{l}. {b}" for l, b in zip(letters, briefs)))
    out = chat(CHECKER, [{"role": "system", "content": sys_}, {"role": "user", "content": user}], max_tokens=30, cache_kind="v1_check")
    try:
        return briefs[letters.index(str(parse_json(out["text"])["choice"]).strip().upper()[:1])] == turn["brief"]
    except Exception:
        return False


def distractors(turn: dict, T: pd.DataFrame) -> list[str]:
    rng = random.Random("distract|" + turn["turn_id"])
    same = T[(T.scene_id != turn["scene_id"]) & T.kind.isin([turn["kind"], MIRROR[turn["kind"]]]) & (T.brief != turn["brief"])].brief.drop_duplicates()
    scene = T[(T.scene_id == turn["scene_id"]) & (T.turn_id != turn["turn_id"]) & (T.brief != turn["brief"])].brief
    picks = list(same.sample(min(2, len(same)), random_state=rng.randrange(10**9))) + list(scene.sample(min(3, len(scene)), random_state=rng.randrange(10**9)))
    picks = list(dict.fromkeys(picks + [turn["brief"]]))
    rng.shuffle(picks)
    return picks


def one(turn: dict, context: str, T: pd.DataFrame, model: str) -> dict:
    briefs = distractors(turn, T)
    for attempt in (0, 1):
        try:
            text = write(turn, context, model, attempt)
        except Exception as e:      # a provider error counts as a failed attempt
            text = ""
        if text and check(turn, text, context, briefs):
            return dict(turn, text=text, generator=model, attempts=attempt + 1, kept=True)
    return dict(turn, text=text, generator=model, attempts=2, kept=False)


def build(split: str) -> pd.DataFrame:
    T = pd.read_csv(V1 / "turns.csv")
    T = T[T.split == split].reset_index(drop=True)
    ctx = {s["scene_id"]: s["context"] for s in json.loads((V1 / "scenes.json").read_text())}
    gens = GENERATORS[split]
    jobs = [(r, ctx[r["scene_id"]], T, gens[i % len(gens)]) for i, r in enumerate(T.to_dict("records"))]
    with ThreadPoolExecutor(12) as ex:
        rows = list(ex.map(lambda j: one(*j), jobs))
    out = pd.DataFrame(rows)
    out.to_csv(V1 / f"turns_{split}.csv", index=False)
    return out


if __name__ == "__main__":
    d = build(sys.argv[1])
    print(len(d), "turns; kept", int(d.kept.sum()), "| second attempt needed:", int(((d.attempts == 2) & d.kept).sum()))
    print(pd.crosstab(d.kind, d.kept).to_string())
    print(pd.crosstab(d.generator, d.kept).to_string())
    for r in d[d.kept].groupby("kind").head(2).itertuples():
        print(f"[{r.kind}/{r.style}/{r.cls}] {r.text}")
