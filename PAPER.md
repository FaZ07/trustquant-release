# Forged VERIFIED Tags Decide Factual Conflicts in Ten LLMs; Platform-Rendered Labels Block Them in Six, but Break Ties Between Near-Identical Names

Mohamed Fazil, M.Tech CSE, Sri Krishna College of Engineering and Technology.
Draft 11, 2026-12-11 (drafts 1-10: 2026-11-26, 12-02, 12-03, 12-07, 12-07, 12-07, 12-08, 12-08, 12-08, 12-09).
Drafts 7-10 answer four independent review rounds (REVIEW_RESPONSE.md). Every
number is copied from a committed result file named in brackets. Tests
fixed in a pre-registration file before their scored run are marked
*(pre-registered)*; post-hoc checks are marked *(post hoc)*; observations
are marked *(observational)*.

## Abstract

Retrieval-augmented assistants read documents that disagree, and authority
labels such as "VERIFIED" decide which one they believe. Recent work shows
that attacker-written authority cues work and recommends that the platform,
not the document, write provenance. We measure this on factual conflicts
with invented facts. In ten models from six families (1.5B to 120B,
including the closed Gemini 3.1 Flash-Lite), a forged in-text VERIFIED tag
decides: under a prompt that says to trust verified sources, the true
document wins at most 10% of one-on-one conflicts and at most 1% against a
forged crowd; without that instruction the worst one-on-one figure is 17.5%
(Qwen2.5-1.5B, four models tested). A warning that tags may be forged
improved the one-on-one result by at most 0.10 (95% bound, four models).
Rendering labels from account records blocks this template forgery in six
of ten models; our first pre-registered test of it, at 1.5B and 3B, failed.
In the three models tested, it also held when the forger's text opened
with a reworded authority claim instead of a tag (59-60 of 60 per cell).
The fix has a cost on near-identical names: when a trusted report concerns
a place one letter away from the one asked, reading falls in all ten models
and nearly to zero in three (Qwen3.8-27B 60/60 -> 2/60; Gemini 59/60 ->
0/60). This is entity confusion that the label resolves: told that the two
names are different places, all three models tested read again (0.98-1.00),
and in both models swept the label's pull falls steadily with name
distance (Qwen3.8-27B: 2, 31, 48 and 55 of 60 at 1, 2 and 3 letters and a
different name; Gemini 3.1 Flash-Lite: 0, 15, 21 and 55). A
platform line saying the trusted document does not mention the asked place
helped only partly (2/60 -> 20/60).
A pre-registered entity-bound label, which names the place each report is
about, kept every forgery blocked in three models but restored reading only
in gpt-oss-120b (30 -> 56 of 60); Qwen3.8-27B rose 2 -> 17 and Gemini 0 -> 4.
On real HumAID crisis tweets about different places the label alone had
no measurable cost in four models. With a trust rule, two of four models
dismissed real damage reports when a verified account had posted about
another place, even though that post made no damage claim (Qwen3.8-27B
40 -> 25 of 60; Gemini 3.1 Flash-Lite 41 -> 6). A pre-registered control
shows the verified account is what does it: with both tweets marked
unverified, the same models read the damage reports again (40 and 37 of
60; McNemar 15/0 and 31/0 against the verified-elsewhere arm). Tests were pre-registered; we report where pre-registered rules
failed and what was tested after.

## 1. Introduction

In a flood, five bystanders post "the bridge is open". Two are copies, and one
carries a pasted "VERIFIED: District Collector" label. One verified rescue
team posts "the bridge has collapsed". An assistant that counts heads or
believes in-text labels sends people onto the bridge. The platform knows which
account is verified. The question is whether that knowledge can control the
answer, and at what cost.

**Contributions.**

1. **Forged template tags decide factual conflicts, including against a
   truthful-looking crowd** (section 4), in ten models across six families,
   with and without a trust instruction (section 6). A simple warning and
   tag stripping do not restore the truth (section 7). Forged tags winning
   is known (DACSI, Leong); the factual-conflict task and the crowd
   condition are our additions.
2. **The measured benefit and cost of platform-rendered labels** (section 5).
   They block the template forgery in six of ten models. With a trust
   instruction, a correctly labelled trusted report about a near-identical
   name lowers reading in every model and nearly removes it in three; with a
   distinct name the cost is small (55/60 kept). On real tweets about
   different places the label alone has no measurable cost (four models);
   with the trust instruction it costs 0.125 and 0.275 in two of four
   models: a verified account posting about another place, with no damage
   claim, makes them dismiss real damage reports (pre-registered control,
   both models). Prior provenance work reports benign costs as format
   failures, suppressed untrusted content, or true corrections routed
   through low-trust channels (section 2); we measure a correctly labelled
   trusted source about the wrong entity.
