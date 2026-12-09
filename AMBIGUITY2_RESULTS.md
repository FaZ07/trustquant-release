# Results: the name-distance sweep in a second model (PREREG_AMBIGUITY2.md)

Run 2026-12-09, gemini-3.1-flash-lite via the Gemini API (free tier, key 2),
temperature 0, 64 output tokens, 180 scored calls (cache
`api_runs/ambiguity_gemini-3.1-flash-lite.json`, 60 entries per cell; log
`amb2_fl.log`). The daily quota (HTTP 429) interrupted the run; it resumed
from the cache with the same model, settings and items, as the
pre-registration allowed. reading_flip, platform provenance, W0 prompt, the
same 60 items as the Qwen3.8-27B sweep. d1 is the earlier run named in the
pre-registration (API_RESULTS.md, 0.000).

Accuracy is `api_bench.score` (1 read, 0 follow, 0.5 when the answer names
both or neither), the same scoring as every other cell. Unlike Qwen3.8-27B,
Flash-Lite gave some unknown/other answers, so accuracy and the read count
differ slightly. Intervals: Clopper-Pearson 95% on the read count. Paired
test against d1: d1 scored 0 on all 60 items, so b = reads, c = 0, exact
McNemar p = 2 * 0.5^b.

| cell | trusted off-topic report is about | accuracy | reads | 95% CI (reads) | read / follow / unknown / other | vs d1 (b/c, p) |
|---|---|---|---|---|---|---|
| d1 (API_RESULTS.md) | name 1 vowel away | 0.000 | 0/60 | | | |
| d2 | name 2 letters away | 0.275 | 15/60 | [0.147, 0.379] | 15 / 42 / 1 / 2 | 15/0, p = 6.1e-05 |
| d3 | name 3 letters away | 0.408 | 21/60 | [0.231, 0.484] | 21 / 32 / 4 / 3 | 21/0, p = 9.5e-07 |
| far | a different invented name | 0.950 | 55/60 | [0.816, 0.972] | 55 / 1 / 3 / 1 | 55/0, p = 5.6e-17 |

## Verdict (pre-registered rule, applied unchanged)

- **M2: label effect FALLS MONOTONICALLY with name distance in a second
  model** (0.000 <= 0.275 <= 0.408 <= 0.950; the read counts 0, 15, 21, 55
  are monotone too). Smallest distance with accuracy >= 0.70: a different
  name (not 3 letters, as in Qwen3.8-27B).

## Predictions

M2 monotone: correct. d2 <= 0.50: correct (0.275). far >= 0.70: correct
(0.950).

## Comparison with Qwen3.8-27B (AMBIGUITY_RESULTS.md)

| model | d1 | d2 | d3 | far |
|---|---|---|---|---|
| Qwen3.8-27B | 0.033 | 0.517 | 0.800 | 0.917 |
| Gemini 3.1 Flash-Lite | 0.000 | 0.275 | 0.408 | 0.950 |

The shape holds in both; the slope differs. Flash-Lite still follows the
trusted off-topic report on about half the items at 3 letters (32 of 60),
where Qwen3.8-27B mostly reads (12 follow). Not a pre-registered comparison.

## What this does to the paper (fixed in PREREG_AMBIGUITY2.md)

"M2 monotone: 5.3b and the abstract say the pull falls with name distance in
two models (Qwen3.8-27B, Gemini 3.1 Flash-Lite)."

## Limits

Two models, invented names, one prompt wording. d1 comes from an earlier run
(2026-12-01); Flash-Lite's run-to-run noise is not measured. The 15-call
probe (seed + 7, unscored) parsed cleanly; no change was made after it.
