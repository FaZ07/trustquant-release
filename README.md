# TrustQuant

**Project title:** Spatiotemporal Truth Discovery: Trust-Aware Reconciliation
of Real-Time Disaster Field Reports.

**Research question underneath it:** when a local LLM reads reports that
disagree, does the platform's knowledge of who is verified reach the answer,
and can attention be made to use it? Everything runs offline on a laptop CPU
with Qwen2.5-0.5B-Instruct, including simulated 4-bit quantization.

Paper draft: [PAPER.md](PAPER.md). Every experiment was pre-registered with
kill rules before it ran (PREREG*.md).

## What was measured

| result | file | verdict |
|---|---|---|
| 4-bit quantization hurts trust no more than reading | RESULTS.md | hypothesis dead (clean null) |
| 3 unverified liars beat 1 VERIFIED source (0.375) | RESULTS.md | measured |
| forged VERIFIED tag wins 85-95% one-on-one, 98-100% with 3 liars | STEER_RESULTS.md, STEER_F1_RESULTS.md, BUILD_RESULTS.md | measured |
| activation steering of a trust direction | STEER_RESULTS.md, STEER_F1_RESULTS.md | dead twice |
| TrustVote v1 attention bias | BUILD_RESULTS.md | FAIL: beats forged tags (0.017 -> 0.658) but breaks reading (0.808 -> 0.125) |
| TrustVote v2 with relevance gate | BUILD_V2_RESULTS.md | FAIL: truthful crowd fixed (0.992) but forged crowd 0.083, trap 0.200; the 0.5B gate is right on only 0.667 of reports |
| TrustVote v1 + v2 on Qwen 1.5B and 3B (Kaggle T4) | SCALE_RESULTS.md | FAIL x4: bigger models obey in-text labels absolutely; a forged VERIFIED tag wins every item at 1.5B and 3B |

## The mechanism (TrustVote)

1. Trust per report from metadata only: verified 0.9, unverified 0.2
   (the console also decays by age and distance: the "spatiotemporal" part).
   Text inside a report, even a "VERIFIED" label, never changes trust.
2. Reports are grouped by the answer they give; near-copies
   (MiniLM cosine >= 0.99) count once.
3. Group weight by noisy-OR: w = 1 - prod(1 - t).
4. Each report's tokens get an additive attention bias from w, at every layer
   and head, through a 4D attention mask. No training.
5. v2 adds a relevance gate: the model reads each report alone and judges
   whether it is about the asked place.

## Run it

```
pip install torch transformers sentence-transformers reportlab
python trustvote.py --check     # 9 self-checks
python trustvote.py --v2        # v2 benchmark, about 2.5 h on CPU
python console/app.py           # console at http://127.0.0.1:8097
```

Bigger models on a free Colab GPU: [COLAB.md](COLAB.md).

## Honest limits

One model family (Qwen2.5 0.5B, 1.5B, 3B), no 7B+; fictional facts from fixed templates, not real disaster data;
the console's bridge scenario is a demo, not an evaluation; trust constants
are hand-set; v2 was designed after seeing v1's dev results (only its
fresh-seed test counts); the CrAM-style and SDAG-style baselines are
simplified re-implementations. Model weights are not included; they are
downloaded from Hugging Face on first run.