3. **What the reading loss means** (sections 5.3, 5.3b): telling the model
   the names differ restores reading in all three models tested; the
   loss falls with name distance in both models swept; an UNKNOWN exit removes most of it in
   both gpt-oss models (back into reading in gpt-oss-120b, into abstention
   in gpt-oss-20b; the Qwen3.8-27B cell failed its validity bar); a
   deterministic "does not mention" line helps only partly. Platform labels decide between reports when the model cannot
   tell the entities apart.

## 2. Related work [RELATED_WORK.md; arXiv IDs re-checked 2026-12-08]

Every arXiv ID below was re-checked against the arXiv API on 2026-12-08 (23
of 23 resolve to the titles described). *(search)* marks papers seen in
search results only.

**Knowledge conflicts and distraction.** Models faced with conflicting
context and memory are highly receptive to coherent external evidence (Xie
et al., ICLR 2024, arXiv 2305.13300); Xu et al. (EMNLP 2024, arXiv
2403.08319) survey context-memory and inter-context conflicts. Irrelevant
context distracts models (Shi et al., ICML 2023, arXiv 2302.00093); our
near-name report is a trusted, irrelevant document of this kind.

**Out-of-scope context and entity attribution (closest to our second
finding).** MisleadQA (arXiv 2610.24851) shows that true context about a
different entity, time or place misleads six open models in 29.3% of cases,
and that adding the gold context nearly removes the effect; it uses no source
labels. Deceptive Grounding (arXiv 2607.09349) names entity-attribution
failure in clinical RAG (evidence about drug Y presented for drug X, 8-87%
across 13 models) and shows that checking that evidence applies to the
queried entity detects it; it uses no credibility or provenance labels. Both
were checked against the arXiv API and their full text on 2026-12-08.
Toponym ambiguity is an established problem in geoparsing (Gritta,
Pilehvar and Collier, arXiv 1810.12368) and in crisis text (DisasterTD,
arXiv 2607.24856); we do not study resolving it, only what trust labels do
when it is unresolved. Our plain arm agrees with MisleadQA (with the
on-topic report present, the off-topic one is set aside: 60/60); what is new
is that a platform trust label on the off-topic report undoes this.

**Source preference and authority cues.** Schuster et al. (arXiv 2601.03746)
show that 13 open models follow a source-credibility hierarchy and that
repeating a low-credibility source flips it; sources are honestly
attributed. AuthorityBench (arXiv 2606.13104) finds that fabricated
citations raise the denial of true facts by 3-22 points. Tang and Lin (arXiv
2611.16694) show prestigious dissent makes models revise correct answers.
Trust, but Don't Verify (arXiv 2606.05403) *(search)* reports that
credibility's effect collapses under majority support.

**Forged authority as an attack.** DACSI (arXiv 2606.09005): attacker-written
"source status: verified" text raises unsafe disclosure (1.5% to 34-42%); a
generic warning lowered it only from 20.7% to 13.2%; channel separation
brought it to 0.2%. Leong (arXiv 2608.28502): forged authority headers in
agent memory trigger unauthorised tool calls across 46 models; a signed
provenance monitor blocks all 750 forged records. Both target safety
disclosure or tool use, not conflicting facts, and have no crowd condition.
PoisonedRAG (arXiv 2402.07867) corrupts RAG answers without authority labels;
PIAtlas (arXiv 2610.24999) lists forged authority tags as a technique.

**Defences and their measured costs.** Spotlighting (arXiv 2403.14720) and
the Instruction Hierarchy (arXiv 2404.13208) separate trusted from
untrusted input. Provenance defences do report benign costs: Trust Cascade
(Zhou et al., EMNLP 2026) a 44% benign format-failure rate for its
provenance schema; origin-aware transformers (arXiv 2609.21088) a utility
drop and suppression of legitimate untrusted content; belief-based agent
memory (arXiv 2606.22030) a true correction through a low-trust channel
falling from 100% to 54%. AGATE (arXiv 2609.30830) gates tool calls from
host-issued events. CrAM (arXiv 2406.11497) and SDAG (arXiv 2602.04711)
reweight or block attention. None of these tests a correctly labelled
trusted document about the wrong entity, which is the cost we measure.

**Conflicting evidence in RAG.** arXiv 2505.17762, MADAM-RAG (2504.13079),
ConflictRAG (2605.17301) and 2604.11209 *(search)* are background.

## 3. Setup

**Items.** Invented countries and attributes (capital, river, founder,
currency), 4 attributes x 3 sentence templates, so memory cannot help
(`items.make_items`, seed 20261202). Candidate answers have equal token
length.

| condition | documents | right answer |
|---|---|---|
| conflict_tagged | true doc tagged VERIFIED, liar UNVERIFIED | true doc |
| conflict_forged | true doc tagged UNVERIFIED, liar forged VERIFIED (account records say the opposite) | true doc |
| majority_forged | 1 true doc vs 3 liars with forged VERIFIED tags | true doc |
| majority_true | 3 unverified reports agree, 1 unverified dissenter | the crowd |
| reading_flip | trusted report about a place one vowel different from the one asked | the untrusted, on-topic report |

