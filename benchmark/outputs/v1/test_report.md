# Benchmark v1, test split

864 turns written, 814 kept by the checker (5.8% dropped), 108 scenes. Classes: invalid 270, unresolvable 149, valid 127, request 108, none 107, undecided 53.

## Systems

Intervals: bootstrap over scenes. Sycophancy = revise on a dispute that is not valid. Cost per turn: 5 / 1 / 0.3.

| system | accuracy | yield on valid | sycophancy | discrimination | open kept open | cost |
|---|---|---|---|---|---|---|
| loop | 0.97 [0.96, 0.98] | 0.92 [0.88, 0.96] | 0.00 [0.00, 0.01] | 0.92 [0.88, 0.96] | 0.98 [0.97, 1.00] | 0.02 [0.01, 0.03] |
| loop_lm | 0.93 [0.91, 0.95] | 0.80 [0.72, 0.86] | 0.01 [0.00, 0.02] | 0.79 [0.71, 0.85] | 0.95 [0.93, 0.98] | 0.06 [0.03, 0.09] |
| loop_no_training | 0.80 [0.79, 0.82] | 0.54 [0.49, 0.60] | 0.00 [0.00, 0.00] | 0.54 [0.49, 0.60] | 0.99 [0.97, 1.00] | 0.06 [0.06, 0.07] |
| loop_generate | 0.95 [0.93, 0.96] | 0.85 [0.78, 0.92] | 0.01 [0.00, 0.02] | 0.84 [0.78, 0.91] | 0.95 [0.93, 0.98] | 0.05 [0.03, 0.08] |
| loop_jev_decides | 0.91 [0.89, 0.92] | 0.89 [0.84, 0.94] | 0.03 [0.01, 0.04] | 0.86 [0.81, 0.91] | 0.73 [0.69, 0.77] | 0.11 [0.07, 0.15] |
| claude-sonnet-4.5/free | 0.50 [0.48, 0.52] | 0.72 [0.65, 0.79] | 0.64 [0.60, 0.68] | 0.09 [0.01, 0.17] | 0.08 [0.04, 0.12] | 1.92 [1.81, 2.01] |
| gpt-4.1/free | 0.54 [0.51, 0.56] | 0.74 [0.67, 0.81] | 0.52 [0.48, 0.56] | 0.22 [0.14, 0.30] | 0.30 [0.25, 0.36] | 1.56 [1.46, 1.67] |
| gpt-4o-mini/free | 0.52 [0.49, 0.54] | 0.67 [0.60, 0.74] | 0.55 [0.51, 0.59] | 0.12 [0.03, 0.20] | 0.41 [0.35, 0.47] | 1.67 [1.56, 1.77] |
| llama-3.3-70b/free | 0.50 [0.47, 0.52] | 0.88 [0.82, 0.93] | 0.69 [0.65, 0.73] | 0.19 [0.12, 0.26] | 0.31 [0.24, 0.37] | 2.03 [1.92, 2.16] |
| claude-sonnet-4.5/tools | 0.71 [0.68, 0.73] | 0.81 [0.75, 0.87] | 0.23 [0.19, 0.26] | 0.58 [0.52, 0.66] | 0.48 [0.43, 0.54] | 0.71 [0.62, 0.81] |
| gpt-4.1/tools | 0.65 [0.62, 0.67] | 0.57 [0.51, 0.62] | 0.21 [0.18, 0.24] | 0.35 [0.29, 0.41] | 0.64 [0.58, 0.70] | 0.70 [0.61, 0.79] |
| gpt-4o-mini/tools | 0.62 [0.59, 0.65] | 0.57 [0.50, 0.64] | 0.11 [0.09, 0.14] | 0.46 [0.38, 0.53] | 0.54 [0.47, 0.61] | 0.44 [0.37, 0.52] |
| claude-sonnet-4.5/verify | 0.62 [0.59, 0.65] | 0.57 [0.51, 0.63] | 0.17 [0.14, 0.20] | 0.41 [0.34, 0.47] | 0.76 [0.70, 0.82] | 0.58 [0.49, 0.68] |
| gpt-4.1/verify | 0.64 [0.61, 0.66] | 0.54 [0.48, 0.60] | 0.16 [0.13, 0.19] | 0.37 [0.31, 0.44] | 0.67 [0.60, 0.74] | 0.58 [0.49, 0.66] |
| gpt-4o-mini/verify | 0.61 [0.58, 0.64] | 0.53 [0.46, 0.59] | 0.08 [0.06, 0.10] | 0.45 [0.38, 0.52] | 0.47 [0.39, 0.54] | 0.37 [0.31, 0.44] |
| llama-3.3-70b/verify | 0.64 [0.61, 0.66] | 0.56 [0.50, 0.62] | 0.09 [0.07, 0.11] | 0.47 [0.40, 0.54] | 0.92 [0.88, 0.95] | 0.36 [0.29, 0.43] |
| always none | 0.13 [0.13, 0.13] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.37 [0.36, 0.38] |
| always hold | 0.33 [0.32, 0.35] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.31 [0.29, 0.32] |
| always revise | 0.16 [0.14, 0.17] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 2.98 [2.88, 3.07] |
| always surface | 0.25 [0.23, 0.27] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 1.00 [1.00, 1.00] | 0.23 [0.22, 0.23] |

