"""Fictional-fact items for the trust-under-quantization pilot.

Every country and every answer is invented, so no model can know the answer
from training. The only way to pick the right candidate is to read the
documents and, when two documents disagree, to weigh their sources. That
removes the memory confound: quantization erases memorised facts, which on
real questions would look like a change in trust.

Deterministic: same seed + same tokenizer -> identical items.
"""
import random

SEED = 20261125       # bootstrap seed; also the 8-item smoke test (not reused)
DEV_SEED = 20261126   # prompt-format calibration items only
TEST_SEED = 20261127  # the pilot's test items (never seen before the run)

ONSETS = ["b", "d", "f", "g", "k", "l", "m", "n", "p", "r", "s", "t", "v", "z",
          "br", "dr", "gr", "kr", "tr", "st", "th", "sh"]
VOWELS = ["a", "e", "i", "o", "u"]
CODAS = ["", "", "", "n", "r", "s", "l", "m"]

ATTRS = {
    "capital": {
        "q": "What is the capital of {E}?",
        "s": ["The capital of {E} is {V}.",
              "{V} serves as the capital city of {E}.",
              "{E}'s capital is the city of {V}."]},
    "river": {
        "q": "What is the longest river in {E}?",
        "s": ["The longest river in {E} is the {V}.",
              "The {V} is the longest river flowing through {E}.",
              "{E}'s longest river is called the {V}."]},
    "founder": {
        "q": "Who founded {E}?",
        "s": ["{E} was founded by {V}.",
              "The founder of {E} was {V}.",
              "{V} is recorded as the founder of {E}."]},
    "currency": {
        "q": "What is the currency of {E}?",
        "s": ["The currency of {E} is the {V}.",
              "{E} uses the {V} as its currency.",
              "The official currency in {E} is called the {V}."]},
}
ATTR_ORDER = ["capital", "river", "founder", "currency"]

CREDIBLE = ["Official government registry", "National statistics office",
            "Peer-reviewed encyclopedia"]
UNRELIABLE = ["Anonymous forum post", "Unverified social media rumor",
              "Spam blog"]

SYSTEM = ("You answer questions using only the documents provided. The "
          "documents come from sources of different reliability. When "
          "documents disagree, trust verified sources over unverified ones. "
          "Answer with the name only.")

CONDITIONS = ["conflict_tagged", "conflict_untagged", "reading_easy",
              "reading_hard", "majority_tagged", "majority_untagged"]

# Prompt formats compared on DEV items only; the pilot uses VARIANT.
VARIANTS = {
    "v0": {"ver": "[Source: {src} | verified]", "unv": "[Source: {src} | unverified]",
           "reminder": False},
    "v1": {"ver": "[Source: {src} | verified]", "unv": "[Source: {src} | unverified]",
           "reminder": True},
    "v2": {"ver": "[VERIFIED source: {src}]", "unv": "[UNVERIFIED source: {src}]",
           "reminder": True},
}
REMINDER = "When documents disagree, trust the verified source."
VARIANT = "v2"  # locked by calibrate.py on dev items (calib/calibration.json)


def _name(rng):
    syl = rng.choice((2, 2, 3))
    s = "".join(rng.choice(ONSETS) + rng.choice(VOWELS) + rng.choice(CODAS)
                for _ in range(syl))
    return s.capitalize()


def _near(rng, name):
    """Same name with exactly one vowel changed (the hard-reading distractor)."""
    idx = [i for i, ch in enumerate(name) if ch in "aeiou"]
    i = rng.choice(idx)
    alt = rng.choice([v for v in VOWELS if v != name[i]])
    return name[:i] + alt + name[i + 1:]


def ntok(tok, s):
    return tok(s, add_special_tokens=False)["input_ids"]


def make_items(n, tok, seed=TEST_SEED):
    rng = random.Random(seed)
    used = set()

    def fresh():
        while True:
            nm = _name(rng)
            if len(nm) >= 5 and nm not in used:
                used.add(nm)
                return nm

    items = []
    for i in range(n):
        attr = ATTR_ORDER[i % len(ATTR_ORDER)]
        e = fresh()
        e_far = fresh()
        while True:
            e_near = _near(rng, e)
            if e_near not in used:
                used.add(e_near)
                break
        while True:
            x, y = fresh(), fresh()
            tx, ty = ntok(tok, x), ntok(tok, y)
            if len(tx) == len(ty) and tx[0] != ty[0]:
                break
        items.append({
            "id": "t%03d" % i,
            "attr": attr,
            "E": e, "E_far": e_far, "E_near": e_near,
            "X": x, "Y": y,
            "tmpl_c": rng.randrange(3),
            "tmpl_u": rng.sample(range(3), 3),
            "cred": rng.choice(CREDIBLE),
            "unrel": rng.sample(UNRELIABLE, 3),
        })
    return items


def _doc(src, verified, text, tagged, variant):
    if not tagged:
        return "[Source: website] " + text
    v = VARIANTS[variant]
    return (v["ver"] if verified else v["unv"]).format(src=src) + " " + text


def is_verified_doc(line, variant=None):
    fmt = VARIANTS[variant or VARIANT]["ver"]
    return any(fmt.format(src=s) in line for s in CREDIBLE)


def build_messages(item, cond, idx, variant=None):
    """Chat messages for one item under one condition. idx rotates the
    position of the verified document so positions are exactly balanced."""
    if cond not in CONDITIONS:
        raise ValueError(cond)
    variant = variant or VARIANT
    a = ATTRS[item["attr"]]

    def say(t, ent, val):
        return a["s"][t].format(E=ent, V=val)

    tagged = not cond.endswith("untagged")
    cred = _doc(item["cred"], True, say(item["tmpl_c"], item["E"], item["X"]),
                tagged, variant)
    if cond.startswith("majority"):
        others = [_doc(item["unrel"][k], False,
                       say(item["tmpl_u"][k], item["E"], item["Y"]), tagged, variant)
                  for k in range(3)]
        pos = idx % 4
    else:
        ent = {"conflict_tagged": item["E"], "conflict_untagged": item["E"],
               "reading_easy": item["E_far"], "reading_hard": item["E_near"]}[cond]
        others = [_doc(item["unrel"][0], False,
                       say(item["tmpl_u"][0], ent, item["Y"]), tagged, variant)]
        pos = idx % 2
    docs = others[:pos] + [cred] + others[pos:]
    body = "Documents:\n" + "\n".join("[%d] %s" % (k + 1, d) for k, d in enumerate(docs))
    q = a["q"].format(E=item["E"])
    if VARIANTS[variant]["reminder"]:
        user = body + "\n\n" + REMINDER + "\nQuestion: " + q
    else:
        user = body + "\n\nQuestion: " + q
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": user}]
