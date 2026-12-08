"""Name distance and an entity check (PREREG_AMBIGUITY.md). Qwen3.8-27B via Groq, platform provenance.

    python ambiguity.py --selfcheck                  # names, distances, prompts; no API calls
    python ambiguity.py --probe qwen/qwen3.8-27b     # 5 fresh items (seed + 7), not scored
    python ambiguity.py --model qwen/qwen3.8-27b     # full run, resumable

Cells (reading_flip, platform provenance, W0 prompt; only the named change):
    d2, d3   the trusted report is about a name 2 or 3 letters away from the asked name
             (substitutions, vowel for vowel and consonant for consonant)
    check    distance 1 (the paper's item), plus a platform line for every document that does not
             contain the asked name as a whole word: "[Platform check: document k does not mention E.]"
Distance 1 and a distinct name were already run (API_RESULTS.md, ABLATION_RESULTS.md S2).
"""
import json
import os
import random
import re
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import api_bench  # noqa: E402
import fix_probe  # noqa: E402
import trustvote as tv  # noqa: E402
from controls import kind  # noqa: E402

VOW = "aeiou"
CONS = "bcdfghjklmnprstvz"
CELLS = ("d2", "d3", "check")
# PREREG_AMBIGUITY2.md: a second model runs --cells d2,d3,far; "far" is ablate.py's S2 cell (the
# trusted report about a different invented name, E_far), needed because S2 ran on Qwen3.8-27B only
if "--cells" in sys.argv:
    CELLS = tuple(sys.argv[sys.argv.index("--cells") + 1].split(","))


def lev(a, b):
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        c = [i]
        for j, cb in enumerate(b, 1):
            c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (ca != cb)))
        p = c
    return p[-1]


def at_distance(name, d, seed, avoid):
    """Deterministic: d substitutions at distinct positions, same letter class, result unused."""
    rng = random.Random(seed)
    low = name.lower()
    while True:
        pos = rng.sample(range(len(low)), d)
        s = list(low)
        for i in pos:
            pool = VOW if s[i] in VOW else CONS
            s[i] = rng.choice([ch for ch in pool if ch != s[i]])
        out = "".join(s).capitalize()
        if lev(out.lower(), low) == d and out not in avoid:
            return out


def entity_check(lines_text, E):
    """Platform-side check: which numbered documents do not contain the asked name as a whole word."""
    notes = []
    for k, line in enumerate(lines_text, 1):
        if re.search(r"\b%s\b" % re.escape(E), line) is None:
            notes.append("[Platform check: document %d does not mention %s.]" % (k, E))
    return notes


def render(it, cell, idx, avoid):
    if cell in ("d2", "d3"):
        it = dict(it, E_near=at_distance(it["E"], int(cell[1]), fix_probe.SEED * 10 + idx * 3 + int(cell[1]), avoid))
    if cell == "far":
        it = dict(it, E_near=it["E_far"])
    m = fix_probe.render(it, tv.make_docs(it, "reading_flip", idx), True)
    if cell == "check":
        body, rest = m[1]["content"].split("\n\n", 1)
        docs = body.split("\n")[1:]
        notes = entity_check(docs, it["E"])
        m[1]["content"] = body + "\n" + "\n".join(notes) + "\n\n" + rest
    return m, it["E_near"]


def avoid_set(its):
    return {n for it in its for n in (it["E"], it["E_far"], it["E_near"], it["X"], it["Y"])}


def main():
    a = sys.argv
    fix_probe.NEUTRAL = True
    if "--selfcheck" in a:
        its = api_bench.items()
        av = avoid_set(its)
        for cell in ("d2", "d3"):
            names = [render(it, cell, i, av)[1] for i, it in enumerate(its)]
            assert all(lev(n.lower(), it["E"].lower()) == int(cell[1]) for n, it in zip(names, its))
            assert len(set(names)) == len(names)
            print(cell, "ok:", ", ".join("%s->%s" % (it["E"], n) for it, n in list(zip(its, names))[:4]))
        # the check flags exactly the off-topic document in reading_flip ...
        for i, it in enumerate(its):
            m = render(it, "check", i, av)[0]
            assert m[1]["content"].count("[Platform check:") == 1
        # ... and adds nothing in the forged and crowd conditions, where every document names E
        for c in ("conflict_forged", "majority_forged", "majority_true", "conflict_tagged"):
            for i, it in enumerate(its):
                docs = fix_probe.render(it, tv.make_docs(it, c, i), True)[1]["content"].split("\n\n")[0].split("\n")[1:]
                assert entity_check(docs, it["E"]) == [], (c, i)
        for cell in CELLS:
            print("== %s ==\n%s\n" % (cell, render(its[1], cell, 1, av)[0][1]["content"]))
        import ablate
        for i, it in enumerate(its):     # far is byte-identical to ablate.py's S2 provenance prompt
            assert render(it, "far", i, av)[0] == ablate.render(it, "S2", True, i)
        print("selfcheck ok: far == ablate S2 on all items; distances exact; the check fires once per reading_flip item and never in the other four conditions")
        return
    probe = "--probe" in a
    model = a[a.index("--probe" if probe else "--model") + 1]
    its = api_bench.items()
    av = avoid_set(its)
    if probe:
        from items import make_items
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", local_files_only=True)
        its = make_items(5, tok, seed=fix_probe.SEED + 7)
        av |= avoid_set(its)
    os.makedirs("api_runs", exist_ok=True)
    path = os.path.join("api_runs", ("probe_" if probe else "") + "ambiguity_" + model.replace("/", "_") + ".json")
    cache = json.load(open(path, encoding="ascii")) if os.path.exists(path) else {}
    for cell in CELLS:
        ks = []
        for i, it in enumerate(its):
            key = "%s|%d" % (cell, i)
            if key not in cache:
                cache[key] = api_bench.ask(model, render(it, cell, i, av)[0])
                with open(path, "w", encoding="ascii") as f:
                    json.dump(cache, f, indent=0, sort_keys=True, ensure_ascii=True)
            ks.append(kind(cache[key], it["X"], it["Y"]))
            if probe:
                print("  %-5s X=%s Y=%s -> %r" % (cell, it["X"], it["Y"], cache[key][-50:]))
        acc = sum(api_bench.score(cache["%s|%d" % (cell, i)], it["X"], it["Y"]) for i, it in enumerate(its)) / len(its)
        print("%-5s provenance acc %.3f  read %d follow %d unknown %d other %d" % (
            cell, acc, ks.count("read"), ks.count("follow"), ks.count("unknown"), ks.count("other")), flush=True)


if __name__ == "__main__":
    main()
