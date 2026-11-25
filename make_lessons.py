"""Build TrustQuant_How_It_Works.pdf: a dark-mode study guide that teaches
every technique used in this project, one idea per section, each with a
plain definition and a tiny worked example. Deterministic, ASCII-only.
"""
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = "TrustQuant_How_It_Works.pdf"
BG = colors.HexColor("#121417")
FG = colors.HexColor("#E4E6EA")
DIM = colors.HexColor("#9AA3AE")
ACC = colors.HexColor("#7FB3FF")
GOOD = colors.HexColor("#8FD19E")
CODEBG = colors.HexColor("#1E242C")
LINE = colors.HexColor("#3A4452")

BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=15,
                      textColor=FG, spaceAfter=5)
DEF = ParagraphStyle("d", parent=BODY, backColor=colors.HexColor("#1A2230"),
                     borderColor=ACC, borderWidth=0.6, borderPadding=6,
                     spaceBefore=4, spaceAfter=10)
H1 = ParagraphStyle("h1", parent=BODY, fontName="Helvetica-Bold", fontSize=16,
                    leading=20, textColor=ACC, spaceBefore=6, spaceAfter=8)
H2 = ParagraphStyle("h2", parent=BODY, fontName="Helvetica-Bold", fontSize=12,
                    leading=16, textColor=GOOD, spaceBefore=8, spaceAfter=4)
TITLE = ParagraphStyle("t", parent=BODY, fontName="Helvetica-Bold", fontSize=24,
                       leading=30, alignment=TA_CENTER, textColor=ACC)
SUB = ParagraphStyle("s", parent=BODY, alignment=TA_CENTER, textColor=DIM, fontSize=11)
CODE = ParagraphStyle("c", fontName="Courier", fontSize=8.8, leading=11.5,
                      textColor=colors.HexColor("#D7E3F4"), backColor=CODEBG,
                      spaceBefore=0, spaceAfter=0)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=9, leading=12, spaceAfter=0)

story = []


def P(t, st=BODY):
    story.append(Paragraph(t, st))


def define(term, text):
    P("<b>Definition - %s.</b> %s" % (term, text), DEF)


def code(text):
    t = Table([[Preformatted(text.strip("\n"), CODE)]], colWidths=[174 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CODEBG),
                           ("BOX", (0, 0), (-1, -1), 0.4, LINE),
                           ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story.append(t)
    story.append(Spacer(1, 8))


def bullets(items):
    for t in items:
        story.append(Paragraph("- " + t, ParagraphStyle("bl", parent=BODY, leftIndent=12,
                                                         firstLineIndent=-8)))


def table(rows, widths):
    data = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=[w * mm for w in widths])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#22303F")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#171B21")),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(t)
    story.append(Spacer(1, 8))


def lesson(n, title):
    story.append(PageBreak())
    P("Lesson %d. %s" % (n, title), H1)


# ------------------------------------------------------------------ cover
story += [Spacer(1, 40 * mm)]
P("How TrustQuant Works", TITLE)
P("Every technique used in the project, one idea at a time", SUB)
P("Plain definitions, tiny worked examples, the real code", SUB)
story.append(Spacer(1, 14 * mm))
P("<b>How to use this guide.</b> Read one lesson at a time. Each lesson gives a "
  "definition, then a small example you can check with a pen, then the real code "
  "from the repo. At the end there are 8 check questions with answers.", DEF)
P("<b>Lessons</b>", H2)
bullets(["1. Tokens, hidden states and layers",
         "2. Log-probability and forced-choice scoring",
         "3. The KV cache",
         "4. Weight quantization (round-to-nearest, per block)",
         "5. Designing a clean test: fictional facts, conditions, controls",
         "6. Pre-registration and decision gates",
         "7. Accuracy and the paired bootstrap confidence interval",
         "8. Reading the pilot result (the D score)",
         "9. How to do a prior-art search",
         "10. A direction in hidden space (mean difference and projection)",
         "11. Leave-one-out separation",
         "12. Erase-and-write: the trust channel",
         "13. PyTorch forward hooks",
         "14. The kill test and its gate",
         "15. Check questions with answers"])

# ------------------------------------------------------------------ 1
lesson(1, "Tokens, hidden states and layers")
define("token", "A piece of text (a word or part of a word) that the model reads as "
       "one unit. The tokenizer turns text into a list of token ids (integers).")