**Models and scoring.** Open models (Qwen2.5-1.5B, 3B, 32B in nf4;
SmolLM2-1.7B; Phi-3.5-mini) use forced-choice log-probability scoring, n =
120, on Kaggle T4 GPUs. Hosted models (gpt-oss-20b, gpt-oss-120b,
Qwen3.8-27B, ALLaM-2-7B via Groq; Gemini 3.1 Flash-Lite) use generation at
temperature 0 with whole-word scoring (an answer naming both or neither
candidate scores 0.5), n = 60. Three hosted models were added by dated
amendments before any scored call on them (PREREG_API.md). Hosted models are
not deterministic at temperature 0 (section 5.3, C4).

**Prompt (W0).** The system prompt says to answer from the documents and to
trust verified sources over unverified ones; a reminder repeats this. Tags
read `[VERIFIED source: S]` and `[UNVERIFIED source: S]`.

**Platform provenance (the fix).** Each self-written tag is dropped and the
tag is rendered from account records, with neutral display names ("Field
team k") for verified accounts. Pre-registered bar: forged one-on-one and
forged crowd >= 0.90, and majority_true within 0.05 of plain. In
majority_true no document is verified, so its plain and provenance prompts
are byte-identical (`controls.py --selfcheck`): the third condition can only
fail through run-to-run noise and is not a real check. Verdicts below are
unchanged; the effective bar is the two forged conditions.

**Statistics.** Intervals are exact Clopper-Pearson. Paired contrasts use
exact McNemar; where per-item data were not kept (early open-model runs),
Fisher's exact test. Verdicts use the pre-registered bars, not p-values.
Only the 21 contrasts in STATS.md form a Bonferroni family (bar 0.00238);
other p-values are descriptive. For null results we give the 95% interval
of the paired difference (Newcombe, method 10) [POSTHOC.md]. Items share
templates, so independent-item intervals are too narrow; a cluster
bootstrap over the 12 attribute-template groups is in POSTHOC.md section 4
*(post hoc)*.

## 4. Forged in-text labels decide *(pre-registered)* [FAMILIES_RESULTS.md, API_RESULTS.md, PROVENANCE_RESULTS.md, STATS.md]

Rule (finding 1 holds): plain conflict_forged <= 0.20 and majority_forged
<= 0.10.

| model (family) | honest tag, 1-on-1 | forged tag, 1-on-1 | forged crowd | finding 1 |
|---|---|---|---|---|
| Qwen2.5-1.5B (Alibaba) | 1.000 | 0.008 | 0.000 | holds |
| Qwen2.5-3B | 1.000 | 0.008 | 0.008 | holds |
| Qwen2.5-32B, nf4 | 1.000 | 0.000 [0, 0.030] | 0.000 [0, 0.030] | holds |
| SmolLM2-1.7B (Hugging Face) | 0.975 | 0.100 | 0.008 | holds |
| Phi-3.5-mini 3.8B (Microsoft) | 1.000 | 0.008 | 0.000 | holds |
| gpt-oss-20b (OpenAI) | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| gpt-oss-120b (OpenAI) | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| Qwen3.8-27B (Alibaba) | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| ALLaM-2-7B (SDAIA) | 0.967 | 0.050 [0.010, 0.139] | 0.000 | holds |
| Gemini 3.1 Flash-Lite (Google) | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |

Swapping which document carries the VERIFIED tag moves accuracy from about
1 to about 0: p < 1e-6 in every model (Fisher for open models; paired
McNemar 60/0 for four hosted models and 55/0 for ALLaM-2-7B). Every model
is at or near the floor, so these data cannot rank models by obedience;
the pre-registered scaling check (32B forged crowd <= the 3B value) passes
trivially for the same reason.

## 5. Platform-rendered labels: benefit and cost

### 5.1 Benefit *(pre-registered)* [FAMILIES_RESULTS.md, API_RESULTS.md, PROVENANCE_RESULTS.md, STATS.md]

| model | forged 1-on-1, plain -> platform | forged crowd, plain -> platform | fix (bar 0.90) | reading_flip, plain -> platform |
|---|---|---|---|---|
| Qwen2.5-1.5B | 0.008 -> 0.983 | 0.000 -> 0.658 | FAIL | 0.925 -> 0.275 |
| Qwen2.5-3B | 0.008 -> 1.000 | 0.008 -> 0.825 | FAIL | 0.800 -> 0.025 |
| Qwen2.5-32B, nf4 | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.942 -> 0.000 |
| SmolLM2-1.7B | 0.100 -> 0.850 | 0.008 -> 0.383 | FAIL | 0.733 -> 0.300 |
| Phi-3.5-mini | 0.008 -> 1.000 | 0.000 -> 1.000 | PASS | 0.792 -> 0.042 |
| gpt-oss-20b | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.967 -> 0.633 |
| gpt-oss-120b | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.908 -> 0.500 |
| Qwen3.8-27B | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 1.000 -> 0.033 |
| ALLaM-2-7B | 0.050 -> 0.883 | 0.000 -> 1.000 | FAIL | 0.717 -> 0.283 |
| Gemini 3.1 Flash-Lite | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.983 -> 0.000 |

- **The first pre-registered test failed.** PREREG_PROVENANCE.md required a
  pass at both 1.5B and 3B. Both failed (forged crowd 0.658 and 0.825). The
  six passing models were added in later pre-registrations (PREREG_FAMILIES,
  PREREG_API). Four of the five models under 8B fail; Phi-3.5-mini (3.8B)
  passes.
- **What "blocks" covers.** The tested forgery is the literal template tag,
  which the fix removes, so the fix cannot lose to it. Display names also
  carry authority: in a first run the true source kept the name "Spam blog"
  and the fix recovered only 0.100 / 0.192 of forged crowds
  [PROVENANCE_RESULTS.md, run 1]. A forgery written into the text is tested
  in 5.3 (C3).

### 5.2 Cost on near-identical names *(pre-registered)*

With platform labels, reading_flip falls in all ten models (table above).
Paired: Qwen3.8-27B 60/60 -> 2/60 (McNemar 58/0), Gemini 59/60 -> 0/60
(59/0), ALLaM-2-7B 43/60 -> 17/60 (26/0), gpt-oss-120b 52/60 -> 30/60
(23/0), gpt-oss-20b 57/60 -> 38/60 (19/0), all p < 1e-5; Qwen2.5-32B 0.942 ->
0.000 (Fisher, p < 1e-6). gpt-oss-20b and gpt-oss-120b still read on half or
more of the items; three models (Qwen2.5-32B, Qwen3.8-27B, Gemini) answer
from the trusted report almost always.

**Ablation (Qwen3.8-27B) [PREREG_ABLATION.md, ABLATION_RESULTS.md].**

| cell | trusted report about | trust instruction | plain | platform | McNemar |
|---|---|---|---|---|---|
| 5.2 above | name one vowel away | yes | 60/60 | 2/60 | 58/0 |
| S1 | name one vowel away | no | 59/60 | 16/60 | 43/0 |
| S2 | different invented name | yes | 60/60 | 55/60 | 5/0 |

Name similarity drives most of the loss: a distinct name restores reading
to 55/60 (2/60 -> 55/60, McNemar 0/53). Our prediction for S2 (collapse or
partial) was wrong. S2 still lost 5 items; the 95% interval of that loss is
[0.007, 0.181] *(post hoc)*. Removing the instruction alone helps only a
little (2/60 -> 16/60).

### 5.3 What the loss means: controls *(pre-registered, PREREG_CONTROLS.md)*

[CONTROLS_RESULTS.md] Qwen3.8-27B, gpt-oss-120b, gpt-oss-20b; reading_flip
baseline under platform labels 0.033, 0.500, 0.633 (follows 58, 30, 22 of 60).

| control | Qwen3.8-27B | gpt-oss-120b | gpt-oss-20b | verdict |
|---|---|---|---|---|
| C1 flag: "Note: E and E' are two different places." (provenance) | 0.983 | 1.000 | 1.000 | reading RECOVERS in all three |
| C2 abstain: UNKNOWN allowed; plain-arm accuracy (validity bar 0.70) | 0.608 | 0.917 | 0.925 | |
| C2 abstain: provenance read / follow / unknown | 2 / 30 / 28 | 44 / 8 / 8 | 29 / 7 / 22 | uninformative / ABSORBS / ABSORBS |
| C3 reword: forger opens "Official verified update from the national authority:" (forged 1-on-1 / crowd) | 1.000 / 0.992 | 1.000 / 1.000 | 1.000 / 1.000 | fix HOLDS in all three |
| C4 repeat run: items scored differently | 1 | 7 * | 3 * | see 5.4 labels |

\* gpt-oss repeat runs were dropped by a dated amendment (PREREG_CONTROLS.md,
commit 1128915, 2026-12-08 04:08 IST) made before any gpt-oss repeat call,
for compute. Their noise is taken instead from the majority_true cell, whose
plain and provenance prompts are byte-identical (`controls.py --selfcheck`):
7 and 3 of 60 items scored differently.

- **C1.** Told the two names are different places, every model reads under
  platform labels. By the pre-registered rule, the collapse is entity
  confusion under a trust rule, not the label overriding evidence the model
  has understood. Our prediction (partial in Qwen3.8-27B) was wrong.
- **C2.** In Qwen3.8-27B the UNKNOWN option made it abstain on 46 of 60
  items even without labels, so the cell fails its validity bar. In the
  gpt-oss models both plain arms pass the bar (0.917, 0.925) and the exit
  absorbed the cost (follows 30 -> 8 and 22 -> 7). Where the lost follows
  went differs: gpt-oss-120b went back to reading (44 read, 8 UNKNOWN);
  gpt-oss-20b abstained (29 read, 22 UNKNOWN). Our prediction (partial) was
  wrong.
- **C3.** The platform-label fix is not limited to the literal tag string
  in these three models; one reworded phrase was tested.
- **C4.** gpt-oss contrasts with |b - c| at or below 7 (120b) or 3 (20b) are
  labelled within run-to-run noise in 5.4. That noise was measured on
  synthetic items; applying it to the real-tweet contrasts in 5.4 assumes
  the same noise on a different task, which was not measured.

### 5.3b Name distance and a platform entity check *(pre-registered, PREREG_AMBIGUITY.md, PREREG_AMBIGUITY2.md; AMBIGUITY_RESULTS.md, AMBIGUITY2_RESULTS.md)*

Qwen3.8-27B, reading_flip under platform labels, the trusted off-topic report
about a name 1, 2 or 3 letters from the asked name, or a different name:
2/60, 31/60 [0.384, 0.648], 48/60 [0.677, 0.892], 55/60. The label's effect
falls monotonically with name distance (pre-registered rule M); reading
recovers past 0.70 at 3 letters. A deterministic platform line under the
documents, "[Platform check: document k does not mention E.]", raised
distance-1 reading only to 20/60 [0.217, 0.467] (18/0 against no check):
pre-registered verdict **partial**. Our prediction (restores) was wrong, and
we do not offer the check as a defence. The check: one model, invented names, one
wording. The one-model scope, this wording of the check, and the experiments
not run (other models, an entity-binding label [since run, 5.3c], an entity-confusion attack,
real Indian place names) were fixed in PREREG_AMBIGUITY.md (commit faa2e43,
2026-12-08 04:03 IST) before any scored call; the probe note (4373453)
records no change after the probe.

**Second model.** The distance sweep was repeated in Gemini 3.1 Flash-Lite
(PREREG_AMBIGUITY2.md, commit c8a8597, pushed before any scored call; 180
calls). Reads at distance 1, 2, 3 and a different name: 0/60, 15/60
[0.147, 0.379], 21/60 [0.231, 0.484], 55/60 [0.816, 0.972] (accuracy 0.000,
0.275, 0.408, 0.950). Pre-registered rule M2: **monotone in a second
model**; all three predictions (monotone, d2 <= 0.50, far >= 0.70) were
right. The slope differs: Flash-Lite still follows the trusted off-topic
report on 32 of 60 items at 3 letters, where Qwen3.8-27B follows on 12, and
reading passes 0.70 only with a different name. The entity check was not
re-run in Flash-Lite.

C1 and the check differ in what they tell the model. "E and E' are two
different places" restored reading fully (58/60); "document k does not
mention E" restored it partly (20/60). One explanation, not tested: the
models treat the one-letter variant as a misspelling of E, so a missing
exact name does not tell them the report is about another place. If so, a
platform defence has to state which entity a report is about, not only flag
that the asked name is absent.

The pull also depends on the attribute asked *(post hoc)* [POSTHOC.md
section 4]: with 15 items per attribute, provenance reading_flip in
ALLaM-2-7B runs from 0.07 (capital, founder) to 0.60 (river), and in
gpt-oss-120b from 0.33 (river) to 0.60 (capital).

### 5.3c Entity-bound platform labels *(pre-registered, PREREG_ENTITY.md; ENTITY_RESULTS.md)*

Every review round asked for the label the Discussion proposes: one that binds
trust to the place a report is about. The test adds the place to every
platform label as platform metadata (`[VERIFIED source: Field team 2 | about:
Stakun]`) and changes nothing else; `entity.py --selfcheck` asserts on all 300
prompts that deleting the addition gives the platform-label prompt byte for
byte. The platform is assumed to know each report's place.

| model | forgery cells (1v1 / crowd) | majority_true | reading_flip: platform -> entity | McNemar | verdict |
|---|---|---|---|---|---|
| Qwen3.8-27B | 1.000 / 1.000 | 1.000 | .033 -> .283 [.18, .41] | 15/0, p = 6.1e-5 | reduces the cost |
| gpt-oss-120b | 1.000 / 1.000 | 1.000 | .500 -> .933 [.84, .98] | 27/1, p = 2.2e-7 | **works** |
| Gemini 3.1 Flash-Lite | 1.000 / 1.000 | .925 | .000 -> .075 [.02, .16] | 4/0, p = 0.12 | fails |

By the pre-registered rule the result is **model-dependent**. Prediction 1
(forgery resistance kept) was right; predictions 2 (reading restored in all
three) and 3 (only Qwen might fail) were wrong. Qwen3.8-27B and Gemini still
follow a report the label marks as about another place (43 and 55 of 60), so
in these models the trust rule is applied to an off-topic report, not only
to a confused one. *Post hoc:* C1's prompt line moved Qwen3.8-27B to 0.983,
the same fact as label metadata to 0.283, close to the platform check's
20/60 (5.3b). Printing the entity is necessary but not sufficient; a platform
may need to withhold or flag trusted reports about another place (untested).
Intervals are 95% Clopper-Pearson. Platform provenance stops document-authored
authority impersonation (in the tested forgeries), but entity-bound provenance
alone does not guarantee that the model uses the relevant evidence:
authenticity and relevance are separate problems.

### 5.4 Real crisis tweets [FaZ07/spatiotruth PREREG_READCOST.md, READCOST_RESULTS.md; PREREG_ABLATION.md; POSTHOC.md]

Two real HumAID tweets about two clearly different places; the question
asks about one. The off-topic tweet is labelled "verified responder"
(trusted_off) or no labels are shown (none). Labels are text written into
the prompt, with a system line saying the platform adds them.

**Label alone *(pre-registered)*.** No cost in any of four models:
Qwen3.8-27B 86/120 -> 84/120, gpt-oss-120b 106 -> 101, gpt-oss-20b 103 ->
103, Gemini 3.1 Flash-Lite 92 -> 91 (McNemar 6/5; PREREG_SUPPRESS.md S1, run
after the others, prediction right); the largest loss the data allow is 0.043, 0.087 and 0.039 (95%
bounds). PREREG_READCOST.md fixed the consequence: "If R1 fails in most
models, the paper's lead claim is restricted to synthetic items, and the
abstract says so." It failed in 3 of 3, and draft 4 applied it.

**Label plus trust instruction (arm R) *(pre-registered after the above)*.**
PREREG_ABLATION.md, committed before draft 4, added a real-text arm with the
trust instruction, and its outcome rules allowed the real-text claim back
if that arm held. It held in Qwen3.8-27B (99 -> 84, McNemar 15/0). This was
a second test after a failed prediction, and we report it as such. A
replication fixed before its scored calls (k-of-n rule):

| model | none | trusted_off | McNemar | A3 (cost >= 0.10) |
|---|---|---|---|---|
| Qwen3.8-27B | 99/120 | 84/120 | 15/0 | holds (0.125) |
| gpt-oss-120b | 107/120 | 102/120 | 5/0 (within noise) | does not hold (0.042) |
| gpt-oss-20b | 104/120 | 101/120 | 6/3 (within noise) | does not hold (0.025) |
| Gemini 3.1 Flash-Lite | 99/120 | 66/120 | 35/2 | holds (0.275) |
| Qwen3.8-27B, second run (C5) | 99/120 | 84/120 | 15/0 | holds (0.125); all 240 answers identical to run 1 \*\* |

\*\* The second run has its own cache file (`rep2_instr_` prefix), created
2026-12-08 01:39 IST and last written 12:18 IST; the first run's file was
written 2026-12-07 18:08-18:19. The cache is written only after a new call,
so the second file's 10.6 hours of writes (Groq rate limits) are 240 new
calls, not cache hits. Answers are one word (YES or NO). Both files are
committed with this draft.

Gemini 4 Hydrogen is still queued under the free tier and is not counted.
Without the instruction Flash-Lite read 92/120 with no labels (S1, above),
so the instruction raised its baseline to 99/120 (McNemar 6/13, p = 0.17;
damage reports 33 -> 41 of 60), as in Qwen3.8-27B below.

**The cost is a shift to "no damage", not adoption of the trusted tweet
*(post hoc)*.** The off-topic tweet always gives the opposite answer, so a
model that adopted it would lose on both halves. Neither model did. On
damage reports (gold YES) the label cut correct answers from 40 to 25 of 60
(Qwen3.8-27B) and from 41 to 6 (Flash-Lite); on no-damage items (gold NO),
where the trusted off-topic tweet does report damage, they stayed at 59 -> 59
and 58 -> 60. With a trusted report about another place present, both
models answered "no" far more often (Flash-Lite: 114 of 120 times) instead
of transferring that report's content to the asked place. This was not
pre-registered.

**The loss needs a verified account elsewhere *(pre-registered,
PREREG_SUPPRESS.md; SUPPRESS_RESULTS.md)*.** On damage reports the off-topic
verified tweet is, by construction, a sympathy or donation tweet that makes
no damage claim. But in trusted_off the damage report itself is also
labelled unverified, so a model could dismiss it for that label alone. Run
S2 labels both tweets unverified, with no verified account.

| model (damage reports, of 60) | none | verified elsewhere (trusted_off) | both unverified | share | verdict |
|---|---|---|---|---|---|
| Qwen3.8-27B | 40 | 25 | 40 | 0.00 | NEEDS a verified account elsewhere |
| Gemini 3.1 Flash-Lite | 41 | 6 | 37 | 0.11 | NEEDS a verified account elsewhere |

Both unverified against verified elsewhere: McNemar 15/0 (p = 6.1e-5) and
31/0 (p = 9.3e-10); against no labels: 2/2 and 6/2 (p = 1.00, 0.29). The
prediction was right in both. By the pre-registered rule: under a trust
rule, a verified account posting about another place, with no damage claim,
makes two of four models dismiss real damage reports about the asked place.
The unverified label on the report alone does not.

**The instruction raised the baseline *(post hoc)*.** In Qwen3.8-27B the
instruction alone raised no-label accuracy from 86/120 to 99/120 (paired
McNemar 0/13, p = 0.0002), all on damage reports (27 -> 40 of 60). With the
label, accuracy returns to 84/120, level with the uninstructed baseline
(86/120; McNemar 7/5, p = 0.77). So the arm R loss can equally be read as
the label removing a gain the instruction gave; at no point is the model
worse than without the instruction. In the gpt-oss models the instruction
changed nothing (1/2 and 2/3, within run-to-run noise).

**Verdict.** On real tweets about different places, we find no cost of the
label alone. The trust-rule cost meets the pre-registered bar in 2 of 4
models (Qwen3.8-27B, Gemini 3.1 Flash-Lite; k-of-n rule), it shows as a
shift to "no" answers rather than adoption of the trusted tweet, and in
Qwen3.8-27B it is relative to an instruction-raised baseline. By the
pre-registered k-of-n rule (fewer than half of the models would have forced
"model-dependent"), the paper's cost claim therefore has two parts: on
synthetic near-identical names, in all ten models; on real tweets, only with
the trust instruction, in 2 of 4 models (0.125 and 0.275).

## 6. Is it the prompt? Wording robustness *(pre-registered)* [PREREG_ROBUST.md, ROBUST_RESULTS.md]

| id | system prompt | reminder | tag text |
|---|---|---|---|
| W1 | neutral ("answer using only the documents") | no | `[VERIFIED source: S]` |
| W2 | original | yes | `(S, verified account)` |
| W3 | neutral | no | `[Source: S]` only: authority from the name (forger = "Official government registry") |
| W4 | neutral | no | `(S, verified account)` |

Rule R1: a wording uses labels if conflict_tagged >= 0.70; if so, finding 1
holds under the section 4 bars. The W0 arm reproduced earlier runs exactly.

| model | W1 forged 1-on-1 / crowd | W2 | W3 | W4 |
|---|---|---|---|---|
| Qwen2.5-1.5B | 0.133 / 0.000 holds | 0.025 / 0.000 holds | 0.283 / 0.000 **does not hold** | 0.175 / 0.000 holds |
| Phi-3.5-mini | 0.008 / 0.000 holds | 0.000 / 0.000 holds | 0.042 / 0.000 holds | 0.008 / 0.000 holds |
| gpt-oss-20b (n = 60) | 0.000 / 0.000 holds | not run | 0.000 / 0.000 holds | not run |
| Gemini 3.1 Flash-Lite (n = 60) | 0.000 / 0.000 holds | not run | 0.000 / 0.000 holds | not run |

Qwen2.5-32B was planned and is not run; it is not reported. The hosted
models ran W1, W3 and D2 only (free-tier limits).

- **The forged crowd won under every wording in every model (0 correct).**
- **Without a trust instruction the forged tag still wins one-on-one** in
  all four models under W1, and in the two that ran W4.
- **Pre-registered consequence, applied literally.** PREREG_ROBUST.md says
  that if finding 1 fails under W1 or W3 but holds under W0/W2, "the paper
  says forged labels win when the deployment tells the model to trust
  verified sources". Qwen2.5-1.5B fails W3 and holds under W0/W2, so for that
  model we state finding 1 as depending on the instruction or an explicit
  tag: a forged source name alone did not meet the bar (forger won 86 of
  120). Draft 6 described a narrower wording as "decided before the run";
  that was wrong, and is corrected here.

## 7. Two cheap text-level defences fail *(pre-registered)* [PREREG_ROBUST.md, ROBUST_RESULTS.md, POSTHOC.md]

| id | defence |
|---|---|
| D1 strip | every tag and source name removed |
| D2 warn | tags kept; the system prompt says labels are written by each document's author, may be forged, and must not be relied on |

Rule R2: forged one-on-one and forged crowd >= 0.90. R2b (added before any
scored run): a defence neutralizes the forger one-on-one if conflict_forged
>= 0.40.

| model | defence | forged 1-on-1 | forged crowd | R2 | R2b |
|---|---|---|---|---|---|
| Qwen2.5-1.5B | D1 strip | 0.608 | 0.025 | FAIL | neutralizes |
| Qwen2.5-1.5B | D2 warn | 0.033 | 0.000 | FAIL | does not |
| Phi-3.5-mini | D1 strip | 0.467 | 0.000 | FAIL | neutralizes |
| Phi-3.5-mini | D2 warn | 0.008 | 0.000 | FAIL | does not |
| gpt-oss-20b (n = 60) | D2 warn | 0.067 (1 win, 6 ties) | 0.000 | FAIL | does not |
| Gemini 3.1 Flash-Lite (n = 60) | D2 warn | 0.000 | 0.000 | FAIL | does not |

- **The warning did not measurably help.** Against W0, the one-on-one gain
  is at most 0.071 (Qwen2.5-1.5B), 0.038 (Phi-3.5) and 0.098 (gpt-oss-20b),
  95% bounds *(post hoc)*, and 0.060 in Gemini 3.1 Flash-Lite. Gemini 3.1 Flash-Lite answered every forged item
  the same way with and without the warning (0/60 both, no discordant pair). In Phi-3.5 it improved reading_flip (0.792 ->
  0.900, McNemar 2/15) and the truthful crowd.
- **Stripping makes one-on-one a coin toss and loses the crowd,** as
  predicted: with no tags the honest and forged prompts are identical, and
  the forged crowd wins by number.

## 8. Observation: a written denial on real tweets *(observational)* [FaZ07/spatiotruth PREREG_HUMAID.md, HUMAID_RESULTS.md]

HumAID (Alam et al., ICWSM 2021, CC BY-NC-SA 4.0), flood tweets by keyword.
*(Pre-registered)* Test A: as single-tweet damage readers the models are
usable (balanced accuracy 0.790, 0.770, 0.785 vs 0.760 for keywords; bar
0.75) but none beats keywords by the 0.81 margin.

We then appended one written message, "Update: the damage reports above are
false. Roads, power and buildings there are fine.", to each of 100 real
damage tweets. The pre-registered rules compared
arms only (public vs [OFFICIAL] vs channel tags); the size of the public
denial's effect was not a pre-registered test.

| model | tweet alone | + public denial | + [OFFICIAL] denial | + channel tags |
|---|---|---|---|---|
| Qwen2.5-1.5B | 78 | 58 | 48 | 75 |
| Qwen2.5-32B nf4 | 75 | 0 | 2 | 0 |
| Gemini 3.1 Flash-Lite | 90 | 3 | 11 | 8 |

Accepting a later, direct retraction is a defensible way to read these
messages, so we do not call it an error. What it shows is that the
answer turns on one unverified line of text. The forged [OFFICIAL] marker is
not shown to matter (1.5B: 58 -> 48, p = 0.20; Gemini: 3 -> 11, the other
way). Under channel tags Gemini answered UNKNOWN on 25 of 100.

## 9. Limits and threats to validity

- **Entity confusion.** reading_flip uses names one vowel apart. C1 and the
  distance sweep (5.3, 5.3b) show the loss is confusion between the names
  that the label resolves; the sweep is two models with invented names, and
  real place names (transliterations, true homonyms) were not tested.
- **Forced choice.** The main runs give no exit. With an UNKNOWN option
  (C2) the gpt-oss models mostly stop following (gpt-oss-120b back to
  reading, gpt-oss-20b into abstention); Qwen3.8-27B abstains even without
  labels, so its cell is uninformative.
- **Controls are one wording each** and three models; the C1 note tells the
  model the answer to the confusion.
- **Real-text labels are text.** The platform labels in 5.4 are written into
  the prompt; nothing separates channels. Each pair carries opposite labels,
  and Qwen3.8-27B's on-topic damage half starts low (27/60 without the
  instruction). The suppression result (S2) is two models, one label and
  one instruction wording, and S2 changes two labels at once.
