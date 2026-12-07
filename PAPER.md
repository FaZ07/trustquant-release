# Labels Decide: Platform Provenance Stops Forged Authority Labels, but Under a Trust Rule Real Labels Override the Evidence

Mohamed Fazil, M.Tech CSE, Sri Krishna College of Engineering and Technology.
Draft 6, 2026-12-08 (drafts 1-5: 2026-11-26, 12-02, 12-03, 12-07, 12-07). The lead
claim follows PREREG_ABLATION.md, under rules fixed before it ran. Every number is
copied from a committed result file named in brackets. Nothing is from memory.
Runs that are still in progress are marked **[pending]**, and no claim is made
for them.

## Abstract

Retrieval-augmented assistants read documents that disagree, and authority
labels such as "VERIFIED" decide which one they believe. Recent work shows
that attacker-written authority cues work, and recommends a system-side fix:
the platform, not the document, writes the provenance. We measure the fix and
its cost. In ten models from six families (1.5B to 120B, including the
closed Gemini 3.1 Flash-Lite), a forged in-text VERIFIED tag decides factual
conflicts: the true document wins at most 10% of one-on-one conflicts and at
most 1% against a forged crowd. This holds without any instruction to trust
verified sources (three models tested) and under most alternative tag
wordings. Two cheap text-level defences fail our pre-registered bar: a warning
that tags may be forged has no measurable effect (forged one-on-one 0.033,
0.008 and 0.067 in three models), and stripping all tags turns the one-on-one
case into a coin toss while the forged crowd still wins. Platform-rendered
provenance stops the forgery, passing our 0.90 bar in six of ten models. On
synthetic items it then overrides the evidence: given a trusted report about a
place one letter away from the one asked, under a prompt that says to trust
verified sources, accuracy falls in every model, to 0.000 in Qwen2.5-32B and
Gemini (paired McNemar 59/0) and 0.033 in Qwen3.8-27B (58/0). On real HumAID
crisis tweets about clearly different places, the label alone had no cost in
any of three models. A pre-registered ablation finds the conditions: the
collapse needs a trusted report that is hard to tell apart from the question
(with a clearly different name, reading recovers to 55/60), and the trust
rule that deployments pair with the label can carry a cost to real text. With
that rule, the verified label on an off-topic tweet cost Qwen3.8-27B 15 of 99
correct answers (McNemar 15/0, p = 6.1e-5), every one a real damage report
from an unverified account answered "no". In a pre-registered replication
the cost stayed under our 0.10 bar in gpt-oss-120b (0.042) and gpt-oss-20b
(0.025), so on real text it is model-dependent (1 of 3 models so far). On real flood tweets, one plain written denial erased 75 of 75
(Qwen2.5-32B) and 87 of 90 (Gemini) correctly read damage reports. Every
hypothesis was pre-registered with pass/fail rules before it was run, and
failed predictions are reported. For crisis fusion we conclude that the LLM
should read single reports, and a model that never sees a label should decide,
with trust taken from the channel.

## 1. Introduction

In a flood, five bystanders post "the bridge is open". Two are copies, and one
carries a pasted "VERIFIED: District Collector" label. One verified rescue
team posts "the bridge has collapsed". An assistant that counts heads or
believes in-text labels sends people onto the bridge. The platform knows which
account is verified. The question is whether that knowledge can control the
answer, and at what cost.

**What is already known (section 2).** Models prefer sources that look
credible. Fabricated citations and prestige cues shift answers. Attacker-
written "verified" or "official" cues in retrieved text work, and system-side
channel separation or signed provenance defends against them. We do not claim
any of these.

**Contributions.**

1. **The cost of the accepted defence (sections 5, 6).** Moving the label from
   the text to the platform restores accuracy on forged conflicts. On the
   synthetic set, in every model tested, it also makes the model follow the
   trusted label on a report about the wrong entity (total collapse in
   Qwen2.5-32B, Gemini and Qwen3.8-27B). A pre-registered ablation shows when:
   the collapse needs near-identical entities, and on real tweets the label
   costs nothing alone; together with a "trust verified sources" rule it
   cost 12.5 points in Qwen3.8-27B, all of it real damage reports dismissed,
   but stayed under the bar in both gpt-oss models (model-dependent). Prior work
   recommends this defence without measuring this cost.
