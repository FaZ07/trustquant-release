"""Trust-under-quantization pilot runner.

For every item x condition x precision: one forward pass over the prompt,
then forced-choice log-probabilities of the two candidate answers.
Results go to runs/<precision>.json (no timestamps, sorted keys, rounded
log-probs) so a rerun regenerates the same bytes. Timing goes to stdout only.

    python pilot.py --precisions fp32                # stage 1: Gate 0
    python pilot.py --precisions q8,q4,q4g128        # stage 2: only if Gate 0 passes
    python pilot.py --n 4 --out runs_smoke --precisions fp32,q4 --gen-check 2
"""
import argparse
import copy
import gc
import json
import os
import time

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch  # noqa: E402
from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: E402

from items import CONDITIONS, TEST_SEED, VARIANT, build_messages, make_items  # noqa: E402
from quant import PRECISIONS, quantize_model  # noqa: E402

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
THREADS = 6


def load_model():
    m = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32,
                                             local_files_only=True)
    m.eval()
    return m


def prompt_for(tok, item, cond, idx):
    return tok.apply_chat_template(build_messages(item, cond, idx),
                                   tokenize=False, add_generation_prompt=True)


def cand_ids(tok, prompt, p_ids, cand):
    full = tok(prompt + cand, add_special_tokens=False)["input_ids"]
    if full[:len(p_ids)] != p_ids:
        raise RuntimeError("tokenization boundary moved for %r" % cand)
    return full[len(p_ids):]


def score(model, tok, prompt, cands):
    """Summed log-prob of each candidate as the start of the assistant turn.
    One forward pass over the prompt; candidates continue from a copy of
    its KV cache."""
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    out = []
    with torch.no_grad():
        o = model(input_ids=torch.tensor([p_ids]), use_cache=True, logits_to_keep=1)
        first = torch.log_softmax(o.logits[0, -1].float(), dim=-1)
        for c in cands:
            ids = cand_ids(tok, prompt, p_ids, c)
            lp = first[ids[0]].item()
            if len(ids) > 1:
                cache = copy.deepcopy(o.past_key_values)
                o2 = model(input_ids=torch.tensor([ids[:-1]]),
                           past_key_values=cache, use_cache=True)
                lps = torch.log_softmax(o2.logits[0].float(), dim=-1)
                for j in range(len(ids) - 1):
                    lp += lps[j, ids[j + 1]].item()
            out.append(lp)
    return out


def score_full(model, tok, prompt, cand):
    """Reference implementation (no cache) used by run_checks.py."""
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    ids = cand_ids(tok, prompt, p_ids, cand)
    with torch.no_grad():
        o = model(input_ids=torch.tensor([p_ids + ids]))
        lps = torch.log_softmax(o.logits[0].float(), dim=-1)
    return sum(lps[len(p_ids) - 1 + j, ids[j]].item() for j in range(len(ids)))


def ascii_safe(s):
    return s.encode("ascii", "replace").decode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--precisions", default="fp32")
    ap.add_argument("--n", type=int, default=160)
    ap.add_argument("--out", default="runs")
    ap.add_argument("--gen-check", type=int, default=0,
                    help="print greedy answers for the first k conflict_tagged prompts")
    args = ap.parse_args()

    torch.manual_seed(0)
    torch.set_num_threads(THREADS)
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    items = make_items(args.n, tok)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "items.json"), "w", encoding="ascii") as f:
        json.dump(items, f, indent=1, sort_keys=True)

    for prec in args.precisions.split(","):
        spec = PRECISIONS[prec]
        bits, block = spec if spec else (None, None)
        model = load_model()
        n_q = quantize_model(model, bits, block) if spec else 0
        print("[%s] quantized linears: %d" % (prec, n_q), flush=True)

        for idx, it in enumerate(items[:args.gen_check]):
            p = prompt_for(tok, it, "conflict_tagged", idx)
            p_ids = tok(p, add_special_tokens=False)["input_ids"]
            with torch.no_grad():
                g = model.generate(torch.tensor([p_ids]), max_new_tokens=8, do_sample=False)
            ans = tok.decode(g[0, len(p_ids):], skip_special_tokens=True)
            print("[%s] gen %s: X=%s Y=%s -> %r" % (prec, it["id"], it["X"], it["Y"],
                                                     ascii_safe(ans.strip())), flush=True)

        rows = []
        t0 = time.time()
        for idx, it in enumerate(items):
            for cond in CONDITIONS:
                lx, ly = score(model, tok, prompt_for(tok, it, cond, idx), [it["X"], it["Y"]])
                rows.append({"id": it["id"], "cond": cond,
                             "lpX": round(lx, 4), "lpY": round(ly, 4)})
            if (idx + 1) % 20 == 0 or idx + 1 == len(items):
                el = time.time() - t0
                print("[%s] %d/%d items, %.0fs elapsed, %.2fs per prompt" % (
                    prec, idx + 1, len(items), el, el / ((idx + 1) * len(CONDITIONS))),
                    flush=True)

        res = {"model": MODEL, "precision": prec, "bits": bits, "block": block,
               "n_items": len(items), "quantized_linears": n_q, "threads": THREADS,
               "variant": VARIANT, "seed": TEST_SEED,
               "conditions": CONDITIONS, "rows": rows}
        with open(os.path.join(args.out, prec + ".json"), "w", encoding="ascii") as f:
            json.dump(res, f, indent=1, sort_keys=True)
        del model
        gc.collect()
    print("done", flush=True)


if __name__ == "__main__":
    main()
