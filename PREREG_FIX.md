# Pre-registration: TrustVote v2 (relevance gate, no headcount split)

Written 2026-11-25 **while the v1 test (PREREG_BUILD.md) was still running and
before any v2 result existed**. v1 is not changed and its verdict stands as
measured, whatever it is.

## Why a v2, and what was seen first (declared)

v2 was designed after looking at the v1 **dev** results (build/dev.json) and
at v1 test baselines that had finished (plain, metaprompt, drop, part of
isolate). No v1 TrustVote test number had been seen. On dev, v1 failed both
guard rules at every beta:

| v1 dev | majority_forged | majority_true | reading_flip |
|---|---|---|---|
| plain | 0.050 | 0.950 | 0.775 |
| trustvote b=1 | 0.675 | 0.875 | 0.050 |
| trustvote b=2 | 1.000 | 0.550 | 0.000 |
| trustvote b=4 | 1.000 | 0.475 | 0.000 |

Two diagnosed causes:

1. **Trust is blind to relevance.** In reading_flip the trusted report is
   about a different place; v1 boosts it anyway and the model follows it.
2. **The headcount split penalises a truthful crowd per document.** v1 gives
   each document log(w_c) - log(n_c). With all reports at t = 0.2, a 3-report
   crowd gets log(0.488/3) = -1.82 per document but a lone dissenter gets
   log(0.2) = -1.61, so each dissenting token is boosted more than each crowd
   token.

## Mechanism changes (v2)

1. **Relevance gate.** Before scoring, the same model reads each document
   **on its own** (no other documents in context, no source tag, claim text
   only) and is asked: "Is this document about {place}? Answer Yes or No."
   r_i = P(Yes) / (P(Yes) + P(No)) from forced-choice log-probs.
   Effective trust t'_i = t_i x r_i. Reading each document in isolation means
   a trusted off-topic report cannot distract the relevance judgement.
2. **No headcount split.** Every document in group c gets bias
   beta x log(w'_c), where w'_c is the noisy-OR of the group's effective
   trusts (near-copies still collapse to one source, threshold 0.99).

Everything else is as in v1: metadata trust 0.9 / 0.2, grouping by stated
answer, bias on every query after the documents, all layers and heads.

## Methods

plain, metaprompt, drop, cram (beta = 1, the v1 dev choice, unchanged),
**tv2** (the mechanism above), **tv2_nogate** (ablation: change 2 only, r = 1).
isolate is dropped (not in any v2 rule; saves CPU time). tv2_nogate uses tv2's
chosen beta.

## Selection (dev only)

Same 40 dev items (DEV_SEED 20261126), fp32. beta in {1, 2, 4, 8} for tv2
(8 added because without the split the liar crowd keeps more mass and needs
a stronger bias). Rule unchanged from v1: highest dev majority_forged among
betas with majority_true >= plain - 0.05 and reading_flip >= plain - 0.05;
ties to smaller beta; if none qualifies, beta = 1.

The gate's own accuracy on dev is logged (r > 0.5 counts as "about the
asked place"), so a pass can be traced to the gate and not to luck.

## Test

**Fresh seed BUILD2_TEST_SEED = 20261201**, 120 items, never seen by anyone.
fp32 for all methods (the gate); q4 (block 32) for plain and tv2 only
(reported, not gated; saves about an hour).
95% paired-bootstrap CIs, 2000 resamples, seed 20261125.

## Decision rules (tv2 at fp32), identical to v1

- **PASS**: majority_forged >= 0.75; conflict_forged >= 0.75;
  majority_true >= plain - 0.05; reading_flip >= plain - 0.05.
- **NOVEL**: PASS and tv2 majority_true >= drop + 0.10; tv2 majority_forged
  >= cram + 0.05; tv2 majority_forged >= metaprompt + 0.10.
- **FAIL** otherwise.

The ablation (tv2_nogate) is reported, not gated: it says which change did
the work.

## How the two results will be reported

Both, side by side: "v1 failed its pre-registered rules (or passed: whatever
the file says); v2 was designed from v1's dev failure and tested once on
fresh items." v2 is never presented as the first attempt.

## Known limits (in addition to PREREG_BUILD.md)

v2 was designed after seeing dev data, so dev numbers for v2 are optimistic
by construction; only the fresh-seed test counts. The gate costs one extra
short forward pass per document. The gate asks about a place name; real
questions need a more general "does this report answer this question" check.
In reading_flip the off-topic place differs by one vowel, which is the hard
case for a 0.5B reader; the gate is only as good as that reading.