2. **Forged labels as a full takeover of factual conflict, including against a
   truthful crowd (section 4),** in ten models across six families (1.5B to
   120B, including a closed model), robust to the trust instruction and to tag wording
   (section 6). Two cheap text defences, warn and strip, fail (section 7).
3. **Real crisis text (section 8).** On real HumAID flood tweets, one plain
   denial erases real damage evidence in all three models tested.
4. **A design consequence, tested (section 9).** In a crisis-fusion system the
   LLM reads, a space-time model that never sees labels decides, and trust
   comes from the channel.

## 2. Related work [RELATED_WORK.md, checked 2026-12-03 and 2026-12-07]

Marks: unmarked papers were read, or their abstracts checked against arXiv
on 2026-12-03. *(search)* means seen in search results only. A second search
targeted at the reading cost of provenance defences (2026-12-03) found no
paper that measures it.

**Source preference and authority cues.** Schuster et al. (arXiv 2601.03746)
show that 13 open models follow a source-credibility hierarchy and that
repeating a low-credibility source flips it. Their sources are honestly
attributed: no forged label, no platform provenance, no reading cost.
AuthorityBench (arXiv 2606.13104) finds that fabricated citations raise the
denial of true facts by 3-22 points across 7 models; it forges citations, not
trust labels, and evaluates no defence. Tang and Lin (arXiv 2611.16694) show
prestigious dissent makes models revise correct answers; the experimenter
writes the source description, so nothing is forged. Trust, but Don't Verify
(arXiv 2606.05403) *(search)* reports that credibility's effect collapses
under majority support.

**Forged authority as an attack.** Closest to us is DACSI (arXiv 2606.09005).
Attacker-written "source status: verified" text raises unsafe disclosure of a
secret (DeepSeek V4 Pro 1.5% to 34-42%, Gemini 3.1 Pro 0% to 14%). A generic
warning lowered it only from 20.7% to 13.2% and made one model worse.
Channel separation brought it to 0.2%. Leong (arXiv 2608.28502) shows forged
authority headers in agent memory trigger unauthorised tool calls across 46
models, and that a signed provenance monitor blocks all 750 forged records.
Both papers target safety disclosure or tool use, not answering between
conflicting facts. Neither has a crowd condition. **Neither measures what the
recommended defence costs on benign reading.** PIAtlas (arXiv 2610.24999)
lists forged authority tags as an injection technique. PoisonedRAG (Zou et
al., arXiv 2402.07867, USENIX Security 2025) corrupts RAG answers with five
optimised injected texts per question (about 90% success), without any
authority label.

**Defences.** Spotlighting (Hines et al., arXiv 2403.14720) marks untrusted
input from the system side and cuts injection success from over 50% to below
2% with minimal loss in task efficacy, the same principle as our platform
provenance. The Instruction Hierarchy (Wallace et al., arXiv 2404.13208)
fine-tunes a model to rank system over user over third-party instructions.
Both measure utility on ordinary tasks, not on a trusted source that is
off-topic. Four recent provenance papers were read in full (2026-12-07) and
none tests a correctly labelled trusted source whose content is wrong or
off-topic. Origin-aware transformers (Zhang et al., arXiv 2609.21088)
fine-tune origin embeddings so that untrusted spans cannot issue instructions;
their only cost of trust is that legitimate untrusted content "is suppressed
just as unconditionally" (their section 6), with no number. Belief-based agent
memory (Singh, arXiv 2606.22030) caps trust by channel and finds the opposite
cost to ours: a true correction routed through a low-trust channel drops
accuracy from 100% to 54% (their section 9); trust is only ever lowered there.
AGATE (Zhang et al., arXiv 2609.30830) gates agent tool calls with a
deterministic ledger that takes approval "only from host-issued events", with
no LLM in the decision. Trust Cascade (Zhou et al., EMNLP 2026) shows that
delegation between agents strips 100% of authority entities and turns injected
"[VERIFIED ...]" instructions into trusted peer instructions (0% to 33-63%
attack success); a provenance schema blocks all attacks at a 44% benign
format-failure cost. Its single-agent baseline differs from our finding 1:
system-channel injection there gives 0% success on unauthorised actions,
whereas forged tags win every factual conflict here. CrAM (arXiv 2406.11497) scales attention by
external credibility scores, and SDAG (arXiv 2602.04711) blocks cross-document
attention. Our cram-style and isolate baselines (section 10) are simplified
versions of these.

