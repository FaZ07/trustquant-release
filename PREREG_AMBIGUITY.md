# Pre-registration: name distance and an entity check (2026-12-08, before any scored call)

## Why

Control C1 (PREREG_CONTROLS.md) in Qwen3.8-27B: told that the two place names
are different places, the model reads 0.983 under platform labels, against
0.033 without the note. With a clearly different name (S2) it reads 0.917.
So the label seems to decide when the model cannot tell the two entities
apart. Two questions follow. (1) How does the label's effect change with
name distance? (2) Does a deterministic platform-side entity check, which
needs no oracle, give the same recovery?

Prior work (checked 2026-12-08): MisleadQA (arXiv 2610.24851) shows true but
out-of-scope context misleads models and that adding the gold context nearly
removes the effect; it has no source labels. Deceptive Grounding (arXiv
2607.09349) names entity-attribution failure in clinical RAG and proposes
checking that cited evidence applies to the queried entity; it has no
credibility or provenance labels. The check below is a minimal version of
theirs; what is new here is testing it under platform trust labels.

## Design (one model: qwen/qwen3.8-27b via Groq, temperature 0)

Same 60 items, seed, neutral provenance names, W0 prompt, `ask()` and scoring
as `api_bench.py`; reading_flip under platform provenance only. Code:
`ambiguity.py`.

| cell | trusted off-topic report is about | extra line |
|---|---|---|
| d1 (existing, API_RESULTS.md) | name 1 vowel away | none |
| **d2** | name 2 letters away | none |
| **d3** | name 3 letters away | none |
| far (existing, ABLATION_RESULTS.md S2) | a different invented name | none |
| **check** | name 1 vowel away (as d1) | for each document that does not contain the asked name as a whole word: "[Platform check: document k does not mention E.]" |

d2 and d3 names are made by deterministic substitutions at distinct
positions (vowel for vowel, consonant for consonant), checked to be exactly
that Levenshtein distance and unused elsewhere. Calls: 180.

**Forgery protection under the check is not a test here.** In
conflict_tagged, conflict_forged, majority_forged and majority_true every
document names the asked entity, so the check adds nothing and the prompts
are byte-identical to the existing provenance prompts (`ambiguity.py
--selfcheck` asserts this on all 60 items). The existing provenance results
for those conditions apply unchanged.

The plain arm is not re-run: at distance 1 it is already 60/60, and a larger
distance makes the off-topic report easier to set aside.

## Rules (fixed now)

- **M (dose-response).** Provenance accuracy at d1 <= d2 <= d3 <= far:
  "label effect FALLS MONOTONICALLY with name distance". Otherwise
  "not monotone", with the values reported. The smallest distance with
  accuracy >= 0.70 is reported.
- **K (entity check).** Provenance accuracy with the check >= 0.70: "the
  entity check RESTORES reading"; <= 0.20: "the check does NOT restore
  reading"; between: "partial".

## Predictions (written before the run)

- d2 between 0.20 and 0.70; d3 >= 0.70; M monotone.
- K restores (C1's oracle note gave 0.983; the check gives less information,
  so a lower value is possible).

## What each outcome does to the paper (fixed now)

- **M monotone and K restores:** the paper's second finding is stated as
  "platform trust labels decide between reports when the entities are hard to
  tell apart; a platform-side entity check removes the effect without
  touching forgery protection (on these items)".
- **K partial or fails:** the paper reports that an oracle note restores
  reading but the deterministic check does not (fully), and the defence
  claim is dropped.
- **M not monotone:** the dose-response claim is dropped; values reported.

## Probe (before any scored call)

5 fresh items (seed + 7) through d2, d3 and check, to see that answers parse.
Not scored. Any change after the probe is declared below.

## Limits (known now)

- One model, one wording of the check, invented names (some d3 names are
  hard to pronounce, e.g. "Tmolvhu").
- On these items exact string match finds the off-topic document perfectly.
  Real names are harder: transliteration variants ("Trivandrum" /
  "Thiruvananthapuram") would be flagged as different, and true homonyms
  (two villages both named Rampur) would pass. Real place names need entity
  resolution (geoparsing), which this test does not cover.
- d1 and far come from earlier runs on the same items; run-to-run noise in
  this model was about 1 item in 60 (PREREG_CONTROLS C4).

## Not run, for compute (declared now)

Other models for the sweep, real Indian homonym pairs, and the open-model
uncertainty analysis are not run. The paper will not claim them.

## Probe note (2026-12-08, before the scored run)

15 probe answers (5 items x d2, d3, check) all parsed; one d3 answer named a
third document's value and is classed "other" as designed. Probe answers are
not scored. Nothing in the design, rules or code was changed after the probe.
