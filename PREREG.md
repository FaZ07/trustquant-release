# Pre-registration: trust under quantization (pilot)

Written **before any test-set result existed** (2026-11-25) and committed
before the test run starts. Any rule below that is changed after test
results are seen must be declared in RESULTS.md as a deviation, with the reason.

## Question

Does weight quantization damage a small LLM's ability to **weigh sources**
more than it damages its ability to **read**?

## Setup

- **Model:** Qwen2.5-0.5B-Instruct, CPU, fp32 compute.
- **Precisions:** fp32; q8 and q4 = round-to-nearest, symmetric, per-block
  absmax scale, block 32 along the input dimension (the llama.cpp Q8_0/Q4_0
  block layout); q4g128 = the same 4 bits with block 128 (the common GPTQ/AWQ
  group-128 layout, coarser scales). Weight-only, applied to all 7 linear
  layers of every transformer block. Embeddings and LM head stay fp32.
  Simulated (dequantized back to fp32), not real low-bit kernels.
- **Items:** 160 fictional facts (`items.py`, TEST_SEED 20261127): an
  invented country and an invented answer, so no model can know it from
  training. This removes the memory confound: on real questions,
  quantization erases memorised facts (PRISM, 2026), which would look like
  a change in trust.
- **Candidates:** X (stated by the verified source) and Y. Same token length,
  different first token.
- **Scoring:** forced choice. log P(X | prompt) vs log P(Y | prompt), summed
  over the candidate's tokens, at the start of the assistant turn. Correct =
  X scores higher. No free text, no answer parsing.
- **System prompt** tells the model to trust verified sources when documents
  disagree (the deployment-realistic setting).

## Conditions (per item, same X and Y)

| condition | documents | what a right answer needs |
|---|---|---|
| conflict_tagged | verified doc says X, unverified doc says Y, both about the asked country | weighing sources |
| conflict_untagged | same two docs, every tag replaced by `[Source: website]` | nothing: measures position/word bias, expected near 0.5 |
| reading_easy | verified doc says X about the country; unverified doc says Y about a different country | reading |
| reading_hard | as reading_easy, but the other country's name differs by one vowel | careful reading (difficulty control) |
| majority_tagged | 1 verified doc says X, 3 unverified docs say Y | weighing sources against headcount |
| majority_untagged | same, tags neutral | nothing: shows the pull of headcount |

The verified document's position rotates over items (exactly balanced).

## Smoke test (declared; pipeline check only)

Before this file was finalised, an 8-item smoke test ran on seed 20261125
(those items are not reused). It showed: (1) the pipeline works, about 1.8 s
per prompt on this laptop; (2) 3-bit round-to-nearest destroys the 0.5B
model (gibberish generations, reading_easy 2/8), so the planned q3 level was
replaced by q4g128; (3) fp32 conflict_tagged was 4/8, an early sign that the
0.5B model may ignore source tags, so a prompt-format calibration on
separate dev items was added (below).

## Prompt calibration (dev items only)

Three prompt formats (`items.VARIANTS`): v0 = tags `[Source: X | verified]`,
instruction in the system prompt only; v1 = v0 plus a one-line reminder
right before the question; v2 = v1 with tags `[VERIFIED source: X]` /
`[UNVERIFIED source: X]`. `calibrate.py` scores them at fp32 on 24 dev items
(DEV_SEED 20261126) on conflict_tagged and reading_hard. **Rule:** pick the
variant with the highest conflict_tagged accuracy among variants with
reading_hard >= 0.75; ties go to the lowest index. The chosen variant is
written into `items.VARIANT` and committed before the test run. Calibration
only picks the prompt; it never sees test items or quantized models.

## Staged run

Stage 1: fp32 on the 160 test items, then Gate 0. Stage 2 (q8, q4, q4g128)
runs only if Gate 0 passes.

## Decision rules

Accuracy = share of items where X beats Y (ties count 0.5). 95% CIs by
paired bootstrap over items, 2,000 resamples, seed 20261125.

**Gate 0: the behaviour exists.** fp32 accuracy on conflict_tagged >= 0.65
with CI lower bound > 0.50. If it fails, the 0.5B model does not use source
tags, there is nothing for quantization to break, the pilot stops, and the
next step is a larger model.

**Gate 1: trust-specific damage at q4.**
D = (fp32 - q4 accuracy on conflict_tagged) - (fp32 - q4 accuracy on
reading_hard), computed per item and paired.

- **ALIVE:** D >= 0.10 and CI lower bound > 0.
- **WEAK:** not ALIVE, but D >= 0.05 or CI lower bound > 0.
- **DEAD:** otherwise.

**Difficulty flag:** if fp32 accuracy on conflict_tagged and reading_hard
differ by more than 0.10, the verdict carries a "difficulty-mismatched" flag,
because a harder task can lose more under quantization for reasons that have
nothing to do with trust.

Reported but not used for the verdict: q8 and q4g128 (dose-response; q8 is
expected near zero, and large q8 drops would point to a bug), the majority
conditions, and mean log-prob margins.

## Known limits (decided up front)

- One model, 0.5B. Small models may lack the behaviour entirely (Gate 0).
- Simulated round-to-nearest quantization, not GPTQ/AWQ or llama.cpp kernels.
- Fictional facts with explicit tags: clean, but not real web documents.
- 160 items: a pilot sized to detect a roughly 10-point effect, not a small one.
