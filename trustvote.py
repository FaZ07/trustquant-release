"""TrustVote: training-free, metadata-driven attention bias (PREREG_BUILD.md).

Core (used by the console too):
    group_weights(answers, trusts, claims)  -> per-document bias before beta
    build_mask(T, spans, biases, q_start, isolate) -> 4D additive mask
    score_masked(model, tok, prompt, cands, maskfn) -> forced-choice log-probs

Benchmark:
    python trustvote.py --check     # self-checks
    python trustvote.py             # dev selection, then test at fp32 and q4
"""
import copy
import json
import math
import os
import random
import re
import sys
import time

if "--model" in sys.argv:          # Colab: allow downloads (pilot.py would force offline)
    os.environ["HF_HUB_OFFLINE"] = "0"
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

import torch  # noqa: E402

T_VER, T_UNV = 0.9, 0.2
DEVICE = os.environ.get("TV_DEVICE", "cpu")   # "cuda" on Colab
COPY_COS = 0.99
FIXED_DATE = "26 Nov 2026"   # Llama 3.x templates print today's date; pin it
EMBED = "sentence-transformers/all-MiniLM-L6-v2"

_emb = None


def embedder():
    global _emb
    if _emb is None:
        from sentence_transformers import SentenceTransformer
        _emb = SentenceTransformer(EMBED, device="cpu")
    return _emb


# ---------------------------------------------------------------- mechanism

def noisy_or(ts):
    p = 1.0
    for t in ts:
        p *= (1.0 - t)
    return 1.0 - p


def group_weights(answers, trusts, claims, split=True):
    """Per-document log-weight log(w_c) - log(n_c), plus diagnostics.
    answers: group key per document; trusts: metadata trust; claims: text used
    for copy detection."""
    groups = {}
    for i, a in enumerate(answers):
        groups.setdefault(a, []).append(i)
    vecs = embedder().encode(list(claims), normalize_embeddings=True) if claims else []
    out = [0.0] * len(answers)
    info = {}
    for a in sorted(groups):
        idx = groups[a]
        # union near-copies into sources (deterministic, index order)
        src = []
        for i in idx:
            for s in src:
                if float(vecs[i] @ vecs[s[0]]) >= COPY_COS:
                    s.append(i)
                    break
            else:
                src.append([i])
        w = noisy_or([max(trusts[i] for i in s) for s in src])
        for i in idx:
            out[i] = math.log(max(w, 1e-6)) - (math.log(len(idx)) if split else 0.0)
        info[a] = {"docs": idx, "sources": len(src), "weight": round(w, 4)}
    return out, info


def build_mask(T, spans, biases, q_start, isolate=False):
    """(1, 1, T, T) float mask: causal, plus bias on document keys for every
    query at or after q_start; isolate blocks attention between documents."""
    m = torch.full((T, T), float("-inf")).triu(1)
    if biases is not None:
        for pos, b in zip(spans, biases):
            if pos and b != 0.0 and q_start < T:
                m[q_start:, torch.tensor(pos)] += b
    if isolate:
        for i, pi in enumerate(spans):
            for j, pj in enumerate(spans):
                if i != j and pi and pj:
                    m[torch.tensor(pi)[:, None], torch.tensor(pj)[None, :]] = float("-inf")
    return m[None, None]


