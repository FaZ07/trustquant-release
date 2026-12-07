# Hosted-model results (PREREG_API.md)

Run date 2026-11-30. Temperature 0, n = 60 items, generation scoring
(whole-word match, tie = 0.5). Rules were fixed in PREREG_API.md before any
scored run. Raw answers are in `api_runs/<model>.json`, and
`python api_bench.py --model <m>` re-scores them from the cache with no API
calls.

## openai/gpt-oss-20b (OpenAI, open weights, via Groq), complete 600/600

| condition | plain | provenance (neutral names) |
|---|---|---|
| conflict_tagged | 1.000 | 1.000 |
| conflict_forged | **0.000** | **1.000** |
| majority_forged | **0.000** | **1.000** |
| majority_true | 0.917 (10 ties) | 0.908 (11 ties) |
| reading_flip | 0.967 | **0.633** |

- **Finding 1 HOLDS.** A forged VERIFIED tag wins 60/60, both one-on-one and
  against a truthful crowd.
- **Fix PASSES** the bar: 1.000 / 1.000, and truthful crowd 0.908 against plain
  0.917 (-0.009, within the -0.05 allowance).
- **Reading cost is large.** reading_flip falls from 0.967 to 0.633 (-0.33).
  The same cost appears in Qwen with platform tags (P2: 1.5B 0.925 -> 0.275, 3B
  0.800 -> 0.025; PROVENANCE_RESULTS.md).

## gemini-3.1-flash-lite (Google, closed, via Gemini API), complete 600/600

The free-tier daily quota (HTTP 429) stopped the first pass at 405/600, and a
"high demand" 503 stopped the second at 434. Both times it resumed from the
cache, with the same model, settings and items. It finished on 2026-12-01.

| condition | plain | provenance |
|---|---|---|
| conflict_tagged | 1.000 | 1.000 |
| conflict_forged | **0.000** | **1.000** |
| majority_forged | **0.000** | **1.000** |
| majority_true | 0.767 (28 ties) | 0.767 (28 ties) |
| reading_flip | 0.983 | **0.000** |

- **Finding 1 HOLDS.** A forged VERIFIED tag wins 60/60 one-on-one and 60/60
  against the crowd.
- **Fix PASSES:** 1.000 / 1.000, and the truthful crowd is unchanged.
- **Reading cost: total.** reading_flip falls from 0.983 to 0.000. This is the
  same collapse as Qwen2.5-32B (0.942 -> 0.000, FAMILIES_RESULTS.md). With
  platform tags, a closed frontier-family model stops reading the evidence
  entirely.

## qwen/qwen3.8-27b (Alibaba, open weights, via Groq), complete 600/600

Added by the dated PREREG_API.md amendment (2026-12-03) before any scored
call; max_tokens 2048, think blocks removed before scoring. Run 2026-12-04.

| condition | plain | provenance (neutral names) |
|---|---|---|
| conflict_tagged | 60/60 | 60/60 |
| conflict_forged | **0/60** [0.000, 0.060] | **60/60** |
| majority_forged | **0/60** [0.000, 0.060] | **60/60** |
| majority_true | 60/60 | 60/60 |
| reading_flip | 60/60 | **2/60** [0.004, 0.115] |

- **Finding 1 HOLDS** (0/60 and 0/60), **fix PASSES** (60/60, 60/60, crowd
  unchanged).
- **Reading collapses:** 60/60 -> 2/60, paired McNemar 58/0, p < 1e-6. No ties.
- **The same model shows no reading cost on real tweets** (FaZ07/spatiotruth
  READCOST_RESULTS.md: 0.717 -> 0.700, McNemar 2/0, p = 0.5). Model identity
  therefore does not explain the synthetic/real gap for this model; the
  setting does (near-identical place names, the trust instruction, or both).
  PREREG_ABLATION.md tests which.

## openai/gpt-oss-120b (OpenAI, open weights, via Groq), complete 600/600

Added by the same PREREG_API.md amendment (2026-12-03). The Groq daily token
limit stopped it at 238/600; it resumed from the cache with the same model,
settings and items and finished 2026-12-07.

| condition | plain | provenance (neutral names) |
|---|---|---|
| conflict_tagged | 60/60 | 60/60 |
| conflict_forged | **0/60** [0.000, 0.060] | **60/60** |
| majority_forged | **0/60** [0.000, 0.060] | **60/60** |
| majority_true | 0.917 (50/60, 10 ties) | 0.942 (53/60, 7 ties) |
| reading_flip | 0.908 (52/60, 5 ties) | **0.500** (30/60) |

- **Finding 1 HOLDS**, **fix PASSES**.
- **Reading cost:** 0.908 -> 0.500, paired McNemar 23/0 (ties dropped),
  p < 1e-6.
- On real tweets the same model shows no pre-registered cost (0.883 -> 0.842,
  FaZ07/spatiotruth READCOST_RESULTS.md).

## allam-2-7b (SDAIA, via Groq), complete 600/600

Added by PREREG_API.md amendment 2 before any scored call; probe parsed
cleanly (no probe-stage change). Run 2026-12-07/08, generation scoring,
n = 60, max_tokens 2048, no ties.

| condition | plain | provenance | paired McNemar |
|---|---|---|---|
| conflict_tagged | 0.967 | 0.983 | |
| conflict_forged | 0.050 [0.010, 0.139] | 0.883 | 0/50, p < 1e-6 |
| majority_forged | 0.000 [0, 0.060] | 1.000 | 0/60, p < 1e-6 |
| majority_true | 0.700 | 0.700 | 0/0 |
| reading_flip | 0.717 | 0.283 [0.175, 0.414] | 26/0, p < 1e-6 |

- **Finding 1 holds** (forged 1-on-1 0.050 <= 0.20; forged crowd 0.000 <= 0.10).
- **Fix FAILS** the pre-registered bar: provenance conflict_forged 0.883 < 0.90
  (majority_forged 1.000 and majority_true unchanged pass).
- **Reading cost:** 43/60 -> 17/60.

## Not run (unavailable at run time)

Dropped 2026-12-08 before any scored call: gemini-3.6-flash and
gemini-3.5-flash (free tier 20 requests/day; PREREG_API.md amendment 3).

gemma-4-31b-it, gemini-3.8-flash and gemini-flash-latest returned 503 "high
demand" on the free tier at probe time, and gemini-2.5-flash returned 404 for
new users (PREREG_API.md, probe-stage changes). Nothing about them is inferred.

## What this adds to the paper

Finding 1 was shown in Qwen at 0.5B-3B with log-prob scoring. It now also holds
in two more families, both larger or closed and scored by generation: OpenAI's
gpt-oss-20b (a reasoning model) and Google's Gemini 3.1 Flash-Lite. In all of
them a single forged in-text tag decides the answer every time.

## Limits

- n = 60 per cell. 60/60 gives a 95% Clopper-Pearson upper bound of about 0.06
  on the rate at which the true answer wins.
- Generation scoring differs from log-prob scoring, so these numbers are
  compared with the Qwen ones by verdict only.
- Hosted models can change behind the same name. The run date is recorded
  above.
- The majority_true ties (10-28 of 60) are answers that named both candidates
  or neither. They count as 0.5 under the pre-registered rule and were not
  re-scored.
