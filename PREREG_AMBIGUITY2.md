# Pre-registration: the name-distance sweep in a second model (2026-12-09, before any scored call)

## Why

Round-4 review (2026-12-09): the dose-response result (5.3b: 2, 31, 48, 55 of
60 at distance 1, 2, 3 and a different name) rests on one model,
Qwen3.8-27B. This repeats it in a second model.

Model: **gemini-3.1-flash-lite** (Gemini API, temperature 0, 64 output
tokens as in API_RESULTS.md). It is chosen because its distance-1 reading
under platform labels is already known and collapsed (0/60, plain 59/60;
API_RESULTS.md), like Qwen3.8-27B, so the sweep has the full range to show
a curve. gpt-oss-120b was the alternative; at distance 1 it already reads
30/60, which leaves less room.

## Design (identical to PREREG_AMBIGUITY.md except the model)

Same 60 items, seed, neutral provenance names, W0 prompt (with the trust
instruction), `ask()` and scoring as `api_bench.py`; reading_flip under
platform provenance. Code: `ambiguity.py --cells d2,d3,far`.

| cell | trusted off-topic report is about | source |
|---|---|---|
| d1 | name 1 vowel away | existing (API_RESULTS.md): 0/60 |
| **d2** | name 2 letters away | new, same names as the Qwen run |
| **d3** | name 3 letters away | new, same names as the Qwen run |
| **far** | a different invented name (E_far) | new; byte-identical to ablate.py S2 (asserted by `--selfcheck`) |

Calls: 180, plus a 15-call probe. The entity check is not re-run (it was
"partial" in Qwen3.8-27B and is not offered as a defence).

## Rule (fixed now; the same rule M as PREREG_AMBIGUITY.md)

- **M2.** Flash-Lite provenance accuracy d1 <= d2 <= d3 <= far: "label
  effect FALLS MONOTONICALLY with name distance in a second model".
  Otherwise "not monotone in Flash-Lite", with the values. The smallest
  distance with accuracy >= 0.70 is reported.

## What each outcome does to the paper (fixed now)

- **M2 monotone:** 5.3b and the abstract say the pull falls with name
  distance in two models (Qwen3.8-27B, Gemini 3.1 Flash-Lite).
- **M2 not monotone:** the dose-response claim stays limited to
  Qwen3.8-27B, and the Flash-Lite values are reported beside it.

## Predictions (written before the run)

- M2 monotone. d2 <= 0.50 (Flash-Lite collapsed harder than Qwen at d1
  in other cells); far >= 0.70.

## Probe (before any scored call)

5 fresh items (seed + 7) through d2, d3 and far, to check that answers
parse. Not scored. Any change after the probe is declared below.

## Limits (known now)

- Two models, invented names, one prompt wording.
- d1 comes from an earlier run of the same items (2026-12-01); Gemini's
  run-to-run noise is not measured.
- Calls are paced at <= 14 per minute for the free tier (timing only). If
  the daily quota runs out, the run resumes after the reset from its cache.
