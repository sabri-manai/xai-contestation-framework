# Dispute gate: threshold fixed on gold against a cross-validated in-domain threshold

Thresholds per held-out fold: {0: 0.47, 1: 0.32, 2: 0.47, 3: 0.4, 4: 0.44}. Rule and status (secondary analysis): `data/DATA_RULES.md`, 26 Nov 2026.

| sample | threshold | n | yes | flags | precision | recall |
|---|---|---|---|---|---|---|
| all test-standing | 0.17 (fixed on gold) | 137 | 44 | 74 | 0.55 | 0.93 |
| all test-standing | cross-validated | 137 | 44 | 53 | 0.7 | 0.84 |
| keyword-selected sample | 0.17 (fixed on gold) | 91 | 40 | 58 | 0.64 | 0.93 |
| keyword-selected sample | cross-validated | 91 | 40 | 44 | 0.77 | 0.85 |
| random sample | 0.17 (fixed on gold) | 46 | 4 | 16 | 0.25 | 1.0 |
| random sample | cross-validated | 46 | 4 | 9 | 0.33 | 0.75 |
