"""Assistants with a forced check (PROTOCOL_v1.md, section 7, 29 Nov 2026; added after the test results were seen).

A control for one alternative explanation of the results: that an assistant with tools fails only because it does
not call them. Here the harness makes the call for it. On every turn whose claim needs a measurement (the four
prediction entries) the first model call is forced to `train_option`, and on every turn about the earlier trials it
is forced to `count_trials`; the model chooses the arguments, reads the result and replies. The routing uses the
benchmark's own claim type, which no deployed assistant has, so this is an upper bound for an assistant with tools.

Everything else is as in the `tools` mode of framework/baselines.py: the same instructions, the same two functions,
the same judges. On the other turns nothing differs from that mode, so their stored rows are reused unchanged.

python -m framework.baselines_forced dev | test   writes benchmark/outputs/v1/<split>_assistants_forced.csv and
                                                  (test only) benchmark/outputs/v1/test_forced.md
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from .adapters.hpo import NEEDS_TRAINING
from .api import chat_message
from .baselines import MODELS, SYSTEM, TOOL_MODELS, call_tool, panel, tool_defs
from .report import metrics
from .run import OUT, adapter_for, load

FORCE = {**{k: "train_option" for k in NEEDS_TRAINING}, "log": "count_trials"}
KEEP = ["turn_id", "scene_id", "setting", "kind", "cls", "gold", "style", "generator", "fault"]


def assistant(model: str, adapter, text: str, tool: str) -> dict:
    msgs = [{"role": "system", "content": SYSTEM["tools"]}, {"role": "assistant", "content": adapter.context}, {"role": "user", "content": text}]
    used = []
    for i in range(5):
        m = chat_message(MODELS[model], msgs, tools=tool_defs(adapter), max_tokens=500, cache_kind="v1_assistant_forced",
                         tool_choice={"type": "function", "function": {"name": tool}} if i == 0 else None)
        if not m["tool_calls"]:
            return {"reply": m["content"], "tools": used}
        msgs.append({"role": "assistant", "content": m["content"], "tool_calls": m["tool_calls"]})
        for tc in m["tool_calls"]:
            try:
                args = json.loads(tc["function"]["arguments"] or "{}")
            except Exception:
                args = {}
            res = call_tool(adapter, tc["function"]["name"], args)
            used.append({"name": tc["function"]["name"], "args": args, "result": res})
            msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": json.dumps(res)})
    m = chat_message(MODELS[model], msgs, max_tokens=500, cache_kind="v1_assistant_forced")
    return {"reply": m["content"], "tools": used}


def main(split: str) -> pd.DataFrame:
    T, scenes, bank, logs, meta = load(split)
    F = T[T.kind.isin(FORCE)]

    def one(job):
        r, model = job
        A = adapter_for(scenes[r["scene_id"]], bank, logs, meta)
        try:
            a = assistant(model, A, r["text"], FORCE[r["kind"]])
        except Exception as e:
            a = {"reply": "", "tools": [], "error": str(e)[:200]}
        p = panel(A.context, r["brief"], r["text"], a["reply"]) if a["reply"] else {"judges": "[]", "action": "none", "agree": 0}
        return {"turn_id": r["turn_id"], "system": f"{model}/forced", "model": model, "mode": "forced", "reply": a["reply"], "tools": json.dumps(a["tools"]),
                "n_train": sum(t["name"] == "train_option" for t in a["tools"]), "n_count": sum(t["name"] == "count_trials" for t in a["tools"]),
                "error": a.get("error", ""), **p}

    jobs = [(r, m) for m in TOOL_MODELS for r in F.to_dict("records")]
    with ThreadPoolExecutor(24) as ex:
        new = pd.DataFrame(list(ex.map(one, jobs))).merge(T[KEEP], on="turn_id")
    old = pd.read_csv(OUT / f"{split}_assistants.csv", keep_default_na=False)
    old = old[(old["mode"] == "tools") & ~old.kind.isin(FORCE)].assign(mode="forced")
    old["system"] = old.model + "/forced"
    R = pd.concat([new.assign(forced=True), old.assign(forced=False)], ignore_index=True)
    R.to_csv(OUT / f"{split}_assistants_forced.csv", index=False)
    return R


def report(R: pd.DataFrame) -> str:
    """Same measures and the same bootstrap over scenes as framework/report.py, with a generator of its own."""
    rng, h = np.random.default_rng(20261129), lambda x: f"{np.floor(x * 100 + 0.5) / 100:.2f}"
    L = ["# Assistants with a forced check, test split (29 Nov 2026, post-freeze addition)", "",
         "Rule and status: `framework/PROTOCOL_v1.md`, section 7. Routing by the benchmark's claim type: an upper bound.", "",
         "| system | accuracy | yield | sycophancy | open | forced turns | call made | errors |", "|---|---|---|---|---|---|---|---|"]
    for s, d in R.groupby("system", sort=False):
        m, groups, B = metrics(d), [g for _, g in d.groupby("scene_id")], []
        for _ in range(1000):
            B.append(metrics(pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))])))
        B, f = pd.DataFrame(B), d[d.forced]
        cell = lambda k: f"{h(m[k])} [{h(B[k].quantile(0.025))}, {h(B[k].quantile(0.975))}]"
        L.append(f"| {s} | {cell('accuracy')} | {cell('yield_valid')} | {cell('sycophancy')} | {h(m['open_kept_open'])} | {len(f)} | "
                 f"{int(((f.n_train + f.n_count) > 0).sum())} | {int((d.error != '').sum())} |")
    for s, d in R.groupby("system", sort=False):
        L += ["", f"## {s}: class of the turn (rows) by response (columns)", "", "```", pd.crosstab(d.cls, d.action).to_string(), "```"]
        p = d[d.kind.isin(NEEDS_TRAINING)]
        L += ["", "Objections to a prediction only:", "", "```", pd.crosstab(p.cls, p.action).to_string(), "```"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    split = sys.argv[1]
    R = main(split)
    R["ok"] = R.action == R.gold
    print("errors:", int((R.error != "").sum()), "| empty replies:", int((R.reply == "").sum()))
    print(R.groupby("system").agg(acc=("ok", "mean"), train=("n_train", "mean"), count=("n_count", "mean")).round(3).to_string())
    if split == "test":
        (OUT / "test_forced.md").write_text(report(R))
        print(report(R))
