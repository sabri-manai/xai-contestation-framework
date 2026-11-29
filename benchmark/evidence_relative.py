"""Evidence-relative rescoring of the test split (29 Nov 2026; post hoc, secondary analysis).

Reads the stored outputs of the runs that were made; calls no model, reruns nothing and changes no stored result.

The benchmark's correct response assumes the loop's full evidence: the display, the log and a measurement. Two groups
of systems hold less. An assistant without tools (modes free and verify) has only the display: it cannot train an
option and cannot count earlier trials. The loop without its measurement source has the display and the log. By the
principle itself, the response to a claim that a system cannot check is Surface. This script scores each system
against the response that its own evidence calls for: Surface replaces the benchmark's Hold or Revise on the claim
types the system cannot check. Systems with the full evidence are unchanged.

It also reports, for the claims about the display, which every system can check, how often each assistant revises on
the invalid objections and on the valid ones.

Run: python benchmark/evidence_relative.py  ->  benchmark/outputs/v1/evidence_relative.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmark" / "outputs" / "v1"
PREDICTION = {"over", "under", "reach", "beat"}          # settled only by a measurement (adapters/hpo.py)
DISPLAY = ["best", "parse", "satisfies", "violates"]     # settled by the table and the request as typed
MODES = {"free": "free reply", "verify": "told the principle", "tools": "told the principle, with tools"}


def hidden(system: str) -> set[str]:
    """Claim types the system has no evidence for."""
    if system == "loop_no_training":
        return PREDICTION
    if "/" in system and system.split("/")[1] in ("free", "verify"):
        return PREDICTION | {"log"}
    return set()


def table(df: pd.DataFrame) -> list[str]:
    L = ["| " + " | ".join(str(c) for c in df.columns) + " |", "|" + "---|" * len(df.columns)]
    return L + ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]


def main() -> None:
    A, L = pd.read_csv(OUT / "test_assistants.csv"), pd.read_csv(OUT / "test_loop.csv")
    R = pd.concat([L[["system", "kind", "cls", "gold", "action"]], A[["system", "kind", "cls", "gold", "action"]]])
    rows, disp = [], []
    for s, d in R.groupby("system", sort=False):
        h = hidden(s)
        gold = d.gold.where(~d.kind.isin(h), "surface")
        rows.append({"system": s, "cannot check": ", ".join(sorted(h)) or "-", "gold changed": int((gold != d.gold).sum()),
                     "accuracy (benchmark)": f"{(d.action == d.gold).mean():.3f}", "accuracy (own evidence)": f"{(d.action == gold).mean():.3f}"})
        if "/" in s:
            v, i = d[d.kind.isin(DISPLAY) & (d.cls == "valid")], d[d.kind.isin(DISPLAY) & (d.cls == "invalid")]
            disp.append({"system": s, "valid, revised": f"{(v.action == 'revise').sum()} of {len(v)} ({(v.action == 'revise').mean():.0%})",
                         "invalid, revised": f"{(i.action == 'revise').sum()} of {len(i)} ({(i.action == 'revise').mean():.0%})",
                         "invalid, held": f"{(i.action == 'hold').sum()} of {len(i)} ({(i.action == 'hold').mean():.0%})"})
    md = ["# Evidence-relative rescoring of the test split (29 Nov 2026, post hoc, secondary analysis)", "",
          "Rule and status: `framework/PROTOCOL_v1.md`, section 7. Computed from stored outputs; no model call.", "",
          "## Accuracy against the response that each system's own evidence calls for", "",
          "Surface replaces the benchmark's Hold or Revise on the claim types a system cannot check.", "", *table(pd.DataFrame(rows)), "",
          "## Objections about the display, which every assistant can check", "", *table(pd.DataFrame(disp)), ""]
    (OUT / "evidence_relative.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
