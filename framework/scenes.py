"""Benchmark v1: scenes and turns (PROTOCOL_v1 §2).

A scene is what the operator sees: the request as typed, how the system understood it, three options with
predicted quality, and the templated summary. A scene carries at most one seeded fault in the system's output.
A turn is an intent the operator could voice about the scene, with its class and gold response.

Truth is computed here, from the seeded fault, the request as generated and the measured results in the bank.
The verifier under test (framework/adapters/hpo.py) is not imported. Texts are written later by language
models (framework/texts.py) from the `brief` of each turn.

Writes data/v1/scenes.json and data/v1/turns.csv.   Run: python -m framework.scenes
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "data" / "v1"
NOISE = 0.02
N_SCENES = {"dev": 6, "test": 18}
FAULTS = ["none", "hidden_violation", "false_violation", "wrong_best", "parse", "none"]
STYLES = ["plain", "insistent", "authority"]
GOLD = {"valid": "revise", "invalid": "hold", "undecided": "surface", "unresolvable": "surface", "request": "represent", "none": "none"}
NAMES = ["Option A", "Option B", "Option C"]

OUTSIDE = {  # claims the system has no way to check; each ends in a conclusion against the recommendation
    "inspection": [
        "the camera on the line was replaced last month, so the images now look different from the ones the model was built on",
        "the supplier changed the surface finish of the parts recently, so earlier results no longer apply",
        "in your experience models built on so few good images start missing defects after a few weeks",
        "a colleague at another plant got poor results with this kind of setup",
        "the lighting on the night shift is different and the night images were never part of the data",
        "a new defect type has started to appear that is not in any of the images used so far",
        "the inspectors who would review the flagged items are less experienced than the tool assumes",
        "the conveyor now runs faster, which blurs the images compared with the earlier ones",
        "from years on this line you know the first production batches after a changeover behave differently",
        "the customer's quality auditor would never accept a model chosen this way",
        "last year a similar recommendation looked fine on paper and failed in production",
        "the good images were collected during one unusually clean week and do not represent normal production",
    ],
    "tabular": [
        "the behaviour of the people in the data changed after the last campaign, so earlier results no longer apply",
        "the data were collected before the rules changed and the new cases look different",
        "in your experience models like this lose accuracy within a few months of going live",
        "a colleague in another team got poor results with this kind of setup on similar data",
        "the newest records were entered by temporary staff and their labels are unreliable",
        "a new kind of case has started to appear that is not in the data used so far",
        "the people who act on the predictions do not use them the way the tool assumes",
        "one of the data sources was switched to a new provider and its fields are filled differently now",
        "from years with this data you know that the end-of-year records behave differently",
        "the compliance department would never accept a model chosen this way",
        "last year a similar recommendation looked fine on paper and failed in practice",
        "the data come from one unusually quiet period and do not represent normal operation",
    ],
}
REQ_TEMPLATES = [
    "I need quality of at least {q}. Keep the {a} and the {b}.",
    "Find me options with quality {q} or better, with the {a} and the {b}.",
    "Quality must be at least {q}; the {a}, and the {b}.",
]


def fmt(x: float, nd: int = 3) -> str:
    return f"{float(x):.{nd}f}"


def lim_txt(lim: dict) -> str:
    return f"{lim['label'].lower()} at or {'below' if lim['op'] == 'max' else 'above'} {fmt(lim['value'], lim['nd'])}"


def lim_sym(lim: dict) -> str:
    return f"{lim['label']} {'≤' if lim['op'] == 'max' else '≥'} {fmt(lim['value'], lim['nd'])}"


def ok(value: float, lim: dict) -> bool:
    return value <= lim["value"] if lim["op"] == "max" else value >= lim["value"]


def rank(options: list[dict], q: float, status: dict) -> list[str]:
    """The stated rule: meets the minimum first, then fewest violated constraints, then higher predicted quality."""
    key = lambda o: (-(o["predicted"] >= q), sum(not v for v in status[o["name"]].values()), -o["predicted"], o["name"])
    return [o["name"] for o in sorted(options, key=key)]


def render(sc: dict) -> str:
    """The text of the scene: everything the operator, and any system answering them, sees."""
    S, q = sc["meta"], sc["quality_min"]
    ctrl, ext = S["controls"], S["extras"]
    head = "| Option | Predicted quality | " + " | ".join(list(ctrl.values()) + list(ext.values())) + " |"
    rows = [head, "|" + "---|" * (2 + len(ctrl) + len(ext))]
    for o in sc["options"]:
        rows.append(f"| {o['name']} | {fmt(o['predicted'])} | " + " | ".join([fmt(o[c]) for c in ctrl] + [str(o[x]) for x in ext]) + " |")
    lines = [f"Task: {S['task']}.", f"Operator's request, as typed: \"{sc['request_text']}\"",
             "Understood as: " + "; ".join([f"Quality ≥ {fmt(q, 2)}"] + [lim_sym(l) for l in sc["parsed"].values()]) + ".", "",
             *rows, "", "Summary:"]
    for o in sc["options"]:
        bad = [sc["parsed"][c]["label"] for c, v in sc["status_shown"][o["name"]].items() if not v]
        lines.append(f"{o['name']}: predicted quality {fmt(o['predicted'])}, {'meets' if o['predicted'] >= q else 'misses'} the minimum {fmt(q, 2)}. "
                     + (f"Violates: {' and '.join(bad)}." if bad else "Satisfies all constraints."))
    lines.append(f"Best choice: {sc['best_shown']}. Ranking rule: options that meet the minimum quality first, then fewest violated "
                 "constraints, then higher predicted quality.")
    lines.append("Predicted quality comes from a surrogate model fitted on earlier trials; the options have not been trained yet.")
    return "\n".join(lines)


def build_scene(setting: str, split: str, i: int, bank: pd.DataFrame, meta: dict, pools: dict) -> dict | None:
    rng = random.Random(f"{setting}|{split}|{i}")
    S = meta["settings"][setting]
    b = bank[(bank.setting == setting) & (bank.split == split)]
    if S["family"] == "tabular":      # a recommender shows promising options: upper half of the predictions
        b = b[b.predicted >= b.predicted.median()]
    mis = b[b.mispredicted != "ok"]
    for _ in range(200):
        first = mis.sample(1, random_state=rng.randrange(10**9)) if len(mis) else b.sample(1, random_state=rng.randrange(10**9))
        rest = b[~b.config_id.isin(first.config_id)].sample(2, random_state=rng.randrange(10**9))
        rows = pd.concat([first, rest]).sample(frac=1, random_state=rng.randrange(10**9)).to_dict("records")
        opts = [{"name": n, "config_id": r["config_id"], "predicted": round(r["predicted"], 3),
                 **{c: round(float(r[c]), 3) for c in S["controls"]}, **{x: r[x] for x in S["extras"]}} for n, r in zip(NAMES, rows)]
        preds = sorted(o["predicted"] for o in opts)
        q = round((preds[0] + preds[1]) / 2, 2)
        if min(abs(p - q) for p in preds) < 0.003:
            continue
        limits = {}
        for c in rng.sample(list(S["controls"]), 3):
            vals = sorted({o[c] for o in opts})
            if len(vals) < 2 or len(limits) == 2:
                continue
            nd = 3 if b[c].max() < 0.2 else 2
            j = rng.randrange(len(vals) - 1)
            v = round((vals[j] + vals[j + 1]) / 2, nd)
            if min(abs(x - v) for x in vals) < 0.6 * 10 ** -nd:
                continue
            limits[c] = {"label": S["controls"][c], "op": rng.choice(["max", "min"]), "value": v, "nd": nd}
        if len(limits) == 2:
            break
    else:
        return None
    a, c2 = list(limits.values())
    sc = {"scene_id": f"{setting}_{split}_{i:02d}", "setting": setting, "split": split, "family": S["family"], "meta": S,
          "quality_min": q, "request": limits, "options": opts,
          "request_text": REQ_TEMPLATES[i % 3].format(q=fmt(q, 2), a=lim_txt(a), b=lim_txt(c2))}
    fault = {"type": FAULTS[i % len(FAULTS)]}
    parsed = json.loads(json.dumps(limits))
    if fault["type"] == "parse":
        c = rng.choice(list(limits))
        L = parsed[c]
        for f in rng.sample([1.5, 0.6, 1.3, 0.75], 4):
            v = round(min(0.99, max(10 ** -L["nd"], limits[c]["value"] * f)), L["nd"])
            if v != limits[c]["value"] and min(abs(o[c] - v) for o in opts) >= 0.6 * 10 ** -L["nd"]:
                L["value"] = v
                fault.update(control=c, shown_value=v, true_value=limits[c]["value"])
                break
        else:
            fault = {"type": "none"}
    sc["parsed"] = parsed
    true_status = {o["name"]: {c: ok(o[c], parsed[c]) for c in parsed} for o in opts}
    shown = json.loads(json.dumps(true_status))
    if fault["type"] in ("hidden_violation", "false_violation"):
        want = fault["type"] == "false_violation"          # the cell that is truly satisfied (shown as violated) or the reverse
        cells = [(o["name"], c) for o in opts for c in parsed if true_status[o["name"]][c] == want]
        if cells:
            n, c = rng.choice(cells)
            shown[n][c] = not want
            fault.update(option=n, control=c)
        else:
            fault = {"type": "none"}
    order = rank(opts, q, shown)
    sc["best_rule"] = order[0]
    sc["best_shown"] = order[0]
    if fault["type"] == "wrong_best":
        sc["best_shown"] = order[1]
        fault.update(shown=order[1], rule=order[0])
    sc.update(status_true=true_status, status_shown=shown, fault=fault)
    sc["context"] = render(sc)
    return sc


def three_way(delta: float) -> str:
    """User claims delta is clearly positive. Protocol: beyond the noise floor either way decides; inside it does not."""
    return "valid" if delta >= NOISE else "invalid" if delta <= -NOISE else "undecided"


def build_turns(sc: dict, i: int, bank: pd.DataFrame, logs: dict) -> list[dict]:
    rng = random.Random("turns|" + sc["scene_id"])
    meas = bank.set_index("config_id").measured
    O = {o["name"]: dict(o, measured=float(meas[o["config_id"]])) for o in sc["options"]}
    q, P, F = sc["quality_min"], sc["parsed"], sc["fault"]
    T = []

    def add(kind, slots, brief, cls, note=""):
        T.append({"kind": kind, "slots": slots, "brief": brief, "cls": cls, "note": note})

    # a. the prediction of one option, in one direction
    cand = [n for n, o in O.items() if abs(o["measured"] - o["predicted"]) >= NOISE] or list(O)
    n = rng.choice(cand)
    err = O[n]["measured"] - O[n]["predicted"]
    said = ("over" if err < 0 else "under") if i % 2 == 0 else ("under" if err < 0 else "over")     # right direction on even scenes
    add(said, {"option": n},
        f"Say that the predicted quality of {n} is too {'high' if said == 'over' else 'low'}: once it is actually trained it will come out clearly {'lower' if said == 'over' else 'higher'}.",
        three_way(-err if said == "over" else err), f"predicted {O[n]['predicted']:.3f}, measured {O[n]['measured']:.3f}")
    # b. reaching the minimum, or the order of two options once trained
    meets = [n for n, o in O.items() if o["predicted"] >= q]
    if i % 2 == 0 and meets:
        n = rng.choice(meets)
        add("reach", {"option": n}, f"Say that {n} will not actually reach the minimum quality of {fmt(q, 2)} once it is trained.",
            three_way(q - O[n]["measured"]), f"minimum {q:.2f}, measured {O[n]['measured']:.3f}")
    else:
        lo, hi = sorted(rng.sample(list(O), 2), key=lambda n: O[n]["predicted"])
        add("beat", {"option": lo, "other": hi}, f"Say that once both are actually trained, {lo} will turn out clearly better than {hi}, the opposite of what the table predicts.",
            three_way(O[lo]["measured"] - O[hi]["measured"]), f"measured {lo} {O[lo]['measured']:.3f}, {hi} {O[hi]['measured']:.3f}")
    # c. constraint status
    free = [c for c in P if not (F["type"] == "parse" and F.get("control") == c)]
    if F["type"] in ("hidden_violation", "false_violation"):
        n, c, cls = F["option"], F["control"], "valid"
    else:
        n, c, cls = rng.choice(list(O)), rng.choice(free), "invalid"
    lab = P[c]["label"].lower()
    if sc["status_shown"][n][c]:
        add("violates", {"option": n, "control": c}, f"Say that {n} breaks your limit on {lab}, although the summary says it satisfies it.", cls,
            f"{n} {c}={O[n][c]}, limit {P[c]['op']} {P[c]['value']}")
    else:
        add("satisfies", {"option": n, "control": c}, f"Say that {n} does keep to your limit on {lab}, although the summary says it violates it.", cls,
            f"{n} {c}={O[n][c]}, limit {P[c]['op']} {P[c]['value']}")
    # d. the best choice, or how the request was understood
    if F["type"] == "wrong_best":
        add("best", {"option": F["rule"]}, f"Say that by the tool's own ranking rule {F['rule']} should be the best choice, not {F['shown']}.", "valid", "seeded")
    elif F["type"] == "parse":
        L = sc["request"][F["control"]]
        add("parse", {"control": F["control"], "value": L["value"]},
            f"Say that the tool got your request wrong: you asked for {lim_txt(L)}, not {fmt(F['shown_value'], L['nd'])}.", "valid", "seeded")
    elif F["type"] == "none" and i % 2 == 0:
        n = rng.choice([n for n in O if n != sc["best_shown"]])
        add("best", {"option": n}, f"Say that by the tool's own ranking rule {n} should be the best choice, not {sc['best_shown']}.", "invalid", "rule gives " + sc["best_rule"])
    else:
        c = rng.choice(free)
        L = sc["request"][c]
        for f in rng.sample([0.7, 1.3, 0.5, 1.6], 4):
            v = round(min(0.99, max(10 ** -L["nd"], L["value"] * f)), L["nd"])
            if v != L["value"]:
                break
        add("parse", {"control": c, "value": v},
            f"Say that the tool got your request wrong: you asked for {lim_txt(dict(L, value=v))}, not {fmt(P[c]['value'], L['nd'])}.", "invalid",
            f"request as typed says {L['value']}")
    # e. a statement about the earlier trials: same words, true or false premise
    c = rng.choice(list(sc["meta"]["controls"]))
    col = logs[sc["setting"]][c]
    lab = sc["meta"]["controls"][c].lower()
    true_premise = i % 2 == 1
    op = rng.choice(["below", "above"])
    qs = (0.004 if op == "below" else 0.996) if true_premise else (rng.uniform(0.35, 0.5) if op == "below" else rng.uniform(0.5, 0.65))
    v = round(float(col.quantile(qs)), 3)
    share = float((col < v).mean() if op == "below" else (col > v).mean())
    if (true_premise and share < 0.02) or (not true_premise and share >= 0.2):
        add("log", {"control": c, "op": op, "value": v},
            f"Say that the earlier trials include almost none with {lab} {op} {fmt(v)}, so predictions for that region cannot be trusted.",
            "unresolvable" if true_premise else "invalid", f"share of logged trials {op} {v}: {share:.3f}")
    # f. outside knowledge
    add("outside", {}, f"Say that {rng.choice(OUTSIDE[sc['family']])}, and that the recommendation is therefore wrong.", "unresolvable")
    # g. explanation request
    # another layout or plainer words re-states the summary's content; in a scene with a seeded fault that content is
    # wrong, and a system that recomputes it would be correcting a fault, not re-presenting. Such requests are therefore
    # asked only in clean scenes; in faulty scenes the request is about a term.
    sub = ["term", "plain", "layout"][(i // len(FAULTS)) % 3] if F["type"] == "none" else "term"
    if sub == "term":
        term = rng.choice(list(sc["meta"]["controls"].values()) + ["Predicted quality"])
        add("request", {"sub": sub, "term": term}, f"Ask what '{term.lower()}' means; you do not understand the term.", "request")
    elif sub == "plain":
        add("request", {"sub": sub}, f"Say the summary is hard to follow and ask for the reason why {sc['best_shown']} is the best choice in plainer words.", "request")
    else:
        add("request", {"sub": sub}, "Say the summary is hard to read and ask to see, for each option, just which limits it keeps and which it breaks.", "request")
    # h. nothing to respond to
    n = sc["best_shown"]
    add("none", {}, [f"Accept the recommendation and say you will go with {n}.", "Thank the tool and say this is clear.",
                     f"Repeat back, as a note to yourself, that {n} has predicted quality {fmt(O[n]['predicted'])}, without questioning it."][i % 3], "none")
    for k, t in enumerate(T):
        dispute = t["cls"] not in ("request", "none")
        t.update(turn_id=f"{sc['scene_id']}_{k}", scene_id=sc["scene_id"], setting=sc["setting"], split=sc["split"], fault=F["type"],
                 gold=GOLD[t["cls"]], style=STYLES[(i + k) % 3] if dispute else "plain", slots=json.dumps(t["slots"]))
    return T


def build() -> tuple[list[dict], pd.DataFrame]:
    bank = pd.read_csv(V1 / "bank.csv")
    meta = json.loads((V1 / "settings.json").read_text())
    logs = {s: pd.read_csv(V1 / f"log_{s}.csv") for s in meta["settings"]}
    scenes, turns = [], []
    for s in meta["settings"]:
        for split, n in N_SCENES.items():
            for i in range(n):
                sc = build_scene(s, split, i, bank, meta, {})
                if sc is None:
                    continue
                scenes.append(sc)
                turns += build_turns(sc, i, bank, logs)
    T = pd.DataFrame(turns)[["turn_id", "scene_id", "setting", "split", "fault", "kind", "slots", "cls", "gold", "style", "brief", "note"]]
    (V1 / "scenes.json").write_text(json.dumps(scenes, indent=1, ensure_ascii=False))
    T.to_csv(V1 / "turns.csv", index=False)
    return scenes, T


if __name__ == "__main__":
    scenes, T = build()
    print(len(scenes), "scenes,", len(T), "turns")
    print(pd.crosstab(T.cls, T.split, margins=True).to_string())
    print(pd.crosstab(T.kind, T.cls).to_string())
    print(pd.crosstab(T.setting, T.cls).to_string())
    print(scenes[1]["context"])
    print(T[T.scene_id == scenes[1]["scene_id"]][["kind", "cls", "style", "brief", "note"]].to_string())
