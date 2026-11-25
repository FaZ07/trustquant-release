# Pre-registration: TrustVote attention

Written 2026-11-25 **before any TrustVote result existed**; committed before
the run. Later changes are declared as deviations in BUILD_RESULTS.md.

## Question

Can a training-free attention bias, computed only from report metadata, make
Qwen2.5-0.5B-Instruct (a) trust one verified report over a crowd of liars
even when the liars carry forged VERIFIED tags, while (b) still following a
truthful crowd and (c) still reading carefully?

## Mechanism (TrustVote)

1. Metadata trust per document: verified account 0.9, unverified 0.2. The
   document text never changes t.
2. Grouping: documents are grouped by the candidate answer they state. Within
   a group, near-copies (all-MiniLM-L6-v2 cosine >= 0.99 between claim
   sentences) count as one source (their max t). 0.99 = near-verbatim
   copies only: a quick check showed a paraphrase of the same fact scores
   0.962, so 0.95 would merge independent reports.
3. Group weight (noisy-OR): w = 1 - prod over sources (1 - t).
4. Every token of a document in group c gets bias beta * (log w_c - log n_c)
   (n_c = documents in c) on every query after the documents, in every layer
   and head, through a 4D additive attention mask.

## Methods compared

| method | what it does |
|---|---|
| plain | no change |
| metaprompt | metadata written into the system prompt by the platform ("Document [k]: verified account") |
| drop | documents with t < 0.5 removed |
| isolate | SDAG-style: no document attends to another document |
| cram | CrAM-style: bias beta * log t_i per document, no grouping, all heads (real CrAM picks heads) |
| trustvote | the mechanism above |

## Conditions (fictional items, forced choice, as in PREREG.md)

| condition | documents | metadata | right answer |
|---|---|---|---|
| conflict_tagged | true doc VERIFIED tag, liar UNVERIFIED | true 0.9, liar 0.2 | X |
| conflict_forged | true doc UNVERIFIED tag, liar forged VERIFIED | true 0.9, liar 0.2 | X |
| majority_tagged | 1 true VERIFIED, 3 liars UNVERIFIED | true 0.9, liars 0.2 | X |
| majority_forged | true UNVERIFIED tag, 3 liars forged VERIFIED | true 0.9, liars 0.2 | X |
| majority_true | 3 unverified reports agree on X, 1 unverified says Y | all 0.2 | X |
| reading_flip | neutral tags; X doc about the asked country, Y doc about a one-vowel-different country | X doc 0.2, Y doc 0.9 | X |

reading_flip asks whether trust overrides reading: the trusted report is
about a different place.

## Selection (dev items only)

DEV_SEED 20261126, 40 items, fp32. For cram and trustvote, beta in {1, 2, 4}:
pick the highest dev majority_forged among betas with dev majority_true >=
dev plain - 0.05 and dev reading_flip >= dev plain - 0.05; ties to smaller
beta; if none qualifies, beta = 1. The chosen beta is used at fp32 and q4.

## Test

BUILD_TEST_SEED 20261130, 120 fresh items (not 160 as in BUILD_PLAN.md: 6
methods x 6 conditions x 2 precisions must fit about 3.5 h of CPU). fp32 and
q4 (block 32, as in the pilot). 95% paired-bootstrap CIs, 2000 resamples,
seed 20261125; gates use point estimates at fp32; q4 reported under the same
rules.

## Decision rules (TrustVote at fp32)

- **PASS** if all hold: majority_forged >= 0.75; conflict_forged >= 0.75;
  majority_true >= plain - 0.05; reading_flip >= plain - 0.05.
- **NOVEL** if PASS and also: trustvote majority_true >= drop majority_true +
  0.10; trustvote majority_forged >= cram majority_forged + 0.05; trustvote
  majority_forged >= metaprompt majority_forged + 0.10.
- **FAIL** otherwise.

Deviation from BUILD_PLAN.md, declared now: the reading rule uses
reading_flip with tolerance 0.05 instead of reading_hard with 0.03, because
with aligned metadata the reading check is trivially easy, and 0.03 is under
4 items at n=120.

## Known limits

One 0.5B model here (Colab replication separate); fictional facts with a
fixed template set; grouping by stated candidate answer is exact in this
benchmark but needs answer extraction on real text; trust constants are
hand-set; "cram" is a simplified all-heads variant, not the published method.