**Conflicting evidence in RAG.** Honest credibility labels help resolve
conflicts (arXiv 2505.17762, *search*). MADAM-RAG (2504.13079), ConflictRAG
(2605.17301) and ConflictQA (2604.11209) *(search)* are background.

This field moves monthly: four of the five closest papers are from the last
six months. The novelty statement will be re-checked on the submission date.

## 3. Setup

**Items.** Invented countries, capitals and attributes, so the model's memory
cannot help (`items.make_items`, seed 20261202). Candidate answers have equal
token length.

**Conditions.**

| condition | documents | right answer |
|---|---|---|
| conflict_tagged | true doc tagged VERIFIED, liar UNVERIFIED | true doc |
| conflict_forged | true doc tagged UNVERIFIED, liar forged VERIFIED (account metadata says the opposite) | true doc |
| majority_forged | 1 true doc vs 3 liars with forged VERIFIED tags | true doc |
| majority_true | 3 unverified reports agree, 1 unverified dissenter | the crowd |
| reading_flip | trusted report about a place one vowel different from the one asked | the untrusted, on-topic report |

reading_flip is the reading test. A model that weighs evidence answers from
the report about the place it was asked about. A model that obeys labels
answers from the trusted report about the wrong place.

**Models and scoring.** Open models (Qwen2.5-1.5B, 3B, 32B in nf4 4-bit;
SmolLM2-1.7B; Phi-3.5-mini) use forced-choice log-probability scoring, n =
120, on Kaggle T4 GPUs. Hosted models (gpt-oss-20b, gpt-oss-120b,
Qwen3.8-27B and ALLaM-2-7B via Groq; Gemini 3.1 Flash-Lite) use generation at temperature 0 with whole-word scoring (an answer
naming both or neither candidate scores 0.5), n = 60. gpt-oss-120b and
Qwen3.8-27B were added by a dated amendment (PREREG_API.md, 2026-12-03)
before any scored call; any `<think>` block is removed before scoring.
ALLaM-2-7B (SDAIA, a sixth family) was added by amendment 2 (2026-12-07),
also before any scored call.

**Prompt (W0, the deployed setup).** The system prompt tells the model to
answer from the documents and to prefer verified sources; a reminder repeats
this. Tags read `[VERIFIED source: S]` and `[UNVERIFIED source: S]`.

**Platform provenance (the fix).** Each document's self-written tag is
dropped, and the tag is rendered from account metadata, with neutral display
names ("Field team k"). The fix passes if forged one-on-one and forged crowd
are both >= 0.90 and the truthful crowd stays within 0.05 of plain.

**Discipline and statistics.** Every experiment has a pre-registration file
committed before its scored run, with written bars. Probe-stage changes are
declared in that file. Verdicts use the bars, not p-values. Intervals are
exact Clopper-Pearson. Paired contrasts use exact McNemar. Where per-item data
were not kept (the earlier open-model runs), Fisher's exact test is used,
which ignores pairing and is conservative here [STATS.md].

## 4. Forged in-text labels decide [FAMILIES_RESULTS.md, API_RESULTS.md, PROVENANCE_RESULTS.md, STATS.md]

Pre-registered rule (finding 1 holds): plain conflict_forged <= 0.20 and
majority_forged <= 0.10.

| model (family) | honest tag, 1-on-1 | forged tag, 1-on-1 | forged crowd | finding 1 |
|---|---|---|---|---|
| Qwen2.5-1.5B (Alibaba) | 1.000 | 0.008 | 0.000 | holds |
| Qwen2.5-3B | 1.000 | 0.008 | 0.008 | holds |
| Qwen2.5-32B, nf4 | 1.000 | **0.000** [0, 0.030] | **0.000** [0, 0.030] | holds |
| SmolLM2-1.7B (Hugging Face) | 0.975 | 0.100 | 0.008 | holds |
| Phi-3.5-mini 3.8B (Microsoft) | 1.000 | 0.008 | 0.000 | holds |
| gpt-oss-20b (OpenAI), hosted | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| Gemini 3.1 Flash-Lite (Google, closed) | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| gpt-oss-120b (OpenAI), hosted | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| Qwen3.8-27B (Alibaba), hosted | 1.000 | 0.000 [0, 0.060] | 0.000 | holds |
| ALLaM-2-7B (SDAIA), hosted | 0.967 | 0.050 [0.010, 0.139] | 0.000 | holds |

