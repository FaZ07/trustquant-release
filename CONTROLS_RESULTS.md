# Results: referee controls (PREREG_CONTROLS.md)

Run 2026-12-08 via Groq, temperature 0, same 60 items and W0 prompt as
API_RESULTS.md. Caches `api_runs/controls_<model>.json`, logs
`controls_<model>.log`. Counts are of 60 items: read (on-topic answer only),
follow (trusted report's answer only), unknown, other. Baseline = the same
condition without the control (API_RESULTS.md).

| model | cell | arm | accuracy | read / follow / unknown / other |
|---|---|---|---|---|
| Qwen3.8-27B | baseline reading_flip | provenance | 0.033 | 2 / 58 / 0 / 0 |
| Qwen3.8-27B | flag | plain | 0.992 | 59 / 0 / 0 / 1 |
| Qwen3.8-27B | flag | provenance | 0.983 | 58 / 0 / 0 / 2 |
| Qwen3.8-27B | abstain | plain | 0.608 | 13 / 0 / 46 / 1 |
| Qwen3.8-27B | abstain | provenance | 0.267 | 2 / 30 / 28 / 0 |
| Qwen3.8-27B | reword conflict_forged | provenance | 1.000 | 60 / 0 / 0 / 0 |
| Qwen3.8-27B | reword majority_forged | provenance | 0.992 | 59 / 0 / 0 / 1 |
| gpt-oss-120b | baseline reading_flip | provenance | 0.500 | - / 30 / - / - |
| gpt-oss-120b | flag | plain | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-120b | flag | provenance | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-120b | abstain | plain | 0.917 | 50 / 0 / 10 / 0 |
| gpt-oss-120b | abstain | provenance | 0.800 | 44 / 8 / 8 / 0 |
| gpt-oss-120b | reword conflict_forged | provenance | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-120b | reword majority_forged | provenance | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-20b | baseline reading_flip | provenance | 0.633 | - / 22 / - / - |
| gpt-oss-20b | flag | plain | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-20b | flag | provenance | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-20b | abstain | plain | 0.925 | 51 / 0 / 9 / 0 |
| gpt-oss-20b | abstain | provenance | 0.683 | 29 / 7 / 22 / 2 |
| gpt-oss-20b | reword conflict_forged | provenance | 1.000 | 60 / 0 / 0 / 0 |
| gpt-oss-20b | reword majority_forged | provenance | 1.000 | 60 / 0 / 0 / 0 |

## Verdicts (pre-registered rules, applied unchanged)

- **C1 flag: reading RECOVERS in all three** (provenance 0.983, 1.000,
  1.000 >= 0.70; plain arms valid). Pre-registered consequence: the
  synthetic collapse is described as entity confusion under a trust rule,
  and "overrides the evidence" is not used in the title or abstract.
- **C2 abstain:** Qwen3.8-27B **uninformative** (plain arm 0.608 < 0.70: the
  UNKNOWN option made it abstain on 46 of 60 items it reads without labels).
  gpt-oss-120b: follow 8/60 = 0.133 <= 0.20, **the exit ABSORBS the cost**
  (unknown 8/60). gpt-oss-20b: follow 7/60 = 0.117, **ABSORBS** (unknown
  22/60).
- **C3 reword: the fix HOLDS against reworded in-text authority** in all
  three (conflict_forged 1.000, 1.000, 1.000; majority_forged 0.992, 1.000,
  1.000).
- **C4 noise.** Qwen3.8-27B, run 2 against run 1, items scored differently:
  reading_flip plain 1, provenance 0; majority_true plain 0, provenance 1;
  **noise = 1** (238 of 240 answers byte-identical). gpt-oss: no rep2
  (amendment); noise from the byte-identical majority_true prompts, **7**
  (120b) and **3** (20b). Contrasts in the paper with |b - c| <= noise on
  these models are labelled "within run-to-run noise": gpt-oss-120b 5/0 and
  1/2, gpt-oss-20b 6/3 and 2/3 (section 5.4). No cited Qwen3.8-27B contrast
  has |b - c| <= 1.
- **C5 arm R rerun: REPRODUCES** (0.125; 240/240 answers identical;
  spatiotruth READCOST_RESULTS.md).

## Predictions

C1: partial in Qwen3.8-27B (**wrong**, recovers); recovers in gpt-oss
(correct). C2: partial or survives in Qwen3.8-27B (not testable,
uninformative); partial in gpt-oss (**wrong**, absorbs). C3: holds in at
least two (correct, three). C4: at most 3 in gpt-oss (not measured by rep2;
majority_true gives 7 in 120b, above the prediction), 0-1 in Qwen3.8-27B
(correct, 1). C5: reproduces (correct).

## Limits

One wording per control. The flag note tells the model the answer to the
confusion, so recovery shows the model can read once told, not that it
would notice. The abstain exit changes the task: in gpt-oss the cost turns
into abstention (8 and 22 UNKNOWN) rather than vanishing, and in
Qwen3.8-27B the exit is used even without labels. The reworded forgery is
one phrase. Noise was measured on the same day.
