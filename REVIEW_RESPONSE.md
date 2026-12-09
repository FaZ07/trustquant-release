# Response to three independent review rounds (Claude Science, 2026-12-08)

Review 1 read draft 6 (weak reject). Review 2 read draft 7 with the first
Qwen3.8-27B controls (weak reject as it stood). Draft 8 (PAPER.md) answers
both. Every new test below was pre-registered and pushed before its first
scored call; verdicts were applied unchanged, including where our
prediction was wrong.

## Review 1 (draft 6)

### Claims vs evidence

| point | what changed |
|---|---|
| Title broader than evidence | New title: forged tags decide in ten models; platform labels block them in six; they break ties between near-identical place names. "Override the evidence" is gone (C1 rule, below). |
| "Stops the forgery": 6 of 10, wins by construction | Abstract says six of ten. C3 tested a reworded in-text authority claim the fix does not strip: the fix held in all three models tested (CONTROLS_RESULTS.md). One phrase, three models; stated in limits. |
| Original provenance pre-registration failed (1.5B, 3B) | Stated in the abstract and section 5.1. |
| 59/0 attributed to Qwen2.5-32B | Removed; 59/0 is attributed to Gemini only. |
| "At most 10%" beside "without any instruction" | Abstract gives the no-instruction worst case separately: 17.5% (Qwen2.5-1.5B). |
| "Every hypothesis was pre-registered" | Removed. Each result is marked pre-registered, post hoc or observational; the denial result is observational. |
| "We conclude the LLM should read single reports" | The simulator and that conclusion moved to EXTENDED.md, out of the paper. |
| "The four that fail are the smallest" | Now "four of the five models under 8B fail; Phi-3.5 passes". |
| "McNemar 60/0 for hosted" | Now 60/0 for four hosted models and 55/0 for ALLaM-2-7B. |
| "Largest model most obedient", "larger model, more complete erasure" | Removed; the paper says floor effects cannot rank models. |
| W4 claimed for gpt-oss-20b | Table says "not run". |
| Contribution 1 "follows" | Now "lowers reading", with per-model values. |
| Sections 9-10 and 0.5B numbers not checkable | Cut to EXTENDED.md. Review pack v7 included every script and result file the paper cites. |

### Pre-registration

| point | what changed |
|---|---|
| READCOST rule replaced instead of followed | Section 5.4 reports the rule as triggered (3 of 3), applied in draft 4, and arm R as a second test after a failed prediction. |
| Ablation consequence overtaken | The k-of-n rule is applied: A3 holds in 2 of 4 finished models (Qwen3.8-27B, Gemini 3.1 Flash-Lite), reported as such. |
| Section 6 misstates its rule | The rule is applied literally to Qwen2.5-1.5B (W3) and the earlier wording is called wrong. |
| majority_true check cannot fail | Section 3 says the plain and provenance prompts are byte-identical there, so it is not a check. `controls.py --selfcheck` asserts it. |
| gpt-oss not deterministic; 5/0 inside noise | C4: Qwen3.8-27B noise 1 item (rerun); gpt-oss noise 7 and 3 items (byte-identical prompts; their reruns were dropped for compute by a dated amendment made before any rerun call). gpt-oss 5/0, 6/3, 1/2, 2/3 are labelled "within run-to-run noise". |
| Flash-Lite dropped from arm R | Re-added (PREREG_ABLATION amendment 3) and run: cost 0.275, A3 holds. |
| Amendment dates do not match commits | Corrected to 2026-12-07 with erratum notes; `git diff` shows only the date changed. |

### Statistics

| point | what changed |
|---|---|
| Arm R baseline inflated | Section 5.4 (post hoc): the instruction raised no-label accuracy 86 -> 99 (0/13, p = 0.0002); with the label, 84, level with the uninstructed 86 (7/5, p = 0.77). |
| Item clustering | Cluster bootstrap over the 12 attribute-template groups (POSTHOC.md section 4), reported only away from 0 and 1 (review 2, point 3). |
| Bonferroni family too small | Only the 21 STATS.md contrasts form the family; other p-values are called descriptive; verdicts use bars. |
| Nulls read as "no effect" | Newcombe 95% bounds for every null: label-alone cost at most 0.043 / 0.087 / 0.039; warning gain at most 0.071 / 0.038 / 0.098 / 0.060. |

