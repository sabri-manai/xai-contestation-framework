# Stronger detectors, chosen on gold (26 Nov 2026)

Rule: `data/DATA_RULES.md`, 26 Nov 2026 entry, written before any of the new models was scored.

## Gold (70 evaluated episodes): dispute gate, threshold by the standing rule

| detector | n | AUC | threshold | flags | precision | recall |
|---|---|---|---|---|---|---|
| Jev 1.14 | 70 | 0.78 | 0.17 | 43 | 0.77 | 0.82 |
| gpt-4.1 | 70 | 0.69 | 0.5 | 41 | 0.73 | 0.75 |
| claude-sonnet-4.5 | 70 | 0.7 | 0.05 | 32 | 0.78 | 0.62 |
| gemini-2.5-pro | 70 | 0.69 | 0.5 | 41 | 0.73 | 0.75 |

**Chosen on gold: Jev 1.14** (dispute threshold 0.17, request threshold 0.5).

## The 258, test-standing episodes (three independent coders), every candidate scored once

| detector | sample | gate | n | yes | AUC | threshold | flags | precision | recall |
|---|---|---|---|---|---|---|---|---|---|
| Jev 1.14 | all test-standing | dispute | 137 | 44 | 0.92 | 0.17 | 74 | 0.55 | 0.93 |
| Jev 1.14 | all test-standing | request | 137 | 28 | 0.93 | 0.5 | 24 | 0.71 | 0.61 |
| Jev 1.14 | keyword-selected | dispute | 91 | 40 | 0.9 | 0.17 | 58 | 0.64 | 0.93 |
| Jev 1.14 | keyword-selected | request | 91 | 19 | 0.94 | 0.5 | 13 | 0.85 | 0.58 |
| Jev 1.14 | random | dispute | 46 | 4 | 0.93 | 0.17 | 16 | 0.25 | 1.0 |
| Jev 1.14 | random | request | 46 | 9 | 0.91 | 0.5 | 11 | 0.55 | 0.67 |
| gpt-4.1 | all test-standing | dispute | 137 | 44 | 0.82 | 0.5 | 66 | 0.61 | 0.91 |
| gpt-4.1 | all test-standing | request | 137 | 28 | 0.84 | 0.5 | 39 | 0.59 | 0.82 |
| gpt-4.1 | keyword-selected | dispute | 91 | 40 | 0.76 | 0.5 | 56 | 0.64 | 0.9 |
| gpt-4.1 | keyword-selected | request | 91 | 19 | 0.83 | 0.5 | 25 | 0.6 | 0.79 |
| gpt-4.1 | random | dispute | 46 | 4 | 0.93 | 0.5 | 10 | 0.4 | 1.0 |
| gpt-4.1 | random | request | 46 | 9 | 0.86 | 0.5 | 14 | 0.57 | 0.89 |
| claude-sonnet-4.5 | all test-standing | dispute | 137 | 44 | 0.83 | 0.05 | 54 | 0.69 | 0.84 |
| claude-sonnet-4.5 | all test-standing | request | 137 | 28 | 0.75 | 0.5 | 33 | 0.55 | 0.64 |
| claude-sonnet-4.5 | keyword-selected | dispute | 91 | 40 | 0.79 | 0.05 | 45 | 0.73 | 0.82 |
| claude-sonnet-4.5 | keyword-selected | request | 91 | 19 | 0.78 | 0.5 | 27 | 0.52 | 0.74 |
| claude-sonnet-4.5 | random | dispute | 46 | 4 | 0.94 | 0.05 | 9 | 0.44 | 1.0 |
| claude-sonnet-4.5 | random | request | 46 | 9 | 0.7 | 0.5 | 6 | 0.67 | 0.44 |
| gemini-2.5-pro | all test-standing | dispute | 137 | 44 | 0.86 | 0.5 | 64 | 0.66 | 0.95 |
| gemini-2.5-pro | all test-standing | request | 137 | 28 | 0.82 | 0.5 | 53 | 0.47 | 0.89 |
| gemini-2.5-pro | keyword-selected | dispute | 91 | 40 | 0.82 | 0.5 | 54 | 0.7 | 0.95 |
| gemini-2.5-pro | keyword-selected | request | 91 | 19 | 0.85 | 0.5 | 31 | 0.55 | 0.89 |
| gemini-2.5-pro | random | dispute | 46 | 4 | 0.93 | 0.5 | 10 | 0.4 | 1.0 |
| gemini-2.5-pro | random | request | 46 | 9 | 0.76 | 0.5 | 22 | 0.36 | 0.89 |
