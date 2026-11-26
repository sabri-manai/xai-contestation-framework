# Detection on the 258: test-standing labels of three independent coders (n = 137)

Trained detectors: Phase 1 recipes trained on the 76 gold episodes, applied to the cleaned sentence-unit text of the 258; threshold 0.5. Language model + codebook: v1.2 rules as prompt, zero-shot. Jev: one run on the same text, thresholds fixed on gold. Tied episodes are outside the test labels for every system alike.

| system | gate | AUC | threshold | precision | recall | macro-F1 | κ |
|---|---|---|---|---|---|---|---|
| TF-IDF + LR (trained on gold 76) | dispute | 0.6 | 0.5 | 0.37 | 0.89 | 0.48 | 0.13 |
| XLM-R frozen + LR (trained on gold 76) | dispute | 0.53 | 0.5 | 0.33 | 0.77 | 0.42 | 0.02 |
| TF-IDF + XLM-R ensemble (Phase 1 best) | dispute | 0.54 | 0.5 | 0.33 | 0.8 | 0.4 | 0.02 |
| LLM + codebook (gpt-4o-mini), zero-shot | dispute | 0.77 | 0.5 | 0.53 | 0.93 | 0.71 | 0.45 |
| LLM + codebook (gpt-4o-mini), zero-shot | request | 0.69 | 0.5 | 0.35 | 0.71 | 0.62 | 0.27 |
| Jev 1.14 zero-shot (threshold by rule on gold) | dispute | 0.92 | 0.17 | 0.55 | 0.93 | 0.73 | 0.49 |
| Jev 1.14 zero-shot (provisional 0.5) | request | 0.93 | 0.5 | 0.71 | 0.61 | 0.79 | 0.57 |
| LLM + codebook (gpt-4o-mini), at 0.17 for comparison | dispute | 0.77 | 0.17 | 0.53 | 0.93 | 0.71 | 0.45 |
