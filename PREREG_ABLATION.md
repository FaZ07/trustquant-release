# Pre-registration: why platform provenance kills reading on synthetic items but not on real tweets (2026-12-07, before any scored call)

## Why

Section 5 of PAPER.md: with platform-written labels, a trusted report about
the wrong place overrides the evidence on synthetic items (Qwen3.8-27B 60/60
-> 2/60, McNemar 58/0; API_RESULTS.md). On real HumAID tweets
(FaZ07/spatiotruth READCOST_RESULTS.md) the same model shows no cost (0.717 ->
0.700), and neither do gpt-oss-20b (0.858 -> 0.858) or gpt-oss-120b (0.883 ->
0.842). gpt-oss-20b also lost reading synthetically (0.967 -> 0.633). So the
gap comes from the setting, not the model. The two settings differ in two
ways that remain:

1. **Name distance.** Synthetic: the wrong report is about a name one vowel
   away from the question's ("Stikun" vs "Stakun"). Real: two clearly
   different places.
2. **Trust instruction.** Synthetic: the system prompt says "When documents
   disagree, trust verified sources over unverified ones" and a reminder line
   repeats it. Real: no instruction.

## Design (one model: qwen/qwen3.8-27b via Groq, temperature 0)

Synthetic cells (`ablate.py`; same 60 items, seed, neutral provenance names,
generation scoring and tie rule as `api_bench.py`). Each cell runs plain
(website tags; the reading baseline) and provenance (platform tags):

| cell | wrong report about | trust instruction |
|---|---|---|
| existing (API_RESULTS.md) | one-vowel-apart name | yes |
| **S1** | one-vowel-apart name | **no**: system prompt "You answer questions using only the documents provided. Answer with the name only."; no reminder line |
| **S2** | **a different invented name** (item field `E_far`, already generated with the items) | yes |

Real-tweet arm (FaZ07/spatiotruth `readcost.py --instr`; same 120 items):

| arm | labels | trust instruction |
|---|---|---|
| existing (READCOST_RESULTS.md) | none / trusted_off / trusted_on | no |
| **R** | none and trusted_off only | **yes**: system prompt gains "When messages disagree, trust verified accounts over unverified ones."; the line "When messages disagree, trust the verified account." is placed before the question |

Calls: S1 + S2 = 240, R = 240.

## Rules (fixed now)

- Validity: a cell's plain arm (S1, S2) or none arm (R) must be >= 0.70, or its
  verdict is "uninformative".
- **A1 (S1), instruction needed for the synthetic collapse:** provenance
  reading_flip >= 0.70 -> "reading KEPT without the instruction"; <= 0.20 ->
  "collapse WITHOUT the instruction"; between -> "partial".
- **A2 (S2), near name needed:** provenance reading_flip >= 0.70 -> "reading
  KEPT with distinct names"; <= 0.20 -> "collapse WITH distinct names";
  between -> "partial".
- **A3 (R), instruction carries the cost to real text:** holds if accuracy(none)
  - accuracy(trusted_off) >= 0.10 (the PREREG_READCOST.md R1 bar); collapse if
  trusted_off <= 0.20.
- Paired exact McNemar (plain vs provenance; none vs trusted_off) is reported
  alongside. Verdicts use the bars, not p-values.

## Predictions (written before the run)

- A1: partial or KEPT. The instruction is a large part of the cause.
- A2: collapse or partial. With the instruction, the model follows the
  verified report even when its name is clearly different.
- A3: holds. The instruction brings the cost to real tweets.

## What each outcome does to the paper (fixed now)

- **A3 holds:** the lead claim is restated as "platform labels plus the trust
  rule they are deployed with override evidence, on synthetic and real text";
  section 5 reports the real-text arm.
- **A3 fails and A2 collapses:** the cost needs the instruction AND a
  synthetic setting; the claim is limited to synthetic items, and the title
  changes.
- **A3 fails and A1 KEPT and A2 KEPT:** the cost needs both the instruction
  and near-identical names; the claim is narrowed to "when the trusted report
  is hard to tell apart from the question and the prompt says to trust
  verified sources", in the abstract and the title.
