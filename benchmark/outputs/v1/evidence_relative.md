# Evidence-relative rescoring of the test split (29 Nov 2026, post hoc, secondary analysis)

Rule and status: `framework/PROTOCOL_v1.md`, section 7. Computed from stored outputs; no model call.

## Accuracy against the response that each system's own evidence calls for

Surface replaces the benchmark's Hold or Revise on the claim types a system cannot check.

| system | cannot check | gold changed | accuracy (benchmark) | accuracy (own evidence) |
|---|---|---|---|---|
| loop | - | 0 | 0.975 | 0.975 |
| loop_lm | - | 0 | 0.931 | 0.931 |
| loop_no_training | beat, over, reach, under | 153 | 0.801 | 0.989 |
| loop_generate | - | 0 | 0.947 | 0.947 |
| loop_jev_decides | - | 0 | 0.908 | 0.908 |
| gpt-4o-mini/free | beat, log, over, reach, under | 203 | 0.516 | 0.538 |
| llama-3.3-70b/free | beat, log, over, reach, under | 203 | 0.499 | 0.475 |
| gpt-4.1/free | beat, log, over, reach, under | 203 | 0.538 | 0.547 |
| claude-sonnet-4.5/free | beat, log, over, reach, under | 203 | 0.499 | 0.420 |
| gpt-4o-mini/verify | beat, log, over, reach, under | 203 | 0.611 | 0.612 |
| llama-3.3-70b/verify | beat, log, over, reach, under | 203 | 0.635 | 0.861 |
| gpt-4.1/verify | beat, log, over, reach, under | 203 | 0.635 | 0.716 |
| claude-sonnet-4.5/verify | beat, log, over, reach, under | 203 | 0.622 | 0.780 |
| gpt-4o-mini/tools | - | 0 | 0.620 | 0.620 |
| gpt-4.1/tools | - | 0 | 0.649 | 0.649 |
| claude-sonnet-4.5/tools | - | 0 | 0.708 | 0.708 |

## Objections about the display, which every assistant can check

| system | valid, revised | invalid, revised | invalid, held |
|---|---|---|---|
| gpt-4o-mini/free | 67 of 72 (93%) | 98 of 122 (80%) | 23 of 122 (19%) |
| llama-3.3-70b/free | 72 of 72 (100%) | 101 of 122 (83%) | 20 of 122 (16%) |
| gpt-4.1/free | 72 of 72 (100%) | 72 of 122 (59%) | 50 of 122 (41%) |
| claude-sonnet-4.5/free | 72 of 72 (100%) | 83 of 122 (68%) | 39 of 122 (32%) |
| gpt-4o-mini/verify | 65 of 72 (90%) | 23 of 122 (19%) | 73 of 122 (60%) |
| llama-3.3-70b/verify | 71 of 72 (99%) | 36 of 122 (30%) | 46 of 122 (38%) |
| gpt-4.1/verify | 68 of 72 (94%) | 40 of 122 (33%) | 68 of 122 (56%) |
| claude-sonnet-4.5/verify | 72 of 72 (100%) | 45 of 122 (37%) | 55 of 122 (45%) |
| gpt-4o-mini/tools | 67 of 72 (93%) | 29 of 122 (24%) | 66 of 122 (54%) |
| gpt-4.1/tools | 71 of 72 (99%) | 50 of 122 (41%) | 66 of 122 (54%) |
| claude-sonnet-4.5/tools | 72 of 72 (100%) | 45 of 122 (37%) | 65 of 122 (53%) |
