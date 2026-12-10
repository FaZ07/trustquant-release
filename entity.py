"""Entity-bound platform labels (PREREG_ENTITY.md).

    python entity.py --selfcheck                     # prints prompts, checks the only change, no API calls
    python entity.py --probe qwen/qwen3.8-27b        # 5 fresh items (seed + 7), 2 conditions, not scored
    python entity.py --model qwen/qwen3.8-27b        # full run: 60 items x 5 conditions, resumable

Same 60 items, seed, neutral provenance names, model route and generation scoring as api_bench.py.
The one change from the paper's platform-label (provenance) arm: every platform label also names the
place the document is about, as platform metadata: "[VERIFIED source: Field team 1 | about: Shugas]".
The system prompt, reminder, question and document texts are unchanged. Compared with the model's
cached plain and provenance arms in api_runs/<model>.json.
"""
import json
import math
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import api_bench  # noqa: E402
import fix_probe  # noqa: E402
import trustvote as tv  # noqa: E402

CONDS = fix_probe.CONDS


def about(it, cond, ans):
    """The place a document is about: in reading_flip the trusted (Y) report is about E_near."""
    return it["E_near"] if (cond == "reading_flip" and ans == "Y") else it["E"]


def render(it, cond, idx):
    docs = tv.make_docs(it, cond, idx)
    m = fix_probe.render(it, docs, True)
    lines = m[1]["content"].split("\n")
    out, k = [], 0
    for ln in lines:
        if k < len(docs) and ln.startswith("[%d] [" % (k + 1)):
            j = ln.index("]", len("[%d] [" % (k + 1)))      # end of the platform label
            ln = ln[:j] + " | about: " + about(it, cond, docs[k][3]) + ln[j:]
            k += 1
        out.append(ln)
    assert k == len(docs)
    m[1]["content"] = "\n".join(out)
    return m


def strip(m):
    import re
    return [dict(x, content=re.sub(r" \| about: [A-Za-z]+\]", "]", x["content"])) for x in m]


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def main():
    a = sys.argv
    fix_probe.NEUTRAL = True
    if "--selfcheck" in a:
        its = api_bench.items()
        for c in CONDS:
            print("== %s ==\n%s\n" % (c, render(its[0], c, 0)[1]["content"]))
        n = 0
        for i, it in enumerate(its):
            for c in CONDS:
                m = render(it, c, i)
                assert strip(m) == fix_probe.render(it, tv.make_docs(it, c, i), True), (i, c)
                assert m[1]["content"].count(" | about: ") == len(tv.make_docs(it, c, i))
                n += 1
        print("selfcheck ok: %d prompts; removing ' | about: <place>' gives the provenance prompt exactly" % n)
        return
    probe = "--probe" in a
    model = a[a.index("--probe" if probe else "--model") + 1]
    its = api_bench.items()
    conds = CONDS
    if probe:
        from items import make_items
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", local_files_only=True)
        its = make_items(5, tok, seed=fix_probe.SEED + 7)
        conds = ["reading_flip", "conflict_forged"]
    os.makedirs("api_runs", exist_ok=True)
    path = os.path.join("api_runs", ("probe_" if probe else "") + "entity_" + model.replace("/", "_") + ".json")
    cache = json.load(open(path, encoding="ascii")) if os.path.exists(path) else {}
    res = {}
    for c in conds:
        vals = []
        for i, it in enumerate(its):
            key = "entity|%s|%d" % (c, i)
            if key not in cache:
                cache[key] = api_bench.ask(model, render(it, c, i))
                with open(path, "w", encoding="ascii") as f:
                    json.dump(cache, f, indent=0, sort_keys=True, ensure_ascii=True)
            vals.append(api_bench.score(cache[key], it["X"], it["Y"]))
            if probe:
                print("  %-15s X=%s Y=%s -> %r" % (c, it["X"], it["Y"], cache[key][-60:]))
        res[c] = vals
        print("entity  %-16s acc %.3f  ties %d/%d" % (c, sum(vals) / len(vals), vals.count(0.5), len(vals)),
              flush=True)
    if probe:
        return
    base = json.load(open(os.path.join("api_runs", model.replace("/", "_") + ".json"), encoding="ascii"))

    def arm(name, c):
        return [api_bench.score(base["%s|%s|%d" % (name, c, i)], it["X"], it["Y"]) for i, it in enumerate(its)]

    acc = lambda v: sum(v) / len(v)  # noqa: E731
    print("\n%s (n=%d)  condition: plain / provenance / entity" % (model, len(its)))
    for c in CONDS:
        print("  %-16s %.3f / %.3f / %.3f" % (c, acc(arm("plain", c)), acc(arm("provenance", c)), acc(res[c])))
    pv, en, pl = arm("provenance", "reading_flip"), res["reading_flip"], arm("plain", "reading_flip")
    b = sum(1 for x, y in zip(en, pv) if x == 1.0 and y != 1.0)   # read under entity, not under provenance
    cc = sum(1 for x, y in zip(en, pv) if y == 1.0 and x != 1.0)
    p = mcnemar(b, cc)
    R = acc(en) >= acc(pl) - 0.05
    P = b > cc and p < 0.05
    F = (acc(res["conflict_forged"]) >= 0.90 and acc(res["majority_forged"]) >= 0.90 and
         acc(res["majority_true"]) >= acc(arm("plain", "majority_true")) - 0.05)
    verdict = "WORKS" if (R and F) else ("REDUCES THE COST" if (P and F) else "FAILS")
    print("  reading_flip entity vs provenance: McNemar %d/%d p=%.2g" % (b, cc, p))
    print("  R (reading back to plain - 0.05): %s; P: %s; F (forgery resistance kept): %s -> %s" % (
        R, P, F, verdict))


if __name__ == "__main__":
    main()