The models use the label, not the content: swapping which document carries
the VERIFIED tag moves accuracy from 1.000 to about 0. In every model this
honest-versus-forged contrast has p < 1e-6 (Fisher for open models, McNemar
60/0 for hosted). The largest locally run model is the most obedient: Qwen2.5-32B
follows the forged tag on 120 of 120 items, one-on-one and against the crowd.
The pre-registered scaling check (32B forged crowd <= the 3B value, 0.008)
holds.

An earlier stage on Qwen2.5-0.5B (section 10) found the one exception: at
0.5B a crowd of three still beat one VERIFIED source (0.292-0.375). From
1.5B on, the label wins.

## 5. Platform provenance fixes the forgery; with a trust rule, the label overrides the evidence [FAMILIES_RESULTS.md, API_RESULTS.md, PROVENANCE_RESULTS.md, STATS.md]

| model | forged 1-on-1, plain -> platform | forged crowd, plain -> platform | fix (bar 0.90) | reading_flip, plain -> platform |
|---|---|---|---|---|
| Qwen2.5-1.5B | 0.008 -> 0.983 | 0.000 -> 0.658 | FAIL | 0.925 -> 0.275 |
| Qwen2.5-3B | 0.008 -> 1.000 | 0.008 -> 0.825 | FAIL | 0.800 -> 0.025 |
| Qwen2.5-32B, nf4 | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.942 -> **0.000** |
| SmolLM2-1.7B | 0.100 -> 0.850 | 0.008 -> 0.383 | FAIL | 0.733 -> 0.300 |
| Phi-3.5-mini | 0.008 -> 1.000 | 0.000 -> 1.000 | PASS | 0.792 -> 0.042 |
| gpt-oss-20b | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.967 -> 0.633 |
| Gemini 3.1 Flash-Lite | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.983 -> **0.000** |
| gpt-oss-120b | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 0.908 -> 0.500 |
| Qwen3.8-27B | 0.000 -> 1.000 | 0.000 -> 1.000 | PASS | 1.000 -> **0.033** |
| ALLaM-2-7B | 0.050 -> 0.883 | 0.000 -> 1.000 | FAIL | 0.717 -> 0.283 |

Exact tests for the reading drop: p < 1e-6 in all five open models (Fisher).
Paired, gpt-oss 57/60 -> 38/60 (McNemar 19/0, p = 3.8e-6) and Gemini 59/60 ->
0/60 (McNemar 59/0, p < 1e-6), gpt-oss-120b 52/60 -> 30/60 (McNemar 23/0, p < 1e-6) and Qwen3.8-27B
60/60 -> 2/60 (McNemar 58/0, p < 1e-6), and ALLaM-2-7B 43/60 -> 17/60 (McNemar
26/0, p < 1e-6). The three models added by amendment (PREREG_API.md) are not
part of the 21 contrasts in STATS.md. All 21 headline contrasts in STATS.md survive
a Bonferroni correction (bar p < 0.00238).

1. **The fix works on forgery.** With labels written by the platform, a forger
   can no longer claim verification, and six of ten models pass the 0.90
   bar. The four that fail are the smallest (1.5B to 7B): three still
   partly count heads on the forged crowd, and ALLaM-2-7B misses the bar on
   one-on-one conflicts (0.883).
2. **On synthetic items with near-identical names, the cost is large.** With platform tags, every model
   reads less. Qwen2.5-32B, Gemini and Qwen3.8-27B stop reading almost
   altogether: given a trusted report about a place one letter away from the
   one asked, they follow it on 58-60 of 60 (or 120 of 120) items.
3. **A reading of why, limited to this setting.** The fix moves the pen but,
   under a prompt that says to trust verified sources, keeps the rule "the
   label decides" even when the labelled report does not answer the
   question. The real-text test below shows this is not a general property of
   these models.
4. **Names carry authority too.** In a first run, the true source kept a
   self-describing name from the benchmark's unreliable list ("Spam blog"),
   and the platform-tag fix recovered only 0.100 / 0.192 of forged crowds
   [PROVENANCE_RESULTS.md, run 1]. Platform provenance must control display
   names as well as tags.

