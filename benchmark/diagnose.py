"""Where the loop's errors come from. Descriptive only: reads the outputs of the runs that were made, reruns
nothing and chooses nothing. Added on 28 Nov 2026, after all results (PROTOCOL_v1.md, section 7).

Benchmark (test split): how often Detect fires per class of turn.
Natural episodes: the detector's false alarms on the 74 episodes where the coders saw neither a dispute nor a
request, split by which detector fired, how confident it was, how the episode was sampled, and whether the three
coders were unanimous; and what happened to the 19 requests.

Run: python benchmark/diagnose.py  ->  benchmark/outputs/v1/diagnosis.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmark" / "outputs" / "v1"
T_DISPUTE, T_REQUEST = 0.17, 0.5
IND = "BCD"


def yes(s: pd.Series) -> pd.Series:
    return s.astype(str).str.lower().eq("true")


def unanimous_no(row: pd.Series) -> bool:
    """No independent coder marked the episode as a dispute or as a request."""
    marks = [row[f"{g}_{c}"] for g in ("is_contestation", "explanation_request") for c in IND]
    return not any(m == "yes" for m in marks)


def table(df: pd.DataFrame) -> list[str]:
    L = ["| " + " | ".join(str(c) for c in df.columns) + " |", "|" + "---|" * len(df.columns)]
    return L + ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]


def main() -> None:
    L = ["# Where the loop's errors come from (descriptive, 28 Nov 2026)", ""]

    t = pd.read_csv(OUT / "test_loop.csv", keep_default_na=False)
    t = t[t.system == "loop"].assign(fired=lambda d: yes(d.fired))
    g = t.groupby("cls").agg(turns=("fired", "size"), detect_fired=("fired", "sum")).reset_index()
    L += ["## Benchmark, test split: Detect per class", ""] + table(g) + [""]
    addressed = t[t.cls != "none"]
    L += [f"Turns that call for a response: {int(addressed.fired.sum())} of {len(addressed)} detected. "
          f"Turns that call for none: {int(t[t.cls == 'none'].fired.sum())} of {int((t.cls == 'none').sum())} flagged.", ""]

    n = pd.read_csv(OUT / "natural_loop.csv", keep_default_na=False).assign(fired=lambda d: yes(d.fired))
    lab = pd.read_csv(ROOT / "data" / "labels_258.csv", keep_default_na=False)
    n = n.merge(lab[["episode_id"] + [f"{g}_{c}" for g in ("is_contestation", "explanation_request") for c in IND]], on="episode_id")
    n["pc"] = pd.to_numeric(n.p_contestation_jev); n["pr"] = pd.to_numeric(n.p_request_jev)
    n["by_dispute"] = n.pc >= T_DISPUTE; n["by_request"] = n.pr >= T_REQUEST
    n["unanimous_no"] = n.apply(unanimous_no, axis=1)

    none = n[n.reference == "none"]
    fa = none[none.fired]
    L += ["## Natural episodes where the coders saw neither a dispute nor a request", "",
          f"{len(none)} episodes; the detector fires on {len(fa)} ({len(fa) / len(none):.0%}).", ""]
    trig = pd.Series({"dispute detector only": int((fa.by_dispute & ~fa.by_request).sum()),
                      "request detector only": int((~fa.by_dispute & fa.by_request).sum()),
                      "both": int((fa.by_dispute & fa.by_request).sum())})
    L += ["Which detector fired:"] + [f"- {k}: {v}" for k, v in trig.items()] + [""]
    d = fa[fa.by_dispute]
    L += [f"Of the {len(d)} false alarms of the dispute detector, {int((d.pc < 0.5).sum())} have a probability below 0.5 "
          f"and {int((d.pc >= 0.5).sum())} of 0.5 or more.", ""]
    s = none.groupby("sample_batch").agg(episodes=("fired", "size"), false_alarms=("fired", "sum")).reset_index()
    L += ["By how the episode was sampled:"] + table(s) + [""]
    u = none.groupby("unanimous_no").agg(episodes=("fired", "size"), false_alarms=("fired", "sum")).reset_index()
    u["unanimous_no"] = u.unanimous_no.map({True: "all three coders: nothing", False: "one coder saw a dispute or a request"})
    L += ["By agreement of the three coders:"] + table(u) + [""]
    L += ["What the loop did after a false alarm:"] + [f"- {k}: {v}" for k, v in fa.action.value_counts().items()] + [""]

    req = n[n.reference == "represent"]
    L += ["## The requests (no dispute)", "", f"{len(req)} episodes; the detector fires on {int(req.fired.sum())}; "
          f"the request detector itself is at or above {T_REQUEST} on {int(req.by_request.sum())}.", "",
          "Response: " + ", ".join(f"{k} {v}" for k, v in req.action.value_counts().items()), "",
          "Claim type chosen on the flagged ones: " + ", ".join(f"{k or 'none'} {v}" for k, v in req[req.fired].kind.value_counts().items()), ""]

    sur = n[n.reference == "surface"]
    L += ["## The disputes on grounds that cannot be checked", "", f"{len(sur)} episodes; the detector fires on {int(sur.fired.sum())}. "
          "Response: " + ", ".join(f"{k} {v}" for k, v in sur.action.value_counts().items()), ""]

    r = pd.read_csv(OUT / "natural_loop_recalibrated.csv", keep_default_na=False).assign(fired=lambda d: yes(d.fired))
    rn = r[r.reference == "none"]
    L += ["## With the cross-validated dispute threshold (secondary analysis)", "",
          f"False alarms on the {len(rn)} episodes with nothing: {int(rn.fired.sum())}. "
          "Response there: " + ", ".join(f"{k} {v}" for k, v in rn.action.value_counts().items()), "",
          "Requests: " + ", ".join(f"{k} {v}" for k, v in r[r.reference == 'represent'].action.value_counts().items()), "",
          "Uncheckable disputes: " + ", ".join(f"{k} {v}" for k, v in r[r.reference == 'surface'].action.value_counts().items()), ""]

    (OUT / "diagnosis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
