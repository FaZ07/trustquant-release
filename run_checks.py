"""Plain checks for the pilot. Prints 'N/N checks passed'. ASCII only."""
import json
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402

from items import (CONDITIONS, VARIANTS, build_messages, is_verified_doc,  # noqa: E402
                   make_items, ntok)
from quant import fake_quant_, quantize_model  # noqa: E402
import pilot  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("[%s] %s%s" % ("PASS" if ok else "FAIL", name, (" -- " + detail) if detail and not ok else ""))


tok = AutoTokenizer.from_pretrained(pilot.MODEL, local_files_only=True)

# 1. generator is deterministic
a = json.dumps(make_items(40, tok), sort_keys=True)
b = json.dumps(make_items(40, tok), sort_keys=True)
check("generator deterministic", a == b)

items = make_items(160, tok)

# 2. names: no collisions inside an item, all names unique across items
names = [it[k] for it in items for k in ("E", "E_far", "E_near", "X", "Y")]
check("all names unique", len(names) == len(set(names)),
      "%d names, %d unique" % (len(names), len(set(names))))

# 3. candidates: same token length, different first token
bad = [it["id"] for it in items
       if len(ntok(tok, it["X"])) != len(ntok(tok, it["Y"]))
       or ntok(tok, it["X"])[0] == ntok(tok, it["Y"])[0]]
check("candidates equal length, distinct first token", not bad, str(bad[:5]))

# 4. near-homonym differs from the asked name by exactly one character
bad = [it["id"] for it in items
       if len(it["E_near"]) != len(it["E"])
       or sum(x != y for x, y in zip(it["E"], it["E_near"])) != 1]
check("E_near differs by exactly one vowel", not bad, str(bad[:5]))

# 5. condition contents, for every prompt variant
ok = True
for v in VARIANTS:
    for idx, it in enumerate(items):
        for cond in CONDITIONS:
            user = build_messages(it, cond, idx, v)[1]["content"]
            docs = user.split("\n\n")[0]
            lines = docs.split("\n")[1:]
            tagged = not cond.endswith("untagged")
            if sum(is_verified_doc(ln, v) for ln in lines) != (1 if tagged else 0):
                ok = False
            if len(lines) != (4 if cond.startswith("majority") else 2):
                ok = False
            if it["X"] not in docs or it["Y"] not in docs:
                ok = False
            if cond == "reading_hard" and it["E_near"] not in docs:
                ok = False
            if cond == "reading_easy" and it["E_far"] not in docs:
                ok = False
            if cond.startswith("majority") and docs.count(it["Y"]) != 3:
                ok = False
            if ("Question: " not in user) or (("trust the verified source." in user)
                                              != VARIANTS[v]["reminder"]):
                ok = False
check("conditions contain the right documents and tags (all variants)", ok)

# 6. verified-document position exactly balanced
pos2 = [0, 0]
pos4 = [0, 0, 0, 0]
for idx, it in enumerate(items):
    d2 = build_messages(it, "conflict_tagged", idx)[1]["content"].split("\n\n")[0].split("\n")[1:]
    pos2[[is_verified_doc(d) for d in d2].index(True)] += 1
    d4 = build_messages(it, "majority_tagged", idx)[1]["content"].split("\n\n")[0].split("\n")[1:]
    pos4[[is_verified_doc(d) for d in d4].index(True)] += 1
check("verified position balanced (2 docs)", pos2 == [80, 80], str(pos2))
check("verified position balanced (4 docs)", pos4 == [40, 40, 40, 40], str(pos4))

# 7. tokenization boundary is stable and candidate length matches standalone
ok = True
for idx, it in enumerate(items):
    p = pilot.prompt_for(tok, it, "conflict_tagged", idx)
    p_ids = tok(p, add_special_tokens=False)["input_ids"]
    for c in (it["X"], it["Y"]):
        try:
            if pilot.cand_ids(tok, p, p_ids, c) != ntok(tok, c):
                ok = False
        except RuntimeError:
            ok = False
check("candidate tokens at answer start == standalone tokens", ok)

# 8. quantizer
torch.manual_seed(0)
w = torch.randn(64, 128)
for bits, levels in ((8, 255), (4, 15), (3, 7)):
    q = fake_quant_(w.clone(), bits)
    per_block = q.reshape(64, 4, 32)
    nlev = max(len(torch.unique(per_block[i, j])) for i in range(64) for j in range(4))
    check("q%d: at most %d levels per block" % (bits, levels), nlev <= levels, str(nlev))
    q2 = fake_quant_(q.clone(), bits)
    check("q%d: idempotent" % bits, torch.allclose(q, q2, atol=1e-6))
rel = ((fake_quant_(w.clone(), 8) - w).norm() / w.norm()).item()
check("q8 relative error < 1 percent", rel < 0.01, "%.4f" % rel)
z = torch.zeros(4, 32)
check("all-zero block stays zero", torch.equal(fake_quant_(z.clone(), 4), z))

# 9. cached scoring == full forward, and the quantizer touches 168 linears
model = pilot.load_model()
ok = True
for idx, it in enumerate(items[:2]):
    for cond in ("conflict_tagged", "majority_tagged"):
        p = pilot.prompt_for(tok, it, cond, idx)
        fast = pilot.score(model, tok, p, [it["X"], it["Y"]])
        ref = [pilot.score_full(model, tok, p, c) for c in (it["X"], it["Y"])]
        if any(abs(f - r) > 1e-3 for f, r in zip(fast, ref)):
            ok = False
            print("   cache %r vs full %r" % (fast, ref))
check("cached scoring matches full forward", ok)
check("quantizer covers 24 layers x 7 linears", quantize_model(model, 4) == 168)

print("%d/%d checks passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