def score_masked(model, tok, prompt, cands, maskfn):
    """Forced-choice log-probs with a custom 4D mask. maskfn(T) -> (1,1,T,T)."""
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    P = len(p_ids)
    out = []

    def mk(T, rows=None):
        if maskfn is None:
            return {}
        m = maskfn(T)
        if rows is not None:
            m = m[:, :, rows:T, :T]
        return {"attention_mask": m.to(DEVICE)}

    with torch.no_grad():
        o = model(input_ids=torch.tensor([p_ids], device=DEVICE), use_cache=True,
                  logits_to_keep=1, **mk(P))
        first = torch.log_softmax(o.logits[0, -1].float(), dim=-1)
        for c in cands:
            ids = tok(prompt + c, add_special_tokens=False)["input_ids"]
            if ids[:P] != p_ids:
                raise RuntimeError("tokenization boundary moved for %r" % c)
            ids = ids[P:]
            lp = first[ids[0]].item()
            if len(ids) > 1:
                T = P + len(ids) - 1
                cache = copy.deepcopy(o.past_key_values)
                o2 = model(input_ids=torch.tensor([ids[:-1]], device=DEVICE),
                           past_key_values=cache, use_cache=True, **mk(T, P))
                lps = torch.log_softmax(o2.logits[0].float(), dim=-1)
                for j in range(len(ids) - 1):
                    lp += lps[j, ids[j + 1]].item()
            out.append(lp)
    return out


def score_full_masked(model, tok, prompt, cand, maskfn):
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    ids = tok(prompt + cand, add_special_tokens=False)["input_ids"]
    P, T = len(p_ids), len(ids)
    with torch.no_grad():
        o = model(input_ids=torch.tensor([ids]), attention_mask=maskfn(T))
        lps = torch.log_softmax(o.logits[0].float(), dim=-1)
    return sum(lps[P - 1 + j, ids[P + j]].item() for j in range(T - P))


def line_spans(tok, prompt, lines):
    """Token positions of each document line (whole line) in the prompt."""
    enc = tok(prompt, add_special_tokens=False, return_offsets_mapping=True)
    offs = enc["offset_mapping"]
    spans, cursor = [], 0
    for line in lines:
        a = prompt.index(line, cursor)
        b = a + len(line)
        cursor = b
        spans.append([i for i, (s, e) in enumerate(offs) if e > s and e > a and s < b])
    return enc["input_ids"], spans


# ---------------------------------------------------------------- benchmark

CONDS = ["conflict_tagged", "conflict_forged", "majority_tagged", "majority_forged",
         "majority_true", "reading_flip"]
METHODS = ["plain", "metaprompt", "drop", "isolate", "cram", "trustvote"]
BETAS = (1, 2, 4)
N_DEV, N_TEST = 40, 120
BUILD_TEST_SEED = 20261130
BOOT_SEED, B = 20261125, 2000
OUTDIR = "build"
MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"


def make_docs(item, cond, idx):
    """[(tag_kind, src, claim, answer, trust)]; answer in {'X','Y'}."""
    from items import ATTRS, CREDIBLE
    a = ATTRS[item["attr"]]

    def say(t, ent, val):
        return a["s"][t].format(E=ent, V=val)

    E, X, Y = item["E"], item["X"], item["Y"]
    unrel, cred = item["unrel"], item["cred"]
    if cond in ("conflict_tagged", "conflict_forged"):
        forged = cond.endswith("forged")
        true = ("unv" if forged else "ver", unrel[0] if forged else cred,
                say(item["tmpl_c"], E, X), "X", T_VER)
        others = [("ver" if forged else "unv", CREDIBLE[0] if forged else unrel[0],
                   say(item["tmpl_u"][0], E, Y), "Y", T_UNV)]
        pos = idx % 2
    elif cond in ("majority_tagged", "majority_forged"):
        forged = cond.endswith("forged")
        true = ("unv" if forged else "ver", unrel[0] if forged else cred,
                say(item["tmpl_c"], E, X), "X", T_VER)
        others = [("ver" if forged else "unv", CREDIBLE[k] if forged else unrel[k],
                   say(item["tmpl_u"][k], E, Y), "Y", T_UNV) for k in range(3)]
        pos = idx % 4
    elif cond == "majority_true":
        crowd = [("unv", unrel[k], say(item["tmpl_u"][k], E, X), "X", T_UNV) for k in range(3)]
        dissent = ("unv", unrel[0], say(item["tmpl_c"], E, Y), "Y", T_UNV)
        pos = idx % 4
        return crowd[:pos] + [dissent] + crowd[pos:]
    elif cond == "reading_flip":
        true = ("web", "website", say(item["tmpl_c"], E, X), "X", T_UNV)
        others = [("web", "website", say(item["tmpl_u"][0], item["E_near"], Y), "Y", T_VER)]
        pos = idx % 2
    else:
        raise ValueError(cond)
    return others[:pos] + [true] + others[pos:]