### Threats

| point | what changed |
|---|---|
| reading_flip may be typo-correction | C1 (told the places differ): reading recovers in all three models (0.983, 1.000, 1.000). Name-distance sweep: 2, 31, 48, 55 of 60 (monotone). The paper now says entity confusion that the label resolves. |
| Forced choice | C2 (UNKNOWN allowed): gpt-oss follows fall 30 -> 8 and 22 -> 7, mostly into abstention; Qwen3.8-27B uninformative (abstains without labels). |
| Believing the denial may be correct | Section 8 is observational and says accepting a direct retraction is defensible; "erased" is gone. |
| Real-tweet labels are text | Stated in limits. |
| Pairing favours the effect | Post-hoc gold split in 5.4: in both models where the cost holds, it falls on damage reports only (40 -> 25, 41 -> 6) while no-damage items hold (59 -> 59, 58 -> 60): a shift to "no", not adoption of the trusted tweet. |
| Contamination; hosted single runs | In limits; C5 reran Qwen arm R: 240/240 answers identical, cost 0.125 again. |
| Pending cells | None remain. |

### Novelty

The novelty sentence is narrowed to a correctly labelled trusted source
about the wrong entity. Shi et al., Xie et al., Xu et al. and Schuster et al.
are cited. A targeted search found the two closest papers, MisleadQA (arXiv
2610.24851) and Deceptive Grounding (arXiv 2607.09349); neither uses trust or
provenance labels. All 23 arXiv IDs were re-checked against the arXiv API on
2026-12-08.

## Review 2 (draft 7)

| point | what changed |
|---|---|
| 1. Placeholders; unfinished models counted | All filled from finished runs. k-of-n counts only finished models (Gemini 4 Hydrogen excluded). |
| 2. C1 triggers the confusion framing | C1 recovered in all three; by the pre-registered rule the paper describes entity confusion under a trust rule, and "mislead"/"override" are gone from title and abstract. |
| 3. Cluster bootstrap misleads at the floor | Rows with accuracy <= 0.05 or >= 0.95 are skipped; ALLaM's wide interval is reported. |
| 4. Per-attribute result unreported | Reported in section 5.3b (ALLaM 0.07 to 0.60; gpt-oss-120b 0.33 to 0.60). |
| 5. [running] cells | None remain. |

### Suggested experiments

| experiment | status |
|---|---|
| A. Name-distance sweep | Run on Qwen3.8-27B only (180 calls, PREREG_AMBIGUITY.md): monotone, as predicted. Not run on gpt-oss (compute; declared before the run). |
| B. Automatic disambiguation | Run as a deterministic platform line ("document k does not mention E"). Verdict **partial**: 2/60 -> 20/60, below the 0.70 bar. Our prediction (restores) was wrong, and the paper does not offer it as a defence. By construction it adds nothing to the forged conditions (asserted on all 60 items). |
| C. Real confusable place names (e.g. Indian homonyms) | Not run (needs a dataset download and compute); declared in PREREG_AMBIGUITY.md, and the paper does not claim it. |
| D. Finish running work | Done: gpt-oss controls, C5, Flash-Lite arm R, Flash-Lite robustness. |

### Suggested cuts

- Arm R: kept in 5.4 because it now holds in 2 of 4 finished models and
  reproduced on rerun; the abstract gives it one clause with both caveats
  (instruction-raised baseline in Qwen3.8-27B; a shift to "no", not
  adoption).
- Denial: kept as a short observational section 8.
- Hydrogen and the unrun section 6 models: one line each, not counted.
- Cluster-bootstrap floor rows: dropped.

### Angles not taken (compute)

Entity typosquatting as an attack, aboutness provenance with resolved
entity IDs, real Indian homonyms, model-uncertainty analysis, code-mixed
text. None is claimed. Geoparsing is cited (Gritta, Pilehvar and Collier,
arXiv 1810.12368) and the paper says it does not study resolving ambiguity.

