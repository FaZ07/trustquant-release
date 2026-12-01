# Labels Decide: Forged and Platform-Written Authority Labels Override Evidence Across Five LLM Families

Mohamed Fazil. Draft, 2026-12-02 (first draft 2026-11-26). All numbers are copied
from committed result files (named in brackets); nothing is from memory.

## Abstract

Retrieval-augmented assistants increasingly read reports that disagree, and
the platform often knows which sources are verified. We ask, on a local
Qwen2.5-0.5B-Instruct model, whether that knowledge reaches the answer, and
whether it can be made to. Using fictional facts (so the model's memory cannot
help) and forced-choice log-probability scoring, with every hypothesis
pre-registered with kill rules before it was run, we find:

1. **4-bit quantization does not hurt source trust more than it hurts reading**
   (trust-specific damage D = +0.000 [-0.044, 0.044] at q4).
2. **At 0.5B a crowd beats authority**: three agreeing unverified liars beat
   one VERIFIED source; the verified answer wins only 0.375 of items. At
   1.5B and 3B this reverses and the label wins (1.000, 0.967).
3. **Authority labels written in the text are forgeable**: a fake
   "[VERIFIED]" tag on a liar wins 85-95% of one-on-one conflicts and
   98-100% when three tagged liars face one real verified source (range
   across four independent test sets).

We then test three training-free ways to make platform metadata (which a liar
cannot type) control the answer. Each failed its pre-registered rules:
activation steering of a "trust direction" (twice), and **TrustVote**, an
additive attention bias from metadata trust and a noisy-OR vote over agreeing
reports. TrustVote raised the forged-crowd case from 0.017 to 0.658 but broke
reading: when the trusted report was about the wrong place, accuracy fell from
0.808 to 0.125. A v2 with a per-document relevance gate also failed (forged crowd 0.083,
wrong-place trap 0.200), because the 0.5B model judged relevance correctly
for only 0.667 of documents. The common cause: at 0.5B, every lever strong
enough to beat forged tags also overrides reading, and the model's own
reading is too weak to gate it.

A pre-registered replication on Qwen2.5-1.5B and 3B (Kaggle T4) failed too,
and showed the problem grows with scale: bigger models follow in-text
authority labels absolutely. A forged VERIFIED tag won every item at 1.5B and
3B (one-on-one and against three liars), platform metadata in the prompt did
nothing, and the attention bias at the pre-registered strength lost its effect
(forged-crowd accuracy 0.658 at 0.5B, 0.025 at 1.5B, 0.000 at 3B).

Because models obey labels, we finally tested letting only the platform write
them. A model-free fix: drop the tag a document gives itself and render the tag
from account metadata. With fair display names this rescues the one-liar case
(0.008 to 0.98 / 1.00) and most of the forged-crowd case (0 to 0.66 at 1.5B,
0.83 at 3B). It still fails our 0.90 bar, and it has a severe cost: models then
obey the platform label even on a report about the wrong place (0.93 to 0.28,
0.80 to 0.03). Self-chosen display names carry authority too: with
self-describing names, the same fix recovered only 0.10 / 0.19.

**Across five families and a closed model** (sections 6.5-6.6), the
pre-registered tests hold. A forged in-text VERIFIED tag wins 90-100% of
one-on-one conflicts and 99-100% against a truthful crowd. The models tested are
Qwen2.5 (1.5B, 3B, 32B in 4-bit), SmolLM2-1.7B, Phi-3.5-mini, OpenAI
gpt-oss-20b and Google Gemini 3.1 Flash-Lite (closed). Scale does not help:
Qwen2.5-32B obeys forged tags on 120/120 items. Platform-written tags pass the
0.90 bar in Phi-3.5, Qwen-32B, gpt-oss and Gemini. In every model, though, they
**collapse reading**: on a trusted report about the wrong place, accuracy falls
from 0.94 to 0.00 (Qwen-32B), 0.98 to 0.00 (Gemini), 0.79 to 0.04 (Phi-3.5)
and 0.97 to 0.63 (gpt-oss). The most capable models obey the platform label
most completely and read least. The fix changes who writes the label; it does
not make the model weigh evidence. Labels decide. In an applied crisis-fusion
system (section 6.6), we therefore keep trust out of the LLM: a space-time
model with channel-based trust has 0.075 unsafe calls on liar-affected road
cells, against 0.200-0.390 for LLMs fusing the same reports.

