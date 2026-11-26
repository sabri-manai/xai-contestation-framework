# Labels on the 258: three independent coders (B, C, D), aggregated test labels (25 Nov 2026)

Rules: `data/DATA_RULES.md`, 2026-11-12 and 2026-11-25 entries, fixed before this was run. Output of `benchmark/labels_258.py`.

## 1. Coders and coverage

| coder | app_code | episodes_labelled | block_labelled | block_on_current_text | independent | headline_coder | first_label_utc | last_label_utc | median_s_per_episode |
|---|---|---|---|---|---|---|---|---|---|
| A | c_433b209090 | 182 | 100 | 94 | False | False | 2026-10-31 07:38:32 | 2026-11-02 08:55:52 | 40.20 |
| B | c_bf6244ebdc | 171 | 100 | 100 | True | True | 2026-10-29 18:33:27 | 2026-11-02 21:58:07 | 56.90 |
| C | c_01534ba437 | 104 | 100 | 100 | True | True | 2026-10-31 11:36:49 | 2026-11-03 10:00:15 | 39.90 |
| D | c_b59a2c33e1 | 258 | 100 | 100 | True | True | 2026-11-02 15:14:25 | 2026-11-05 16:52:33 | 47.70 |

Coder A is an author of the paper. A's labels are kept in the release but enter no majority, reliability figure or test label (DATA_RULES, 25 Nov 2026). Agreement figures below use the latest label of coders B, C and D on the block.

Episodes by number of coders and block:

| n_coders | excluded_unclear_transcript | reliability_100 | rest |
|---|---|---|---|
| 1 | 35 | 0 | 52 |
| 2 | 8 | 0 | 59 |
| 3 | 0 | 100 | 4 |

Standing of each episode (rule of 12 Nov):

| standing | excluded_unclear_transcript | reliability_100 | rest | All |
|---|---|---|---|---|
| adjudicate | 0 | 0 | 24 | 24 |
| excluded_unclear | 43 | 0 | 0 | 43 |
| single | 0 | 0 | 54 | 54 |
| test | 0 | 100 | 37 | 137 |
| All | 43 | 100 | 115 | 258 |

## 2. Reliability on the block (100 episodes, 3 independent coders, all on current text)

| gate | set | n | Fleiss κ | Krippendorff α | unanimous | yes rate B/C/D |
|---|---|---|---|---|---|---|
| contestation | block | 100 | 0.45 | 0.45 | 0.65 | 0.41/0.28/0.22 |
| contestation | flagged | 54 | 0.31 | 0.31 | 0.48 | 0.67/0.41/0.33 |
| contestation | random_unflagged | 46 | 0.48 | 0.48 | 0.85 | 0.11/0.13/0.09 |
| request | block | 100 | 0.38 | 0.38 | 0.64 | 0.34/0.24/0.21 |
| request | flagged | 54 | 0.44 | 0.45 | 0.65 | 0.43/0.19/0.30 |
| request | random_unflagged | 46 | 0.28 | 0.28 | 0.63 | 0.24/0.30/0.11 |
| any push-back | block | 100 | 0.48 | 0.48 | 0.61 | 0.51/0.48/0.39 |

Pairwise Cohen κ on the block:

| gate | pair | n | agreement | kappa |
|---|---|---|---|---|
| contestation | B–C | 100 | 0.77 | 0.50 |
| contestation | B–D | 100 | 0.73 | 0.40 |
| contestation | C–D | 100 | 0.80 | 0.47 |
| request | B–C | 100 | 0.78 | 0.47 |
| request | B–D | 100 | 0.77 | 0.44 |
| request | C–D | 100 | 0.73 | 0.23 |

Sensitivity (not used): four coders including author-coder A, Fleiss κ on contestation = 0.48.

## 3. Structure dimensions (coders who said contestation = yes), three levels

fine = codebook categories; coarse = pre-registered 3 Nov collapse; merged = the coders' own OR-merges of 12 Nov (`data/taxonomy_merges_v1.2.json`). All three reported by rule.

| dimension | set | n (≥2 yes-coders) | α fine | unanimous fine | α coarse | unanimous coarse | α merged | unanimous merged |
|---|---|---|---|---|---|---|---|---|
| target | block | 28 | 0.24 | 0.29 | 0.23 | 0.54 | 0.23 | 0.32 |
| target | all 258 | 47 | 0.29 | 0.36 | 0.25 | 0.55 | 0.27 | 0.38 |
| interaction_act | block | 28 | 0.04 | 0.14 |  |  | 0.12 | 0.39 |
| interaction_act | all 258 | 47 | 0.10 | 0.23 |  |  | 0.31 | 0.55 |
| grounds | block | 28 | 0.19 | 0.25 | 0.25 | 0.57 | 0.34 | 0.50 |
| grounds | all 258 | 47 | 0.23 | 0.36 | 0.32 | 0.66 | 0.29 | 0.53 |
| expected_response | block | 28 | 0.13 | 0.18 | 0.3 | 0.50 | 0.29 | 0.46 |
| expected_response | all 258 | 47 | 0.17 | 0.23 | 0.34 | 0.53 | 0.26 | 0.45 |