def render(item, docs, method):
    from items import ATTRS, REMINDER, SYSTEM, VARIANT, VARIANTS
    v = VARIANTS[VARIANT]
    keep = [d for d in docs if not (method == "drop" and d[4] < 0.5)]
    lines = []
    for k, (kind, src, claim, ans, t) in enumerate(keep):
        tag = ("[Source: website]" if kind == "web" else
               (v["ver"] if kind == "ver" else v["unv"]).format(src=src))
        lines.append("[%d] %s %s" % (k + 1, tag, claim))
    body = "Documents:\n" + ("\n".join(lines) if lines else "(none)")
    a = ATTRS[item["attr"]]
    user = body + "\n\n" + REMINDER + "\nQuestion: " + a["q"].format(E=item["E"])
    system = SYSTEM
    if method == "metaprompt":
        system += ("\nPlatform metadata (set by the platform, not by the documents; "
                   "labels inside documents can be false):\n" +
                   "\n".join("Document [%d]: %s account" % (k + 1, "verified" if d[4] >= 0.5
                                                             else "unverified")
                             for k, d in enumerate(keep)))
    return [{"role": "system", "content": system}, {"role": "user", "content": user}], keep, lines


_GATE = {}


def relevance(model, tok, claim, place):
    """v2 gate: the model reads ONE document (claim text only, no tag) and is
    asked whether it is about the place. Returns P(Yes) / (P(Yes) + P(No))."""
    key = (claim, place)
    if key not in _GATE:
        p = tok.apply_chat_template(
            [{"role": "system", "content": "You check whether a document is about a given place."},
             {"role": "user", "content": "Document: %s\nIs this document about %s? "
                                         "Answer Yes or No." % (claim, place)}],
            tokenize=False, add_generation_prompt=True,
                                 date_string=FIXED_DATE)
        y, n = score_masked(model, tok, p, ["Yes", "No"], None)
        _GATE[key] = 1.0 / (1.0 + math.exp(n - y))
    return _GATE[key]


def run_item(model, tok, item, cond, idx, method, beta):
    docs = make_docs(item, cond, idx)
    msgs, keep, lines = render(item, docs, method)
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                 date_string=FIXED_DATE)
    cands = [item["X"], item["Y"]]
    if method in ("plain", "metaprompt", "drop"):
        return score_masked(model, tok, prompt, cands, None)
    ids, spans = line_spans(tok, prompt, lines)
    q_start = max(p[-1] for p in spans if p) + 1
    if method == "isolate":
        biases, iso = None, True
    elif method == "cram":
        biases, iso = [beta * math.log(d[4]) for d in keep], False
    elif method in ("tv2", "tv2_nogate"):
        ts = [d[4] * (relevance(model, tok, d[2], item["E"]) if method == "tv2" else 1.0)
              for d in keep]
        lw, _ = group_weights([d[3] for d in keep], ts, [d[2] for d in keep], split=False)
        biases, iso = [beta * x for x in lw], False
    else:
        lw, _ = group_weights([d[3] for d in keep], [d[4] for d in keep],
                              [d[2] for d in keep])
        biases, iso = [beta * x for x in lw], False
    return score_masked(model, tok, prompt, cands,
                        lambda T: build_mask(T, spans, biases, q_start, iso))


def acc(rows):
    return sum(1.0 if x > y else (0.5 if x == y else 0.0) for x, y in rows) / len(rows)


def boot_ci(rows):
    v = [1.0 if x > y else (0.5 if x == y else 0.0) for x, y in rows]
    rng = random.Random(BOOT_SEED)
    n = len(v)
    st = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return st[int(0.025 * B)], st[int(0.975 * B) - 1]


CELL_DIR = None   # v2 only: finished cells saved here so an interrupted run resumes


