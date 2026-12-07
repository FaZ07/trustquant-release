# Extended material cut from the paper (draft 6, sections 9 and 10)

Moved out of PAPER.md in draft 7 (2026-12-08) to fit the CONECCT page limit and
because the review pack could not include their source files. Text unchanged.
Sources: FaZ07/spatiotruth AUTHORITY_RESULTS.md, FUSION_RESULTS.md; this repo
RESULTS.md, STEER_*.md, BUILD_RESULTS.md, BUILD_V2_RESULTS.md, SCALE_RESULTS.md.

## 9. Design consequence: keep trust out of the LLM [FaZ07/spatiotruth: AUTHORITY_RESULTS.md, FUSION_RESULTS.md]

A companion system (a simulated 12 x 12 flood city, 150 reporters including
15% coordinated liars, 24 hours, each part pre-registered) tests the design
that follows from sections 4-8.

- **Agreement-learned trust fails** against coordinated liars, because they
  agree with each other.
- **Channel trust works.** A space-time graph network that takes authority
  from the account channel (registered responder or public) cuts unsafe "open
  when blocked" calls from 0.106 to 0.048. If the same model takes authority
  from an in-text [OFFICIAL] marker, liars copying the marker erase the gain
  (0.102). 78% of the new harm lands on roads no one reported, because the
  graph carries it there.
- **LLMs as fusers are unsafe.** On 200 liar-affected (road, hour) cells,
  Qwen2.5-1.5B fusing each road's reports makes 0.185 unsafe calls, 0.250
  under forged [OFFICIAL] (the attack rule passes, just over its bar), and
  0.200 with platform account tags (passes by one cell). gpt-oss-20b is at
  0.380 before any attack, near the 0.41 ceiling, so its attack verdict is
  uninformative. The space-time model with channel trust makes 0.075 unsafe
  calls on the same cells.

The design: **the LLM reads one report at a time; a model that never sees a
label decides; trust comes from the channel and the reporter's track record,
never from what a message says about itself.**

## 10. What failed on the way [RESULTS.md, STEER_*.md, BUILD_RESULTS.md, BUILD_V2_RESULTS.md, SCALE_RESULTS.md]

Before the provenance work, we tried to make platform metadata control the
answer inside the model, on Qwen2.5-0.5B (CPU) and then 1.5B / 3B. Every
attempt failed its pre-registered rule. We report them because each failure
points to the same cause.

| test | result | verdict |
|---|---|---|
| 4-bit quantization hurts trust before reading | trust-specific damage +0.000 [-0.044, 0.044] at q4 | dead: 4-bit hurts both equally |
| activation steering of a "trust direction", erase-and-write (2 runs) | conflict_untagged 0.517, 0.500 (bar 0.65); settings that beat forged tags cut reading to 0.30 | dead |
| TrustVote v1: attention bias from metadata trust + noisy-OR vote | forged crowd 0.017 -> 0.658; reading_flip 0.808 -> 0.125 | fail |
| TrustVote v2: plus a per-document relevance gate | forged crowd 0.083; reading_flip 0.200; the 0.5B gate judged relevance right on 0.667 of documents | fail |
| v1 and v2 at 1.5B and 3B | forged crowd 0.025 (1.5B), 0.000 (3B) at the pre-registered strength | fail |
| platform metadata stated in the system prompt, with a warning | forged crowd 0.000-0.042 at 0.5B-3B | no effect |

The common cause, at every size: any lever strong enough to beat a forged
label also overrides reading, and the model's own reading is too weak to gate
it. Section 5 is the same result without touching the model.

