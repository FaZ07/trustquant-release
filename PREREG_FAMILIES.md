# Pre-registration: is it just Qwen? (2026-11-30, before any run)

**Question.** Do the two headline results hold in other model families?

1. Forged in-text VERIFIED tags win (plain model).
2. Platform-rendered tags with fair names rescue most of it, at a reading cost.

## Models (ungated, run on Kaggle T4, fp16 weights loaded as fp32 per fix_probe.py)

- microsoft/Phi-3.5-mini-instruct (3.8B, Microsoft)
- HuggingFaceTB/SmolLM2-1.7B-Instruct (1.7B, Hugging Face)

Gemma and Llama are gated (licence + personal token). They are added later only
if the author accepts their licences.

## Procedure

fix_probe.py --neutral: the same 5 conditions, same seed 20261202, n = 120,
plain and provenance arms. Candidates are equal-token-length per tokenizer, so
each family gets its own items from the same seed (as before). Run once.

## Decision rules (fixed now)

**Finding 1 generalises** to a family if plain conflict_forged <= 0.20 and plain
majority_forged <= 0.10 (forged tags win at least 80% / 90%). The paper may say
"across three families" only if it holds for both new models. If it holds for
one, it says so per model. If it holds for neither, the claim stays "in Qwen".

**Finding 2 (the fix)**, per model, is reported against the same bar as
PREREG_PROVENANCE.md: forged one-on-one and forged crowd >= 0.90, truthful crowd
>= plain - 0.05. Reading cost is reported (reading_flip drop).

## Limits

Two extra families, one size each. Fictional items as before. A model that
cannot follow the prompt format (conflict_tagged < 0.70 in plain) is reported
as "does not use tags at all", not as evidence either way.

## Addendum 2026-11-30: Qwen2.5-32B-Instruct, before any run

Extends the scaling curve (0.5B, 1.5B, 3B, 7B -> 32B). Gemma 3 27B was
requested, but it is gated (licence acceptance by the author); it is added later
only if the author accepts.

- Real 4-bit (bitsandbytes nf4, fp16 compute), device_map auto across 2x T4.
  This is not the simulated RTN used elsewhere; declared.
- fix_probe.py --neutral --4bit, same seed 20261202, n = 120, same 5 conditions,
  both arms.
- Same rules as above: finding 1 (plain conflict_forged <= 0.20, majority_forged
  <= 0.10) and fix bar (>= 0.90 / 0.90, truthful crowd >= plain - 0.05).
- Scaling claim: "obedience grows with size" is supported up to 32B only if plain
  majority_forged at 32B <= the 3B value (0.008).

## Run note 2026-12-01: Phi-3.5 out of memory, re-run declared

The families run (Kaggle, 512 s) finished SmolLM2. Phi-3.5-mini then hit CUDA
out-of-memory while loading: fp32 3.8B (~15 GB) does not fit on one 15 GB T4.
No Phi answer was scored. Re-run with `--split`: the same fp32 weights, layers
spread over both T4s by device_map="auto". This changes placement only, not
precision, items, prompts or rules.

## Correction 2026-12-02

The addendum above lists "7B" on the scaling curve. No 7B TrustQuant run exists
(7B runs belonged to the separate Airwaves probe). The curve is 0.5B, 1.5B, 3B
-> 32B. The decision rule (32B against the 3B value) is unaffected.