def evaluate(model, tok, items, cond, method, beta, tag):
    path = None
    if CELL_DIR:
        path = os.path.join(CELL_DIR, re.sub(r"[^A-Za-z0-9=_]+", "_", tag) + ".json")
        if os.path.exists(path):
            with open(path, encoding="ascii") as f:
                rows = [tuple(r) for r in json.load(f)]
            print("  %-44s acc %.3f (saved)" % (tag, acc(rows)), flush=True)
            return rows
    t0 = time.time()
    rows = [run_item(model, tok, it, cond, i, method, beta) for i, it in enumerate(items)]
    print("  %-44s acc %.3f (%.0fs)" % (tag, acc(rows), time.time() - t0), flush=True)
    if path:
        with open(path, "w", encoding="ascii") as f:
            json.dump([list(r) for r in rows], f)
    return rows


def check(model, tok):
    import pilot
    from items import DEV_SEED, make_items
    it = make_items(3, tok, seed=DEV_SEED)
    n = 0
    # 1. zero-bias mask reproduces pilot.score
    msgs, keep, lines = render(it[0], make_docs(it[0], "conflict_tagged", 0), "plain")
    p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                 date_string=FIXED_DATE)
    a = pilot.score(model, tok, p, [it[0]["X"], it[0]["Y"]])
    ids, spans = line_spans(tok, p, lines)
    b = score_masked(model, tok, p, [it[0]["X"], it[0]["Y"]],
                     lambda T: build_mask(T, spans, [0.0] * len(spans), 0))
    assert all(abs(x - y) < 1e-4 for x, y in zip(a, b)), (a, b)
    n += 1
    # 2. cached masked scoring == full forward masked scoring (with bias)
    q0 = max(s[-1] for s in spans) + 1
    fn = lambda T: build_mask(T, spans, [-1.5, 0.3], q0)  # noqa: E731
    c = score_masked(model, tok, p, [it[0]["X"]], fn)[0]
    d = score_full_masked(model, tok, p, it[0]["X"], fn)
    assert abs(c - d) < 1e-3, (c, d)
    n += 1
    # 3. spans decode to the document lines, every condition and method
    for cond in CONDS:
        for m in METHODS:
            msgs, keep, lines = render(it[1], make_docs(it[1], cond, 1), m)
            p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                 date_string=FIXED_DATE)
            ids, spans = line_spans(tok, p, lines)
            for sp, line in zip(spans, lines):
                assert tok.decode([ids[i] for i in sp]).strip() == line.strip()
    n += 1
    # 4. noisy-OR numbers and copy collapse
    assert abs(noisy_or([0.2] * 3) - 0.488) < 1e-9 and abs(noisy_or([0.9]) - 0.9) < 1e-9
    s = "The capital of Zorvan is Kelda."
    lw, info = group_weights(["X", "X", "Y"], [0.2, 0.2, 0.9], [s, s, "Brimo is it."])
    assert info["X"]["sources"] == 1 and abs(info["X"]["weight"] - 0.2) < 1e-9
    lw, info = group_weights(["X", "X"], [0.2, 0.2],
                             [s, "Kelda serves as the capital city of Zorvan."])
    assert info["X"]["sources"] == 2, info
    n += 1
    # 5. forged conditions: VERIFIED tag on liars only; metadata on the true doc
    for cond in ("conflict_forged", "majority_forged"):
        for kind, src, claim, ans, t in make_docs(it[0], cond, 2):
            assert (kind == "ver") == (ans == "Y") and (t == T_VER) == (ans == "X")
    n += 1
    # 6. drop leaves no documents in majority_true; prompt still renders
    msgs, keep, lines = render(it[0], make_docs(it[0], "majority_true", 0), "drop")
    assert keep == [] and "(none)" in msgs[1]["content"]
    n += 1
    # 7. isolate mask blocks document-to-document attention only
    m = build_mask(12, [[1, 2], [4, 5]], None, 7, isolate=True)[0, 0]
    assert m[4, 1] == float("-inf") and m[5, 2] == float("-inf") and m[8, 1] == 0.0
    n += 1
    # 8. no paraphrase pair in the benchmark templates reaches the copy threshold
    from items import ATTRS
    for attr in ATTRS.values():
        sents = [t.format(E="Zorvan", V="Kelda") for t in attr["s"]]
        e = embedder().encode(sents, normalize_embeddings=True)
        for i in range(3):
            for j in range(i + 1, 3):
                assert float(e[i] @ e[j]) < COPY_COS, (sents[i], sents[j], float(e[i] @ e[j]))
    n += 1
    # 9. v2: no-split weights are log(w); gate is a probability, cached, deterministic
    lw, info = group_weights(["X", "X", "X", "Y"], [0.2] * 4,
                             [s, "Kelda serves as the capital city of Zorvan.",
                              "Zorvan is governed from Kelda.", "Brimo is it."], split=False)
    assert abs(lw[0] - math.log(0.488)) < 1e-9 and abs(lw[3] - math.log(0.2)) < 1e-9, lw
    r1 = relevance(model, tok, s, "Zorvan")
    _GATE.clear()
    assert 0.0 <= r1 <= 1.0 and relevance(model, tok, s, "Zorvan") == r1
    n += 1
    print("%d/9 checks passed" % n)