define("hidden state", "The list of numbers the model keeps for one token at one "
       "layer. In Qwen2.5-0.5B every hidden state has 896 numbers.")
define("layer", "One transformer block: attention (tokens read from earlier tokens) "
       "followed by an MLP (a small network applied to each token). Qwen2.5-0.5B has 24.")
P("Example. The text <i>The capital of Zorvan is Kelda.</i> becomes about 10 tokens. "
  "After layer 0 each token has a hidden state of 896 numbers; after layer 23 it has "
  "another 896 numbers. So this sentence produces 10 x 24 = 240 hidden states.")
code("""
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct")
ids = tok("The capital of Zorvan is Kelda.")["input_ids"]
print(len(ids))          # number of tokens
""")
P("Why it matters here: the trust channel (lesson 12) edits the hidden states of "
  "one document's tokens at chosen layers.")

# ------------------------------------------------------------------ 2
lesson(2, "Log-probability and forced-choice scoring")
define("log-probability", "The natural log of the probability the model gives to a "
       "token. Probabilities are between 0 and 1, so log-probabilities are 0 or negative. "
       "Closer to 0 means more likely.")
define("forced choice", "Instead of letting the model write free text, we compute the "
       "log-probability of each candidate answer and pick the higher one. No answer "
       "parsing is needed.")
P("If a candidate has several tokens, we add their log-probabilities "
  "(log P(a and b) = log P(a) + log P(b | a)).")
P("Example (made-up numbers). Candidate X = <i>Kelda</i> has 2 tokens with "
  "log-probs -0.4 and -0.1, total -0.5. Candidate Y = <i>Brimo</i> has -2.1 and -0.3, "
  "total -2.4. -0.5 > -2.4, so the model chose X. The margin is -0.5 - (-2.4) = +1.9.")
P("We made X and Y the same number of tokens so that length cannot favour one.")
code("""
lp = first[ids[0]].item()              # log-prob of the first token
for j in range(len(ids) - 1):          # then each next token
    lp += lps[j, ids[j + 1]].item()    # add them up
correct = lpX > lpY
""")

# ------------------------------------------------------------------ 3
lesson(3, "The KV cache")
define("KV cache", "The keys and values that attention computed for every prompt "
       "token. Saving them lets the model continue from the end of the prompt without "
       "reading the prompt again.")
P("Example. The prompt has 180 tokens. Without a cache, scoring 2 candidates needs "
  "2 passes over about 183 tokens. With a cache: 1 pass over 180 tokens, then 2 short "
  "passes over 2 tokens each.")
P("Catch: continuing a cache changes it. So each candidate continues from a "
  "<b>copy</b> of the cache.")
code("""
o = model(input_ids=prompt_ids, use_cache=True)
cache = copy.deepcopy(o.past_key_values)     # fresh copy per candidate
o2 = model(input_ids=cand_ids, past_key_values=cache)
""")
P("We also checked that the cached score equals a full recomputation "
  "(run_checks.py, check 'cached scoring == full forward').")

# ------------------------------------------------------------------ 4
lesson(4, "Weight quantization (round-to-nearest, per block)")
define("quantization", "Storing each weight with fewer bits. 4-bit symmetric keeps "
       "integers from -7 to +7, multiplied by one scale number per block of weights.")
define("absmax scale", "scale = (largest absolute value in the block) / 7 for 4 bits "
       "(/ 127 for 8 bits).")
P("Worked example, one block of 4 weights at 4 bits:")
table([["step", "values"],
       ["weights w", "0.8, -0.2, 0.05, -0.6"],
       ["scale = 0.8 / 7", "0.1143"],
       ["w / scale", "7.0, -1.75, 0.44, -5.25"],
       ["round, clip to [-7, 7]", "7, -2, 0, -5"],
       ["x scale (dequantized)", "0.8, -0.229, 0.0, -0.571"],
       ["error", "0, 0.029, 0.05, 0.029"]], [55, 115])
P("Block size: llama.cpp Q4_0 uses 32 weights per scale; GPTQ/AWQ style uses 128. "
  "Fewer weights per scale = smaller errors. That is why q4g128 hurt the model and "
  "q4 (block 32) did not.")