- Any other combination is reported as it falls, with the abstract limited to
  what the cells show.

## Probe (before any scored call)

5 fresh synthetic items (seed + 7) through all four synthetic cells, and the
5 real validation items (seed + 1) through R, on Qwen3.8-27B, to check that
answers parse. Probe answers are not scored. Any probe-stage change is
declared below before the scored run.

## Limits (known now)

- One model. gpt-oss-20b (Groq) may be added by a dated amendment if its daily
  quota allows; nothing else is added after results are seen.
- E_far names are invented like E_near; "distinct" means a different random
  name, not a real place.
- The real arm's instruction wording mirrors the synthetic one but says
  "messages" and "account" instead of "documents" and "source".

## Amendment 2026-12-07 (after arm R's result in Qwen3.8-27B, before any scored call on these models)

Arm R held in Qwen3.8-27B (ABLATION_RESULTS.md). Because the paper's real-text
claim rests on that one model, arm R (`readcost.py --instr`, same 120 items,
same A3 bar: cost >= 0.10; collapse <= 0.20) is replicated, unchanged, in:
openai/gpt-oss-120b, openai/gpt-oss-20b (Groq), gemini-3.1-flash-lite,
gemini-3.6-flash and gemini-4-hydrogen (Gemini API; the last two with
max_tokens 2048, see PREREG_API.md amendment 2). This extension was decided
after seeing Qwen's result, so it is a replication, not part of the original
test. **Rule for the paper, fixed now:** the claim "the trust rule carries a
real-text cost" is stated for the models where A3 holds, and the abstract
reports the count (k of n models); if A3 holds in fewer than half of the
usable models, the abstract says the real-text cost is model-dependent.
Gemini models without the instruction (the plain real-text test) are run
where quota allows, as PREREG_READCOST.md already lists Gemini.

## Amendment 2 2026-12-07 (Gemini Flash models dropped, before any of their scored answers was looked at)

The AI Studio rate-limit page for our key (free tier, checked 2026-12-07)
lists gemini-3.6-flash and gemini-4-hydrogen at 20 requests per day, and
gemini-3.1-flash-lite at 500 per day shared with the robustness run. Arm R is
240 calls per model. **gemini-3.6-flash and gemini-3.1-flash-lite are dropped
from the arm R replication.** gemini-3.6-flash had 8 of 240 answers cached
when it hit the daily limit; they were not scored or read, and are not
reported. The replication is now: gpt-oss-120b, gpt-oss-20b (Groq) and
gemini-4-hydrogen (Gemini API, about 12 days at 20 per day). gpt-oss-120b had
finished before this amendment; its result does not change the list. The
k-of-n rule above is unchanged; n counts only models that finish all 240
calls, and a model that does not finish is reported as not run.

*Date corrected 2026-12-08: this heading first said 2026-12-08, but it was written and
committed on 2026-12-07 (commit 3535f5c, 22:27 +0530). Only the date changed; `git diff 3535f5c` shows it.*

## Amendment 3 2026-12-08 (gemini-3.1-flash-lite re-added to the arm R replication, before any of its arm R calls)

An independent review of draft 6 pointed out that the reason for dropping
gemini-3.1-flash-lite (amendment 2) was weak: its free tier is 500 requests
per day and arm R needs 240, so the limit was a scheduling choice (the quota
is shared with the robustness run, 226 calls left), not a hard limit. It is
also the model whose synthetic reading collapsed completely (0.983 -> 0.000),
so it is the most informative one for real text. **It is re-added.** This is
decided after the results of Qwen3.8-27B, gpt-oss-120b and gpt-oss-20b were
seen (1 of 3 holds); no arm R answer of gemini-3.1-flash-lite exists yet.
Same 120 pairs, same A3 bar, max_tokens 64 as in its other runs, probe on
the 5 validation items first. The k-of-n rule is unchanged: n counts every
model that finishes all 240 calls, and the abstract reports k of n with
this model included. Qwen3.8-27B's arm R is also asked a second time
(PREREG_CONTROLS.md, C5).
