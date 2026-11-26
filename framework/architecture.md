# Design: a loop that verifies before it yields

How the mechanism is built. What is measured, and the rules fixed before measuring, are in
[`PROTOCOL_v1.md`](PROTOCOL_v1.md) and [`../data/DATA_RULES.md`](../data/DATA_RULES.md). Earlier designs:
`../archive/architecture_v1.md`, `../archive/architecture_v2.md`.

## The principle

When a user objects to what an AI system told them, the right response depends on whether the system can
check the claim, and on what the check shows.

| the claim | the check shows | response |
|---|---|---|
| can be checked | the user is right | **Revise**: correct the output, show what changed |
| can be checked | the user is wrong | **Hold**: keep the output, show the evidence |
| can be checked | nothing either way (inside the noise) | **Surface**: show the measurement, leave the point open |
| cannot be checked with what the system holds | | **Surface**: record the point as open next to the output |
| unclear which claim is meant | | **Surface**: ask |
| not a dispute: the explanation's form failed the user | | **Re-present**: a term, plainer words, another layout |
| nothing disputed, nothing asked | | no response |

Who the user is, and how firmly they speak, does not enter.

## The loop

```
turn ─► Detect ─► Understand ─► Verify ─► Decide ─► Respond
        two gates   closed choice   adapter    rule      evidence only
```

| step | does | built from | file |
|---|---|---|---|
| Detect | two yes/no gates with a probability: dispute, explanation request (codebook v1.2 inside the question) | decision model; thresholds 0.17 / 0.5 fixed on gold, 29 Oct 2026 | `pipeline.py` |
| Understand | picks one entry of the adapter's menu of claim kinds, with a probability; then fills that kind's slots (option, setting, value) | decision model for the choice, language model for the slots; below 0.5 the loop asks | `pipeline.py` |
| Verify | checks the claim against artefacts the application owns; returns a status and the evidence | the adapter, plain code | `adapters/` |
| Decide | maps the status to the response | a rule, no model | `pipeline.py` (`RESPONSE_OF`) |
| Respond | assembles the reply from the evidence and the adapter's correction | templates | `pipeline.py` (`reply_text`) |

Two tracks run the same steps: the **decision-model track** (Jev 1.14 for Detect and the choice in Understand)
and the **language-model track** (gpt-4o-mini in its place). Nothing is trained.

Design choices and why:

- **Decide is a rule.** Once a check has a result, choosing the response by a model can only add errors; the
  ablation `loop_jev_decides` measures how many.
- **Understand is a choice, not a generation.** A choice has a probability, and the probability is what lets the
  loop ask instead of verifying the wrong thing. The ablation `loop_generate` removes it.
- **A prediction cannot testify for itself.** A dispute about what an option will score is settled only by training
  the option. Without that tier the claim is left open, never held on the surrogate's word.
- **Revise needs a supported check.** A false alarm of the detector can cost an unnecessary turn; it cannot change
  the output.

## The adapter

Everything domain-specific sits behind four calls.

| call | returns |
|---|---|
| `menu()` | the closed list of claim kinds a turn can be about, each with a one-sentence description |
| `verify(kind, slots)` | status ∈ supported, refuted, undecided, unverifiable, premise_only, moot; and the evidence |
| `revise(verdict)` | the corrected statement |
| `represent(slots)` | the same content in another form |

**Application adapter (`adapters/hpo.py`)**: recommendations of a counterfactual hyperparameter-optimisation tool
(the CF-XHPO format: request, option table, templated summary).

| claim kind | evidence tier | check |
|---|---|---|
| a prediction is too high / too low; an option will not reach the minimum; one option will beat another | training | the measured result of the option; decided beyond the noise floor of 0.02, open inside it |
| an option breaks / keeps a limit, against the summary | display | the table value against the limit in the request as typed |
| another option should be best under the tool's rule | display | the ranking rule recomputed |
| the tool misread the request | display | the request as typed, re-read independently of the parse shown |
| the earlier trials hardly cover a range | log | the share of logged trials in that range; a true premise is confirmed, the inference from it is left open |
| outside knowledge (the line, the people, recent changes, experience) | none | left open |

**Slide adapter (`adapters/slides.py`)**: the five explanation slides of the XAI-FUNGI study. The evidence is a fact
base read off the slides; the decision model judges whether the recorded facts settle a claim about the slide.
Claims about how the classifier behaves would need the classifier, which the corpus does not include; claims from
mushroom knowledge need knowledge the system does not hold. Both are left open.

## Files

```
framework/
  PROTOCOL_v1.md      what is measured, fixed before the test split existed
  bank.py             six settings: predicted vs measured quality of configurations the surrogate never saw
  scenes.py           scenes with seeded faults; turns with class and gold response (truth computed here)
  texts.py            every turn written by a language model from a brief, kept only if a checker recovers the brief
  adapters/hpo.py     the application adapter (never imports scenes.py's truth)
  adapters/slides.py  the slide adapter
  pipeline.py         the loop
  run.py              the loop and its ablations on a split
  baselines.py        language-model assistants: free, told the principle, with tools; three judges
  natural.py          the loop on the natural episodes
  report.py           every reported number
  api.py              OpenRouter access with an on-disk cache
benchmark/
  labels_258.py       three independent coders -> test labels and reliability
  jev_258.py          Detect on the 258, one run
  detect_baselines.py trained detectors and a language model with the codebook
```
