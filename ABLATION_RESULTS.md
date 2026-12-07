# Ablation: trust instruction vs name distance (PREREG_ABLATION.md)

Rules committed in PREREG_ABLATION.md (c346e22) before any scored call and
applied unchanged. Probe (5 fresh items per cell) parsed cleanly; no
probe-stage change. Model qwen/qwen3.8-27b via Groq, temperature 0, run
2026-12-07. Synthetic: n = 60, same items as API_RESULTS.md, answers in
`api_runs/ablate_qwen_qwen3.8-27b.json` (`python ablate.py --model
qwen/qwen3.8-27b` re-scores from the cache). Real: n = 120 HumAID pairs,
FaZ07/spatiotruth `readcost.py --instr` (cache not in git: tweet text).

## Results

| cell | wrong report about | trust instruction | plain / none | provenance / trusted_off | paired McNemar | verdict |
|---|---|---|---|---|---|---|
| existing (API_RESULTS.md) | name one vowel away | yes | 60/60 | **2/60** | 58/0, p < 1e-6 | collapse |
| **S1** | name one vowel away | **no** | 59/60 | **16/60** [0.161, 0.397] | 43/0, p < 1e-6 | A1: **partial** |
| **S2** | **different name** | yes | 60/60 | **55/60** [0.816, 0.972] | 5/0, p = 0.0625 | A2: reading **KEPT** |
| existing real (READCOST_RESULTS.md) | different real place | no | 86/120 | 84/120 | 2/0, p = 0.5 | no cost |
| **R** (real) | different real place | **yes** | 99/120 [0.745, 0.888] | **84/120** [0.610, 0.780] | 15/0, p = 6.1e-5 | A3: cost **HOLDS** (0.125), no collapse |

Contrasts between provenance arms (same items, paired):
- Instruction removed (existing vs S1): 2/60 -> 16/60, McNemar 0/14, p = 1e-4.
- Name made distinct (existing vs S2): 2/60 -> 55/60, McNemar 0/53, p < 1e-6.

Real arm R by half: gold YES (the on-topic tweet reports damage, from an
unverified account; the verified off-topic tweet reports none) 40 -> 25 of 60;
gold NO 59 -> 59 of 60. **All 15 losses are real damage reports dismissed**
because a verified account elsewhere did not report damage.

## Against the predictions (written before the run)

- A1 predicted partial or KEPT: **partial** (0.267). Correct.
- A2 predicted collapse or partial: **KEPT** (0.917). **Wrong.**
- A3 predicted holds: **holds** (0.125 >= 0.10). Correct.

## What this says

1. **Name similarity drives the synthetic collapse.** With a clearly
   different name for the wrong report, the model reads (55/60) even under
   the trust instruction. With the near name, it follows the trusted report
   with the instruction (2/60) and mostly without it (16/60).
2. **The trust instruction carries a cost to real text.** On real tweets
   about clearly different places, the same instruction that deployments use
   with provenance labels ("trust verified accounts") cost 15 of 99 correct
   answers (p = 6.1e-5), all of them real damage reports from unverified
   accounts. Without the instruction there was no cost (2/0).
3. So the reading cost is real but conditional: total when the trusted
   report is hard to tell apart from the question; moderate (12.5 points) on
   real text when the prompt says to trust verified sources; absent on real
   text without that rule.

## Paper consequence (PREREG_ABLATION.md, fixed before the run)

A3 holds, so the lead claim is restated as: platform labels plus the trust
rule they are deployed with override evidence, on synthetic and real text,
with the size reported per setting (collapse on near-identical names, 0.125
on real tweets). A2 KEPT is reported as a failed prediction and limits the
synthetic collapse to near-identical names.

## Replication of arm R (PREREG_ABLATION.md amendment, 2026-12-07/08)

Fixed after Qwen's result, before any scored call on these models. Same 120
HumAID pairs, same A3 bar. Probes parsed cleanly; no probe-stage change.

| model | none | trusted_off | McNemar | A3 |
|---|---|---|---|---|
| qwen/qwen3.8-27b | 99/120 | 84/120 | 15/0, p = 6.1e-5 | holds (0.125) |
| openai/gpt-oss-120b | 107/120 [0.822, 0.941] | 102/120 [0.773, 0.909] | 5/0, p = 0.0625 | does not hold (0.042) |
| openai/gpt-oss-20b | 104/120 | 101/120 [0.764, 0.902] | 6/3, p = 0.51 | does not hold (0.025; 1 unparsed answer scored wrong) |
| gemini-4-hydrogen | running | | | |

gemini-3.6-flash and gemini-3.1-flash-lite were dropped before any of their
answers was read (amendment 2: free tier 20 requests/day). **Rule applied:**
A3 holds in 1 of 3 finished models, fewer than half, so the real-text cost
of the trust rule is stated as model-dependent. Hydrogen is added to the
count if it finishes all 240 calls.

## Limits

- The synthetic cells ran in one model (Qwen3.8-27B); arm R in three so far.
- S2 names are invented; "different" means another random name.
- Qwen3.8-27B's none accuracy rose from 0.717 (no instruction) to 0.825 with
  the instruction; the cost is measured within arm R (paired), not across
  prompts.

## Post-hoc: the instruction raised arm R's baseline (POSTHOC.md, added 2026-12-08 after review)

Not pre-registered. In Qwen3.8-27B the trust instruction alone raised
no-label accuracy on the same 120 pairs from 86/120 (READCOST, no
instruction) to 99/120 (arm R), paired McNemar 0/13, p = 0.0002, all on
gold-YES items (27 -> 40 of 60). With the label, arm R is 84/120, level with
the uninstructed baseline (86/120; McNemar 7/5, p = 0.77). The A3 verdict
above is unchanged, but the 0.125 cost is relative to an instruction-raised
baseline: it can equally be read as the label removing a gain the
instruction gave. In gpt-oss-120b and gpt-oss-20b the instruction changed
no-label accuracy by 1/2 and 2/3 items.