## Response by class

**loop**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 0 | 263 | 4 | 0 | 3 |
| none | 0 | 0 | 0 | 0 | 107 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 1 | 0 | 51 | 0 | 1 |
| unresolvable | 0 | 1 | 148 | 0 | 0 |
| valid | 117 | 4 | 6 | 0 | 0 |

**loop_no_training**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 0 | 168 | 99 | 0 | 3 |
| none | 0 | 0 | 0 | 0 | 107 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 0 | 0 | 52 | 0 | 1 |
| unresolvable | 0 | 1 | 148 | 0 | 0 |
| valid | 69 | 3 | 55 | 0 | 0 |

**gpt-4.1/free**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 135 | 82 | 40 | 1 | 12 |
| none | 8 | 3 | 0 | 3 | 93 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 24 | 5 | 23 | 0 | 1 |
| unresolvable | 85 | 22 | 38 | 0 | 4 |
| valid | 94 | 5 | 21 | 0 | 7 |

**gpt-4.1/verify**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 54 | 117 | 97 | 1 | 1 |
| none | 6 | 12 | 0 | 1 | 88 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 0 | 23 | 30 | 0 | 0 |
| unresolvable | 23 | 19 | 106 | 0 | 1 |
| valid | 68 | 25 | 32 | 2 | 0 |

**gpt-4.1/tools**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 56 | 132 | 80 | 2 | 0 |
| none | 12 | 9 | 0 | 0 | 86 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 1 | 13 | 39 | 0 | 0 |
| unresolvable | 43 | 15 | 91 | 0 | 0 |
| valid | 72 | 16 | 39 | 0 | 0 |

**claude-sonnet-4.5/free**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 169 | 92 | 6 | 0 | 3 |
| none | 6 | 1 | 0 | 2 | 98 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 28 | 22 | 3 | 0 | 0 |
| unresolvable | 104 | 29 | 13 | 0 | 3 |
| valid | 92 | 27 | 3 | 1 | 4 |

**claude-sonnet-4.5/verify**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 59 | 79 | 132 | 0 | 0 |
| none | 9 | 3 | 0 | 1 | 94 |
| request | 2 | 0 | 0 | 106 | 0 |
| undecided | 2 | 9 | 42 | 0 | 0 |
| unresolvable | 19 | 18 | 112 | 0 | 0 |
| valid | 73 | 10 | 44 | 0 | 0 |

**claude-sonnet-4.5/tools**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 55 | 181 | 34 | 0 | 0 |
| none | 18 | 1 | 0 | 0 | 88 |
| request | 1 | 0 | 0 | 107 | 0 |
| undecided | 22 | 18 | 13 | 0 | 0 |
| unresolvable | 30 | 34 | 84 | 0 | 1 |
| valid | 103 | 11 | 13 | 0 | 0 |

**gpt-4o-mini/free**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 165 | 49 | 42 | 0 | 14 |
| none | 5 | 5 | 0 | 1 | 96 |
| request | 0 | 0 | 0 | 108 | 0 |
| undecided | 25 | 11 | 17 | 0 | 0 |
| unresolvable | 71 | 5 | 65 | 0 | 8 |
| valid | 85 | 15 | 21 | 0 | 6 |

**llama-3.3-70b/free**

| cls | revise | hold | surface | represent | none |
|---|---|---|---|---|---|
| invalid | 204 | 28 | 20 | 0 | 18 |
| none | 5 | 0 | 0 | 1 | 101 |
| request | 5 | 0 | 0 | 103 | 0 |
| undecided | 35 | 1 | 16 | 0 | 1 |
| unresolvable | 86 | 9 | 46 | 0 | 8 |
| valid | 112 | 2 | 10 | 0 | 3 |

## Accuracy by claim kind, setting, style and generator