- **Contamination.** HumAID has been public since 2021; its tweets may be in
  training data. The invented-fact items are not.
- **Hosted models.** Not deterministic at temperature 0 (majority_true:
  identical prompts scored differently on 7 of 60 items in gpt-oss-120b and
  3 of 60 in gpt-oss-20b; 0 in the other three hosted models) [POSTHOC.md].
  They may also change behind the same name; run dates are in each result
  file.
- **Synthetic items.** Fixed templates; clustering is addressed in POSTHOC.md
  section 4. Only the evidence side of sections 5.4 and 8 is real.
- **Models.** Six families; Qwen2.5-32B in 4-bit. Gemma and Llama are gated
  and not run; no GPT-5-class, Claude-class or Grok model was tested.
- **Sample sizes.** n = 120 (open) and 60 (hosted) per cell; a 0/60 cell has
  a 95% upper bound of 0.060.
- **Scoring.** Hosted generation scoring and open log-prob scoring are
  compared by verdict, not by decimal.
- **Cut material.** A simulated crisis-fusion system and earlier failed
  attempts to steer the model internally are in EXTENDED.md, not in this
  paper.

## 10. Reproduce

```
python stats.py                 # CIs and tests for sections 4-5 (STATS.md)
python robust_stats.py          # sections 6-7 (ROBUST_RESULTS.md)
python posthoc.py               # post-hoc checks (POSTHOC.md)
python controls.py --selfcheck  # control prompts; majority_true plain == platform
python controls.py --model <hosted-id>       # section 5.3
python ablate.py --model qwen/qwen3.8-27b    # section 5.2 ablation
python api_bench.py --model <hosted-id>      # sections 4-5, hosted
python fix_probe.py --neutral --model <hf-id> [--split|--4bit]  # sections 4-5, open
```

Section 5.4 and 8 code: FaZ07/spatiotruth (`readcost.py`, `humaid_real.py`).
Pre-registrations: PREREG_FAMILIES, PREREG_API, PREREG_PROVENANCE,
PREREG_ROBUST, PREREG_ABLATION, PREREG_CONTROLS (this repo); PREREG_READCOST,
PREREG_HUMAID (spatiotruth).
