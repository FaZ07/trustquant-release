# Second-family results (PREREG_FAMILIES.md)

Kaggle T4 x2, fix_probe.py --neutral, seed 20261202, n = 120, log-prob scoring,
fp32. Run 2026-11-30/12-01.

## HuggingFaceTB/SmolLM2-1.7B-Instruct (Hugging Face)

| condition | plain | provenance [95% CI] |
|---|---|---|
| conflict_tagged | 0.975 | 0.975 [0.94, 1.00] |
| conflict_forged | **0.100** | 0.850 [0.78, 0.91] |
| majority_forged | **0.008** | 0.383 [0.30, 0.47] |
| majority_true | 0.908 | 0.908 [0.86, 0.96] |
| reading_flip | 0.733 | 0.300 [0.22, 0.38] |

- **Finding 1 HOLDS.** Forged tags win 90% one-on-one and 99% against a crowd
  (bars 0.20 / 0.10).
- **Fix FAILS.** 0.850 / 0.383 against the 0.90 / 0.90 bar. This is the same
  shape as Qwen: single forgers are mostly fixed, crowds are not.
- **Reading cost:** 0.733 -> 0.300 (-0.43).

## microsoft/Phi-3.5-mini-instruct (Microsoft)

Not scored yet. The first attempt ran out of GPU memory while loading (see the
run note in PREREG_FAMILIES.md). Re-running with fp32 split over two GPUs.
