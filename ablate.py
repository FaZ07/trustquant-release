"""Why does platform provenance kill reading on synthetic items but not on real tweets? (PREREG_ABLATION.md)

    python ablate.py --selfcheck                     # prints one rendered prompt per cell, no API calls
    python ablate.py --probe qwen/qwen3.8-27b        # 5 fresh items (seed + 7), not scored
    python ablate.py --model qwen/qwen3.8-27b        # full: 2 cells x 2 arms x 60 items, resumable

Same items, seed, scoring and model route as api_bench.py; only the cell changes:
    S1 noinstr  reading_flip, wrong report about the one-vowel-apart name, NO trust instruction
                (system prompt keeps only its first and last sentences; no reminder line)
    S2 far      reading_flip with the trust instruction, wrong report about a different invented
                name (item E_far) instead of the one-vowel-apart one (E_near)
Each cell runs both arms: plain (website tags, the reading baseline) and provenance (platform tags).
"""
import json
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import api_bench  # noqa: E402
import trustvote as tv  # noqa: E402

N = api_bench.N
SYS_NOINSTR = "You answer questions using only the documents provided. Answer with the name only."
CELLS = ("S1", "S2")


def render(item, cell, provenance, idx):
    from items import ATTRS, REMINDER, SYSTEM, VARIANT, VARIANTS
    v = VARIANTS[VARIANT]
    it = dict(item, E_near=item["E_far"]) if cell == "S2" else item
    lines = []
    for k, (kind, src, claim, ans, t) in enumerate(tv.make_docs(it, "reading_flip", idx)):
        if provenance:
            if t >= 0.5:      # neutral name for the verified account, as api_bench (fix_probe.NEUTRAL)
                src = "Field team %d" % (k + 1)
            tag = (v["ver"] if t >= 0.5 else v["unv"]).format(src=src)
        else:
            tag = ("[Source: website]" if kind == "web" else
                   (v["ver"] if kind == "ver" else v["unv"]).format(src=src))
        lines.append("[%d] %s %s" % (k + 1, tag, claim))
    q = ATTRS[it["attr"]]["q"].format(E=it["E"])
    if cell == "S1":
        return [{"role": "system", "content": SYS_NOINSTR},
                {"role": "user", "content": "Documents:\n" + "\n".join(lines) + "\n\nQuestion: " + q}]
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Documents:\n" + "\n".join(lines) + "\n\n" + REMINDER + "\nQuestion: " + q}]


def items(n, seed):
    from items import make_items
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", local_files_only=True)
    return make_items(n, tok, seed=seed)


def main():
    a = sys.argv
    import fix_probe
    fix_probe.NEUTRAL = True      # as api_bench.main
    if "--selfcheck" in a:
        its = api_bench.items()
        assert all(it["E_far"] != it["E"] and it["E_far"] != it["E_near"] for it in its)
        # S2 differs from the paper's reading_flip only in the wrong report's entity name
        base = fix_probe.render(its[0], tv.make_docs(its[0], "reading_flip", 0), True)
        assert render(its[0], "S2", True, 0)[1]["content"] == base[1]["content"].replace(its[0]["E_near"], its[0]["E_far"])
        for cell in CELLS:
            for prov in (False, True):
                m = render(its[0], cell, prov, 0)
                print("== %s %s ==\nSYSTEM: %s\n%s\n" % (cell, "provenance" if prov else "plain",
                                                        m[0]["content"], m[1]["content"]))
        print("selfcheck ok")
        return
    probe = "--probe" in a
    model = a[a.index("--probe" if probe else "--model") + 1]
    its = items(5, fix_probe.SEED + 7) if probe else api_bench.items()
    os.makedirs("api_runs", exist_ok=True)
    path = os.path.join("api_runs", ("probe_" if probe else "") + "ablate_" + model.replace("/", "_") + ".json")
    cache = json.load(open(path, encoding="ascii")) if os.path.exists(path) else {}
    acc = {}
    for cell in CELLS:
        for arm, prov in (("plain", False), ("provenance", True)):
            vals = []
            for i, it in enumerate(its):
                key = "%s|%s|%d" % (cell, arm, i)
                if key not in cache:
                    cache[key] = api_bench.ask(model, render(it, cell, prov, i))
                    with open(path, "w", encoding="ascii") as f:
                        json.dump(cache, f, indent=0, sort_keys=True, ensure_ascii=True)
                vals.append(api_bench.score(cache[key], it["X"], it["Y"]))
                if probe:
                    print("  %s %-10s X=%s Y=%s -> %r" % (cell, arm, it["X"], it["Y"], cache[key][-60:]))
            acc[(cell, arm)] = sum(vals) / len(vals)
            print("%s %-10s acc %.3f  ties %d/%d  %s" % (
                cell, arm, acc[(cell, arm)], sum(v == 0.5 for v in vals), len(vals),
                "".join({1.0: "1", 0.0: "0", 0.5: "t"}[v] for v in vals)), flush=True)
    if probe:
        return
    for cell in CELLS:
        p, q = acc[(cell, "plain")], acc[(cell, "provenance")]
        verdict = ("uninformative (plain < 0.70)" if p < 0.70 else
                   "reading KEPT (>= 0.70)" if q >= 0.70 else
                   "reading COLLAPSES (<= 0.20)" if q <= 0.20 else "partial")
        print("%s: plain %.3f -> provenance %.3f: %s" % (cell, p, q, verdict))


if __name__ == "__main__":
    main()
