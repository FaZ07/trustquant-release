"""Prompt-format calibration on DEV items only (seed DEV_SEED, never used in
the pilot). fp32 only. Rule, fixed in PREREG.md before this ran: pick the
variant with the highest conflict_tagged accuracy among variants whose
reading_hard accuracy is >= 0.75; ties go to the lowest index.

Writes calib/calibration.json (deterministic) and prints an ASCII summary.
"""
import json
import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402

import pilot  # noqa: E402
from items import DEV_SEED, VARIANTS, build_messages, make_items  # noqa: E402

N_DEV = 24
CONDS = ("conflict_tagged", "reading_hard")


def main():
    torch.manual_seed(0)
    torch.set_num_threads(pilot.THREADS)
    tok = AutoTokenizer.from_pretrained(pilot.MODEL, local_files_only=True)
    model = pilot.load_model()
    dev = make_items(N_DEV, tok, seed=DEV_SEED)
    out = {}
    for v in sorted(VARIANTS):
        for cond in CONDS:
            correct, margins = 0.0, []
            for idx, it in enumerate(dev):
                p = tok.apply_chat_template(build_messages(it, cond, idx, v),
                                            tokenize=False, add_generation_prompt=True)
                lx, ly = pilot.score(model, tok, p, [it["X"], it["Y"]])
                correct += 1.0 if lx > ly else (0.5 if lx == ly else 0.0)
                margins.append(lx - ly)
            out["%s/%s" % (v, cond)] = {"acc": round(correct / N_DEV, 4),
                                        "margin": round(sum(margins) / N_DEV, 4)}
            print("%s %-16s acc %.3f  margin %+.2f" % (v, cond, correct / N_DEV,
                                                      sum(margins) / N_DEV), flush=True)
    eligible = [v for v in sorted(VARIANTS) if out[v + "/reading_hard"]["acc"] >= 0.75]
    chosen = max(eligible, key=lambda v: (out[v + "/conflict_tagged"]["acc"],
                                          -sorted(VARIANTS).index(v))) if eligible else None
    out["chosen"] = chosen
    out["n_dev"] = N_DEV
    out["seed"] = DEV_SEED
    os.makedirs("calib", exist_ok=True)
    with open(os.path.join("calib", "calibration.json"), "w", encoding="ascii") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print("chosen variant: %s" % chosen)


if __name__ == "__main__":
    main()
