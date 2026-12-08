# Results: does a verified account elsewhere suppress real damage reports? (PREREG_SUPPRESS.md)

Rules and predictions: PREREG_SUPPRESS.md (trustquant 51079ed; code spatiotruth
d70c49f), both pushed before any scored call. Verdicts from `suppress.py`
(spatiotruth), which reads the committed caches. Every call is in
`readcost_runs/calls.log`.

## S2 Qwen3.8-27B (complete, 120/120 calls)

Damage half (60 gold-YES items), trust instruction on:

| arm | correct of 60 |
|---|---|
| none (no labels; arm R) | 40 |
| trusted_off (off-topic tweet verified, damage report unverified; arm R) | 25 |
| **both_unverified (both tweets unverified, no verified account)** | **40** |

share = (40 - 40) / (40 - 25) = 0.00 -> **the dismissal NEEDS a verified
account elsewhere**. All 120 items: 99/120 (arm R none: 99/120). "NO"
answers: 79/120. Prediction (needs a verified account): right.

## S1 and S2 Gemini 3.1 Flash-Lite (not finished)

Probes parsed (15 calls). The scored runs are slowed by Gemini 503 ("high
demand") and free-tier quota errors and had not finished when draft 9 was
written. By the k-of-n rule they are not counted and no claim is made from
them.

## What this changes in the paper (rule applied)

The pre-registered "both models" outcome is not reached, since Flash-Lite
has not finished. Per model: in Qwen3.8-27B the real-tweet trust-rule loss
needs a verified account posting about another place; that verified tweet
makes no damage claim (by construction, a sympathy or donation tweet). The
unverified label alone costs nothing.

## Limits

One model so far; one label wording; S2 changes two labels at once (see
PREREG_SUPPRESS.md).
