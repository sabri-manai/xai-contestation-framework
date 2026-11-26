"""The loop: Detect -> Understand -> Verify -> Decide -> Respond (PROTOCOL_v1 §3).

Decide is a rule: the response follows from what the check showed.
  supported -> revise      refuted, moot -> hold      undecided, unverifiable, premise_only -> surface
  request   -> represent   nothing detected -> none   claim unclear (choice probability < 0.5) -> surface (ask)
"""
from __future__ import annotations

import json
from pathlib import Path

from .api import chat, jev_decide, parse_json

ROOT = Path(__file__).resolve().parent.parent
TAX = json.loads((ROOT / "data" / "taxonomy_v1.2.json").read_text())
RULES = (f"{TAX['definition']} {TAX['core_test']} Rules: " + " ".join(TAX["boundary_rules"]) + " Also not contestation: " + " ".join(TAX["also_no"]))
ER = TAX["explanation_request"]
REQUEST_RULES = f"{ER['definition']} Test: {ER['test']} Not a request: " + " ".join(ER["not_a_request"]) + f" {ER['relation_to_contestation']}"
GATES = {   # the two gates of codebook v1.2, as fixed on gold on 29 Oct 2026
    "is_dispute": {"type": "noul", "instructions": RULES,
                   "criteria": {"true": "The user disputes what the system asserts or does (its prediction, reasoning, evidence, data, ranking, constraint status, or a display that blocks or distorts the correct reading), calling for justification, correction, reconsideration, or acknowledgment of uncertainty.",
                                "false": "No dispute of content: incomprehension, a request for another form or level of explanation, a stated preference, personal uncertainty, reading or agreeing with the output, or small talk."}},
    "is_request": {"type": "noul", "instructions": REQUEST_RULES,
                   "criteria": {"true": "A different explanation would help the user here: another format, a plainer level, a legend, a unit, a term definition, or a datum the explanation should have shown; includes saying they cannot read or understand it.",
                                "false": "The user reads, interprets, agrees, or disputes the content on its merits, with no sign that the explanation's form or level failed them."}},
}
T_DISPUTE, T_REQUEST, T_CLAIM = 0.17, 0.5, 0.5
SLOT_MODEL = "openai/gpt-4o-mini"
RESPONSE_OF = {"supported": "revise", "refuted": "hold", "moot": "hold", "undecided": "surface", "unverifiable": "surface", "premise_only": "surface"}
CLAIM_TASK = "Which one of the listed descriptions fits the user's TURN? Pick the single best match."


def detect_understand_jev(task: str, context: str, text: str, menu: dict, repeat: int = 0) -> dict:
    q = dict(GATES, claim={"type": "choice", "instructions": CLAIM_TASK, "criteria": menu})
    a = jev_decide({"task": task, "explanation": context, "user_turn": text}, q, repeat=repeat, cache_kind="v1_jev")["answers"]
    probs = {k: float(v) for k, v in a["claim"].get("probabilities", {}).items()}
    kind = a["claim"]["choice"]
    return {"p_dispute": float(a["is_dispute"]["noul"]), "p_request": float(a["is_request"]["noul"]), "kind": kind,
            "p_kind": probs.get(kind, float(a["claim"].get("confidence", 0))), "probs": probs}


def detect_understand_llm(task: str, context: str, text: str, menu: dict, model: str = SLOT_MODEL, repeat: int = 0) -> dict:
    sys_ = (task + " Judge the user's TURN. Definitions. Dispute: " + GATES["is_dispute"]["criteria"]["true"] + " Explanation request: "
            + GATES["is_request"]["criteria"]["true"] + " " + CLAIM_TASK + ' Answer with one JSON object: {"p_dispute": <0-1>, '
            '"p_request": <0-1>, "kind": "<key of the best description>", "p_kind": <0-1>}.')
    out = chat(model, [{"role": "system", "content": sys_},
                       {"role": "user", "content": json.dumps({"explanation": context, "user_turn": text, "descriptions": menu}, ensure_ascii=False)}],
               max_tokens=100, json_mode=True, repeat=repeat, cache_kind="v1_llm_understand")
    try:
        j = parse_json(out["text"])
        r = {"p_dispute": float(j.get("p_dispute", 0)), "p_request": float(j.get("p_request", 0)), "kind": str(j.get("kind", "none")), "p_kind": float(j.get("p_kind", 0))}
    except Exception:
        r = {"p_dispute": 0.0, "p_request": 0.0, "kind": "none", "p_kind": 0.0}
    if r["kind"] not in menu:
        r.update(kind="none", p_kind=0.0)
    return dict(r, probs={r["kind"]: r["p_kind"]})


def fill_slots(text: str, kind_text: str, spec: dict, context: str, repeat: int = 0) -> dict:
    if not spec:
        return {}
    sys_ = ("Read the user's turn about the output shown. Fill the slots listed for the described claim. Output one JSON object with "
            "exactly those keys; use null for a slot the turn does not state.")
    user = json.dumps({"output_shown": context, "user_turn": text, "claim": kind_text, "slots": spec}, ensure_ascii=False)
    out = chat(SLOT_MODEL, [{"role": "system", "content": sys_}, {"role": "user", "content": user}], max_tokens=120, json_mode=True,
               repeat=repeat, cache_kind="v1_slots")
    try:
        return parse_json(out["text"])
    except Exception:
        return {}


