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

## S1 Gemini 3.1 Flash-Lite, no instruction (complete, 240/240)

none 92/120, trusted_off 91/120, McNemar 6/5, cost 0.008 -> **does NOT
hold** (validity: none 0.767 >= 0.70). Prediction right. The label alone
now has no measurable real-text cost in 4 of 4 models. Instruction effect on
the no-label baseline: 92 -> 99 of 120 (McNemar 6/13, p = 0.17; damage half
33 -> 41).

## S2 Gemini 3.1 Flash-Lite (complete, 120/120)

Damage half: none 41, trusted_off 6, both_unverified 37 of 60. share =
(41 - 37) / (41 - 6) = 0.11 -> **the dismissal NEEDS a verified account
elsewhere**. Prediction right. All items 96/120; "NO" answers 82/120 (114/120
under trusted_off).

Paired, damage half: both_unverified vs trusted_off McNemar 31/0 (p =
9.3e-10; Qwen3.8-27B 15/0, p = 6.1e-5); both_unverified vs none 6/2 (p =
0.29; Qwen3.8-27B 2/2).

## Rule applied

"S2 needs a verified account in both models": the real-tweet finding is
stated as "under a trust rule, a verified account posting about another
place, with no damage claim, makes two of four models dismiss unverified
damage reports about the asked place", and leads the real-data results. S1
did not hold, so "no measurable cost of the label alone" now covers four
models.

Run notes: the Flash-Lite calls hit Gemini 503 ("high demand") and the
free-tier 15 requests/minute limit; the script was restarted with a 4.3 s
pause before each Gemini call (timing only; prompts, settings and parsing
unchanged; cached answers kept). Part of the run used a second key on a
free-tier project; same model id.

## Limits

Two models; one label wording; one instruction wording; S2 changes two
labels at once (see PREREG_SUPPRESS.md). Gemini run-to-run noise is not
measured.