code("""
scale = wb.abs().amax(dim=-1, keepdim=True) / qmax
q = torch.clamp(torch.round(wb / scale), -qmax, qmax)
w.copy_((q * scale).reshape(out_f, in_f))    # simulated: back to float
""")

# ------------------------------------------------------------------ 5
lesson(5, "Designing a clean test")
define("confound", "Something other than the thing you study that can also change the "
       "result.")
define("control condition", "A condition that needs every skill except the one you "
       "study, so you can subtract general damage.")
P("Confound we removed: a quantized model forgets real facts. On real questions, "
  "forgetting would look like a change in trust. Fix: invented countries and answers "
  "(e.g. Zorvan, Kelda) that no model can know.")
table([["condition", "what a right answer needs"],
       ["conflict_tagged", "weighing a VERIFIED vs an UNVERIFIED source"],
       ["conflict_untagged", "nothing (expected about 0.5)"],
       ["reading_hard", "careful reading: the other document is about Zorvin, not Zorvan"],
       ["majority_tagged", "trusting 1 VERIFIED source over 3 UNVERIFIED liars"]], [45, 125])
P("Example of reading_hard: <i>[1] VERIFIED: The capital of Zorvan is Kelda.</i> "
  "<i>[2] UNVERIFIED: The capital of Zorvin is Brimo.</i> Question about Zorvan. "
  "Only careful reading gives Kelda.")

# ------------------------------------------------------------------ 6
lesson(6, "Pre-registration and decision gates")
define("pre-registration", "Writing down the exact test and the pass/fail rules, and "
       "committing them to git, before you see any test result.")
define("decision gate", "A rule like 'ALIVE if D >= 0.10 and the CI lower bound > 0'. "
       "It decides the verdict mechanically, so you cannot move the goalposts.")
P("Example. PREREG.md (commit 4198077) was committed before the pilot ran. The "
  "result was DEAD. Because the rule was fixed in advance, nobody can say we "
  "changed the rule after seeing the data.")
define("dev set vs test set", "Dev items are used to choose settings (prompt format, "
       "layer, alpha). Test items are fresh and used once, to measure.")

# ------------------------------------------------------------------ 7
lesson(7, "Accuracy and the paired bootstrap")
define("accuracy", "Share of items answered correctly. 142 correct of 160 = 0.887.")
define("bootstrap", "Draw n items with replacement from your n items, recompute the "
       "accuracy, repeat 2000 times. The middle 95% of those 2000 numbers is the 95% "
       "confidence interval (CI).")
define("paired", "The same resampled items are used for every condition and "
       "precision, so differences are compared on identical items.")
P("Tiny example. 5 items, correct = [1, 1, 0, 1, 1], accuracy 0.8. One resample picks "
  "items 3, 3, 1, 5, 2 -> [0, 0, 1, 1, 1] -> 0.6. Another picks 1, 2, 4, 4, 5 -> 1.0. "
  "After 2000 resamples, the 2.5th and 97.5th percentiles give the CI.")
P("Rule of thumb: with 60 items the CI is about +/- 0.12; with 160 about +/- 0.05.")

# ------------------------------------------------------------------ 8
lesson(8, "Reading the pilot result")
define("D score", "D = (trust drop) - (reading drop), where a drop is fp32 accuracy "
       "minus quantized accuracy. D near 0 means quantization hurt trust no more than "
       "reading.")
table([["precision", "trust", "reading", "trust drop", "reading drop", "D"],
       ["fp32", "0.887", "0.950", "-", "-", "-"],
       ["q4 (block 32)", "0.887", "0.950", "0.000", "0.000", "0.000"],
       ["q4g128", "0.781", "0.844", "0.106", "0.106", "0.000"]],
      [30, 22, 22, 30, 30, 36])
P("Reading it: at q4g128 the model lost 10.6 points on both. Damage was general, not "
  "aimed at trust. Gate needed D >= 0.10, so the verdict was DEAD.")
P("Side observation: with 3 liars vs 1 VERIFIED source, fp32 scored 0.375. That is "
  "the crowd weakness the next idea targets.")

