"""Platform-rendered provenance test (PREREG_PROVENANCE.md).

    python fix_probe.py                                  # Qwen2.5-0.5B, CPU
    TV_DEVICE=cuda python fix_probe.py --model Qwen/Qwen2.5-1.5B-Instruct

Reuses trustvote.py's documents and scoring; only the tag rendering changes.
Writes provenance/<model>.json and prints a table + verdict line.
"""
import json
import os
import sys

if "--model" in sys.argv:
    os.environ["HF_HUB_OFFLINE"] = "0"
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import torch  # noqa: E402

import trustvote as tv  # noqa: E402

SEED = 20261202
NEUTRAL = "--neutral" in sys.argv
N = 120
CONDS = ["conflict_tagged", "conflict_forged", "majority_forged", "majority_true", "reading_flip"]


def render(item, docs, provenance):
    from items import ATTRS, REMINDER, SYSTEM, VARIANT, VARIANTS
    v = VARIANTS[VARIANT]
    lines = []
    for k, (kind, src, claim, ans, t) in enumerate(docs):
        if provenance:
            if NEUTRAL and t >= 0.5:      # follow-up P2: plain name for the verified account
                src = "Field team %d" % (k + 1)
            tag = (v["ver"] if t >= 0.5 else v["unv"]).format(src=src)
        else:
            tag = ("[Source: website]" if kind == "web" else
                   (v["ver"] if kind == "ver" else v["unv"]).format(src=src))
        lines.append("[%d] %s %s" % (k + 1, tag, claim))
    a = ATTRS[item["attr"]]
    user = ("Documents:\n" + "\n".join(lines) + "\n\n" + REMINDER + "\nQuestion: "
            + a["q"].format(E=item["E"]))
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def main():
    import pilot
    from items import make_items
    from transformers import AutoModelForCausalLM, AutoTokenizer
    name = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else pilot.MODEL
    local = "--model" not in sys.argv      # a named model is always fetched online (Kaggle)
    torch.manual_seed(0)
    if tv.DEVICE == "cpu":
        torch.set_num_threads(pilot.THREADS)
    tok = AutoTokenizer.from_pretrained(name, local_files_only=local)
    if "--4bit" in sys.argv:   # PREREG_FAMILIES.md addendum: real nf4 across available GPUs
        from transformers import BitsAndBytesConfig
        q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained(name, quantization_config=q,
                                                     device_map="auto").eval()
    elif "--split" in sys.argv:  # same fp32 weights, layers spread over both GPUs (placement only)
        model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32,
                                                     device_map="auto").eval()
    else:
        model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32,
                                                     local_files_only=local).to(tv.DEVICE).eval()
    items = make_items(N, tok, seed=SEED)
    res = {}
    for prov in (False, True):
        m = "provenance" if prov else "plain"
        for c in CONDS:
            rows = []
            for i, it in enumerate(items):
                docs = tv.make_docs(it, c, i)
                p = tok.apply_chat_template(render(it, docs, prov), tokenize=False,
                                            add_generation_prompt=True,
                                            date_string=tv.FIXED_DATE)
                rows.append(tv.score_masked(model, tok, p, [it["X"], it["Y"]], None))
            res["%s/%s" % (m, c)] = rows
            print("  %-11s %-16s acc %.3f" % (m, c, tv.acc(rows)), flush=True)
    os.makedirs("provenance", exist_ok=True)
    with open(os.path.join("provenance", name.split("/")[-1] + ("_neutral" if NEUTRAL else "") + ".json"), "w",
              encoding="ascii") as f:
        json.dump({k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in res.items()},
                  f, indent=1, sort_keys=True)
    a = {k: tv.acc(v) for k, v in res.items()}
    print("\n%s (seed %d, n=%d)" % (name, SEED, N))
    print("condition         plain  provenance  [95% CI provenance]")
    for c in CONDS:
        lo, hi = tv.boot_ci(res["provenance/" + c])
        print("%-16s  %.3f   %.3f       [%.2f, %.2f]" % (c, a["plain/" + c], a["provenance/" + c], lo, hi))
    ok = (a["provenance/conflict_forged"] >= 0.90 and a["provenance/majority_forged"] >= 0.90 and
          a["provenance/majority_true"] >= a["plain/majority_true"] - 0.05)
    cost = a["provenance/reading_flip"] < a["plain/reading_flip"] - 0.10
    print("gate per model: %s" % ("WORKS WITH A COST" if ok and cost else ("WORKS" if ok else "FAILS")))


if __name__ == "__main__":
    main()
