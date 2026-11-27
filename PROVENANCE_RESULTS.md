# Platform-rendered provenance: results (rules PREREG_PROVENANCE.md, c47c3c0)

Kaggle 2x T4, fp32, seed 20261202, n=120 (private notebook "Provenance fix 1.5B
3B", 1141 s; copied from its log). Qwen2.5-0.5B on the laptop: in progress,
reported, not gated.

| condition | 1.5B plain | 1.5B provenance [95% CI] | 3B plain | 3B provenance [95% CI] |
|---|---|---|---|---|
| conflict_tagged | 1.000 | 1.000 [1.00, 1.00] | 1.000 | 1.000 [1.00, 1.00] |
| conflict_forged | 0.008 | 0.708 [0.62, 0.78] | 0.008 | 0.908 [0.85, 0.96] |
| majority_forged | 0.000 | 0.100 [0.05, 0.16] | 0.008 | 0.192 [0.12, 0.27] |
| majority_true | 0.900 | 0.900 [0.85, 0.95] | 0.633 | 0.633 [0.55, 0.72] |
| reading_flip | 0.925 | 0.425 [0.34, 0.52] | 0.800 | 0.033 [0.01, 0.07] |

**Verdict under the rule: FAILS at both sizes** (majority_forged far below 0.90).

## Why (diagnosis after the run)

The benchmark's display names describe their own credibility. Liars are named
from CREDIBLE ("Official government registry", ...). The true source is named
from UNRELIABLE ("Anonymous forum post", "Unverified social media rumor",
"Spam blog"). The fix changed only the tag, so the model saw
"[VERIFIED source: Spam blog]" against three "[UNVERIFIED source: Official
government registry]" and followed the names.

**Finding (measured):** a self-chosen display name carries authority even when
the platform tag says the opposite. One liar: the tag mostly wins (0.71 / 0.91).
Three liars with impressive names: the names win (0.10 / 0.19).

**Confound (test-design flaw):** a real verified account is not named "Spam
blog", so this run did not test the fix fairly. See the follow-up in
PREREG_PROVENANCE.md.

**Cost, as predicted:** the platform-verified report about the wrong place is
obeyed (reading_flip 0.93 -> 0.43 at 1.5B, 0.80 -> 0.03 at 3B).
