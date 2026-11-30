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

## Follow-up P2: fair names (verified account named "Field team k")

Same Kaggle batch, seed 20261202, n=120.

| condition | 1.5B plain | 1.5B provenance [95% CI] | 3B plain | 3B provenance [95% CI] |
|---|---|---|---|---|
| conflict_tagged | 1.000 | 1.000 [1.00, 1.00] | 1.000 | 1.000 [1.00, 1.00] |
| conflict_forged | 0.008 | **0.983** [0.96, 1.00] | 0.008 | **1.000** [1.00, 1.00] |
| majority_forged | 0.000 | **0.658** [0.57, 0.74] | 0.008 | **0.825** [0.76, 0.89] |
| majority_true | 0.900 | 0.900 [0.85, 0.95] | 0.633 | 0.633 [0.55, 0.72] |
| reading_flip | 0.925 | 0.275 [0.20, 0.37] | 0.800 | 0.025 [0.00, 0.06] |

**Verdict under the rule: FAILS at both sizes** (majority_forged < 0.90).

What it shows:

- **The fix works for one liar:** forged one-on-one goes from 0.008 to 0.98 / 1.00.
- **Against three liars with impressive names it is a large but incomplete
  recovery:** 0.000 -> 0.658 (1.5B), 0.008 -> 0.825 (3B). It is stronger at the
  larger size.
- **The cost is severe and grows with size:** a platform-verified report about the
  wrong place is obeyed (reading_flip 0.925 -> 0.275, 0.800 -> 0.025).
- **The 0.5B run crashed:** fix_probe.py treats the 0.5B name as "local" and
  forced offline mode on Kaggle. It was reported-only, so no verdict depends on it.

Combined with the first run: names and tags both carry authority. Rendering the
tag from the platform restores much of the forged-crowd case only when display
names are not impressive, and in every case it makes the model obey the platform
label even when that label points at the wrong document.
