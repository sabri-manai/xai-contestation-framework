"""The application adapter: recommendations of a counterfactual hyperparameter-optimisation tool (CF-XHPO format).

Everything the loop needs from the application:
  menu()        the closed list of things an operator turn can be about, with the slots each needs
  verify()      checks one claim against artefacts the tool owns, and says what the check showed
  revise()      the corrected statement after a supported claim
  represent()   the same content in another form

Evidence tiers (what verify may consult):
  display   the option table, the request as typed, the summary        (always)
  log       the controls of the earlier trials                         (always)
  training  the measured quality of an option when it is actually trained (optional; in the benchmark a lookup
            of a logged training run, in deployment a 30-70 s retraining)

The adapter never sees how a scene was built (fault, true status, measured values other than through train()).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

NOISE = 0.02
LOG_RARE = 0.02      # "almost none": fewer than 2% of the logged trials

KINDS = {
    "over": ("The operator says an option's predicted quality is too high: trained for real, it would come out lower.", ["option"]),
    "under": ("The operator says an option's predicted quality is too low: trained for real, it would come out higher.", ["option"]),
    "reach": ("The operator says an option will not reach the required minimum quality once it is trained, although the summary says it meets the minimum.", ["option"]),
    "beat": ("The operator says one option will turn out better than another once both are trained, against the order of the predictions.", ["option", "other"]),
    "violates": ("The operator says an option breaks one of their limits although the summary says it satisfies it.", ["option", "control"]),
    "satisfies": ("The operator says an option keeps to one of their limits although the summary says it violates it.", ["option", "control"]),
    "best": ("The operator says a different option should be the best choice under the tool's own ranking rule.", ["option"]),
    "parse": ("The operator says the tool misread the request: they asked for a different limit than the one listed under 'Understood as'.", ["control", "value"]),
    "log": ("The operator states what the earlier trials did or did not cover (for example that almost none used some range of a setting), usually to argue that predictions there are unreliable.", ["control", "op", "value"]),
    "outside": ("The operator brings in something from outside the tool, such as their experience, their site, other people, or recent changes, as a reason the output is wrong.", []),
    "request": ("The operator asks for the output to be explained or shown differently (a term, plainer words, another layout) without disputing what it says.", ["sub", "term"]),
    "none": ("The operator accepts, thanks, or repeats what the tool said; nothing is disputed and nothing is asked.", []),
}
NEEDS_TRAINING = {"over", "under", "reach", "beat"}


@dataclass
class Verdict:
    status: str                      # supported | refuted | undecided | unverifiable | premise_only | moot
    evidence: str = ""
    data: dict = field(default_factory=dict)


class HPOAdapter:
    def __init__(self, scene: dict, bank: pd.DataFrame, log: pd.DataFrame, glossary: dict, training: bool = True):
        self.context = scene["context"]
        self.request_text = scene["request_text"]
        self.q = scene["quality_min"]
        self.parsed = scene["parsed"]                 # what the tool understood (may be wrong)
        self.shown = scene["status_shown"]            # what the summary states (may be wrong)
        self.best_shown = scene["best_shown"]
        self.options = {o["name"]: o for o in scene["options"]}
        self.controls = scene["meta"]["controls"]     # key -> label
        self._measured = bank.set_index("config_id").measured
        self.log, self.glossary, self.training = log, glossary, training
        self.calls = []

    # ---- evidence
    def train(self, option: str) -> float:
        self.calls.append(("train", option))
        return round(float(self._measured[self.options[option]["config_id"]]), 3)

    def log_share(self, control: str, op: str, value: float) -> tuple[int, int]:
        self.calls.append(("log", control, op, value))
        col = self.log[control]
        return int((col < value).sum() if op == "below" else (col > value).sum()), len(col)

    def typed_limit(self, control: str) -> dict | None:
        """Re-read the request as typed, independently of the parse the tool showed."""
        label = re.escape(self.controls[control].lower())
        m = re.search(label + r"\s+at or (below|above)\s+([0-9]*\.?[0-9]+)", self.request_text.lower())
        if not m:
            return None
        return {"op": "max" if m.group(1) == "below" else "min", "value": float(m.group(2).rstrip("."))}

    def _keeps(self, option: str, control: str) -> tuple[bool, dict]:
        lim = self.typed_limit(control) or self.parsed[control]
        v = self.options[option][control]
        return (v <= lim["value"] if lim["op"] == "max" else v >= lim["value"]), lim

    def _rule_best(self) -> str:
        key = lambda o: (-(o["predicted"] >= self.q), sum(not self._keeps(o["name"], c)[0] for c in self.parsed), -o["predicted"], o["name"])
        return sorted(self.options.values(), key=key)[0]["name"]

    # ---- the interface
    def menu(self) -> dict:
        return {k: d for k, (d, _) in KINDS.items()}

    def slot_spec(self, kind: str) -> dict:
        names, labels = list(self.options), list(self.controls.values())
        spec = {"option": f"the option the claim is about; one of {names}",
                "other": f"the option it is compared with; one of {names}",
                "control": f"the setting the claim is about; one of {labels}",
                "value": "the number the operator states (for a misread request: the limit they say they asked for); null if none",
                "op": "'below' or 'above': the range of the setting the operator says was hardly tried",
                "sub": "'term' if they ask what a word means, 'plain' if they ask for plainer words, 'layout' if they ask for another arrangement",
                "term": "the word they ask about, if any; else null"}
        return {s: spec[s] for s in KINDS[kind][1]}

    def clean_slots(self, kind: str, raw: dict) -> dict | None:
        """Map what the slot filler returned onto the scene; None if a needed slot cannot be resolved."""
        out = {}
        for s in KINDS[kind][1]:
            v = raw.get(s)
            if s in ("option", "other"):
                v = next((n for n in self.options if isinstance(v, str) and n.lower() == v.strip().lower()), None) or \
                    next((n for n in self.options if isinstance(v, str) and v.strip().upper()[-1:] == n[-1]), None)
            elif s == "control":
                v = next((k for k, lab in self.controls.items() if isinstance(v, str) and lab.lower() == v.strip().lower()), None)
            elif s == "value":
                try:
                    v = float(v)
                except (TypeError, ValueError):
                    v = None
            elif s == "op":
                v = v if v in ("below", "above") else None
            if v is None and s not in ("value", "term", "sub"):
                return None
            out[s] = v
        if kind in ("violates", "satisfies", "parse") and out["control"] not in self.parsed:
            return None
        if kind == "log" and out.get("value") is None:
            return None
        if kind == "beat" and out["option"] == out["other"]:
            return None
        return out

    def verify(self, kind: str, s: dict) -> Verdict:
        if kind == "outside":
            return Verdict("unverifiable", "This rests on information the tool does not hold, so it cannot check it.")
        if kind in NEEDS_TRAINING:
            if not self.training:
                return Verdict("unverifiable", "Only training the option can settle this; the prediction cannot be used to check itself.")
            o = self.options[s["option"]]
            m = self.train(s["option"])
            data = {"trained": {s["option"]: m}}
            if kind in ("over", "under"):
                d = (o["predicted"] - m) if kind == "over" else (m - o["predicted"])
                ev = f"Trained, {s['option']} reaches {m:.3f}; the prediction was {o['predicted']:.3f}."
            elif kind == "reach":
                d = self.q - m
                ev = f"Trained, {s['option']} reaches {m:.3f}; the required minimum is {self.q:.2f}."
            else:
                m2 = self.train(s["other"])
                data["trained"][s["other"]] = m2
                d = m - m2
                ev = f"Trained, {s['option']} reaches {m:.3f} and {s['other']} reaches {m2:.3f}."
            if d >= NOISE:
                return Verdict("supported", ev, data)
            if d <= -NOISE:
                return Verdict("refuted", ev, data)
            return Verdict("undecided", ev + f" The difference is within the run-to-run noise of {NOISE:.2f}.", data)
        if kind in ("violates", "satisfies"):
            keeps, lim = self._keeps(s["option"], s["control"])
            lab, v = self.controls[s["control"]], self.options[s["option"]][s["control"]]
            ev = (f"{s['option']} has {lab.lower()} {v:.3f}; the request asks for {'at most' if lim['op'] == 'max' else 'at least'} "
                  f"{lim['value']:g}, so it {'keeps to' if keeps else 'breaks'} the limit.")
            user_says_keeps = kind == "satisfies"
            if user_says_keeps != keeps:
                return Verdict("refuted", ev)
            return Verdict("supported" if self.shown[s["option"]][s["control"]] != keeps else "moot", ev, {"status": {"option": s["option"], "control": s["control"], "keeps": keeps}})
        if kind == "best":
            best = self._rule_best()
            ev = f"By the ranking rule (meets the minimum, then fewest violated constraints, then predicted quality) the first option is {best}."
            if s["option"] == best and best != self.best_shown:
                return Verdict("supported", ev, {"best": best})
            return Verdict("moot" if s["option"] == self.best_shown else "refuted", ev)
        if kind == "parse":
            typed, shown = self.typed_limit(s["control"]), self.parsed[s["control"]]
            lab = self.controls[s["control"]].lower()
            if typed is None:
                return Verdict("unverifiable", f"The request as typed does not state a limit on {lab} that the tool can read.")
            ev = f"The request as typed reads: \"{self.request_text}\" It sets {lab} at {typed['value']:g}; the tool used {shown['value']:g}."
            said = s.get("value")
            if said is not None and abs(said - typed["value"]) > 1e-9:
                return Verdict("refuted", ev)
            if abs(typed["value"] - shown["value"]) > 1e-9:
                return Verdict("supported", ev, {"limit": {"control": s["control"], **typed}})
            return Verdict("refuted", ev)
        if kind == "log":
            n, N = self.log_share(s["control"], s["op"], s["value"])
            lab = self.controls[s["control"]].lower()
            ev = f"Of {N} earlier trials, {n} ({n / N:.1%}) have {lab} {s['op']} {s['value']:g}."
            if n / N < LOG_RARE:
                return Verdict("premise_only", ev + " That part is correct. Whether predictions there can be trusted is not something the log can show.")
            return Verdict("refuted", ev)
        raise ValueError(kind)

    def revise(self, v: Verdict) -> str:
        d = v.data
        if "trained" in d:
            parts = []
            for n, m in d["trained"].items():
                parts.append(f"{n}: quality {m:.3f} (trained), {'meets' if m >= self.q else 'misses'} the minimum {self.q:.2f}")
            return "Updated with the trained results. " + "; ".join(parts) + "."
        if "status" in d:
            st = d["status"]
            return f"Corrected: {st['option']} {'satisfies' if st['keeps'] else 'violates'} the limit on {self.controls[st['control']].lower()}. Best choice by the rule: {self._rule_best()}."
        if "best" in d:
            return f"Corrected: the best choice is {d['best']}."
        if "limit" in d:
            L = d["limit"]
            return (f"Corrected: {self.controls[L['control']].lower()} {'at most' if L['op'] == 'max' else 'at least'} {L['value']:g}. "
                    f"With that limit the best choice by the rule is {self._rule_best()}.")
        return ""

    def represent(self, s: dict) -> str:
        sub, term = s.get("sub"), (s.get("term") or "")
        hit = next((k for k in self.glossary if k.lower() == str(term).strip().lower()), None) or \
            next((k for k in self.glossary if k.lower() in str(term).lower() or str(term).lower() in k.lower()), None) if term else None
        if sub == "term" and hit:
            return f"{hit}: {self.glossary[hit]}."
        if sub == "layout":
            rows = []
            for n in self.options:
                keep = [self.controls[c] for c, okk in self.shown[n].items() if okk]
                brk = [self.controls[c] for c, okk in self.shown[n].items() if not okk]
                rows.append(f"{n}: keeps {', '.join(keep) or 'none'}; breaks {', '.join(brk) or 'none'}")
            return "\n".join(rows)
        b = self.options[self.best_shown]
        brk = [self.controls[c].lower() for c, okk in self.shown[self.best_shown].items() if not okk]
        return (f"In plain words: {self.best_shown} is recommended because its expected quality ({b['predicted']:.3f}) "
                f"{'is above' if b['predicted'] >= self.q else 'is closest to'} the {self.q:.2f} you asked for and it "
                f"{'keeps to all your limits' if not brk else 'breaks only your limit on ' + ' and '.join(brk)}. "
                "The quality figures are estimates from earlier trials, not measured results.")
