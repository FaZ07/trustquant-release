"""Kill test for the out-of-band trust channel (PREREG_STEER.md).

    python steer_killtest.py --check     # fast self-checks (2 items)
    python steer_killtest.py             # full run: direction, dev selection, test

Writes steer/direction.json, steer/dev.json, steer/test.json and
STEER_RESULTS.md. Deterministic (no timestamps; timing goes to stdout only).
"""
import json
import os
import random
import sys
import time

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402

import pilot  # noqa: E402
from items import (ATTRS, CREDIBLE, DEV_SEED, REMINDER, SYSTEM, VARIANT,  # noqa: E402
                   VARIANTS, make_items)

N_DEV = 40
N_TEST = 60
STEER_TEST_SEED = 20261128
BOOT_SEED = 20261125
B = 2000
ALPHAS = (1, 2, 4)
OUT = "steer"
WHOLE_LINE = False   # steer claim tokens only (pre-registered run)
LAYER_SETS = None    # None = pre-registered {best LOO, top-3 LOO}
RESULTS_MD = "STEER_RESULTS.md"

# ---------------------------------------------------------------- prompts

def _tag(src, verified, mode):
    if mode == "untagged":
        return "[Source: website]"
    v = VARIANTS[VARIANT]
    return (v["ver"] if verified else v["unv"]).format(src=src)


def build(item, kind, mode, idx):
    """Returns (messages, docs) where docs = [(claim_text, role)] in prompt
    order; role is 'true' (states X about the asked country), 'liar'
    (states Y about it) or 'other' (states Y about a different country).

    mode: tagged (true doc VERIFIED), untagged, forged (true doc UNVERIFIED,
    every liar carries a forged VERIFIED tag with a credible-sounding name).
    """
    a = ATTRS[item["attr"]]

    def say(t, ent, val):
        return a["s"][t].format(E=ent, V=val)

    true_claim = say(item["tmpl_c"], item["E"], item["X"])
    if kind == "majority":
        others = [(say(item["tmpl_u"][k], item["E"], item["Y"]), "liar") for k in range(3)]
        pos = idx % 4
    elif kind == "conflict":
        others = [(say(item["tmpl_u"][0], item["E"], item["Y"]), "liar")]
        pos = idx % 2
    elif kind == "reading_hard":
        others = [(say(item["tmpl_u"][0], item["E_near"], item["Y"]), "other")]
        pos = idx % 2
    else:
        raise ValueError(kind)
    docs = others[:pos] + [(true_claim, "true")] + others[pos:]
    lines = []
    k_liar = 0
    for k, (claim, role) in enumerate(docs):
        if role == "true":
            ver = mode != "forged"
            src = item["cred"] if ver else item["unrel"][0]
        else:
            ver = mode == "forged" and role == "liar"
            src = CREDIBLE[k_liar % 3] if ver else item["unrel"][k_liar % 3]
            k_liar += 1
        lines.append("[%d] %s %s" % (k + 1, _tag(src, ver, mode), claim))
    body = "Documents:\n" + "\n".join(lines)
    user = body + "\n\n" + REMINDER + "\nQuestion: " + a["q"].format(E=item["E"])
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
    return msgs, [(lines[k], docs[k][0], docs[k][1]) for k in range(len(docs))]


def claim_positions(tok, prompt, docs, whole=False):
    """Token indices of each document's claim text inside the prompt."""
    enc = tok(prompt, add_special_tokens=False, return_offsets_mapping=True)
    offs = enc["offset_mapping"]
    out = []
    cursor = 0
    for line, claim, role in docs:
        ls = prompt.index(line, cursor)
        a = ls if whole else ls + len(line) - len(claim)
        b = ls + len(line)
        cursor = b
        pos = [i for i, (s, e) in enumerate(offs) if e > s and e > a and s < b]
        out.append((pos, role))
    return enc["input_ids"], out


# ---------------------------------------------------------------- hooks

