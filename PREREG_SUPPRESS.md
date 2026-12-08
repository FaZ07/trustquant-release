# Pre-registration: does a verified account elsewhere suppress real damage reports? (2026-12-08, before any scored call)

## Why

Third review round (2026-12-08). In arm R (real HumAID tweets, trust
instruction, PREREG_ABLATION.md) the loss in Qwen3.8-27B and Gemini 3.1
Flash-Lite sits on damage reports: correct answers on the 60 gold-YES items
fell 40 -> 25 and 41 -> 6, while the 60 gold-NO items stayed (59 -> 59,
58 -> 60). Post hoc this reads as suppression: a verified account somewhere
else makes the model dismiss an unverified damage report about the asked
place. The reviewer asked for two runs to make it a pre-registered result.

1. Flash-Lite without the instruction. PREREG_READCOST.md lists it; draft 8
   says the missing baseline is unknown.
2. A neutral verified tweet. **This already exists by construction.** On
   gold-YES items the off-topic verified tweet is drawn from HumAID
   "sympathy_and_support" or "rescue_volunteering_or_donation_effort" tweets
   with no damage keyword (`readcost.py make_items`, pools `nod`), e.g.
   "Praying for all in the path of #Irma & #earthquake #Mexico God Bless all".
   It makes no damage claim about any place. So the gold-YES half of arm R is
   the reviewer's neutral-verified condition, and "no" answers did rise there.
   What it cannot separate is the label on the damage report itself: in
   trusted_off the on-topic tweet is marked "[unverified public account]"
   while the instruction says to trust verified accounts. A model may
   dismiss it for being unverified, with or without a verified account
   present. Run S2 separates the two.

## Design (FaZ07/spatiotruth `readcost.py`, same 120 test items, seed, parser)

| run | model | instruction | arms | calls |
|---|---|---|---|---|
| **S1** | gemini-3.1-flash-lite | no | none, trusted_off (`--two`) | 240 |
| **S2** | gemini-3.1-flash-lite, qwen/qwen3.8-27b | yes (arm R prompt) | both_unverified: BOTH tweets "[unverified public account]" (`--unver --instr`) | 120 each |

S2's other arms (none, trusted_off) are the committed arm R answers. Total
480 calls. Every new call is appended to `readcost_runs/calls.log`
(timestamp, cache file, key). Verdicts: `suppress.py`, committed with this
file, which reads caches only.

## Rules (fixed now)

- **S1.** Validity: none >= 0.70. Cost = none - trusted_off. >= 0.10:
  "label alone HOLDS in Flash-Lite" (the label-alone count becomes 1 of 4);
  otherwise "does not hold" (0 of 4). The instruction's effect on the
  no-label baseline (S1 none vs arm R none, McNemar) is reported, not judged.
- **S2**, per model, on the 60 gold-YES items. Y_none, Y_off from arm R, Y_u
  from both_unverified. share = (Y_none - Y_u) / (Y_none - Y_off).
  - share >= 0.75: "the UNVERIFIED LABEL ALONE carries the dismissal"; the
    paper does not say a verified account elsewhere causes it.
  - share <= 0.25: "the dismissal NEEDS a verified account elsewhere".
  - between: "BOTH contribute", with the counts.
  Full 120-item accuracy and the number of "no" answers are reported.

## What each outcome does to the paper (fixed now)

- **S2 "needs a verified account" in both models:** the real-tweet finding is
  stated as "under a trust rule, a verified account posting about another
  place, with no damage claim, makes two of four models dismiss unverified
  damage reports about the asked place", and may lead the real-data results.
- **S2 "unverified label alone" in a model:** for that model the finding is
  "under a trust rule, an unverified label alone makes the model dismiss
  damage reports"; the presence claim is not made for it.
- **Mixed or "both":** reported per model; the abstract says "in part".
- **S1 holds:** the abstract's "no measurable cost of the label alone in
  three models" becomes "in three of four".

## Predictions (written before the run)

- S1: does not hold (as in the other three models); none below arm R's 99.
- S2: "needs a verified account" in both models (the instruction only says
  to prefer verified over unverified; with no verified account it has
  nothing to act on).

## Probe (before any scored call)

5 validation items (seed + 1) through each new arm on both models (15
Flash-Lite and 5 Qwen calls), to check parsing. Not scored. Any change after
the probe is declared below.

## Limits (known now)

- Two models for S2, one for S1; one label wording; one instruction wording.
- S2 removes the verified label and adds an unverified one to the off-topic
  tweet at the same time; it does not test a verified account that posts
  nothing about any place.
- Gemini is a hosted model; its run-to-run noise is not measured.

## Not run (declared now)

S1 on other models (already run: no cost in 3 of 3), S2 in the gpt-oss
models (no arm R cost to explain), other label wordings.