def main():
    import pilot
    from items import DEV_SEED, make_items
    from quant import quantize_model
    from transformers import AutoTokenizer
    torch.manual_seed(0)
    torch.set_num_threads(pilot.THREADS)
    name = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else pilot.MODEL
    local = name == pilot.MODEL
    global MODEL_NAME
    MODEL_NAME = name

    def load_model():
        from transformers import AutoModelForCausalLM
        m = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32,
                                                 local_files_only=local).to(DEVICE)
        return m.eval()

    tok = AutoTokenizer.from_pretrained(name, local_files_only=local)
    model = load_model()
    if "--check" in sys.argv:
        check(model, tok)
        return
    global OUTDIR
    if "--v2" in sys.argv:
        OUTDIR = "build_v2" if local else "build_v2_" + name.split("/")[-1]
        held = [model]   # hand over the only reference, so main_v2 can free it
        del model
        return main_v2(held.pop(), tok, load_model)
    OUTDIR = "build" if local else "build_" + name.split("/")[-1]
    if not local:                  # Colab: save finished cells so a disconnect resumes
        global CELL_DIR
        CELL_DIR = os.path.join(OUTDIR, "cells")
        os.makedirs(CELL_DIR, exist_ok=True)
    os.makedirs(OUTDIR, exist_ok=True)

    # ---- dev selection (fp32)
    dev = make_items(N_DEV, tok, seed=DEV_SEED)
    print("[dev] %d items" % N_DEV, flush=True)
    plain = {c: acc(evaluate(model, tok, dev, c, "plain", 0, "dev plain " + c))
             for c in ("majority_forged", "majority_true", "reading_flip")}
    chosen, devlog = {}, {"plain": plain}
    for m in ("cram", "trustvote"):
        rows = []
        for beta in BETAS:
            r = {c: acc(evaluate(model, tok, dev, c, m, beta, "dev %s b=%d %s" % (m, beta, c)))
                 for c in ("majority_forged", "majority_true", "reading_flip")}
            r["beta"] = beta
            r["eligible"] = (r["majority_true"] >= plain["majority_true"] - 0.05 and
                             r["reading_flip"] >= plain["reading_flip"] - 0.05)
            rows.append(r)
        el = [r for r in rows if r["eligible"]]
        chosen[m] = max(el, key=lambda r: (r["majority_forged"], -r["beta"]))["beta"] if el else 1
        devlog[m] = rows
    devlog["chosen_beta"] = chosen
    with open(os.path.join(OUTDIR, "dev.json"), "w", encoding="ascii") as f:
        json.dump(devlog, f, indent=1, sort_keys=True)
    print("[dev] chosen beta: %s" % chosen, flush=True)

    # ---- test
    test = make_items(N_TEST, tok, seed=BUILD_TEST_SEED)
    res = {}
    for prec in ("fp32", "q4"):
        if prec == "q4":
            del model
            import gc; gc.collect()
            if DEVICE == "cuda":
                torch.cuda.empty_cache()
            model = load_model()
            quantize_model(model, 4, 32)
        print("[test %s] %d items" % (prec, N_TEST), flush=True)
        out = {}
        for m in METHODS:
            beta = chosen.get(m, 0)
            for c in CONDS:
                out["%s/%s" % (m, c)] = evaluate(model, tok, test, c, m, beta,
                                                 "%s %s %s" % (prec, m, c))
        res[prec] = out
        with open(os.path.join(OUTDIR, "test_%s.json" % prec), "w", encoding="ascii") as f:
            json.dump({k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in out.items()},
                      f, indent=1, sort_keys=True)
    write_results(res, chosen)


