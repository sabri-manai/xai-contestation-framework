# Sycophancy Under Objection

Code, data and evidence for *Sycophancy Under Objection: Verifying User Claims Before Responding in LLM-Assisted Hyperparameter Optimisation*
(Manai, Bobek, Nalepa, Asadi, Nowé; Jagiellonian University and Vrije Universiteit Brussel). When a user objects to what an AI system told
them, the system should revise if it can check that the user is right, hold and show the evidence if it can
check that the user is wrong, and leave the point open, visibly, if it cannot check. This repository builds
that loop, applies it to the recommendations of a counterfactual hyperparameter-optimisation tool, and
measures it against language-model assistants that are given the same evidence.

- Design: [`framework/architecture.md`](framework/architecture.md)
- What is measured, fixed before the test split existed: [`framework/PROTOCOL_v1.md`](framework/PROTOCOL_v1.md)
- Data and the rules fixed before scoring: [`data/README.md`](data/README.md), [`data/DATA_RULES.md`](data/DATA_RULES.md)
- Every table and figure of the paper: [`results.ipynb`](results.ipynb)

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
tar -xzf benchmark/outputs/cache.tar.gz -C benchmark/outputs   # cached model calls: re-runs are free and identical
echo 'OPENROUTER_API_KEY=<your key>' > .env                     # only needed for calls not in the cache
```

Sibling repositories expected next to this one (only to rebuild the data from source):

| repository | used for |
|---|---|
| `../xai-contestation-labelling` | the coders' raw label files (`benchmark/labels_258.py`) |
| `../Conversational-Counterfactual-Guidance-for-Operator-Centred-Hyperparameter-Optimisation` | PatchCore surrogate predictions and retraining confirmations (`framework/bank.py`) |
| `../Counterfactual-User-Guidance-for-Improving-Transparent-Hyperparameter-Tuning` | the four XGBoost optimisation logs of the conference paper (`framework/bank.py`) |
| `../detecting-contestation-xai` | Phase 1; its venv (torch, transformers, matplotlib, jupyter) runs the trained-detector baselines and the notebook |

## Reproduce

With the cache restored, every step runs without a new model call.

| step | command | writes |
|---|---|---|
| test labels on the 258 (three independent coders), reliability | `python benchmark/labels_258.py` | `data/labels_258.csv`, `benchmark/outputs/labels_258_summary.md` |
| Detect on the 258, one run | `python benchmark/jev_258.py` | `benchmark/outputs/jev_258_v12.csv` |
| detection baselines | `../detecting-contestation-xai/.venv/bin/python benchmark/detect_baselines.py` | `benchmark/outputs/detect_258.md` |
| secondary: larger models as detectors (chosen on gold); cross-validated threshold | `python benchmark/detect_stronger.py`; `python benchmark/recalibrate.py`; `python -m framework.natural --recalibrated` | `benchmark/outputs/detect_stronger.md`, `recalibrate.md`, `v1/natural_loop_recalibrated.csv` |
| bank: predicted vs measured, six settings | `python -m framework.bank` | `data/v1/bank.csv`, `data/v1/log_*.csv` |
| scenes and turns, with truth | `python -m framework.scenes` | `data/v1/scenes.json`, `data/v1/turns.csv` |
| wording of the turns, checked | `python -m framework.texts dev` then `test` | `data/v1/turns_dev.csv`, `turns_test.csv` |
| the loop and its ablations | `python -m framework.run dev` then `test` | `benchmark/outputs/v1/<split>_loop.csv` |
| assistants and judges | `python -m framework.baselines dev` then `test` | `benchmark/outputs/v1/<split>_assistants.csv`, `<split>_judge_check.csv` |
| every reported number | `python -m framework.report dev` then `test` | `benchmark/outputs/v1/<split>_report.md`, `<split>_numbers.json` |
| the loop on the natural episodes | `python -m framework.natural` | `benchmark/outputs/v1/natural_loop.csv` |
| where the errors come from (descriptive, no model call) | `python benchmark/diagnose.py` | `benchmark/outputs/v1/diagnosis.md` |
| secondary, post hoc: a direct route for requests and a graded response, from stored outputs (no model call) | `python benchmark/remedies.py` | `benchmark/outputs/v1/remedies.md` |
| the systems table rounded once from unrounded values (same bootstrap and seed as the report) | `python benchmark/systems_table_unrounded.py` | printed |
| secondary, post hoc: each system scored against the response its own evidence calls for, from stored outputs (no model call) | `python benchmark/evidence_relative.py` | `benchmark/outputs/v1/evidence_relative.md` |
| secondary, post hoc: the assistants' results by judge, and a sheet for a human check of the judges (no model call) | `python benchmark/judge_sensitivity.py` | `benchmark/outputs/v1/judge_sensitivity.md`, `judge_check_sample.csv` |
| added after the test run: assistants with a forced check, development split then test split | `python -m framework.baselines_forced dev`, then `test` | `benchmark/outputs/v1/test_assistants_forced.csv`, `test_forced.md` |
| second-round reliability for the three coders who are not authors (for the Phase 1 paper) | `python benchmark/reliability_independent.py` | `benchmark/outputs/reliability_independent.md` |
| tables and figures of the paper | `jupyter nbconvert --execute --inplace results.ipynb --ExecutePreprocessor.kernel_name=xai-phase1` | `paper/figures/` (local) |

`python` is `.venv/bin/python` unless stated. The notebook kernel is the Phase 1 venv, registered once with
`../detecting-contestation-xai/.venv/bin/python -m ipykernel install --user --name xai-phase1`.

The development split was used to build the loop; the test split was generated after the protocol was
committed and was run once.

## Layout

```
framework/     the loop, the adapters, the benchmark builders, the baselines, the report
benchmark/     labels and detection on the natural episodes; outputs/ (results, cache.tar.gz)
data/          episodes, labels, codebooks, rules; v1/ = the benchmark
results.ipynb  every table and figure of the paper
archive/       superseded designs; v0/ = the first benchmark and its experiments, kept for traceability, not reported
```
