# Response to the two independent reviews (Claude Science, 2026-12-08)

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
