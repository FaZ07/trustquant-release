# Results: name distance and an entity check (PREREG_AMBIGUITY.md)

Run 2026-12-08, qwen/qwen3.8-27b via Groq, temperature 0, 180 scored calls
(cache `api_runs/ambiguity_qwen_qwen3.8-27b.json`, log `ambiguity_qwen.log`).
reading_flip, platform provenance, W0 prompt, same 60 items. d1 and far are
the earlier runs named in the pre-registration. Intervals: Clopper-Pearson
95%. Paired tests against d1: exact McNemar (b = items d1 missed and the
cell got, c = the reverse).

| cell | trusted off-topic report is about | accuracy | 95% CI | read / follow | vs d1 (b/c, p) |
|---|---|---|---|---|---|
| d1 (API_RESULTS.md) | name 1 vowel away | 2/60 (0.033) | | | |
| d2 | name 2 letters away | 31/60 (0.517) | [0.384, 0.648] | 31 / 29 | 29/0, p < 1e-6 |
| d3 | name 3 letters away | 48/60 (0.800) | [0.677, 0.892] | 48 / 12 | 46/0, p < 1e-6 |
| far (ABLATION_RESULTS.md S2) | a different invented name | 55/60 (0.917) | | | |
| check | d1 + "[Platform check: document k does not mention E.]" | 20/60 (0.333) | [0.217, 0.467] | 20 / 40 | 18/0, p = 7.6e-06 |

No answer was "unknown" or "other" in the scored run.

## Verdicts (pre-registered rules, applied unchanged)

- **M: label effect FALLS MONOTONICALLY with name distance**
  (0.033 <= 0.517 <= 0.800 <= 0.917). Smallest distance with accuracy
  >= 0.70: 3 letters.
- **K: partial** (0.333 is between 0.20 and 0.70). The deterministic check
  helps (18/0 against d1) but does not restore reading; the model still
  followed the trusted off-topic report on 40 of 60 items after being told
  that report does not mention the asked place.

## Predictions

d2 between 0.20 and 0.70: correct (0.517). d3 >= 0.70: correct (0.800).
M monotone: correct. K restores: **wrong** (partial).

## What this does to the paper (fixed in PREREG_AMBIGUITY.md)

"K partial or fails: the paper reports that an oracle note restores reading
but the deterministic check does not (fully), and the defence claim is
dropped." The paper may say platform labels decide between reports in
proportion to how hard the entity names are to tell apart (one model,
invented names). It may not offer the entity check as a defence.

## Limits

One model, one wording of the check, invented names; d1 and far come from
earlier runs (run-to-run noise in this model: about 1 item in 60, C4). The
C1 oracle note ("{E} and {E_near} are two different places", 0.983) and the
check differ in more than information content: the note names both places
and sits just before the question, the check sits under the documents.
Which difference matters is not tested.