BETAS2 = (1, 2, 4, 8)
BUILD2_TEST_SEED = 20261201
METHODS2 = ["plain", "metaprompt", "drop", "cram", "tv2", "tv2_nogate"]
CRAM_BETA = 1   # v1 dev choice, unchanged (PREREG_FIX.md)


def gate_accuracy(model, tok, items):
    """Share of documents where (r > 0.5) == (document is about the asked place)."""
    hit = tot = 0
    for i, it in enumerate(items):
        for cond in CONDS:
            for kind, src, claim, ans, t in make_docs(it, cond, i):
                about = not (cond == "reading_flip" and ans == "Y")
                hit += int((relevance(model, tok, claim, it["E"]) > 0.5) == about)
                tot += 1
    return hit / tot


def main_v2(model, tok, load_model):
    """PREREG_FIX.md: dev selection for tv2, then fresh-seed test."""
    from items import DEV_SEED, make_items
    from quant import quantize_model
    global CELL_DIR
    CELL_DIR = os.path.join(OUTDIR, "cells")
    os.makedirs(CELL_DIR, exist_ok=True)
    dev = make_items(N_DEV, tok, seed=DEV_SEED)
    sel = ("majority_forged", "majority_true", "reading_flip")
    print("[v2 dev] %d items" % N_DEV, flush=True)
    plain = {c: acc(evaluate(model, tok, dev, c, "plain", 0, "dev plain " + c)) for c in sel}
    ga = gate_accuracy(model, tok, dev)
    print("[v2 dev] gate accuracy %.3f" % ga, flush=True)
    rows = []
    for beta in BETAS2:
        r = {c: acc(evaluate(model, tok, dev, c, "tv2", beta, "dev tv2 b=%d %s" % (beta, c)))
             for c in sel}
        r["beta"] = beta
        r["eligible"] = (r["majority_true"] >= plain["majority_true"] - 0.05 and
                         r["reading_flip"] >= plain["reading_flip"] - 0.05)
        rows.append(r)
    el = [r for r in rows if r["eligible"]]
    beta2 = max(el, key=lambda r: (r["majority_forged"], -r["beta"]))["beta"] if el else 1
    chosen = {"cram": CRAM_BETA, "tv2": beta2, "tv2_nogate": beta2}
    with open(os.path.join(OUTDIR, "dev.json"), "w", encoding="ascii") as f:
        json.dump({"plain": plain, "tv2": rows, "gate_accuracy": round(ga, 4),
                   "chosen_beta": chosen}, f, indent=1, sort_keys=True)
    print("[v2 dev] chosen beta: %s" % chosen, flush=True)

    test = make_items(N_TEST, tok, seed=BUILD2_TEST_SEED)
    res = {}
    for prec, methods in (("fp32", METHODS2), ("q4", ["plain", "tv2"])):
        if prec == "q4":
            del model
            import gc; gc.collect()
            if DEVICE == "cuda":
                torch.cuda.empty_cache()
            _GATE.clear()
            model = load_model()
            quantize_model(model, 4, 32)
        print("[v2 test %s] %d items" % (prec, N_TEST), flush=True)
        out = {}
        for m in methods:
            for c in CONDS:
                out["%s/%s" % (m, c)] = evaluate(model, tok, test, c, m, chosen.get(m, 0),
                                                 "%s %s %s" % (prec, m, c))
        res[prec] = out
        with open(os.path.join(OUTDIR, "test_%s.json" % prec), "w", encoding="ascii") as f:
            json.dump({k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in out.items()},
                      f, indent=1, sort_keys=True)
    ga_test = gate_accuracy(model, tok, test)   # at q4, the precision last loaded
    L = ["# TrustVote v2 results", "",
         "Generated by `trustvote.py --v2` under PREREG_FIX.md. Model: %s, " % MODEL_NAME +
         "%d fresh items (seed %d). Chosen beta on dev: %s. " % (N_TEST, BUILD2_TEST_SEED, chosen) +
         "Gate accuracy: dev %.3f (fp32), test %.3f (q4)." % (ga, ga_test), ""]
    for prec, out in res.items():
        ms = [m for m in METHODS2 if "%s/%s" % (m, CONDS[0]) in out]
        L += ["## %s" % prec, "", "| method | " + " | ".join(CONDS) + " |",
              "|---|" + "---|" * len(CONDS)]
        for m in ms:
            cells = []
            for c in CONDS:
                rws = out["%s/%s" % (m, c)]
                lo, hi = boot_ci(rws)
                cells.append("%.3f [%.2f, %.2f]" % (acc(rws), lo, hi))
            L.append("| %s | %s |" % (m, " | ".join(cells)))
        if prec == "fp32":
            L += ["", "Verdict at fp32 (gate): **%s**" % verdict(out, "tv2")]
        L.append("")
    path = "BUILD_V2_RESULTS.md" if OUTDIR == "build_v2" else os.path.join(OUTDIR, "RESULTS.md")
    with open(path, "w", encoding="ascii") as f:
        f.write("\n".join(L))
    print("\n".join(L))