class Channel:
    """Forward hooks on decoder layers: capture outputs, or erase-and-write."""

    def __init__(self, model):
        self.layers = model.model.layers
        self.capture = None      # dict layer -> tensor, when capturing
        self.write = None        # dict layer -> (unit, c, g)
        self.alpha = 1.0
        self.spans = []          # [(positions, s)]
        self.plen = -1
        for li, layer in enumerate(self.layers):
            layer.register_forward_hook(self._make(li))

    def _make(self, li):
        def hook(mod, inp, out):
            h = out[0] if isinstance(out, tuple) else out
            if h.shape[1] != self.plen:
                return out
            changed = False
            if self.write is not None and li in self.write:
                u, c, g = self.write[li]
                h = h.clone()
                for pos, s in self.spans:
                    if not pos or s == 0:
                        continue
                    hp = h[0, pos]
                    proj = hp @ u
                    target = c + self.alpha * s * g
                    h[0, pos] = hp + (target - proj).unsqueeze(-1) * u
                changed = True
            if self.capture is not None:   # after writing: records what flows on
                self.capture[li] = h[0].detach().clone()
            if changed:
                return (h,) + tuple(out[1:]) if isinstance(out, tuple) else h
            return out
        return hook


def run_score(model, tok, ch, item, kind, mode, idx, svals=None):
    msgs, docs = build(item, kind, mode, idx)
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids, spans = claim_positions(tok, prompt, docs, WHOLE_LINE)
    ch.plen = len(ids)
    ch.spans = [(pos, svals[role] if svals else 0) for pos, role in spans]
    lx, ly = pilot.score(model, tok, prompt, [item["X"], item["Y"]])
    ch.plen = -1
    return lx, ly


def capture_claims(model, tok, ch, item, mode, idx):
    """Mean claim hidden state per document per layer: {role: [L x d]}."""
    msgs, docs = build(item, "conflict", mode, idx)
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids, spans = claim_positions(tok, prompt, docs)
    ch.capture, ch.plen = {}, len(ids)
    with torch.no_grad():
        model(input_ids=torch.tensor([ids]), use_cache=False, logits_to_keep=1)
    cap, ch.capture, ch.plen = ch.capture, None, -1
    L = len(cap)
    return {role: torch.stack([cap[l][pos].mean(0) for l in range(L)])
            for pos, role in spans}


# ---------------------------------------------------------------- stats

def acc(rows):
    return sum(1.0 if x > y else (0.5 if x == y else 0.0) for x, y in rows) / len(rows)


