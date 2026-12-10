"""Figures for the CONECCT version. Numbers copied from AMBIGUITY_RESULTS.md,
AMBIGUITY2_RESULTS.md, ABLATION_RESULTS.md and SUPPRESS_RESULTS.md.

python conference/make_figures.py  -> conference/fig_distance.png, conference/fig_suppress.png
"""
import os
from math import comb

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman"],
                     "font.size": 8, "axes.linewidth": 0.6})


def cdf(k, n, p):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def bis(f, t):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        m = (lo + hi) / 2
        if f(m) > t:
            lo = m
        else:
            hi = m
    return lo


def cp(k, n):
    lo = 0.0 if k == 0 else 1 - bis(lambda q: 1 - cdf(k - 1, n, 1 - q), 0.025)
    hi = 1.0 if k == n else bis(lambda p: cdf(k, n, p), 0.025)
    return lo, hi


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), dpi=300, metadata={"Software": None})
    plt.close(fig)


# Fig. 1: correct readings vs name distance (platform labels, n = 60)
x = [0, 1, 2, 3]
labels = ["1 letter", "2 letters", "3 letters", "different\nname"]
fig, ax = plt.subplots(figsize=(3.4, 1.9))
for name, reads, mk, ls in (("Qwen3.8-27B", [2, 31, 48, 55], "o", "-"),
                            ("Gemini 3.1 Flash-Lite", [0, 15, 21, 55], "s", "--")):
    p = [r / 60 for r in reads]
    ci = [cp(r, 60) for r in reads]
    err = [[pi - c[0] for pi, c in zip(p, ci)], [c[1] - pi for pi, c in zip(p, ci)]]
    ax.errorbar(x, p, yerr=err, marker=mk, ms=3.5, lw=1, ls=ls, capsize=2, color="black",
                mfc="white" if mk == "s" else "black", label=name)
ax.axhline(0.70, lw=0.5, ls=":", color="gray")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylim(-0.03, 1.03)
ax.set_ylabel("correct readings (of 60)")
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
ax.set_yticklabels(["0", "15", "30", "45", "60"])
ax.set_xlabel("trusted off-topic report is about a name ... from the asked one")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout(pad=0.3)
save(fig, "fig_distance.png")

# Fig. 2: real damage reports read correctly (of 60), three label arms
arms = ["no labels", "verified account\nelsewhere", "both tweets\nunverified"]
data = (("Qwen3.8-27B", [40, 25, 40], "black"), ("Gemini 3.1 Flash-Lite", [41, 6, 37], "white"))
fig, ax = plt.subplots(figsize=(3.4, 1.75))
w = 0.36
for j, (name, vals, col) in enumerate(data):
    xs = [i + (j - 0.5) * w for i in range(3)]
    ax.bar(xs, vals, w, color=col, edgecolor="black", lw=0.6, label=name)
    for xi, v in zip(xs, vals):
        ax.text(xi, v + 1.2, str(v), ha="center", fontsize=7)
ax.set_xticks(range(3))
ax.set_xticklabels(arms)
ax.set_ylim(0, 62)
ax.set_ylabel("damage reports read (of 60)")
ax.legend(frameon=False, loc="upper right", fontsize=7)
fig.tight_layout(pad=0.3)
save(fig, "fig_suppress.png")
print("wrote fig_distance.png, fig_suppress.png")