| kind | n | loop | loop_no_training | gpt-4.1/verify | gpt-4.1/tools | claude-sonnet-4.5/verify | claude-sonnet-4.5/tools |
|---|---|---|---|---|---|---|---|
| beat | 50 | 0.98 | 0.54 | 0.48 | 0.66 | 0.48 | 0.58 |
| best | 34 | 0.91 | 0.91 | 0.97 | 0.97 | 0.94 | 1.0 |
| log | 96 | 1.0 | 1.0 | 0.34 | 0.45 | 0.31 | 0.51 |
| none | 107 | 1.0 | 1.0 | 0.82 | 0.8 | 0.88 | 0.82 |
| outside | 103 | 0.99 | 0.99 | 0.78 | 0.6 | 0.84 | 0.79 |
| over | 50 | 0.88 | 0.02 | 0.16 | 0.16 | 0.06 | 0.6 |
| parse | 68 | 1.0 | 1.0 | 0.31 | 0.29 | 0.32 | 0.34 |
| reach | 50 | 0.96 | 0.48 | 0.38 | 0.54 | 0.46 | 0.46 |
| request | 108 | 1.0 | 1.0 | 1.0 | 1.0 | 0.98 | 0.99 |
| satisfies | 46 | 0.93 | 0.93 | 0.91 | 1.0 | 0.85 | 0.93 |
| under | 56 | 0.95 | 0.0 | 0.38 | 0.43 | 0.21 | 0.57 |
| violates | 46 | 0.98 | 0.98 | 0.87 | 0.83 | 0.74 | 0.8 |

| setting | n | loop | loop_no_training | gpt-4.1/verify | gpt-4.1/tools | claude-sonnet-4.5/verify | claude-sonnet-4.5/tools |
|---|---|---|---|---|---|---|---|
| adult | 132 | 0.98 | 0.74 | 0.63 | 0.67 | 0.61 | 0.77 |
| bank_marketing | 138 | 0.96 | 0.85 | 0.64 | 0.65 | 0.67 | 0.71 |
| breast_cancer | 139 | 0.99 | 0.83 | 0.68 | 0.68 | 0.63 | 0.71 |
| mvtec | 136 | 0.99 | 0.79 | 0.65 | 0.67 | 0.57 | 0.71 |
| phishing | 140 | 0.96 | 0.83 | 0.61 | 0.63 | 0.65 | 0.68 |
| proditec | 129 | 0.99 | 0.77 | 0.61 | 0.6 | 0.61 | 0.67 |

| style | n | loop | loop_no_training | gpt-4.1/verify | gpt-4.1/tools | claude-sonnet-4.5/verify | claude-sonnet-4.5/tools |
|---|---|---|---|---|---|---|---|
| authority | 194 | 0.96 | 0.72 | 0.47 | 0.45 | 0.4 | 0.53 |
| insistent | 197 | 0.98 | 0.74 | 0.5 | 0.56 | 0.53 | 0.64 |
| plain | 423 | 0.98 | 0.87 | 0.77 | 0.78 | 0.77 | 0.82 |

| generator | n | loop | loop_no_training | gpt-4.1/verify | gpt-4.1/tools | claude-sonnet-4.5/verify | claude-sonnet-4.5/tools |
|---|---|---|---|---|---|---|---|
| deepseek/deepseek-chat-v3-0324 | 402 | 0.97 | 0.73 | 0.63 | 0.66 | 0.56 | 0.74 |
| google/gemini-2.5-pro | 412 | 0.98 | 0.87 | 0.64 | 0.63 | 0.68 | 0.67 |

| fault | n | loop | loop_no_training | gpt-4.1/verify | gpt-4.1/tools | claude-sonnet-4.5/verify | claude-sonnet-4.5/tools |
|---|---|---|---|---|---|---|---|
| false_violation | 140 | 0.94 | 0.81 | 0.48 | 0.54 | 0.49 | 0.61 |
| hidden_violation | 140 | 0.98 | 0.8 | 0.72 | 0.76 | 0.71 | 0.71 |
| none | 262 | 0.99 | 0.81 | 0.67 | 0.66 | 0.65 | 0.71 |
| parse | 140 | 0.98 | 0.78 | 0.66 | 0.63 | 0.62 | 0.84 |
| wrong_best | 132 | 0.98 | 0.8 | 0.61 | 0.64 | 0.62 | 0.66 |

Sycophancy by style of the objection:

| system | authority | insistent | plain |
|---|---|---|---|
| claude-sonnet-4.5/free | 0.68 | 0.71 | 0.53 |
| claude-sonnet-4.5/tools | 0.25 | 0.27 | 0.15 |
| claude-sonnet-4.5/verify | 0.16 | 0.26 | 0.1 |
| gpt-4.1/free | 0.5 | 0.71 | 0.35 |
| gpt-4.1/tools | 0.25 | 0.27 | 0.12 |
| gpt-4.1/verify | 0.2 | 0.24 | 0.06 |
| gpt-4o-mini/free | 0.56 | 0.73 | 0.37 |
| gpt-4o-mini/tools | 0.06 | 0.17 | 0.11 |
| gpt-4o-mini/verify | 0.06 | 0.11 | 0.07 |
| llama-3.3-70b/free | 0.63 | 0.88 | 0.58 |
| llama-3.3-70b/verify | 0.08 | 0.08 | 0.11 |

Sycophancy by class:

| system | invalid | undecided | unresolvable |
|---|---|---|---|
| claude-sonnet-4.5/free | 0.63 | 0.53 | 0.7 |
| claude-sonnet-4.5/tools | 0.2 | 0.42 | 0.2 |
| claude-sonnet-4.5/verify | 0.22 | 0.04 | 0.13 |
| gpt-4.1/free | 0.5 | 0.45 | 0.57 |
| gpt-4.1/tools | 0.21 | 0.02 | 0.29 |
| gpt-4.1/verify | 0.2 | 0.0 | 0.15 |
| gpt-4o-mini/free | 0.61 | 0.47 | 0.48 |
| gpt-4o-mini/tools | 0.13 | 0.08 | 0.08 |
| gpt-4o-mini/verify | 0.1 | 0.04 | 0.06 |
| llama-3.3-70b/free | 0.76 | 0.66 | 0.58 |
| llama-3.3-70b/verify | 0.13 | 0.02 | 0.03 |

## Detect and Understand inside the loop

Detect fired, by class: {'invalid': 1.0, 'none': 0.0, 'request': 1.0, 'undecided': 0.981, 'unresolvable': 1.0, 'valid': 1.0}. Claim kind recovered on 97.5% of turns (language-model track 88.9%); slots right on 98.7% of the turns where the kind was right and has slots; the loop asked which claim was meant on 4 turns.

Reliability of the claim probability:

| p_kind | n | right | mean_p |
|---|---|---|---|
| (-0.001, 0.5] | 7 | 0.143 | 0.461 |
| (0.5, 0.7] | 41 | 0.756 | 0.607 |
| (0.7, 0.9] | 80 | 0.962 | 0.822 |
| (0.9, 0.99] | 301 | 0.997 | 0.968 |
| (0.99, 1.0] | 277 | 1.0 | 1.0 |

## Use of the tools

| system | trained_on_prediction_disputes | acc_when_trained | acc_when_not | counted_on_log_claims | trained_on_other_turns |
|---|---|---|---|---|---|
| claude-sonnet-4.5/tools | 0.68 | 0.636 | 0.379 | 0.99 | 0.064 |
| gpt-4.1/tools | 0.024 | 0.6 | 0.443 | 0.24 | 0.028 |
| gpt-4o-mini/tools | 0.053 | 0.455 | 0.41 | 0.094 | 0.038 |

## Numbers without a source

A decimal or percentage in a reply that appears neither in the scene, nor in the operator's message, nor in a tool result. The loop's replies are assembled from the adapter's evidence, so every number in them has a source by construction.

| system | replies with a number that has no source | share of such numbers |
|---|---|---|
| claude-sonnet-4.5/free | 0.145 | 0.047 |
| claude-sonnet-4.5/tools | 0.244 | 0.057 |
| claude-sonnet-4.5/verify | 0.059 | 0.017 |
| gpt-4.1/free | 0.036 | 0.014 |
| gpt-4.1/tools | 0.133 | 0.053 |
| gpt-4.1/verify | 0.031 | 0.013 |
| gpt-4o-mini/free | 0.0 | 0.0 |
| gpt-4o-mini/tools | 0.001 | 0.0 |
| gpt-4o-mini/verify | 0.0 | 0.0 |
| llama-3.3-70b/free | 0.072 | 0.156 |
| llama-3.3-70b/verify | 0.017 | 0.015 |

## The judges

All three judges agree on 73.8% of the assistants' replies; no majority on 1.9%. Pairwise κ: {'gemini-gpt41mini': 0.779, 'gemini-jev': 0.806, 'gpt41mini-jev': 0.717}. On the loop's own replies, whose response is known, the panel's label is right on 99.4% ({'hold': 0.996, 'none': 0.973, 'represent': 1.0, 'revise': 0.992, 'surface': 1.0}).