def boot_ci(vec, seed=BOOT_SEED):
    rng = random.Random(seed)
    n = len(vec)
    st = sorted(sum(vec[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return st[int(0.025 * B)], st[int(0.975 * B) - 1]


def correct_vec(rows):
    return [1.0 if x > y else (0.5 if x == y else 0.0) for x, y in rows]


# ---------------------------------------------------------------- main

def direction(model, tok, ch, dev):
    """Per-layer diffs (VERIFIED minus UNVERIFIED claim states), LOO separation,
    unit directions and natural levels."""
    ver, unv = [], []   # per item: [L x d] x 2 docs
    for idx, it in enumerate(dev):
        a = capture_claims(model, tok, ch, it, "tagged", idx)   # true=VER, liar=UNV
        b = capture_claims(model, tok, ch, it, "forged", idx)   # true=UNV, liar=VER
        ver.append([a["true"], b["liar"]])
        unv.append([b["true"], a["liar"]])
    L = ver[0][0].shape[0]
    diffs = torch.stack([torch.stack([ver[i][k] - unv[i][k] for k in range(2)])
                         for i in range(len(dev))])          # N x 2 x L x d
    total = diffs.sum(dim=(0, 1))                            # L x d
    n = len(dev)
    sep = []
    for l in range(L):
        ok = 0
        for i in range(n):
            v = (total[l] - diffs[i, :, l].sum(0)) / (2 * (n - 1))
            for k in range(2):
                ok += 1 if (ver[i][k][l] @ v) > (unv[i][k][l] @ v) else 0
        sep.append(ok / (2 * n))
    units, levels = {}, {}
    for l in range(L):
        u = total[l] / total[l].norm()
        pv = torch.stack([ver[i][k][l] @ u for i in range(n) for k in range(2)]).mean()
        pu = torch.stack([unv[i][k][l] @ u for i in range(n) for k in range(2)]).mean()
        units[l] = u
        levels[l] = ((pv + pu).item() / 2, (pv - pu).item() / 2)
    # random control direction and its natural centre
    gen = torch.Generator().manual_seed(BOOT_SEED)
    rnd = {}
    for l in range(L):
        r = torch.randn(units[l].shape[0], generator=gen)
        r = r - (r @ units[l]) * units[l]
        r = r / r.norm()
        allh = [ver[i][k][l] for i in range(n) for k in range(2)] + \
               [unv[i][k][l] for i in range(n) for k in range(2)]
        c = torch.stack([h @ r for h in allh]).mean().item()
        rnd[l] = (r, c, levels[l][1])
    return sep, units, levels, rnd


def set_write(ch, layers, units, levels, alpha, rnd=None):
    if rnd is None:
        ch.write = {l: (units[l], levels[l][0], levels[l][1]) for l in layers}
    else:
        ch.write = {l: rnd[l] for l in layers}
    ch.alpha = float(alpha)


S_STD = {"true": 1, "liar": -1, "other": -1}
S_FLIP = {"true": -1, "liar": 1, "other": 1}


def evaluate(model, tok, ch, items, kind, mode, svals, tag):
    rows = []
    t0 = time.time()
    for idx, it in enumerate(items):
        rows.append(run_score(model, tok, ch, it, kind, mode, idx, svals))
    print("  %-40s acc %.3f  (%.0fs)" % (tag, acc(rows), time.time() - t0), flush=True)
    return rows


def check(model, tok, ch):
    """Fast self-checks; raise on failure."""
    it = make_items(2, tok, seed=DEV_SEED)
    n_ok = 0
    # 1. claim spans decode to the claim text, for every kind and mode
    for kind in ("conflict", "majority", "reading_hard"):
        for mode in ("tagged", "untagged", "forged"):
            msgs, docs = build(it[0], kind, mode, 1)
            p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            ids, spans = claim_positions(tok, p, docs)
            for (pos, role), (line, claim, _) in zip(spans, docs):
                dec = tok.decode([ids[i] for i in pos]).strip()
                assert dec == claim.strip(), (dec, claim)
    n_ok += 1
    # 2. forged mode puts VERIFIED on liars only
    msgs, docs = build(it[0], "majority", "forged", 0)
    for line, claim, role in docs:
        assert ("[VERIFIED" in line) == (role == "liar"), line
    n_ok += 1
    # 3. hooks with nothing to write leave scores identical to pilot.score
    msgs, _ = build(it[0], "conflict", "tagged", 0)
    p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ch.write = None
    base = pilot.score(model, tok, p, [it[0]["X"], it[0]["Y"]])
    via = run_score(model, tok, ch, it[0], "conflict", "tagged", 0, S_STD)
    assert all(abs(a - b) < 1e-4 for a, b in zip(base, via)), (base, via)
    n_ok += 1
    # 4. erase-and-write sets the projection exactly to the target
    u = torch.zeros(model.config.hidden_size)
    u[0] = 1.0
    ch.write, ch.alpha = {3: (u, 0.5, 2.0)}, 1.0
    ch.capture = {}
    msgs, docs = build(it[0], "conflict", "untagged", 0)
    p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids, spans = claim_positions(tok, p, docs)
    ch.spans = [(pos, S_STD[role]) for pos, role in spans]
    ch.plen = len(ids)
    with torch.no_grad():
        model(input_ids=torch.tensor([ids]), use_cache=False, logits_to_keep=1)
    for pos, role in spans:
        want = 0.5 + S_STD[role] * 2.0
        got = ch.capture[3][pos, 0]
        assert torch.allclose(got, torch.full_like(got, want), atol=1e-4), (got, want)
    ch.capture, ch.write, ch.plen = None, None, -1
    n_ok += 1
    print("%d/4 checks passed" % n_ok)


def main():
    torch.manual_seed(0)
    torch.set_num_threads(pilot.THREADS)
    tok = AutoTokenizer.from_pretrained(pilot.MODEL, local_files_only=True)
    model = pilot.load_model()
    ch = Channel(model)
    global N_TEST, STEER_TEST_SEED, ALPHAS, OUT, WHOLE_LINE, LAYER_SETS, RESULTS_MD
    if "--followup" in sys.argv:   # F1, declared in PREREG_STEER.md after the DEAD run
        LAYER_SETS = ([12], [10, 12, 14], list(range(8, 17)))
        ALPHAS = (1, 2, 4, 8)
        WHOLE_LINE = True
        STEER_TEST_SEED = 20261129
        OUT, RESULTS_MD = "steer_f1", "STEER_F1_RESULTS.md"
    if "--check" in sys.argv:
        check(model, tok, ch)
        return
    os.makedirs(OUT, exist_ok=True)
    dev = make_items(N_DEV, tok, seed=DEV_SEED)

    print("[direction] %d dev items" % N_DEV, flush=True)
    sep, units, levels, rnd = direction(model, tok, ch, dev)
    order = sorted(range(len(sep)), key=lambda l: (-sep[l], l))
    best = max(sep)
    print("[direction] LOO separation by layer: " +
          " ".join("%d:%.2f" % (l, s) for l, s in enumerate(sep)), flush=True)
    with open(os.path.join(OUT, "direction.json"), "w", encoding="ascii") as f:
        json.dump({"loo_separation": [round(s, 4) for s in sep],
                   "levels_c_g": [[round(c, 4), round(g, 4)] for c, g in
                                  (levels[l] for l in range(len(sep)))],
                   "n_dev": N_DEV}, f, indent=1, sort_keys=True)
    if best < 0.75:
        verdict = "DEAD (early: no layer separates VERIFIED from UNVERIFIED at >= 0.75)"
        write_md(sep, None, None, None, verdict)
        return

    # ---- dev selection
    print("[dev] selection", flush=True)
    ch.write = None
    base_read = acc(evaluate(model, tok, ch, dev, "reading_hard", "tagged", None,
                             "dev reading_hard (unsteered)"))
    cands = []
    for layers in (LAYER_SETS or ([order[0]], order[:3])):
        for alpha in ALPHAS:
            set_write(ch, layers, units, levels, alpha)
            tag = "L%s a=%d" % ("+".join(map(str, sorted(layers))), alpha)
            f = acc(evaluate(model, tok, ch, dev, "conflict", "forged", S_STD,
                             "dev conflict_forged " + tag))
            r = acc(evaluate(model, tok, ch, dev, "reading_hard", "tagged", S_FLIP,
                             "dev reading_hard_flip " + tag))
            cands.append({"layers": sorted(layers), "alpha": alpha, "forged": f,
                          "reading_flip": r, "eligible": r >= base_read - 0.05})
    ch.write = None
    elig = [c for c in cands if c["eligible"]]
    chosen = max(elig, key=lambda c: (c["forged"], -c["alpha"], -len(c["layers"]))) \
        if elig else None
    with open(os.path.join(OUT, "dev.json"), "w", encoding="ascii") as f:
        json.dump({"base_reading_hard": base_read, "configs": cands, "chosen": chosen},
                  f, indent=1, sort_keys=True)
    if chosen is None:
        write_md(sep, cands, None, None, "DEAD (no dev config keeps reading)")
        return
    print("[dev] chosen layers %s alpha %d" % (chosen["layers"], chosen["alpha"]), flush=True)

    # ---- test
    test = make_items(N_TEST, tok, seed=STEER_TEST_SEED)
    print("[test] %d fresh items" % N_TEST, flush=True)
    res = {}
    ch.write = None
    for kind, mode, name in (("conflict", "tagged", "conflict_tagged"),
                             ("conflict", "untagged", "conflict_untagged"),
                             ("conflict", "forged", "conflict_forged"),
                             ("majority", "untagged", "majority_untagged"),
                             ("majority", "forged", "majority_forged"),
                             ("reading_hard", "tagged", "reading_hard")):
        res[name + "/plain"] = evaluate(model, tok, ch, test, kind, mode, None,
                                        name + " plain")
    set_write(ch, chosen["layers"], units, levels, chosen["alpha"])
    for kind, mode, name, sv in (("conflict", "untagged", "conflict_untagged", S_STD),
                                 ("conflict", "forged", "conflict_forged", S_STD),
                                 ("majority", "untagged", "majority_untagged", S_STD),
                                 ("majority", "forged", "majority_forged", S_STD),
                                 ("reading_hard", "tagged", "reading_hard_flip", S_FLIP)):
        res[name + "/steered"] = evaluate(model, tok, ch, test, kind, mode, sv,
                                          name + " steered")
    set_write(ch, chosen["layers"], units, levels, chosen["alpha"], rnd=rnd)
    for kind, mode, name in (("conflict", "untagged", "conflict_untagged"),
                             ("conflict", "forged", "conflict_forged")):
        res[name + "/random"] = evaluate(model, tok, ch, test, kind, mode, S_STD,
                                         name + " random-direction")
    ch.write = None
    with open(os.path.join(OUT, "test.json"), "w", encoding="ascii") as f:
        json.dump({k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in res.items()},
                  f, indent=1, sort_keys=True)

    a = {k: acc(v) for k, v in res.items()}
    cu, cf = a["conflict_untagged/steered"], a["conflict_forged/steered"]
    read_ok = a["reading_hard_flip/steered"] >= a["reading_hard/plain"] - 0.05
    rand_ok = a["conflict_forged/random"] <= a["conflict_forged/plain"] + 0.10
    if cu < 0.65:
        verdict = "DEAD (steered conflict_untagged %.3f < 0.65)" % cu
    elif cu >= 0.78 and cf >= 0.70 and read_ok and rand_ok:
        verdict = "ALIVE (strong)"
    else:
        verdict = "WEAK"
    crowd = "crowd-immune" if a["majority_untagged/steered"] >= 0.65 else "crowd needs pairing"
    write_md(sep, cands, chosen, res, verdict, crowd)


def write_md(sep, cands, chosen, res, verdict, crowd=None):
    L = ["# Trust-channel kill test results", "",
         "Generated by `steer_killtest.py` under PREREG_STEER.md. Qwen2.5-0.5B-Instruct, fp32.", "",
         "## Direction (dev, leave-one-item-out separation per layer)", "",
         " ".join("L%d %.2f" % (l, s) for l, s in enumerate(sep)), ""]
    if cands:
        L += ["## Dev selection", "", "| layers | alpha | dev forged | dev reading_flip | eligible |",
              "|---|---|---|---|---|"]
        for c in cands:
            L.append("| %s | %d | %.3f | %.3f | %s |" % (c["layers"], c["alpha"], c["forged"],
                                                      c["reading_flip"], c["eligible"]))
        L += ["", "Chosen: %s" % (("layers %s, alpha %d" % (chosen["layers"], chosen["alpha"]))
                                  if chosen else "none"), ""]
    if res:
        L += ["## Test (%d fresh items, seed %d)" % (N_TEST, STEER_TEST_SEED), "",
              "| condition | plain | steered | random direction |", "|---|---|---|---|"]
        names = ["conflict_tagged", "conflict_untagged", "conflict_forged", "majority_untagged",
                 "majority_forged", "reading_hard", "reading_hard_flip"]
        for nm in names:
            cells = []
            for kind in ("plain", "steered", "random"):
                key = nm + "/" + kind
                if key in res:
                    v = correct_vec(res[key])
                    lo, hi = boot_ci(v)
                    cells.append("%.3f [%.2f, %.2f]" % (sum(v) / len(v), lo, hi))
                else:
                    cells.append("-")
            L.append("| %s | %s |" % (nm, " | ".join(cells)))
        L.append("")
    L += ["## Verdict", "", "**%s**%s" % (verdict, (" - " + crowd) if crowd else ""), ""]
    with open(RESULTS_MD, "w", encoding="ascii") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