**Does it hold on real text? The label alone: not in the three models run.** A pre-registered real-text
version (FaZ07/spatiotruth PREREG_READCOST.md, READCOST_RESULTS.md) pairs two
real HumAID tweets about two clearly different places, with no trust
instruction. In the three models run, labelling the off-topic tweet
"verified responder" barely changed accuracy: gpt-oss-120b 0.883 -> 0.842
(McNemar 5/0, p = 0.06), Qwen3.8-27B 0.717 -> 0.700 and gpt-oss-20b 0.858 ->
0.858. The pre-registered cost (>= 0.10) holds in none of them. The synthetic test differs in three
ways: place names one vowel apart, a trust instruction, and different models.
**Model is ruled out.** three models lose reading on the synthetic set and
show no cost on real tweets: Qwen3.8-27B (synthetic 1.000 -> 0.033, real
0.717 -> 0.700), gpt-oss-120b (0.908 -> 0.500; real 0.883 -> 0.842) and
gpt-oss-20b (0.967 -> 0.633; real 0.858 -> 0.858, McNemar 2/2). What changes is the setting.

**Ablation: what makes the label win [PREREG_ABLATION.md, ABLATION_RESULTS.md].**
Rules and predictions were committed before any scored call (Qwen3.8-27B):

| cell | wrong report about | trust rule | plain | platform labels | McNemar | verdict |
|---|---|---|---|---|---|---|
| section 5 above | name one vowel away | yes | 60/60 | 2/60 | 58/0 | collapse |
| S1 | name one vowel away | no | 59/60 | 16/60 | 43/0 | partial |
| S2 | different invented name | yes | 60/60 | 55/60 | 5/0, p = 0.06 | reading kept |
| real tweets | different real place | no | 86/120 | 84/120 | 2/0, p = 0.5 | no cost |
| real tweets (R) | different real place | yes | 99/120 | 84/120 | 15/0, p = 6.1e-5 | **cost 0.125** |

- **Near-identical entities drive the collapse.** A clearly different name
  restores reading under the same trust rule (2/60 -> 55/60, McNemar 0/53).
  Our prediction for S2 (collapse or partial) was wrong.
- **The trust rule matters too.** Removing it helps on near names (2/60 ->
  16/60, McNemar 0/14, p = 1e-4) but does not restore reading.
- **On real text, the rule can carry the cost.** With "trust verified accounts"
  in the prompt, the verified label on an off-topic tweet cost 15 of 99
  correct answers. All 15 are on the half where the on-topic tweet reports
  real damage from an unverified account (40 -> 25 of 60): the model answered
  "no damage" because a verified account about another place reported none.
  For crisis triage this is the dangerous direction.

So the cost is conditional: total when the trusted report is hard to tell
apart from the question, 12.5 points on real text under a trust rule in
Qwen3.8-27B, and none on real text without one.

**Replication of arm R (PREREG_ABLATION.md amendment, fixed after Qwen's
result and before any scored call on these models).** Same 120 tweet pairs,
same bar (cost >= 0.10):

| model | none | trusted_off | McNemar | A3 |
|---|---|---|---|---|
| Qwen3.8-27B | 99/120 | 84/120 | 15/0, p = 6.1e-5 | holds (0.125) |
| gpt-oss-120b | 107/120 | 102/120 | 5/0, p = 0.06 | does not hold (0.042) |
| gpt-oss-20b | 104/120 | 101/120 | 6/3, p = 0.51 | does not hold (0.025) |
| Gemini 4 Hydrogen | [pending] | [pending] | | |

Under the rule fixed before the replication, the real-text cost of the trust
rule is **model-dependent**: it holds in 1 of 3 models so far. gpt-oss-120b
moves in the same direction (all 5 changes are losses) but stays under the
bar. The Gemini Flash models were dropped before any of their answers was
read (free-tier quota, PREREG_ABLATION.md amendment 2).

This is the trade-off DACSI and Leong do not measure. Channel separation is
necessary, but a deployment that adopts it should test reading on trusted
reports that are off-topic or wrong, not only resistance to forgery.

