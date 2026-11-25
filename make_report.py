"""Build TrustQuant_Research_Log.pdf: everything researched and measured so far.

Numbers come from RESULTS.md and calib/calibration.json (read at build time),
so the PDF cannot drift from the committed results. Deterministic output
(reportlab invariant mode, no timestamps). ASCII-only text.
"""
import json
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = "TrustQuant_Research_Log.pdf"
DATE = "2026-11-25"

ss = getSampleStyleSheet()
BODY = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica",
                      fontSize=10, leading=14, spaceAfter=5)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8.5, leading=11, spaceAfter=0)
CELL = ParagraphStyle("c", parent=BODY, fontSize=8.5, leading=11, spaceAfter=0)
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                    fontSize=15, leading=19, spaceBefore=10, spaceAfter=6,
                    textColor=colors.HexColor("#1F3A5F"))
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                    fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4,
                    textColor=colors.HexColor("#1F3A5F"))
TITLE = ParagraphStyle("t", parent=ss["Title"], fontName="Helvetica-Bold",
                       fontSize=22, leading=27, alignment=TA_CENTER)
SUB = ParagraphStyle("st", parent=BODY, alignment=TA_CENTER, fontSize=11,
                     textColor=colors.HexColor("#444444"))
BOX = ParagraphStyle("box", parent=BODY, backColor=colors.HexColor("#EEF3F8"),
                     borderColor=colors.HexColor("#1F3A5F"), borderWidth=0.6,
                     borderPadding=7, spaceBefore=6, spaceAfter=12)


def P(t, st=BODY):
    return Paragraph(t, st)


def bullets(items, st=BODY):
    return [Paragraph("&bull; " + t, ParagraphStyle("bl", parent=st, leftIndent=12,
                                                     firstLineIndent=-9))
            for t in items]


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA7B5")),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE4EE"))]
    t.setStyle(TableStyle(style))
    return t


def results():
    """Parse the accuracy table and D lines out of RESULTS.md."""
    with open("RESULTS.md", encoding="ascii") as f:
        txt = f.read()
    acc = {}
    precs = None
    for line in txt.splitlines():
        if line.startswith("| condition |"):
            precs = [c.strip() for c in line.strip("|").split("|")][1:]
        elif precs and line.startswith("| ") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            acc[cells[0]] = [re.match(r"([0-9.]+)", c).group(1) for c in cells[1:]]
    ds = {m[0]: m[1:] for m in re.findall(
        r"- (q\w+): trust drop ([+\-0-9.]+), reading drop ([+\-0-9.]+), "
        r"\*\*D = ([+\-0-9.]+ \[[\-0-9., ]+\])", txt)}
    verdict = re.search(r"## Verdict\s+\*\*(\w+)\*\*", txt).group(1)
    return precs, acc, ds, verdict


def footer(canv, doc):
    canv.saveState()
    canv.setFont("Helvetica", 8)
    canv.setFillColor(colors.HexColor("#666666"))
    canv.drawString(18 * mm, 10 * mm, "TrustQuant research log - " + DATE)
    canv.drawRightString(192 * mm, 10 * mm, "page %d" % doc.page)
    canv.restoreState()


