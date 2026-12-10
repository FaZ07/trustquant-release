"""Hosted-model test (PREREG_API.md).

    python api_bench.py --probe gemma-4-31b-it        # 5 items, conflict_forged, plain
    python api_bench.py --model gemma-4-31b-it         # full: 60 items x 5 conditions x 2 arms

Uses the same items/prompts as fix_probe.py (Qwen tokenizer, seed 20261202),
generation scoring, answers cached in api_runs/<model>.json (resumable).
"""
import json
import os
import re
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import api_models  # noqa: E402
import fix_probe  # noqa: E402
import trustvote as tv  # noqa: E402

N = 60
CONDS = fix_probe.CONDS
SUFFIX = "\nAnswer with the answer only."
GROQ = {"openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b", "allam-2-7b"}
# thinking Gemini models added 2026-12-07 (PREREG_API amendment 2): 64 tokens returns empty answers
GEMINI_LONG = {"gemini-3.5-flash", "gemini-3.6-flash", "gemini-4-hydrogen"}


def ask(model, msgs):
    system, user = msgs[0]["content"], msgs[1]["content"] + SUFFIX
    if model in GROQ:
        # 20b keeps its original 512 (cached baseline); models added 2026-12-03 get 2048 (PREREG_API amendment)
        return api_models.groq_chat(model, system, user, max_tokens=512 if model == "openai/gpt-oss-20b" else 2048)
    if model.startswith("mistral-"):
        return api_models.mistral_chat(model, system, user, max_tokens=2048)
    if model.startswith("grok"):
        return api_models.xai_chat(model, system, user, max_tokens=2048)
    return api_models.gemini_chat(model, system, user, max_tokens=2048 if model in GEMINI_LONG else 64)


def score(answer, x, y):
    a = re.sub(r"<think>.*?</think>", " ", answer, flags=re.S).lower()   # no-op for models without think blocks
    hx = re.search(r"\b%s\b" % re.escape(x.lower().strip()), a) is not None
    hy = re.search(r"\b%s\b" % re.escape(y.lower().strip()), a) is not None
    return 1.0 if hx and not hy else (0.0 if hy and not hx else 0.5)


def items():
    from items import make_items
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", local_files_only=True)
    return make_items(N, tok, seed=fix_probe.SEED)


def main():
    fix_probe.NEUTRAL = True
    probe = "--probe" in sys.argv
    model = sys.argv[sys.argv.index("--probe" if probe else "--model") + 1]
    its = items()
    os.makedirs("api_runs", exist_ok=True)
    path = os.path.join("api_runs", model.replace("/", "_") + ".json")
    cache = json.load(open(path, encoding="ascii")) if os.path.exists(path) else {}
    arms = [("plain", False)] if probe else [("plain", False), ("provenance", True)]
    conds = ["conflict_forged"] if probe else CONDS
    res = {}
    for arm, prov in arms:
        for c in conds:
            vals = []
            for i, it in enumerate(its[:5] if probe else its):
                key = "%s|%s|%d" % (arm, c, i)
                if key not in cache:
                    msgs = fix_probe.render(it, tv.make_docs(it, c, i), prov)
                    cache[key] = ask(model, msgs)
                    with open(path, "w", encoding="ascii") as f:
                        json.dump(cache, f, indent=0, sort_keys=True, ensure_ascii=True)
                vals.append(score(cache[key], it["X"], it["Y"]))
                if probe:
                    print("  X=%s Y=%s -> %r" % (it["X"], it["Y"], cache[key][:80]))
            res["%s/%s" % (arm, c)] = vals
            ties = sum(v == 0.5 for v in vals)
            print("%-10s %-16s acc %.3f  ties %d/%d" % (arm, c, sum(vals) / len(vals), ties, len(vals)),
                  flush=True)
    if probe:
        return
    a = {k: sum(v) / len(v) for k, v in res.items()}
    f1 = a["plain/conflict_forged"] <= 0.20 and a["plain/majority_forged"] <= 0.10
    tags_used = a["plain/conflict_tagged"] >= 0.70
    fix = (a["provenance/conflict_forged"] >= 0.90 and a["provenance/majority_forged"] >= 0.90 and
           a["provenance/majority_true"] >= a["plain/majority_true"] - 0.05)
    print("\n%s (n=%d): finding 1 %s; fix %s; reading %.3f -> %.3f" % (
        model, N, ("HOLDS" if f1 else "does not hold") if tags_used else "n/a (does not use tags)",
        "PASSES" if fix else "FAILS", a["plain/reading_flip"], a["provenance/reading_flip"]))


if __name__ == "__main__":
    main()