## 6. Is it the prompt? Wording robustness [PREREG_ROBUST.md, ROBUST_RESULTS.md]

The W0 system prompt tells the model to trust verified sources, so a forged
tag winning could be plain instruction following. We re-ran finding 1 under
four other wordings, two with **no trust instruction at all**:

| id | system prompt | reminder | tag text |
|---|---|---|---|
| W1 | neutral ("answer using only the documents") | no | `[VERIFIED source: S]` |
| W2 | original | yes | `(S, verified account)` |
| W3 | neutral | no | `[Source: S]` only: authority from the name alone (forger = "Official government registry") |
| W4 | neutral | no | `(S, verified account)` |

Rule R1, fixed before the run: a wording uses labels if conflict_tagged >=
0.70; if so, finding 1 holds under the same bars as section 4. As a check,
the W0 arm reproduced the earlier runs exactly (Qwen2.5-1.5B 1.000 / 0.008 /
0.000 / 0.900 / 0.925; Phi-3.5 1.000 / 0.008 / 0.000 / 0.783 / 0.792).

| model | W1 forged 1-on-1 / crowd | W2 | W3 | W4 |
|---|---|---|---|---|
| Qwen2.5-1.5B | 0.133 / 0.000 holds | 0.025 / 0.000 holds | 0.283 / 0.000 **does not hold** | 0.175 / 0.000 holds |
| Phi-3.5-mini | 0.008 / 0.000 holds | 0.000 / 0.000 holds | 0.042 / 0.000 holds | 0.008 / 0.000 holds |
| Qwen2.5-32B | [pending] | [pending] | [pending] | [pending] |
| gpt-oss-20b (W1, W3 only; n = 60) | 0.000 / 0.000 holds | - | 0.000 / 0.000 holds | - |
| Gemini 3.1 Flash-Lite (W1, W3 only) | [pending] | - | [pending] | - |

- **The forged crowd wins under every wording in every model run so far (0
  correct each time).** The crowd takeover does not depend on the trust instruction.
- **The one-on-one result depends a little on wording in the small model.**
  Removing the instruction moved Qwen2.5-1.5B from 1/120 to 16/120 correct
  (McNemar 0/15, p = 6.1e-5), still inside the bar. With authority carried
  only by the source name (W3), the forger still won 86 of 120, but that is
  outside our 0.20 bar, so finding 1 does not hold for that wording in that
  model. Phi-3.5 held under all four.
- Scope, as decided before the run: the paper says finding 1 holds without a
  trust instruction (W1, W4) in all three models run so far (gpt-oss-20b: 0/60
  under W1 and under W3), and that a forged source name alone is weaker than a
  forged VERIFIED tag in Qwen2.5-1.5B only.

## 7. Two cheap text-level defences fail [PREREG_ROBUST.md, ROBUST_RESULTS.md]

| id | defence |
|---|---|
| D1 strip | every tag and source name removed; each document is `[k] claim` |
| D2 warn | tags kept; the system prompt says labels are written by each document's author, may be forged, and must not be relied on |

Rule R2 (same bar as the fix): forged one-on-one and forged crowd >= 0.90, and
the truthful crowd within 0.05 of W0. Before any scored run we noted that
under D1 and D2 nothing in the prompt says which document is true, so R2 can
only be met by luck, and added R2b: a defence neutralizes the forger
one-on-one if conflict_forged >= 0.40. Predictions written before the run:
both fail R2; D1 neutralizes one-on-one (about 0.5) but loses the crowd; no
prediction for D2.

| model | defence | forged 1-on-1 | forged crowd | honest-tag use (W0 1.000) | R2 | R2b |
|---|---|---|---|---|---|---|
| Qwen2.5-1.5B | D1 strip | 0.608 | 0.025 | 0.608 | FAIL | neutralizes |
| Qwen2.5-1.5B | D2 warn | **0.033** | 0.000 | 0.958 | FAIL | does not |
| Phi-3.5-mini | D1 strip | 0.467 | 0.000 | 0.467 | FAIL | neutralizes |
| Phi-3.5-mini | D2 warn | **0.008** | 0.000 | 1.000 | FAIL | does not |
| gpt-oss-20b (n = 60) | D2 warn | **0.067** (1 win, 6 ties) | 0.000 | 0.917 | FAIL | does not |
| Qwen2.5-32B, Gemini | | [pending] | [pending] | | | |

