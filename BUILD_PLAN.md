# Build plan: trust-weighted attention + disaster console

Written 2026-11-25 after the activation trust channel died twice
(STEER_RESULTS.md, STEER_F1_RESULTS.md).

## What we already know (measured, committed)

1. 4-bit (block 32) does not hurt source trust more than reading (pilot, DEAD for the original hypothesis).
2. Three agreeing liars beat one VERIFIED source at full precision (0.375).
3. In-text tags are forgeable: a fake VERIFIED tag wins 87-95% of conflicts, 100% with three liars.
4. Writing trust into hidden states fails on 0.5B: the strength that beats forged tags also wrecks reading.

So trust must come from **metadata, outside the text**, and must act on
**how much each document is read**, not on what the model thinks of it.

## The wheel: TrustVote attention (training-free)

For each question, documents are grouped by the answer they support, then
every token of a document gets an additive attention bias from metadata only.

1. **Trust per report** from metadata, never from text:
   t_i = base(source class) x age decay x distance factor. Fixed before any test:
   verified 0.9, unverified 0.2; half-life and distance scale set once in the
   pre-registration. This is the "spatiotemporal" part of the title.
2. **Group agreeing reports** with sentence embeddings (all-MiniLM-L6-v2,
   already cached): reports whose claims agree form one cluster; near-copies
   (cosine above a fixed threshold) collapse to one report, so a pasted rumour
   counts once.
3. **Noisy-OR cluster weight:** w_c = 1 - product over reports in c of (1 - t_i).
   Independent weak reports add up but saturate:
   3 unverified -> 1 - 0.8^3 = 0.488; 1 verified -> 0.9; 1 unverified -> 0.2.
   So a verified report beats a liar crowd (0.9 > 0.488), and a truthful crowd
   beats a lone unverified dissenter (0.488 > 0.2).
4. **Attention bias:** every token of a document in cluster c gets
   b = log(w_c) - log(n_c) on all queries after the documents, at every layer,
   through a 4D additive attention mask. Checked 2026-11-25: Qwen (sdpa)
   accepts it; zero bias gives identical logits.

Why this is not CrAM/SDAG/Whose Facts Win: no training, no outside credibility
model, trust from metadata a liar cannot type, and the headcount is turned into
a calibrated vote (noisy-OR) instead of being silenced.

## Test (extends the existing benchmark)

New conditions: **majority_true** (three unverified reports agree on the right
answer, one unverified dissenter, no verified source) and the forged-tag
conditions from the kill test. Same fictional items, forced choice, fresh seed,
160 items, at fp32 and q4.

Methods compared: plain; prompting; drop unverified documents; SDAG-style
document isolation (block cross-document attention); CrAM-style scaling
(bias = log t_i per document, no grouping); **TrustVote**.

Pre-registered success (written into PREREG_BUILD.md before any run):

| condition | rule for TrustVote |
|---|---|
| majority_forged (3 forged liars vs 1 real verified) | >= 0.75 |
| conflict_forged | >= 0.75 |
| majority_true (truthful crowd) | >= plain - 0.05 |
| reading_hard | >= plain - 0.03 |
| novelty | beats "drop unverified" on majority_true AND beats CrAM-style on majority_forged |

Kill switch: if TrustVote cannot pass the reading and truthful-crowd rules at
any fixed setting on dev items, stop and report.

## The vehicle: one-screen disaster console

Title: Spatiotemporal Truth Discovery: Trust-Aware Reconciliation of
Real-Time Disaster Field Reports.

- Stdlib HTTP server, server-rendered, one task per screen, diagnostics in an expander.
- Input: reports (text, source class, verified ID yes/no, time, place) + a question.
- Output side by side: plain local model vs TrustVote, both on the same
  4-bit Qwen on CPU; per-report trust t_i, cluster, and attention share in the expander.
- Built-in scenario: five bystander posts say the bridge is open (two are copies),
  one verified rescue team says it collapsed 10 minutes ago.
- Not GroundTruth: GroundTruth reconciles with its own engine; this console
  shows a mechanism inside the transformer. Keep it to one screen.

## Schedule and gates

| day | work | gate |
|---|---|---|
| 1 | PREREG_BUILD.md; TrustVote mask + clustering; self-checks (zero bias = identical; bias lands on the right tokens) | checks pass |
| 2 | Dev check, then 160-item test, fp32 + q4, all six methods (about 3-4 h CPU, overnight) | pre-registered rules |
| 3 | If it passes: Colab replication on Qwen 1.5B + Llama 3.2 1B | same rules |
| 4-5 | Console | built-in scenario answers correctly with TrustVote, wrongly without |
| 6 | Short paper draft + README; push to a private GitHub repo (ask first) | claims match RESULTS files |

## Honest limits up front

Fictional facts plus one built-in disaster scenario, not a real disaster
dataset; small models; clustering by embeddings can merge or split claims
wrongly (report the cases); constants (0.9 / 0.2, half-life) are chosen by
hand and fixed, not learned.
