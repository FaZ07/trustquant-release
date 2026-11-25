# Prior art: "one verified source vs a majority of liars" (searched 2026-11-25)

Question: has anyone (a) located the attention heads that let a majority of
unreliable documents override one reliable source, and (b) fixed it at
inference time without training?

Short answer: nobody has done exactly (a)+(b), but every piece exists
separately. The gap is narrow.

| paper | behaviour (majority vs credibility) | locates heads | inference-time fix |
|---|---|---|---|
| Whose Facts Win? (arXiv 2601.03746, ACL 2026) | YES: 13 models 3B-72B, fictional entities, repetition and majority flip source preference; prompting insufficient | no | no: LoRA fine-tuning (up to 79.2% bias reduction) |
| Causal Localization of Evidence Effects (arXiv 2610.36524) | count effect only, no credibility labels, symbols | YES: 1-12 heads remove 65.5-91.6% of the count effect (Pythia-410M) | no |
| Trust, but Don't Verify (arXiv 2606.05403) | consensus gating: with majority support, causal effect of credibility collapses to near zero | partly: "a small set of late-layer heads", but MLPs dominate heads by 44-8x | no (prompting only; suggests training changes) |
| How LLMs Are Persuaded (arXiv 2605.09314) | persuasion appeals, not majority, not source tags | YES: patch clean->persuaded, single "decision heads" restore up to +65.7 pts | YES: rank-2 update to decision heads' key projections, +12-41 pts |
| CrAM (arXiv 2406.11497, AAAI 2025) | misinformation docs, majority-poisoned case not tested | YES (causal tracing) | YES: scale attention to low-credibility docs, needs external credibility scores |

## What is left for us

Locate the heads where *headcount* overrides *the model's own reading of
source tags*, and fix it training-free, beating prompting on fresh items
without hurting reading. Differences from each neighbour:

- vs Whose Facts Win: mechanism + no fine-tuning.
- vs 2610.36524: credibility vs count conflict, plus a fix.
- vs 2605.09314: different behaviour (majority, not persuasion); we must
  check whether our heads ARE their decision heads (if yes, our result is a
  replication, say so).
- vs CrAM: no external credibility scores; the model reads tags itself.

## Risks found

- 2606.05403 says MLPs, not heads, carry most of the signal in Qwen 32B. If
  that holds on Qwen 0.5B, the head-level step will come back DEAD.
- The field is moving monthly (three of these are from May-Oct 2026).
- Our fp32 majority result (0.375) only reproduces Whose Facts Win; it is
  not a finding on its own.

## Method details read via web-fetch summaries; middle sections of
2601.03746, 2610.36524 and 2605.09314 were summarised, not read verbatim.