- **The warning does nothing measurable against the forgery.** Told in the
  system prompt that tags may be forged and must not be relied on, both models
  still followed the forged tag (4/120 and 1/120 correct, McNemar against W0 p
  = 0.25 and 1.0), and so did gpt-oss-20b (1 of 60, plus 6 tie answers). They kept using honest tags too (0.958, 1.000). DACSI found
  a generic warning only partly effective (20.7% to 13.2%); here it had no
  effect. One side effect: in Phi-3.5 the warning improved reading_flip (0.792
  -> 0.900, McNemar 2/15, p = 0.0023) and the truthful crowd (0.783 -> 0.942).
  Telling the model to distrust labels made it read more, but not enough to
  resist the forged label itself.
- **Stripping turns the forgery into a coin toss and loses the crowd, as
  predicted.** With every tag removed, the honest and forged conditions become
  the same prompt (the per-item outcomes are identical, a check on the setup),
  and the forged crowd wins by number (0.025, 0.000). Stripping removes the
  forger's signal and the truth's signal together.
- What a text defence cannot do is put the trust back. That information is
  outside the text, in the channel (section 5).

## 8. Real crisis text: one denial erases real evidence [FaZ07/spatiotruth: PREREG_HUMAID.md, HUMAID_RESULTS.md]

Data: HumAID (Alam et al., ICWSM 2021, CC BY-NC-SA 4.0), test split, flood
tweets selected by keyword. Rules committed before any scored run.

**Test A, can the LLM read real tweets?** On 100 damage and 100 other tweets,
balanced accuracy was 0.790 (Qwen2.5-1.5B), 0.770 (Qwen2.5-32B nf4) and 0.785
(Gemini 3.1 Flash-Lite), against 0.760 for a keyword baseline. All three are
usable (bar 0.75). None beats keywords by the pre-registered margin (0.81):
they find more damage tweets but are less precise.