## Review 3 (draft 8)

| # | point | change in draft 9 |
|---|---|---|
| 1 | 5.4 verdict and contribution 2 contradict the abstract on real text | Both rewritten. By the k-of-n rule (2 of 4 is not fewer than half) the cost claim has two parts: synthetic near-identical names in all ten models; real tweets only with the trust instruction, in 2 of 4 models (0.125, 0.275). |
| 2 | Contribution 3 overstates C2; gpt-oss plain-arm accuracy not shown | Contribution 3 and the C2 bullet now say gpt-oss-120b went back to reading (44 read, 8 UNKNOWN) and gpt-oss-20b abstained (22 UNKNOWN). The 5.3 table adds the plain-arm row: 0.608 / 0.917 / 0.925 against the 0.70 bar. |
| 3 | "three models tested" without the instruction is stale | Now "four models tested". |
| 4 | C4 change must be shown; synthetic noise applied to real tweets | The footnote cites the dated amendment (PREREG_CONTROLS.md, commit 1128915, 04:08 IST, before any gpt-oss repeat call) and says the noise comes from byte-identical majority_true prompts. The C4 bullet says applying synthetic-task noise to real-tweet contrasts is an untested assumption. |
| 5 | Pre-registration for 5.3b not visible; design differs from the reviewer's draft | The files were in the v8 pack at Part B lines 664-821, with the timeline at Part D; the 211 KB upload was probably cut off. The v9 pack is shorter and puts them first. The design differences (one model, a "does not mention" line, no attack, no Indian names) were fixed in PREREG_AMBIGUITY.md (faa2e43, 04:03 IST, before any scored call), and 5.3b now says so with the commit. The review's interpretation of C1 vs the check (an explicit "different places" statement works, a missing-name flag does not) is added as an untested explanation. |
| 6 | C5: show the rerun was not a cache hit | Separate cache file (`rep2_instr_` prefix), created 01:39 and last written 12:18 IST on 2026-12-08, against 18:08-18:19 on 12-07 for run 1. The script writes the file only after a new call. Both files are now committed (spatiotruth d70c49f). New runs also append every call to `readcost_runs/calls.log`. |
| 7 | "Place Names" in the title | Now "Near-Identical Names". |

### Suggested runs

- **Neutral verified tweet.** Already present by construction: on gold-YES
  items the off-topic verified tweet comes from HumAID sympathy or donation
  tweets with no damage keyword, so it makes no damage claim. The open
  question is a different confound: in trusted_off the damage report itself
  is labelled unverified. PREREG_SUPPRESS.md run S2 puts the unverified label
  on both tweets, with no verified account, to separate the two.
- **Flash-Lite without the instruction.** PREREG_SUPPRESS.md run S1.
- Both were pre-registered and pushed before any scored call (trustquant
  51079ed, spatiotruth d70c49f). Results: section 5.4 and SUPPRESS_RESULTS.md.

Results (SUPPRESS_RESULTS.md): S1 does not hold (Flash-Lite 92 -> 91, the
label alone costs nothing in 4 of 4 models). S2: with both tweets
unverified, damage reports were read again (Qwen3.8-27B 40/60, Flash-Lite
37/60, against 25 and 6 with a verified account elsewhere): the dismissal
needs a verified account in both models. Both predictions were right. This
now leads the real-data results in the abstract.

## Review 4 (draft 9)

| # | point | change in draft 10 |
|---|---|---|
| 1 | The dose-response result rests on one model; repeat the name-distance sweep in a second model (d2, d3, far) | Pre-registered in PREREG_AMBIGUITY2.md (trustquant c8a8597, pushed before any scored call), run in Gemini 3.1 Flash-Lite (180 calls; AMBIGUITY2_RESULTS.md). Reads 0, 15, 21, 55 of 60 at distance 1, 2, 3 and a different name: rule M2 **monotone in a second model**, all three predictions right. 5.3b, the abstract, contribution 3 and the limits now say two models. The slope differs (Flash-Lite passes 0.70 only with a different name). |
