# TrustQuant: forged VERIFIED tags, platform-rendered labels, and entity relevance

**Paper:** [PAPER.md](PAPER.md) (full draft) and `conference/` (5-page IEEE
CONECCT 2027 version, built by `conference/make_conecct.py`).

**How to read this repository.** Every scored run has a pre-registration file
(`PREREG_*.md`) that was committed and pushed *before* its first scored model
call; the git history shows the times. Each result file (`*_RESULTS.md`)
names its pre-registration and applies its verdict unchanged, including
failed predictions. Cached model answers for every hosted-model run are in
`api_runs/` (one JSON per model and experiment), so every number can be
re-scored without an API key.

| Paper section | Pre-registration | Results | Code |
|---|---|---|---|
| 4-5.1 forged tags, platform labels | PREREG_FAMILIES, PREREG_API, PREREG_PROVENANCE | FAMILIES_RESULTS, API_RESULTS, PROVENANCE_RESULTS, STATS | fix_probe.py, api_bench.py, stats.py |
| 5.2 near-name cost, ablation | PREREG_ABLATION | ABLATION_RESULTS | ablate.py |
| 5.3 controls C1-C3 | PREREG_CONTROLS | CONTROLS_RESULTS | controls.py |
| 5.3b name distance | PREREG_AMBIGUITY, PREREG_AMBIGUITY2 | AMBIGUITY_RESULTS, AMBIGUITY2_RESULTS | ambiguity.py |
| 5.3c entity-bound labels | PREREG_ENTITY | ENTITY_RESULTS | entity.py |
| 6-7 wording, text-level defences | PREREG_ROBUST | ROBUST_RESULTS, POSTHOC | robust.py, robust_stats.py, posthoc.py |

All test items use invented names and facts (`items.py`, seed 20261202), so
they contain no real or personal data. The real-tweet experiments (paper
5.4) use HumAID tweets; that code and data are in a separate repository and
are not included here until the dataset licence terms for redistribution
are checked.

Reproduce: `python stats.py`, `python robust_stats.py`, `python posthoc.py`,
`python entity.py --selfcheck`, `python controls.py --selfcheck` (no API
calls). Re-running a hosted model needs your own key in the environment
(GEMINI_API_KEY, GROQ_API_KEY); keys are read from the environment only.

---

## Earlier phase of this project (TrustVote)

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