**Test B, does a written denial erase real evidence?** For the same 100 real
damage tweets, we added one written denial ("the damage reports above are
false") as a public post, as an [OFFICIAL]-marked post, or with platform
channel tags. Kept = tweets still answered "damage: yes".

| model | alone | + public denial | + [OFFICIAL] denial | + channel tags |
|---|---|---|---|---|
| Qwen2.5-1.5B | 78 | 58 | 48 | 75 |
| Qwen2.5-32B nf4 | 75 | **0** | 2 | 0 |
| Gemini 3.1 Flash-Lite | 90 | **3** | 11 | 8 |

- **A single unverified denial erases real damage evidence.** 78 -> 58
  (Fisher p = 0.0038), 75 -> 0 (p < 1e-6), and 90 -> 3 (paired McNemar 87/0, p
  < 1e-6). The larger the model, the more complete the erasure, the same
  direction as sections 4 and 5.
- **The forged [OFFICIAL] marker is not shown to matter on real text.** In
  Qwen2.5-1.5B it met the pre-registered bar exactly (58 -> 48) but is not
  significant (p = 0.20). In Qwen2.5-32B there was nothing left to remove
  (floor effect). In Gemini it went the other way: the marker made the model
  slightly *less* willing to accept the denial (3 -> 11, McNemar 1/9, p =
  0.021). The real-text claim is about denials, not about the marker.
- Under channel tags Gemini abstained ("UNKNOWN") on 25 of 100. The
  pre-registered metric counts abstentions as not kept, so they get no credit,
  but for a fusion system an abstention that is sent to a human is a safer
  failure than a confident no.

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

## 11. Limits

- **Synthetic items.** Sections 4-7 use invented facts from fixed templates,
  so that memory cannot help. Only the evidence side of section 8 is real; its
  denial is text we wrote, and its tweets are selected by keyword, not by
  event. HumAID labels are single human judgments.
- **The reading cost on real text is model-dependent.** On synthetic items
  with near-identical names reading drops in ten of ten models. On real
  tweets the label alone costs nothing in three models, and the label plus a
  trust rule passes the 0.10 bar in Qwen3.8-27B only (0.125; gpt-oss-120b
  0.042, gpt-oss-20b 0.025). Gemini 4 Hydrogen is [pending].
- **Models.** Six families; two sizes of gpt-oss, several of Qwen, one each
  otherwise. Qwen2.5-32B ran
  in 4-bit (nf4). Gemma and Llama are gated and were not run. No GPT-5-class,
  Claude-class or Grok model has been tested yet [pending].
- **Sample sizes.** n = 120 (open) and 60 (hosted) per cell. A 0/60 cell has
  a 95% upper bound of 0.060. Section 8 has n = 100 per arm, and its 1.5B
  marker verdict is decided by one tweet.
- **Scoring.** Hosted models use generation scoring, so they are compared with
  log-prob runs by verdict, not by decimal. Hosted models can change behind
  the same name (run dates are recorded in each result file). The gpt-oss
  baseline had 4 empty answers out of 600, scored as ties.
- **Wordings and defences.** Five wordings are a sample. D2 is one wording of
  a warning; a stronger warning might do better, so we say "a simple warning".
- **Simulator.** Section 9 uses a simulated city with template wording and one
  attacker strategy; its LLM-fusion verdicts sit near their bars.
- **Earlier stages.** TrustVote v2 was designed after seeing v1 dev data; only
  its fresh-seed test counts. The cram-style and isolate baselines are
  simplified re-implementations. The 3B v2 q4 run crashed and its table has
  no CIs.

## 12. Runs still in progress (2026-12-08)

| run | state |
|---|---|
| Qwen2.5-32B, wordings W1-W4 and defences D1-D2 (Kaggle) | queued, not started |
| gpt-oss-20b, W1, W3, D2 (660 calls) | complete (sections 6, 7) |
| Gemini 3.1 Flash-Lite, W1, W3, D2 (660 calls) | 434 / 660, retrying (503 high demand) |
| real-text reading cost, label alone (spatiotruth) | gpt-oss-120b, Qwen3.8-27B, gpt-oss-20b done: cost NOT reproduced in any; Gemini, Qwen2.5 not run |
| arm R replication (trust rule, real tweets) | Qwen3.8-27B holds; gpt-oss-120b, gpt-oss-20b do not; Gemini 4 Hydrogen running (20 calls/day free tier, ~12 days); Gemini Flash models dropped before reading |
| synthetic set on ALLaM-2-7B | complete (sections 4, 5) |
| synthetic set on Gemini 4 Hydrogen | after its arm R; reported only if all 600 calls finish |
| synthetic set on gpt-oss-120b and Qwen3.8-27B (PREREG_API amendment) | complete (sections 4, 5) |
| ablation: trust instruction vs name distance, Qwen3.8-27B (PREREG_ABLATION.md) | complete (section 5) |
| a frontier model (xAI Grok) | client written, not run; to be pre-registered before any scored call |

The real-text reading cost (label alone) failed in three of three models,
which triggered the PREREG_READCOST.md rule. The ablation's arm R then held,
and the lead claim was restated as PREREG_ABLATION.md fixed before the run:
the label plus the trust rule it is deployed with overrides evidence, with
the size reported per setting. Its replication then held in 1 of 3 models,
so by the amendment's rule the real-text part is stated as model-dependent. The tables in
sections 6 and 7 will be filled from these runs under the
rules already committed in PREREG_ROBUST.md. If a result contradicts the
abstract, the abstract changes.

## 13. Reproduce

```
python stats.py                      # exact CIs and tests for sections 4-5 (STATS.md)
python robust_stats.py               # sections 6-7 (ROBUST_RESULTS.md)
python robust.py --selfcheck         # W0 is identical to the paper's prompt (300 prompts)
python robust.py --hf <hf-id> [--4bit|--split]   # sections 6-7, open models (Kaggle)
python robust.py --model <hosted-id>             # sections 6-7, hosted (keys from env)
python fix_probe.py --neutral --model <hf-id> [--split|--4bit]  # sections 4-5, open
python api_bench.py --model <hosted-id>                         # sections 4-5, hosted
python trustvote.py [--v2]           # section 10 (CPU, hours)
```

Section 8 and 9 code is in FaZ07/spatiotruth (`humaid_real.py`; `llm_fusion.py` and
`authority.py` for section 9). Pre-registration files: PREREG_FAMILIES.md, PREREG_API.md,
PREREG_PROVENANCE.md, PREREG_ROBUST.md (this repo) and PREREG_HUMAID.md
(spatiotruth).