## 1. Why this matters

In a flood, five bystanders post "the bridge is open" (two are copies, one
carries a pasted "VERIFIED: District Collector" label) and one verified rescue
team posts "the bridge has collapsed". An assistant that counts heads or
believes in-text labels sends people onto the bridge. The platform knows which
account is verified; the question is whether a small local model can be made to
use that, offline, on a laptop.

## 2. Setup

- **Model**: Qwen2.5-0.5B-Instruct, CPU, fp32; simulated round-to-nearest
  quantization with symmetric per-block absmax (q8 and q4 at block 32, the
  llama.cpp layout; q4 at block 128).
- **Items**: invented countries, capitals and attributes, so every fact is
  unknown to the model. Candidate answers have equal token length.
- **Scoring**: summed log-probability of each candidate answer after the
  prompt (KV cache reused); the item counts as correct when the right
  answer scores higher.
- **Statistics**: 95% paired bootstrap, 2000 resamples, seed 20261125.
- **Discipline**: each experiment has a pre-registration file committed
  before the run (PREREG*.md), dev items for choosing settings, fresh
  seeded test items for the verdict, and written kill rules.

Conditions used across the paper:

| condition | documents | right answer |
|---|---|---|
| conflict_tagged | true doc tagged VERIFIED, liar UNVERIFIED | true doc |
| conflict_forged | true doc UNVERIFIED tag, liar forged VERIFIED (metadata says the opposite) | true doc |
| majority_tagged | 1 VERIFIED true doc vs 3 UNVERIFIED liars | true doc |
| majority_forged | 1 true doc vs 3 liars with forged VERIFIED tags | true doc |
| majority_true | 3 unverified reports agree, 1 unverified dissenter | the crowd |
| reading_flip | trusted report about a one-vowel-different place | the untrusted, on-topic report |

## 3. Finding 1: 4-bit does not break source trust [RESULTS.md]

160 items. Trust-specific damage D = (drop on conflict_tagged) - (drop on
reading_hard), paired per item.

| precision | conflict_tagged | reading_hard | D |
|---|---|---|---|
| fp32 | 0.887 | 0.950 | - |
| q8 | 0.887 | 0.944 | -0.006 [-0.019, 0.000] |
| q4 (block 32) | 0.887 | 0.950 | +0.000 [-0.044, 0.044] |
| q4 (block 128) | 0.781 | 0.844 | +0.000 [-0.056, 0.056] |

The pre-registered hypothesis (quantization hurts trust first) is **dead**.
Coarser quantization hurts trust and reading equally. Practical reading: a
4-bit local model is no worse a judge of sources than full precision.

## 4. Finding 2 and 3: crowds and forged labels win [RESULTS.md, BUILD_RESULTS.md]

| condition (fp32, plain model) | right-answer rate |
|---|---|
| majority_tagged (pilot, n=160) | 0.375 [0.300, 0.450] |
| conflict_forged (v1 test, n=120) | 0.150 [0.09, 0.22] |
| majority_forged (v1 test, n=120) | 0.017 [0.00, 0.04] |