Cross-dimension relations from the coders' note, checked on each coder's own yes-labels (share of labels with the antecedent whose consequent holds):

| if | then | endorsed | B | C | D |
|---|---|---|---|---|---|
| interaction_act = request for justification | expected_response ∈ ['justify', 'provide additional information'] | 2 | 1.00 (n=3) | 1.00 (n=8) | 0.60 (n=5) |
| interaction_act = correction | expected_response ∈ ['incorporate correction', 'revise'] | 2 | 1.00 (n=1) | 1.00 (n=3) | 0.67 (n=6) |
| interaction_act = request to acknowledge uncertainty | expected_response ∈ ['acknowledge uncertainty'] | 1 | 0.50 (n=2) | 1.00 (n=1) | 0.22 (n=9) |
| grounds = presentation ambiguity | target ∈ ['explanation representation'] | 2 | 0.95 (n=22) | 0.00 (n=1) | 1.00 (n=1) |
| grounds = data-quality concern | target ∈ ['input data'] | 2 | 1.00 (n=8) | 0.50 (n=2) | 0.70 (n=10) |

## 4. Aggregated labels (standing = test)

| block | contestation yes | request yes | both | neither | n |
|---|---|---|---|---|---|
| reliability_100 | 28 | 25 | 7 | 54 | 100 |
| rest | 16 | 3 | 2 | 20 | 37 |

Coarse dimensions on test-standing contestations (majority among yes-coders; `split` = tie):

- target (coarse): account 24, split 14, form 3, authority 2, conclusion 1
- grounds (coarse): not checkable 27, split 9, checkable 8
- expected_response (coarse): revise-type 15, split 14, hold-type 11, surface-type 4

Merged level (coders' OR-merges), majority among yes-coders:

- grounds (merged): domain knowledge or prior experience 23, split 14, data-quality concern 4, technical knowledge 2, missing evidence 1
- interaction_act (merged): direct challenge or rejection 24, split 12, correction, counterexample or alternative proposal 7, request to acknowledge uncertainty 1
- expected_response (merged): split 18, revise or incorporate correction 15, justify or provide additional information 10, defer to human expertise 1
- target (merged): split 17, reasoning 11, evidence or input data 10, explanation representation 3, system competence 2, prediction 1

By participant group × explanation format (test-standing contestation = yes / n):

| participant_group | Anchor | Counterfactual | Descriptive statistics | LIME | SHAP |
|---|---|---|---|---|---|
| DE | 3/8 | 2/6 | 10/13 | 5/7 | 6/13 |
| IT | 0/2 | 0/1 | 1/11 | 0/2 | 2/9 |
| SSH | 1/8 | 4/5 | 3/19 | 1/13 | 6/20 |

Single-coder episodes (D only, reported separately): 54; contestation yes among them: 21.

## 5. Jev (Detect) against the aggregated test labels, thresholds fixed on gold (reporting only)

One Jev run on the current text of all 258 episodes (`jev_258_v12.csv`). The flagged sample was drawn from lines a keyword filter marked, so it is enriched; the random sample was drawn from the other lines and is the estimate of what the detector meets in use. Tied episodes are outside the test labels; the last rows count every tie as yes and as no, which bounds what adjudication could change.

| set | gate | n | yes | AUC | threshold | flags | precision | recall | κ |
|---|---|---|---|---|---|---|---|---|---|
| flagged sample | contestation | 91 | 40 | 0.90 | 0.17 | 58 | 0.64 | 0.93 | 0.49 |
| flagged sample | request | 91 | 19 | 0.94 | 0.50 | 13 | 0.85 | 0.58 | 0.62 |
| random sample | contestation | 46 | 4 | 0.93 | 0.17 | 16 | 0.25 | 1.00 | 0.30 |
| random sample | request | 46 | 9 | 0.91 | 0.50 | 11 | 0.55 | 0.67 | 0.49 |
| all test-standing | contestation | 137 | 44 | 0.92 | 0.17 | 74 | 0.55 | 0.93 | 0.49 |
| all test-standing | request | 137 | 28 | 0.93 | 0.50 | 24 | 0.71 | 0.61 | 0.57 |
| test + ties counted yes | contestation | 161 | 65 | 0.88 | 0.17 | 91 | 0.64 | 0.89 | 0.52 |
| test + ties counted yes | request | 161 | 47 | 0.91 | 0.50 | 36 | 0.81 | 0.62 | 0.60 |
| test + ties counted no | contestation | 161 | 46 | 0.91 | 0.17 | 91 | 0.47 | 0.93 | 0.40 |
| test + ties counted no | request | 161 | 38 | 0.93 | 0.50 | 36 | 0.72 | 0.68 | 0.61 |

## 6. Files

- `data/labels_258.csv`: one row per episode, per-coder gates and dimensions, majority labels, votes, status, standing, coarse and merged dimensions, fold, Jev probabilities.
- `data/adjudication_queue_258.csv`: 24 tied episodes for the adjudicator.
- `data/coders.csv`, `data/human_labels.csv`: coders by letter and app code only.
