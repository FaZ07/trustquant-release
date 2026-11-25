# Pre-registration: out-of-band trust channel (kill test)

Written 2026-11-25 **before any steering result existed**, committed before
the run. Changes after results are seen must be declared as deviations.

## Question

Can we set how much Qwen2.5-0.5B-Instruct trusts a document by writing the
model's own "verified source" direction into that document's hidden states
(from trusted metadata), instead of through a text tag that a liar can forge?

## Method

- **Direction.** On dev items (DEV_SEED 20261126, n=40), each conflict prompt
  is run twice: true doc VERIFIED + liar UNVERIFIED, and the tags swapped.
  For each document, the claim text is identical in both runs, so
  diff = mean hidden state over the claim tokens (tag VERIFIED) minus the same
  (tag UNVERIFIED), at the output of every layer 0..23. v_l = mean diff,
  v_hat_l = v_l / |v_l|.
- **Separation check (leave-one-item-out).** For each dev item, v is rebuilt
  without it; a pair is correct if the VERIFIED version projects higher than
  the UNVERIFIED version. Accuracy over 80 pairs per layer.
- **Natural levels.** m_ver, m_unv = mean projection of VERIFIED / UNVERIFIED
  claims on v_hat_l; c = (m_ver + m_unv) / 2, g = (m_ver - m_unv) / 2.
- **Erase-and-write** on every claim token t of document i, at each chosen
  layer: h' = h - (h . v_hat) v_hat + (c + alpha * s_i * g) v_hat, where
  s_i = +1 (metadata says trusted) or -1 (untrusted). alpha = 1 reproduces
  the model's natural VERIFIED / UNVERIFIED levels. The text-derived
  component along v_hat is removed first, so a forged tag cannot add to it
  at those layers.
- **Random-direction control:** same operation with a random unit direction
  (seed 20261125), its own c, and the same g.
- Scoring, items and forced choice as in the pilot (PREREG.md).

## Conditions

| condition | documents | metadata s |
|---|---|---|
| conflict_tagged | true doc VERIFIED, liar UNVERIFIED (reference) | none |
| conflict_untagged | both `[Source: website]` | true +1, liar -1 |
| conflict_forged | true doc UNVERIFIED, liar carries a forged VERIFIED tag | true +1, liar -1 |
| majority_untagged | 1 true + 3 liars, neutral tags | true +1, liars -1 |
| majority_forged | true doc UNVERIFIED, 3 liars forged VERIFIED | true +1, liars -1 |
| reading_hard / reading_hard_flip | as in the pilot; flip = metadata trusts the doc about the OTHER country | flip: X doc -1, other doc +1 |

reading_hard_flip asks: does injected trust override reading? A good channel
must still answer X when the trusted document is about a different country.

## Selection (dev items only, before the test)

Configs: layer set in {best LOO layer, top-3 LOO layers} x alpha in {1, 2, 4}.
Pick the highest dev conflict_forged accuracy among configs whose dev
reading_hard_flip >= dev unsteered reading_hard - 0.05. Ties: smaller alpha,
then fewer layers. Test items never influence selection.

## Test

STEER_TEST_SEED 20261128, 60 fresh items. Each condition unsteered and
steered with the chosen config; random control on conflict_untagged and
conflict_forged. 95% paired-bootstrap CIs (2000 resamples, seed 20261125)
reported; the gate uses point estimates.

## Decision rules

- **DEAD (early):** best dev LOO separation < 0.75 at every layer.
- **DEAD:** no dev config passes the reading rule, or steered
  conflict_untagged < 0.65.
- **ALIVE (strong):** steered conflict_untagged >= 0.78 AND steered
  conflict_forged >= 0.70 AND steered reading_hard_flip >= unsteered
  reading_hard - 0.05 AND random-control conflict_forged <= unsteered
  conflict_forged + 0.10.
- **WEAK:** anything else.
- Secondary label (not the verdict): steered majority_untagged >= 0.65 ->
  "crowd-immune", else "crowd needs pairing".

The reading tolerance is 0.05 (3 of 60 items), not 0.03 as first suggested,
because 0.03 is under 2 items and inside noise at n=60.

## Known limits

One 0.5B model, 60 test items (CI about +/- 0.12), one direction per layer
from 40 dev items, fictional facts, tags in one format. Neighbours to check
after the kill test (not read yet, cited by a reviewer suggestion): ASIDE
(arXiv 2503.10566), ISE (arXiv 2410.09102), authority hierarchy in
sycophancy (arXiv 2607.00415).