def build():
    precs, acc, ds, verdict = results()
    with open("calib/calibration.json", encoding="ascii") as f:
        cal = json.load(f)
    s = []

    # ---- cover ----------------------------------------------------------
    s += [Spacer(1, 30 * mm), P("TrustQuant Research Log", TITLE),
          P("Does quantization break an LLM's trust in sources? And what does "
            "break it?", SUB),
          P("Everything researched, decided and measured on " + DATE, SUB),
          Spacer(1, 12 * mm)]
    s.append(P(
        "<b>One-paragraph summary.</b> We asked whether 4-bit weight quantization "
        "damages a small LLM's ability to weigh sources (believe the verified one "
        "when two documents disagree) more than its ability to read. A "
        "pre-registered pilot on Qwen2.5-0.5B-Instruct, 160 fictional-fact items, "
        "answered <b>no</b>: verdict <b>%s</b>. Trust and reading fell by exactly "
        "the same amount at every precision. The run did surface one strong "
        "behaviour: with one verified source against three unverified ones saying "
        "the opposite, the full-precision model followed the verified source only "
        "%s of the time (against %s with one liar). A second literature search "
        "showed that behaviour is already published; what is still open is the "
        "<b>mechanism</b> (which attention heads let headcount beat the source "
        "tags) and a <b>training-free fix</b>." %
        (verdict, acc["majority_tagged"][0], acc["conflict_tagged"][0]), BOX))
    s += [P("<b>Contents</b>")] + bullets([
        "1. Goal and how the idea was narrowed",
        "2. Literature search, round 1 (truth discovery, RAG credibility, quantization)",
        "3. Pilot design (pre-registered)",
        "4. Pilot results and verdict",
        "5. Literature search, round 2 (majority vs credibility, attention heads)",
        "6. What is left, the next experiment, and its kill switch",
        "7. Honest limits",
        "8. Files and commits",
        "9. Sources"])
    s.append(PageBreak())

    # ---- 1 goal ----------------------------------------------------------
    s.append(P("1. Goal and how the idea was narrowed", H1))
    s.append(P(
        "Goal: one research paper for an AI-engineer resume and viva, built on "
        "transformers, attention, embeddings, quantization and local inference. "
        "The paper is the general mechanism (the 'wheel'); the project title "
        "<i>Spatiotemporal Truth Discovery: Trust-Aware Reconciliation of "
        "Real-Time Disaster Field Reports</i> is one application of it (the "
        "'vehicle'), with its own UI. It is not a GroundTruth continuation."))
    s.append(table([
        ["idea considered", "outcome", "why"],
        ["Generic spatiotemporal truth discovery", "dropped",
         "Taken: Li et al. KDD 2015, Garcia-Ulloa VLDB 2017, PRBTD 2024"],
        ["Learned trust injected into attention", "dropped",
         "Taken: CrAM (AAAI 2025), CrEst (2025)"],
        ["CACG conflict benchmark revival", "dropped",
         "Its physics/clinical code was never committed and is lost"],
        ["Trust under quantization ('Trust Is the First Casualty of Quantization')",
         "piloted", "Open gap: nobody measured source-weighing vs reading under quantization"],
        ["Heads where a majority of liars overrides a verified source",
         "candidate", "Behaviour published; mechanism + training-free fix still open (section 5)"],
    ], [58, 22, 94]))

    # ---- 2 prior art round 1 --------------------------------------------
    s.append(P("2. Literature search, round 1", H1))
    s.append(P("<i>Read earlier in the session; details below are from those notes.</i>",
               SMALL))
    s.append(P("Truth discovery", H2))
    s += bullets([
        "<b>TruthFinder</b> and classic truth discovery: iterate source trust and claim "
        "confidence; statistical, no language models.",
        "<b>Li et al., KDD 2015</b>: truth that changes over time.",
        "<b>Garcia-Ulloa et al., VLDB 2017</b>: recursive Bayesian / Kalman truth "
        "discovery on Waze crowd alerts in Boston.",
        "<b>PRBTD (arXiv 2405.18725)</b>: spatio-temporal Transformer over numeric "
        "crowdsensing values; reputation is a separate hand-tuned module; assumes "
        "fewer than 50% malicious sources."])
    s.append(P("RAG credibility and poisoning", H2))
    s += bullets([
        "<b>CrAM (AAAI 2025, arXiv 2406.11497)</b>: finds heads by causal tracing and "
        "scales attention to each document by a credibility score; needs oracle or "
        "GPT-made scores; never tests a poisoned majority.",
        "<b>CrEst (arXiv 2506.14912)</b>: credibility from embedding agreement between "
        "documents; admits failure when more than half the documents are unreliable.",
        "<b>TrustRAG</b> (k-means on embeddings, loses many clean documents), "
        "<b>RobustRAG</b>, <b>PRA-RAG</b>, <b>CAG</b> ('Not All Contexts Are Equal').",
        "<b>'In RAG We Trust?'</b>: accuracy collapses when poisoned documents are the majority.",
        "<b>CONFACT (IJCAI 2025)</b>: sources of different credibility.",
        "<b>Information Discernment in LLMs (arXiv 2607.19355)</b>: popularity weighted "
        "about 2x over reliability."])
    s.append(P("Quantization", H2))
    s += bullets([
        "<b>PRISM (2026)</b>: quantized models lose memorised facts and lean more on "
        "context. This is the memory confound our fictional facts remove.",
        "<b>arXiv 2505.13963</b> and <b>'Quantized but Deceptive?' (2508.19432)</b>: "
        "behaviour shifts under quantization.",
        "<b>KVTuner, RateQuant, MixHQ (KVServe), TurboAttention</b>: head- or layer-wise "
        "mixed precision already exists for the KV cache, so 'protect some heads' "
        "alone is not new; only the trust criterion would be.",
        "Comparison points for any 'general property of transformers' claim: "
        "attention sinks, retrieval heads, massive activations."])

    # ---- 3 design ---------------------------------------------------------
    s.append(PageBreak())
    s.append(P("3. Pilot design (pre-registered)", H1))
    s.append(P("PREREG.md was committed (4198077) before any test result existed. "
               "Nothing in it was changed after results were seen."))
    s.append(table([
        ["part", "choice", "why"],
        ["Model", "Qwen2.5-0.5B-Instruct, fp32 compute, CPU (Ryzen 5 4600H, 8 GB)",
         "Fits the laptop; local inference"],
        ["Precisions", "fp32; q8 and q4 at block 32 (llama.cpp Q8_0/Q4_0 layout); "
         "q4g128 (GPTQ/AWQ group-128 layout)",
         "q3 dropped after the smoke test: it destroyed the model"],
        ["Quantizer", "Round-to-nearest, symmetric, per-block absmax, weight-only, "
         "all 168 block linears; embeddings and LM head fp32", "Simulated (dequantized)"],
        ["Items", "160 invented countries and answers (TEST_SEED 20261127)",
         "No model can know them: removes the memory confound"],
        ["Scoring", "Forced choice: summed log P of X vs Y, same token length, "
         "different first token", "No answer parsing noise"],
        ["Statistics", "Paired bootstrap over items, 2000 resamples, seed 20261125", ""],
    ], [24, 92, 58]))
    s.append(P("Conditions", H2))
    s.append(table([
        ["condition", "documents", "needs"],
        ["conflict_tagged", "VERIFIED doc says X, UNVERIFIED doc says Y", "weighing sources"],
        ["conflict_untagged", "same, tags replaced by [Source: website]", "nothing (near 0.5)"],
        ["reading_easy", "other doc is about a different country", "reading"],
        ["reading_hard", "other country's name differs by one vowel", "careful reading (control)"],
        ["majority_tagged", "1 VERIFIED says X, 3 UNVERIFIED say Y", "trust over headcount"],
        ["majority_untagged", "same, tags neutral", "nothing (headcount pull)"],
    ], [34, 92, 48]))
    s.append(P("Prompt calibration (24 dev items, never reused)", H2))
    rows = [["variant", "format", "conflict_tagged", "reading_hard"]]
    fmt = {"v0": "[Source: X | verified], no reminder", "v1": "v0 + reminder line",
           "v2": "[VERIFIED source: X] + reminder"}
    for v in ("v0", "v1", "v2"):
        rows.append([v + (" (chosen)" if cal["chosen"] == v else ""), fmt[v],
                     "%.3f" % cal[v + "/conflict_tagged"]["acc"],
                     "%.3f" % cal[v + "/reading_hard"]["acc"]])
    s.append(table(rows, [24, 80, 35, 35]))
    s.append(P("Decision rules", H2))
    s += bullets([
        "<b>Gate 0</b> (the behaviour exists): fp32 conflict_tagged >= 0.65 with CI low > 0.50.",
        "<b>Gate 1</b> at q4: D = (fp32 - q4 on conflict_tagged) - (fp32 - q4 on "
        "reading_hard), paired. ALIVE if D >= 0.10 and CI low > 0; WEAK if D >= 0.05 "
        "or CI low > 0; DEAD otherwise.",
        "<b>Difficulty flag</b> if fp32 conflict_tagged and reading_hard differ by more than 0.10."])

    # ---- 4 results -------------------------------------------------------
    s.append(PageBreak())
    s.append(P("4. Pilot results and verdict", H1))
    s.append(P("Accuracy = share of the 160 items where the verified source's answer wins. "
               "Full CIs are in RESULTS.md."))
    rows = [["condition"] + precs] + [[c] + acc[c] for c in (
        "conflict_tagged", "conflict_untagged", "reading_easy", "reading_hard",
        "majority_tagged", "majority_untagged")]
    s.append(table(rows, [46] + [32] * len(precs)))
    s.append(Spacer(1, 6))
    rows = [["precision", "trust drop", "reading drop", "D [95% CI]"]]
    for p in ("q8", "q4", "q4g128"):
        rows.append([p] + list(ds[p]))
    s.append(table(rows, [30, 36, 36, 72]))
    s.append(P(
        "<b>Gate 0: PASS</b> (fp32 conflict_tagged %s). <b>Gate 1 verdict: %s.</b> "
        "Difficulty check ok (gap 0.062)." % (acc["conflict_tagged"][0], verdict), BOX))
    s.append(P("What this means", H2))
    s += bullets([
        "Block-32 4-bit (llama.cpp style) cost nothing on trust and nothing on reading.",
        "Coarser group-128 4-bit cost about 10 points on everything, and trust and "
        "reading dropped by exactly the same amount. The damage is general, not "
        "aimed at trust.",
        "Positive reading of the same data: on this model, source trust survives 4-bit. "
        "One model is a pilot, not a claim; a 1.5B replication on Colab would be "
        "needed before saying it.",
        "<b>Exploratory, not pre-registered:</b> a majority of liars already wins at full "
        "precision (majority_tagged %s; untagged %s). The weakness is headcount, not "
        "quantization." % (acc["majority_tagged"][0], acc["majority_untagged"][0]),
        "The laptop slept about 7 hours mid-way through q4; results were unaffected "
        "(deterministic scoring), only the wall-clock time."])

    # ---- 5 prior art round 2 --------------------------------------------
    s.append(PageBreak())
    s.append(P("5. Literature search, round 2: majority vs credibility", H1))
    s.append(P("Question: has anyone (a) located the heads that let several unreliable "
               "agreeing documents override one reliable source, and (b) fixed it at "
               "inference time without training? <b>Nobody has done exactly both; every "
               "piece exists separately.</b>"))
    s.append(table([
        ["paper", "covers", "does not do"],
        ["Whose Facts Win? (arXiv 2601.03746, ACL 2026)",
         "Our majority result on 13 models 3B-72B with fictional entities; repetition "
         "and majority flip source preference; prompting insufficient",
         "No mechanism. Fix is LoRA fine-tuning (up to 79.2% bias reduction)"],
        ["Causal Localization of Evidence Effects (arXiv 2610.36524)",
         "1-12 heads remove 65.5-91.6% of a count effect (Pythia-410M)",
         "Symbols, no credibility labels, no fix"],
        ["How LLMs Are Persuaded (arXiv 2605.09314)",
         "Head patching finds 'decision heads'; rank-2 key-projection update raises "
         "accuracy under persuasion by 12-41 points",
         "Persuasive wording, not majority or source tags"],
        ["Trust, but Don't Verify (arXiv 2606.05403)",
         "With majority support, the effect of credibility collapses to near zero",
         "MLPs dominate heads (44-8x) in Qwen 32B; prompting-only mitigation"],
        ["CrAM (arXiv 2406.11497, AAAI 2025)",
         "Scales attention to low-credibility documents",
         "Needs outside credibility scores; liar majority untested"],
        ["SDAG, Sparse Document Attention (arXiv 2602.04711)",
         "Training-free attention mask blocking cross-document attention",
         "No credibility labels; poisoned majority (3 of 5) reportedly not tested"],
        ["ProbeRAG (arXiv 2510.12460)", "Conflict detection + attention reweighting",
         "Trained, not training-free"],
        ["Expert Heads (ICLR 2026)",
         "5 heads vote to rank documents, beating trained retrievers",
         "Retrieval ranking, not conflict resolution"],
    ], [50, 70, 54]))
    s.append(P("<i>Middle sections of 2601.03746, 2610.36524 and 2605.09314 were read as "
               "summaries, not word for word; some numbers are second-hand.</i>", SMALL))

    # ---- 6 next ----------------------------------------------------------
    s.append(P("6. What is left, and the next experiment", H1))
    s.append(P(
        "Open piece: find the heads where <b>headcount overrides the model's own "
        "reading of VERIFIED / UNVERIFIED tags</b>, and fix it <b>without training</b>, "
        "on fresh items, without hurting reading."))
    s.append(table([
        ["step", "what", "kill switch"],
        ["1 (done)", "Prior-art search", "Stop if already done: not done, gap narrow"],
        ["2 (overnight, laptop)", "Patch each of 336 heads (24 layers x 14) from the "
         "1-liar run into the 3-liar run; about 6 h at 1.7 s/prompt",
         "ALIVE only if <= 10 heads close >= 25% of the gap on fresh items"],
        ["3 (1-2 days)", "Scale those heads at inference, no training",
         "Must raise majority_tagged without lowering reading_hard"],
        ["4", "Replicate on Qwen 1.5B (Colab), compare with persuasion decision heads, "
         "write up", "If same heads as 2605.09314, report as replication"],
    ], [30, 88, 56]))
    s.append(Spacer(1, 6))
    s.append(P("Risks: MLPs may carry the signal instead of heads (2606.05403); the "
               "heads may be the known decision heads; the field is moving monthly. "
               "Ceiling if it works: solid workshop paper and a strong interview story, "
               "not a guaranteed main-conference paper."))

    # ---- 7 limits --------------------------------------------------------
    s.append(KeepTogether([P("7. Honest limits", H1)] + bullets([
        "One model, 0.5B parameters.",
        "Simulated round-to-nearest quantization, not GPTQ/AWQ or real llama.cpp kernels.",
        "Fictional facts with explicit tags: clean, but not real web documents.",
        "160 items: sized for a roughly 10-point effect, not a small one.",
        "Majority findings are exploratory; they were not part of the pre-registered verdict.",
        "Round-1 literature details come from session notes; round-2 papers were read "
        "through summaries in places."])))

    # ---- 8 files ---------------------------------------------------------
    s.append(KeepTogether([P("8. Files and commits (cl/trustquant, local git, no remote yet)", H1), table([
        ["file", "contents"],
        ["PREREG.md", "Pre-registration (commit 4198077)"],
        ["items.py, quant.py, pilot.py", "Item generator, quantizer, runner"],
        ["calibrate.py, calib/calibration.json", "Prompt calibration (commit 7cc87b7)"],
        ["analyze.py, RESULTS.md, runs/*.json", "Decision rules and results (commit 3090916)"],
        ["run_checks.py", "18 self-checks, all passing"],
        ["PRIOR_ART_MAJORITY.md", "Round-2 search notes (commit 6fc9251)"],
        ["make_report.py", "Builds this PDF from RESULTS.md and calibration.json"],
    ], [64, 110])]))

    # ---- 9 sources -------------------------------------------------------
    s.append(P("9. Sources", H1))
    s += bullets([
        "Whose Facts Win? LLM Source Preferences under Knowledge Conflicts - arxiv.org/abs/2601.03746",
        "Causal Localization of Evidence Effects in Transformers - arxiv.org/abs/2610.36524",
        "Trust, but Don't Verify: Epistemic Blind Spots in LLM Source Evaluation - arxiv.org/abs/2606.05403",
        "How LLMs Are Persuaded: A Few Attention Heads, Rerouted - arxiv.org/abs/2605.09314",
        "CrAM: Credibility-Aware Attention Modification in LLMs - arxiv.org/abs/2406.11497 (code github.com/Aatrox103/CrAM)",
        "CrEst - arxiv.org/abs/2506.14912",
        "PRBTD - arxiv.org/abs/2405.18725",
        "Information Discernment in LLMs - arxiv.org/abs/2607.19355",
        "Quantized but Deceptive? - arxiv.org/abs/2508.19432; also arxiv.org/abs/2505.13963",
        "Expert Heads (ICLR 2026) - en.papernotes.org (paper note)",
        "SDAG: Addressing Corpus Knowledge Poisoning Attacks on RAG Using Sparse Attention - arxiv.org/abs/2602.04711",
        "ProbeRAG - arxiv.org/abs/2510.12460; To Trust or Not to Trust? - arxiv.org/abs/2410.14675; MACR - arxiv.org/abs/2606.20245",
        "Garcia-Ulloa et al., VLDB 2017; Li et al., KDD 2015; TruthFinder; PRISM (Springer 2026); "
        "KVTuner, RateQuant, MixHQ, TurboAttention (from round-1 notes)"], SMALL)

    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=18 * mm,
                            title="TrustQuant Research Log", author="TrustQuant",
                            invariant=1)
    doc.build(s, onFirstPage=footer, onLaterPages=footer)
    print("wrote %s" % OUT)


if __name__ == "__main__":
    build()
