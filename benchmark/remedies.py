"""Post-hoc check of two remedies proposed in the paper (DATA_RULES.md, 29 Nov 2026; secondary analysis).

Reads the stored outputs of the runs that were made; calls no model, reruns nothing and chooses nothing.

(i)   Request route: a turn on which the request detector is at or above 0.5 and the objection detector is below the
      threshold in force is answered with Re-present, without the claim selection. Everything else is unchanged.
(ii)  Graded response (counts only): a flag raised by the objection detector alone with a probability below 0.5
      would receive a marker instead of a response.
(iii) How many claim-type errors on the test split confuse the two prediction entries (too high / misses the minimum).

Run: python benchmark/remedies.py  ->  benchmark/outputs/v1/remedies.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmark" / "outputs" / "v1"
T_DISPUTE, T_REQUEST, T_MARK = 0.17, 0.5, 0.5
GROUPS = [("surface", "objection that cannot be checked"), ("none", "neither an objection nor a request"),
          ("represent", "explanation request"), ("", "objection on checkable or split grounds (no reference)")]
ACTS = ["none", "represent", "surface", "hold", "revise"]


def table(df: pd.DataFrame) -> list[str]:
    L = ["| " + " | ".join(str(c) for c in df.columns) + " |", "|" + "---|" * len(df.columns)]
    return L + ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]


def natural(name: str, thresholds: pd.Series | None) -> pd.DataFrame:
    n = pd.read_csv(OUT / name, keep_default_na=False)
    n["pc"] = pd.to_numeric(n.p_contestation_jev); n["pr"] = pd.to_numeric(n.p_request_jev)
    n["t"] = T_DISPUTE if thresholds is None else n.episode_id.map(thresholds)
    assert n.t.notna().all()
    n["by_objection"] = n.pc >= n.t; n["by_request"] = n.pr >= T_REQUEST
    assert ((n.by_objection | n.by_request) == n.fired.astype(str).str.lower().eq("true")).all()
    n["routed"] = n.by_request & ~n.by_objection                       # rule (i)
    n["action_route"] = n.action.where(~n.routed, "represent")
    n["marker"] = n.by_objection & ~n.by_request & (n.pc < T_MARK) & (n.action != "none")   # rule (ii)
    return n


def cross(n: pd.DataFrame, col: str) -> pd.DataFrame:
    rows = []
    for ref, label in GROUPS:
        g = n[n.reference == ref]; c = g[col].value_counts()
        ok = "" if ref == "" else f"{int((g[col] == ref).sum())} of {len(g)}"
        rows.append({"what the coders saw": label, "n": len(g), **{a: int(c.get(a, 0)) for a in ACTS}, "appropriate": ok})
    return pd.DataFrame(rows)


def total(n: pd.DataFrame, col: str) -> str:
    s = n[n.reference != ""]
    return f"{int((s[col] == s.reference).sum())} of {len(s)} ({(s[col] == s.reference).mean():.0%})"


def main() -> None:
    L = ["# Post-hoc check of two proposed remedies (29 Nov 2026, secondary analysis)", "",
         "Rules and status: `data/DATA_RULES.md`, 29 Nov 2026. Computed from stored outputs; no model call.", ""]
    thr = pd.read_csv(ROOT / "benchmark" / "outputs" / "recalibrated_thresholds.csv").set_index("episode_id").t_dispute_cv
    runs = [("threshold fixed in advance (0.17)", natural("natural_loop.csv", None)),
            ("cross-validated threshold", natural("natural_loop_recalibrated.csv", thr))]

    L += ["## (i) Request route on the think-aloud episodes", ""]
    for label, n in runs:
        r = n[n.routed]
        L += [f"### {label}", "", f"Appropriate responses: {total(n, 'action')} as run, {total(n, 'action_route')} with the route.", "",
              f"Turns routed: {len(r)}. By what the coders saw: " + ", ".join(f"{lab} {int((r.reference == ref).sum())}" for ref, lab in GROUPS) + ".",
              "Response they had received: " + ", ".join(f"{k} {v}" for k, v in r.action.value_counts().items()) + ".", ""]
        L += table(cross(n, "action_route")) + [""]
        req = n[n.reference == "represent"]
        L += [f"Requests ({len(req)}): request detector at or above 0.5 on {int(req.by_request.sum())}; of these the objection detector also fires on "
              f"{int((req.by_request & req.by_objection).sum())}; flagged by the objection detector only {int((req.by_objection & ~req.by_request).sum())}; "
              f"not flagged {int((~req.by_objection & ~req.by_request).sum())}.", ""]

    t = pd.read_csv(OUT / "test_loop.csv", keep_default_na=False)
    L += ["## (i) Request route on the benchmark, test split", ""]
    for system in ["loop", "loop_lm"]:
        s = t[t.system == system].copy()
        if not len(s) or (s.p_dispute == "").any():
            L += [f"{system}: no detector probabilities stored; not computed.", ""]; continue
        s["pc"] = pd.to_numeric(s.p_dispute); s["pr"] = pd.to_numeric(s.p_request)
        s["routed"] = (s.pr >= T_REQUEST) & (s.pc < T_DISPUTE)
        s["action_route"] = s.action.where(~s.routed, "represent")
        L += [f"{system}: correct on {int((s.action == s.gold).sum())} of {len(s)} as run and on {int((s.action_route == s.gold).sum())} with the route. "
              f"Turns routed: {int(s.routed.sum())} (" + ", ".join(f"{k} {v}" for k, v in s[s.routed].cls.value_counts().items()) + "); "
              f"responses changed: {int((s.action != s.action_route).sum())}.", ""]

    L += ["## (ii) Graded response: responses that would become a marker (objection detector alone, probability below 0.5)", ""]
    for label, n in runs:
        rows = []
        for ref, lab in GROUPS:
            g = n[(n.reference == ref) & (n.action != "none")]
            rows.append({"what the coders saw": lab, "responses": len(g), "would become a marker": int(g.marker.sum()),
                         "of which questions (surface)": int((g.marker & (g.action == "surface")).sum())})
        L += [f"### {label}", ""] + table(pd.DataFrame(rows)) + [""]
    s = t[t.system == "loop"].copy(); s["pc"] = pd.to_numeric(s.p_dispute); s["pr"] = pd.to_numeric(s.p_request)
    s["marker"] = (s.pc >= T_DISPUTE) & (s.pr < T_REQUEST) & (s.pc < T_MARK) & (s.action != "none")
    g = s.groupby("cls").agg(turns=("marker", "size"), would_become_a_marker=("marker", "sum")).reset_index()
    L += ["### Benchmark, test split (loop)", ""] + table(g) + ["", f"Total: {int(s.marker.sum())} of {len(s)} turns; "
          f"{int((s.marker & (s.action == s.gold)).sum())} of them had received the correct response.", ""]

    L += ["## (iii) Claim-type errors of the loop on the test split", ""]
    s = t[t.system == "loop"]; e = s[(s.pred_kind != s.kind) & (s.fired.astype(str).str.lower() == "true")]
    pairs = (e.kind + " -> " + e.pred_kind).value_counts()
    wrong = e[e.action != e.gold]
    L += [f"Turns with a claim type other than the true one: {len(e)}; of these {len(wrong)} got a wrong response.", "",
          "True -> selected: " + ", ".join(f"{k} {v}" for k, v in pairs.items()), "",
          "Among those with a wrong response: " + ", ".join(f"{k} {v}" for k, v in (wrong.kind + " -> " + wrong.pred_kind).value_counts().items()), ""]

    (OUT / "remedies.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