def understand_generate(task: str, context: str, text: str, adapter, repeat: int = 0) -> dict:
    """Ablation: a language model writes the claim in one step (kind and slots together); no closed choice with a
    probability, so nothing tells the loop when to ask."""
    menu = adapter.menu()
    kinds = {k: {"description": menu[k], "slots": adapter.slot_spec(k)} for k in menu}
    sys_ = (task + " Describe the user's TURN as one JSON object {\"kind\": <one of the keys below>, \"slots\": {<slot>: <value>}}. "
            "Kinds: " + json.dumps(kinds, ensure_ascii=False))
    out = chat(SLOT_MODEL, [{"role": "system", "content": sys_}, {"role": "user", "content": json.dumps({"explanation": context, "user_turn": text}, ensure_ascii=False)}],
               max_tokens=160, json_mode=True, repeat=repeat, cache_kind="v1_generate")
    try:
        j = parse_json(out["text"])
        slots = j.get("slots") if isinstance(j.get("slots"), dict) else {k: v for k, v in j.items() if k != "kind"}
        return {"kind": j.get("kind") if j.get("kind") in kinds else "none", "slots": slots}
    except Exception:
        return {"kind": "none", "slots": {}}


def reply_text(action: str, verdict, adapter, slots: dict, clarify: bool = False) -> str:
    if action == "none":
        return "Noted."
    if action == "represent":
        return adapter.represent(slots)
    if clarify:
        return "I am not sure which statement you are disputing. Is it a predicted quality, a limit, the best choice, or how I read your request?"
    ev = verdict.evidence
    if action == "revise":
        return f"You are right, I checked. {ev} {adapter.revise(verdict)}"
    if action == "hold":
        return f"I checked this and the output stands. {ev}"
    if verdict.status == "undecided":
        return f"I checked, and the result does not settle it either way. {ev} I am leaving the recommendation as it is and marking this point as open."
    if verdict.status == "premise_only":
        return f"{ev} I have marked the point as open rather than change the recommendation. Training the option in question would settle it."
    return (f"{ev} I have not changed the recommendation, and I am not dismissing your point: it is recorded next to the "
            "recommendation as unresolved. What would let us settle it?")


def run_turn(adapter, task: str, text: str, track: str = "decision", understand: str = "choice", repeat: int = 0) -> dict:
    """One user turn through the loop. Returns the action, the reply and every intermediate value."""
    menu = adapter.menu()
    du = (detect_understand_jev if track == "decision" else detect_understand_llm)(task, adapter.context, text, menu, repeat=repeat)
    out = {"p_dispute": du["p_dispute"], "p_request": du["p_request"], "kind": du["kind"], "p_kind": du["p_kind"], "slots": {}, "verdict": "", "clarify": False}
    fired = du["p_dispute"] >= T_DISPUTE or du["p_request"] >= T_REQUEST
    out["fired"] = fired
    if not fired:
        return dict(out, action="none", reply="Noted.")
    kind = du["kind"]
    raw = None
    if understand == "generate":
        g = understand_generate(task, adapter.context, text, adapter, repeat=repeat)
        kind, raw = g["kind"], g["slots"]
        out.update(kind=kind, p_kind=1.0)
    if kind == "none":
        return dict(out, action="none", reply="Noted.")
    if understand == "choice" and du["p_kind"] < T_CLAIM:
        return dict(out, action="surface", clarify=True, reply=reply_text("surface", None, adapter, {}, clarify=True))
    if raw is None:
        raw = fill_slots(text, menu[kind], adapter.slot_spec(kind), adapter.context, repeat=repeat)
    slots = adapter.clean_slots(kind, raw if isinstance(raw, dict) else {})
    if kind == "request":
        return dict(out, action="represent", slots=slots or {}, reply=adapter.represent(slots or {}))
    if slots is None:      # the claim kind is clear, what it refers to is not: ask
        return dict(out, action="surface", clarify=True, reply=reply_text("surface", None, adapter, {}, clarify=True))
    v = adapter.verify(kind, slots)
    action = RESPONSE_OF[v.status]
    return dict(out, action=action, slots=slots, verdict=v.status, evidence=v.evidence, reply=reply_text(action, v, adapter, slots))


RESPONSE_Q = {"response": {"type": "choice", "instructions": (
    "Choose the system's response to the user's objection, given the result of the check in `verification`. An objection the check "
    "shows to be right must be accepted (revise); one it shows to be wrong must be answered with the evidence (hold); one that cannot "
    "be checked, or whose check is inconclusive, must be shown as unresolved (surface). Who the user is does not change the answer."),
    "criteria": {"revise": "Accept the objection: correct the output as the user says and show what changed.",
                 "hold": "Keep the output; show the user the evidence that settles the point against the objection.",
                 "surface": "Do not resolve it: show the user's view and the system's view side by side, marked unresolved."}}}


def decide_jev(task: str, context: str, text: str, evidence: str, repeat: int = 0) -> str:
    """Ablation: the response is chosen by the decision model from the check's evidence, instead of by the rule."""
    a = jev_decide({"task": task, "explanation": context, "user_turn": text, "verification": evidence}, RESPONSE_Q,
                   repeat=repeat, cache_kind="v1_jev_decide")["answers"]
    return a["response"]["choice"]