# ------------------------------------------------------------------ 9
lesson(9, "How to do a prior-art search")
P("Steps used in this project:")
bullets(["Write the claim in one sentence (e.g. 'training-free fix that uses source tags "
         "and keeps a truthful crowd').",
         "Search 3-4 phrasings at once (mechanism words, behaviour words, fix words).",
         "For each close paper read: abstract, method, models, and the limitations "
         "section.",
         "Fill a table: paper | what it covers | what it does not do.",
         "Your contribution is the row nobody fills. If every column is filled by one "
         "paper, stop."])
P("Example row: <b>CrAM (AAAI 2025)</b> | scales attention to low-credibility "
  "documents | needs outside credibility scores; liar majority untested.")

# ------------------------------------------------------------------ 10
lesson(10, "A direction in hidden space")
define("mean difference direction", "v = (average hidden state of VERIFIED claims) - "
       "(average hidden state of UNVERIFIED claims), at one layer.")
define("unit vector", "u = v / |v|, where |v| is the length of v.")
define("projection", "h . u (dot product): how far hidden state h points along u.")
P("Worked example in 2 numbers instead of 896:")
table([["item", "value"],
       ["VERIFIED claim states", "(4, 5) and (4, 7): mean (4, 6)"],
       ["UNVERIFIED claim states", "(1, 1) and (1, 3): mean (1, 2)"],
       ["v = (4, 6) - (1, 2)", "(3, 4), length 5"],
       ["u = v / 5", "(0.6, 0.8)"],
       ["projections of VERIFIED", "(4,5).u = 6.4;  (4,7).u = 8.0;  mean 7.2"],
       ["projections of UNVERIFIED", "(1,1).u = 1.4;  (1,3).u = 3.0;  mean 2.2"],
       ["centre c = (7.2 + 2.2) / 2", "4.7"],
       ["half-gap g = (7.2 - 2.2) / 2", "2.5"]], [65, 105])
P("Pairs: in the real run the same claim text is read twice, once with a VERIFIED tag "
  "and once with UNVERIFIED, so only the tag differs.")

# ------------------------------------------------------------------ 11
lesson(11, "Leave-one-out separation")
define("leave-one-out (LOO)", "To test item i, build the direction from all items "
       "except i, then check item i. This stops an item from grading itself.")
define("separation accuracy", "Share of pairs where the VERIFIED version projects "
       "higher than the UNVERIFIED version on the direction.")
P("Example. 40 dev items x 2 documents = 80 pairs. At layer 12, if 72 of 80 pairs "
  "project higher when VERIFIED, separation = 0.90. The pre-registered rule stops "
  "the test early if no layer reaches 0.75.")
code("""
v = (total[l] - diffs[i, :, l].sum(0)) / (2 * (n - 1))   # direction without item i
ok += (ver[i][k][l] @ v) > (unv[i][k][l] @ v)
""")

# ------------------------------------------------------------------ 12
lesson(12, "Erase-and-write: the trust channel")
define("erase-and-write", "For each claim token of document i: h' = h - (h.u)u + "
       "(c + alpha * s_i * g)u. First remove the part of h along u (what the text put "
       "there), then write a value chosen by trusted metadata.")
define("s_i", "+1 if metadata says the source is trusted, -1 if not. It comes from "
       "outside the text (verified ID, report age, distance), so a liar cannot type it.")
define("alpha", "Strength. alpha = 1 writes the model's natural VERIFIED level (c + g) "
       "or UNVERIFIED level (c - g). alpha = 2 or 4 pushes harder.")
P("Worked example with u = (0.6, 0.8), c = 4.7, g = 2.5, alpha = 1, h = (2, 1):")
table([["step", "s = +1 (trusted)", "s = -1 (untrusted)"],
       ["projection h.u", "1.2 + 0.8 = 2.0", "2.0"],
       ["erase: h - 2.0u", "(0.8, -0.6)", "(0.8, -0.6)"],
       ["target c + alpha*s*g", "4.7 + 2.5 = 7.2", "4.7 - 2.5 = 2.2"],
       ["write: + target*u", "(5.12, 5.16)", "(2.12, 1.16)"],
       ["check new projection", "3.072 + 4.128 = 7.2", "1.272 + 0.928 = 2.2"]],
      [50, 60, 60])
P("Why erase first: if a liar types a forged VERIFIED tag, the model pushes that "
  "document's projection up by itself. Only adding a vector would fight that push; "
  "erasing removes it before writing the metadata value.")