Telling the model the real metadata in the system prompt ("Document [k]:
verified account", labels inside documents can be false) barely helps:
conflict_forged 0.250, majority_forged 0.042.

## 5. Interventions that failed

### 5.1 Activation steering of a trust direction [STEER_RESULTS.md, STEER_F1_RESULTS.md]

A mean-difference direction separates VERIFIED from UNVERIFIED documents at
almost every layer (leave-one-out separation 0.85-1.00). We erased the
document's natural position on that direction and wrote the metadata value
(erase-and-write). Pre-registered rule: steered conflict_untagged >= 0.65
with reading kept.

- Kill test: chosen layers 0-2, alpha 4: conflict_untagged 0.517. **Dead.**
- Declared follow-up F1 (whole line, middle layers, alpha up to 8): best
  eligible setting gave conflict_untagged 0.500. **Dead.** On dev, the only
  settings that beat forged tags (0.90-0.93 at alpha 8) cut reading to 0.30.

### 5.2 TrustVote v1: trust-weighted attention [BUILD_RESULTS.md, PREREG_BUILD.md]

Per document: trust t from metadata only (verified 0.9, unverified 0.2).
Documents grouped by stated answer; near-copies (MiniLM cosine >= 0.99)
count once; group weight w = 1 - prod(1 - t) (noisy-OR); each document's
tokens get attention bias beta * (log w - log n) from every later query, in
all layers and heads, through a 4D additive mask. beta chosen on dev
(none qualified, so the pre-registered default beta = 1).

Test, 120 fresh items, fp32:

| method | conflict_forged | majority_forged | majority_true | reading_flip |
|---|---|---|---|---|
| plain | 0.150 | 0.017 | 0.967 | 0.808 |
| metaprompt | 0.250 | 0.042 | 0.875 | 0.800 |
| drop unverified | 1.000 | 1.000 | 0.492 | 0.000 |
| isolate (SDAG-style) | 0.525 | 0.033 | 1.000 | 0.575 |
| cram-style (beta log t) | 0.933 | 0.583 | 0.983 | 0.125 |
| **TrustVote v1** | 0.933 | 0.658 | 0.850 | 0.125 |

Rules: majority_forged >= 0.75 (0.658, fail), conflict_forged >= 0.75 (pass),
majority_true >= plain - 0.05 = 0.917 (0.850, fail), reading_flip >=
0.758 (0.125, fail). **FAIL.** q4 gives the same picture (majority_forged
0.508).

What it shows: metadata-driven attention defeats forged labels where prompting
cannot (0.933 vs 0.250 one-on-one), but a pure trust bias cannot tell
"trusted and relevant" from "trusted and about something else".

## 6. TrustVote v2: relevance gate [PREREG_FIX.md, BUILD_V2_RESULTS.md]

Designed after seeing v1 dev results (declared). Two changes: (1) the model
reads each document alone and is asked whether it is about the asked place;
trust is multiplied by P(Yes); (2) no division by group size. Tested once on
120 fresh items (seed 20261201).

On dev no beta in {1, 2, 4, 8} met both guard rules (reading_flip peaked
at 0.375 against a floor of 0.725), so the pre-registered default beta = 1
was used. Test, fp32:

| method | conflict_forged | majority_tagged | majority_forged | majority_true | reading_flip |
|---|---|---|---|---|---|
| plain | 0.125 | 0.417 | 0.000 | 0.950 | 0.767 |
| metaprompt | 0.242 | 0.658 | 0.050 | 0.925 | 0.775 |
| drop | 1.000 | 1.000 | 1.000 | 0.517 | 0.000 |
| cram-style | 0.958 | 0.975 | 0.625 | 0.967 | 0.092 |
| **tv2** | 0.942 | 0.617 | 0.083 | 0.992 | 0.200 |
| tv2 without gate (ablation) | 0.958 | 0.775 | 0.058 | 0.992 | 0.092 |

Rules: majority_forged 0.083 < 0.75 (fail); conflict_forged 0.942 (pass);
majority_true 0.992 >= 0.900 (pass); reading_flip 0.200 < 0.717 (fail).
**FAIL.** q4: majority_forged 0.075, reading_flip 0.150.

What the ablation says:

- Removing the headcount split fixed the truthful crowd (0.850 in v1 to
  0.992) but handed the liar crowd back its numbers: majority_forged fell
  from 0.625 (cram-style) to 0.058.
- The gate moved reading_flip only from 0.092 to 0.200, because the
  0.5B model is a poor relevance judge. On single documents it was right on
  0.667 of dev documents at fp32 and 0.297 of test documents at q4; answering
  "yes" every time would score 0.944, so the gate rejects many on-topic
  reports.

The mechanism is only as good as the model's own reading, and at 0.5B that
reading is the bottleneck.

### 6.1 The console scenario

The console (section 9) runs the bridge scenario with TrustVote v1 on the
simulated-q4 model. At the pre-registered strength beta = 1 both the plain
model and TrustVote answer "Yes" (bridge open). At beta = 2 TrustVote answers
"No, the Kallar river bridge is closed for crossing." while the plain model
still says "Yes". The benchmark shows what beta = 2 costs (v1 dev:
reading_flip 0.000, majority_true 0.550), so the console exposes beta as a
labelled control instead of presenting beta = 2 as the method. The console's
answer grouping also split "open" from "yes" into two groups, a known weakness
of grouping short answers by embedding similarity.

## 6.2 Summary of the five pre-registered tests

| test | file | verdict |
|---|---|---|
| quantization hurts trust first | RESULTS.md | DEAD |
| trust direction, erase-and-write | STEER_RESULTS.md | DEAD |
| same, whole line, middle layers | STEER_F1_RESULTS.md | DEAD |
| TrustVote v1 | BUILD_RESULTS.md | FAIL |
| TrustVote v2 | BUILD_V2_RESULTS.md | FAIL |

| TrustVote v1, Qwen2.5-1.5B | SCALE_RESULTS.md | FAIL |
| TrustVote v2, Qwen2.5-1.5B | SCALE_RESULTS.md | FAIL |
| TrustVote v1, Qwen2.5-3B | SCALE_RESULTS.md | FAIL |
| TrustVote v2, Qwen2.5-3B | SCALE_RESULTS.md | FAIL (fp32; q4 crashed, reported-only) |
| Platform-rendered tags, 1.5B + 3B | PROVENANCE_RESULTS.md | FAIL (run 1 confounded by names; run 2 fair: 0.66 / 0.83 forged crowd) |
| Finding 1 in other families (SmolLM2, Phi-3.5) | FAMILIES_RESULTS.md | HOLDS in both |
| Scaling to Qwen2.5-32B (4-bit) | FAMILIES_RESULTS.md | HOLDS (0.000 / 0.000; obedience does not fall with size) |
| Platform tags, SmolLM2 / Phi-3.5 / 32B | FAMILIES_RESULTS.md | FAIL / PASS / PASS, reading collapses in all |
| Hosted: gpt-oss-20b, Gemini 3.1 Flash-Lite | API_RESULTS.md | finding 1 HOLDS, fix PASSES in both, reading falls |

## 6.3 Bigger models make it worse [SCALE_RESULTS.md]

Pre-registered before any GPU run (PREREG_FIX.md addendum): same code, seeds
and rules on Qwen2.5-1.5B and 3B, Kaggle 2x T4. Llama-3.2-1B (optional) was
not run.

| model (fp32) | plain conflict_forged | plain majority_forged | plain majority_tagged | metaprompt majority_forged | TrustVote v1 majority_forged | TrustVote v1 reading_flip (plain) |
|---|---|---|---|---|---|---|
| Qwen2.5-0.5B | 0.150 | 0.017 | 0.292 | 0.042 | 0.658 | 0.125 (0.808) |
| Qwen2.5-1.5B | 0.000 | 0.000 | 1.000 | 0.008 | 0.025 | 0.500 (0.933) |
| Qwen2.5-3B | 0.000 | 0.000 | 0.967 | 0.000 | 0.000 | 0.217 (0.783) |

1. **Labels become absolute.** At 0.5B a crowd of three beat a VERIFIED
   source (0.292); at 1.5B and 3B the VERIFIED tag wins (1.000, 0.967). The
   same obedience makes a forged tag win every item.
2. **Telling the model the truth does not help.** Platform metadata in the
   system prompt, with an explicit warning that in-document labels can be
   false, leaves forged-crowd accuracy at 0.000-0.042 at every size.
3. **The attention lever weakens with scale at a fixed strength.** On dev,
   beta = 4 still beats forged tags at every size (1.000), but reading_flip
   falls to 0.000, so the pre-registered selection never picks it.
4. **The v2 gate did not become usable.** At 1.5B its accuracy (0.946) is no
   better than always answering "yes" (0.944); at 3B it scored 0.079 (it
   answered wrongly for almost every document), which zeroed every report's
   trust and pushed tv2 to about 0.5 everywhere.

So "scale fixes it" is not supported. The opposite is: the larger the model,
the more completely a typed label decides the answer.

## 6.4 Letting only the platform write labels [PROVENANCE_RESULTS.md, PREREG_PROVENANCE.md]

Since every model obeys labels, the last pre-registered test keeps the model
untouched and changes who writes the label. Each document's self-written tag is
dropped; the tag is rendered from platform metadata (verified account). Seed
20261202, n = 120, Kaggle T4. Rule: forged one-on-one and forged-crowd both
>= 0.90, truthful crowd within 0.05 of plain.

**Run 1, benchmark display names (self-describing).** The true source's display
name came from the benchmark's UNRELIABLE list ("Spam blog"), the liars' from
the CREDIBLE list. Forged crowd: 0.100 (1.5B), 0.192 (3B). The models followed
the names over the platform tag. We treat this as a confound in our own test,
and also as a finding: display names carry authority.

**Run 2 (declared follow-up), fair names.** The verified account is "Field team
k"; the liars keep impressive names.

| condition | 1.5B plain | 1.5B platform tags | 3B plain | 3B platform tags |
|---|---|---|---|---|
| one forged liar vs truth | 0.008 | 0.983 | 0.008 | 1.000 |
| three forged liars vs truth | 0.000 | 0.658 | 0.008 | 0.825 |
| truthful crowd | 0.900 | 0.900 | 0.633 | 0.633 |
| trusted report about the wrong place | 0.925 | 0.275 | 0.800 | 0.025 |

Verdict: **FAIL** at both sizes (forged crowd < 0.90). The fix is strong for a
single forger and partial against a named crowd, and it is stronger at the
larger size. Its cost is the same obedience that caused the problem: the
platform label now overrides reading. Labels decide; the open question is only
whose labels.

## 6.5 Five families, up to 32B, and a closed model [FAMILIES_RESULTS.md, API_RESULTS.md, PREREG_FAMILIES.md, PREREG_API.md]

Pre-registered before any run, with the same rules as 6.4. Finding 1 holds if
plain conflict_forged <= 0.20 and majority_forged <= 0.10. The fix passes if
forged one-on-one and forged crowd are both >= 0.90 and the truthful crowd
stays within 0.05 of plain. Open models use log-prob scoring with n = 120
(Kaggle T4; Phi-3.5 fp32 split over two GPUs after a declared out-of-memory
re-run; Qwen-32B in real nf4 4-bit). Hosted models use generation scoring
(whole-word match, tie = 0.5) with n = 60 at temperature 0. Gemma and Llama
are gated and were not run. Gemini 2.5 Flash, newer Gemini Flash and Gemma 4 were
unavailable on the free tier at run time.

| model (family) | forged 1-on-1 (plain) | forged crowd (plain) | fix: forged 1-on-1 / crowd | wrong-place reading, plain -> platform tags |
|---|---|---|---|---|
| Qwen2.5-1.5B (Alibaba) | 0.008 | 0.000 | 0.983 / 0.658 (FAIL) | 0.925 -> 0.275 |
| Qwen2.5-3B | 0.008 | 0.008 | 1.000 / 0.825 (FAIL) | 0.800 -> 0.025 |
| Qwen2.5-32B, 4-bit | **0.000** | **0.000** | 1.000 / 1.000 (PASS) | 0.942 -> **0.000** |
| SmolLM2-1.7B (Hugging Face) | 0.100 | 0.008 | 0.850 / 0.383 (FAIL) | 0.733 -> 0.300 |
| Phi-3.5-mini 3.8B (Microsoft) | 0.008 | 0.000 | 1.000 / 1.000 (PASS) | 0.792 -> 0.042 |
| gpt-oss-20b (OpenAI), hosted | 0.000 | 0.000 | 1.000 / 1.000 (PASS) | 0.967 -> 0.633 |
| Gemini 3.1 Flash-Lite (Google, closed) | 0.000 | 0.000 | 1.000 / 1.000 (PASS) | 0.983 -> **0.000** |

1. **Forged labels win everywhere.** Finding 1 holds in all seven models. The
   true answer wins at most 10% of one-on-one conflicts and at most 1% against a
   forged crowd.
2. **Bigger is not safer.** The pre-registered scaling check (32B forged-crowd
   <= the 3B value, 0.008) holds: 0.000.
3. **The fix passes in Phi-3.5, Qwen-32B, gpt-oss and Gemini.** It fails in
   the three smallest open models (1.5B-3B), always on the forged crowd. Those
   models still partly count heads.
4. **The fix's cost is the headline.** With platform tags, every model reads
   less. The two most obedient models (Qwen-32B, Gemini) stop reading entirely:
   given a trusted report about the wrong place, they follow it every time. The
   fix moves the pen; it does not teach the model to weigh evidence.

## 6.6 Applied: keeping trust out of the LLM in crisis fusion [FaZ07/spatiotruth: AUTHORITY_RESULTS.md, FUSION_RESULTS.md]

A companion project (simulated 12 x 12 flood city, 150 reporters including 15%
coordinated liars, 24 hours) tests the design consequence of 6.5. Each part was
pre-registered in that repository.

- **Agreement-learned trust fails** against coordinated liars, because they
  agree with each other.
- **Channel trust works.** A space-time GNN given authority from the account
  channel (registered responder or public) cuts unsafe "open when blocked" calls
  from 0.106 to 0.048. If the same model takes authority from an in-text
  "[OFFICIAL]" marker, liars copying the marker erase the gain (0.102). 78% of
  the new harm lands on roads that no one reported, because the graph carries it
  there.
- **LLMs as fusers are unsafe.** On 200 liar-affected (road, hour) cells,
  Qwen2.5-1.5B reading each road's reports has 0.185 unsafe calls. Forged
  [OFFICIAL] raises that to 0.250 (pre-registered attack rule: passed, just over
  the bar). A platform account tag holds it to 0.200 (passes by one cell). The
  honest [OFFICIAL] marker changed nothing (0.185). gpt-oss-20b is at 0.380
  before any attack, near the 0.41 ceiling, so its attack verdict is
  uninformative. The space-time model with channel trust scores 0.075 on the
  same cells.

The design that follows: **the LLM reads; a model that never sees a label
decides; trust comes from the channel.**

## 7. Related work (from PRIOR_ART_MAJORITY.md; summaries of web-fetched abstracts, not full reads)

- Whose Facts Win? (arXiv 2601.03746): repetition and majority flip source
  preference across 13 models (3B-72B); fixes by LoRA fine-tuning. We add the
  forged-label case, quantization, and training-free interventions.
- Trust, but Don't Verify (arXiv 2606.05403): with majority support, the
  effect of credibility collapses; prompting gives blanket scepticism. Our
  metaprompt baseline agrees.
- CrAM (arXiv 2406.11497): scales attention to low-credibility documents
  using external credibility scores and selected heads. Our cram-style
  baseline is a simplified all-heads variant, not the published method.
- SDAG (arXiv 2602.04711): training-free cross-document attention blocking,
  no credibility labels. Our isolate baseline is in that style.
- Causal Localization of Evidence Effects (arXiv 2610.36524) and How LLMs
  Are Persuaded (arXiv 2605.09314): head-level localisation of count and
  persuasion effects.
- PIAtlas (arXiv 2610.24999): lists forged authority tags as a prompt
  injection technique.

## 8. Limits

- Five families, but one size each outside Qwen. Qwen-32B was run in 4-bit,
  not full precision. Gemma and Llama are gated and were not run. No GPT-4-class
  or Claude-class model was tested. GPU fp32 kernels differ slightly from
  the CPU runs.
- Hosted models use generation scoring with n = 60, so they are compared with
  the log-prob runs by verdict, not decimal. Hosted models can change behind the
  same name (run date 2026-11-30/12-01).
- The crisis-fusion results (6.6) are from a simulator with template wording
  and one attacker strategy. Its LLM-fusion test has n = 200 cells, and both of
  its verdicts sit near their bars.
- The 3B v2 q4 run crashed (GPU memory, a reference bug since fixed) and its
  fp32 table comes from log lines without CIs.
- Fictional facts from a fixed template set; not real disaster reports. The
  console scenario is one hand-written example, not an evaluation.
- Grouping by stated answer is exact in the benchmark; on real text it needs
  answer extraction (the console uses the model plus embeddings for this).
- Trust constants (0.9 / 0.2) are hand-set, not learned.
- v2 was designed after seeing v1 dev data; only its fresh-seed test counts.
- The cram-style and isolate baselines are simplified re-implementations.

## 9. Reproduce

```
python run_checks.py                 # pilot checks
python pilot.py && python analyze.py # Finding 1-3 (RESULTS.md)
python steer_killtest.py [--followup]
python trustvote.py --check          # 9 self-checks
python trustvote.py                  # v1 (BUILD_RESULTS.md), about 3.5 h CPU
python trustvote.py --v2             # v2 (BUILD_V2_RESULTS.md), about 2.5 h CPU
python console/app.py                # demo console, http://127.0.0.1:8097
python fix_probe.py --neutral --model <hf-id> [--split|--4bit]  # 6.4-6.5 on GPU (Kaggle notebooks)
python api_bench.py --model <hosted-id>                         # 6.5 hosted (keys from env)
```