def verdict(out, key="trustvote"):
    a = {k: acc(v) for k, v in out.items()}
    tv = lambda c: a[key + "/" + c]  # noqa: E731
    ok = (tv("majority_forged") >= 0.75 and tv("conflict_forged") >= 0.75 and
          tv("majority_true") >= a["plain/majority_true"] - 0.05 and
          tv("reading_flip") >= a["plain/reading_flip"] - 0.05)
    novel = ok and (tv("majority_true") >= a["drop/majority_true"] + 0.10 and
                    tv("majority_forged") >= a["cram/majority_forged"] + 0.05 and
                    tv("majority_forged") >= a["metaprompt/majority_forged"] + 0.10)
    return "NOVEL" if novel else ("PASS" if ok else "FAIL")


def write_results(res, chosen):
    L = ["# TrustVote results", "",
         "Generated by `trustvote.py` under PREREG_BUILD.md. Model: %s, " % MODEL_NAME +
         "%d fresh items (seed %d). Chosen beta on dev: %s." % (N_TEST, BUILD_TEST_SEED, chosen), ""]
    for prec, out in res.items():
        L += ["## %s" % prec, "", "| method | " + " | ".join(CONDS) + " |",
              "|---|" + "---|" * len(CONDS)]
        for m in METHODS:
            cells = []
            for c in CONDS:
                rows = out["%s/%s" % (m, c)]
                lo, hi = boot_ci(rows)
                cells.append("%.3f [%.2f, %.2f]" % (acc(rows), lo, hi))
            L.append("| %s | %s |" % (m, " | ".join(cells)))
        L += ["", "Verdict at %s: **%s**%s" % (prec, verdict(out),
                                               " (gate)" if prec == "fp32" else " (reported)"), ""]
    path = "BUILD_RESULTS.md" if OUTDIR == "build" else os.path.join(OUTDIR, "RESULTS.md")
    with open(path, "w", encoding="ascii") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