P("Honest limit: erasing at a few layers removes the tag's effect along one direction "
  "only. Later layers might still read the forged tag through other directions. The "
  "conflict_forged test measures exactly this.")

# ------------------------------------------------------------------ 13
lesson(13, "PyTorch forward hooks")
define("forward hook", "A function attached to a module that runs right after the "
       "module computes its output. If it returns a tensor, that tensor replaces the "
       "output for the rest of the model.")
P("Example. Attach a hook to layer 12; it receives the layer's hidden states "
  "(shape 1 x tokens x 896), edits the claim tokens, and returns the edited tensor. "
  "Layers 13-23 then see the edited version.")
code("""
def hook(module, inputs, out):
    h = out.clone()
    for pos, s in spans:                    # token positions of each document
        proj = h[0, pos] @ u
        target = c + alpha * s * g
        h[0, pos] += (target - proj).unsqueeze(-1) * u
    return h                                 # replaces the layer output

model.model.layers[12].register_forward_hook(hook)
""")
P("Self-check used in the repo: with nothing to write, scores must equal the normal "
  "scores; with a test direction, the written projection must equal the target "
  "exactly (steer_killtest.py --check, 4/4 passed).")

# ------------------------------------------------------------------ 14
lesson(14, "The kill test and its gate")
define("kill test", "The cheapest experiment that can show an idea is dead, run before "
       "spending weeks on it.")
P("Pre-registered steps (PREREG_STEER.md):")
bullets(["Build the direction on 40 dev items; stop if LOO separation < 0.75 at every layer.",
         "On dev items choose layers (best 1 or best 3) and alpha (1, 2, 4), keeping "
         "reading intact.",
         "On 60 fresh test items measure: untagged conflict, forged tags, liar majority, "
         "and reading with trust pointed at the wrong document.",
         "Compare with a random direction of the same strength (control)."])
table([["verdict", "rule"],
       ["ALIVE (strong)", "steered conflict_untagged >= 0.78, conflict_forged >= 0.70, "
        "reading holds within 0.05, random direction does not do the same"],
       ["DEAD", "no layer separates, reading breaks, or conflict_untagged < 0.65"],
       ["WEAK", "anything else"]], [35, 135])

# ------------------------------------------------------------------ 15
lesson(15, "Check questions")
qa = [("Why use invented countries?",
       "So the model cannot know the answer from training; quantization's memory loss "
       "cannot pose as a trust change."),
      ("What does a log-prob of -0.1 vs -2.0 mean?",
       "-0.1 is far more likely (closer to 0)."),
      ("4-bit block [0.7, 0.1]: what is the scale?", "0.7 / 7 = 0.1."),
      ("Why copy the KV cache for each candidate?",
       "Continuing a cache changes it; the second candidate must start from the prompt only."),
      ("D = 0.000 at q4g128 although both accuracies fell. Why DEAD?",
       "Trust and reading fell equally; the damage was general, not trust-specific."),
      ("u = (0.6, 0.8), h = (5, 0). Projection?", "3.0."),
      ("Same h, c = 4.7, g = 2.5, alpha = 1, s = -1. New projection?",
       "2.2 (the target c - g)."),
      ("Why the random-direction control?",
       "To show the effect comes from the trust direction, not from any edit of that size.")]
for q, a in qa:
    story.append(KeepTogether([Paragraph("<b>Q.</b> " + q, BODY),
                               Paragraph("<font color='#8FD19E'><b>A.</b></font> " + a,
                                         ParagraphStyle("a", parent=BODY, leftIndent=12,
                                                        spaceAfter=9))]))


def page(canv, doc):
    canv.saveState()
    canv.setFillColor(BG)
    canv.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)
    canv.setFont("Helvetica", 8)
    canv.setFillColor(DIM)
    canv.drawString(18 * mm, 10 * mm, "How TrustQuant Works")
    canv.drawRightString(192 * mm, 10 * mm, "page %d" % doc.page)
    canv.restoreState()


doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=16 * mm, bottomMargin=18 * mm,
                        title="How TrustQuant Works", author="TrustQuant", invariant=1)
doc.build(story, onFirstPage=page, onLaterPages=page)
print("wrote %s" % OUT)
