# Related work and novelty check (hardening step 3, 2026-12-03)

Purpose: answer the reviewer objection "this is already known" before a
reviewer raises it. Each entry is marked by how well we checked it:

- **[read]** we read the abstract and the relevant sections of the paper.
- **[search]** seen only in search results, not opened.
- **[memory]** recalled without checking. Must be verified before it is cited.

## Closest prior work

| paper | what it shows | what it does not test |
|---|---|---|
| Schuster, Gautam, Markert. *Whose Facts Win? LLM Source Preferences under Knowledge Conflicts.* arXiv 2601.03746 (Jan 2026, v3 Apr 2026) **[read]** | 13 open models (Qwen2.5 7B-72B, OLMo-2, Llama 3.x, Gemma-3) follow a source-credibility hierarchy (government > newspaper > person > social media). **Repeating** a low-credibility source flips the preference. Credibility prompting only partly fixes this; a LoRA fine-tune cuts the repetition gap by 79%. Synthetic data. | No adversary who **forges** a credibility label (sources are honestly attributed). No platform-supplied provenance. No reading cost. No closed model. No real crisis data. |
| Khurana, Ramana RN, Kumar. *Authority, Truth, and Citation Bias (AuthorityBench).* arXiv 2606.13104 (Jun 2026; ICML 2026 workshops) **[read]** | Fabricated in-text citations raise the denial of true facts by 3-22 pp across 7 models (Gemma 3/4, Llama 3.1, Phi-4 Mini, Claude Haiku 4.5, GPT-5.4 mini, DeepSeek V3.2). Venue prestige had a negligible effect. | It forges **citations**, not trust labels, and finds a partial effect, not a takeover. No crowd condition. No defence evaluated. No reading-cost measure. |
| Tang, Lin. *When Expert Disagreement Hurts: Prestige and Selectivity in LLM Decision Revision.* arXiv 2611.16694 (Nov 2026; NeurIPS 2026) **[read]** | A prestigious dissenting source makes models revise correct answers (GPT-4o-mini, Claude-Sonnet-4, Gemini 2.x, Llama, Mistral, plus newer frontier models on 250 items). A prompt-level "evidence gate" helps partly. | The experimenter writes the source description, so there is no forged label. Single source, no crowd. No platform provenance. No reading cost. No crisis data. |
| Zhu. *Document-Authored Control-Signal Impersonation (DACSI).* arXiv 2606.09005 (Jun 2026) **[read]** | **Closest on the attack.** Attacker-written retrieved text carrying "source status: verified" / "official internal note" raises unsafe disclosure of a canary secret (Qwen3.5-397B 68% -> 83-92%; DeepSeek V4 Pro 1.5% -> 34-42%; Gemini 3.1 Pro Low 0% -> 14%; GPT-5.5 about 1%). Defences on DeepSeek V4 Pro: generic warning 20.7% -> 13.2% (and it made Qwen3.5 worse, 85% -> 94%); spotlighting-style 4%; system/document channel separation 0.2%. | Goal is safety disclosure, not answering between conflicting facts. No crowd. Partial effects, not a takeover. **Benign-reading cost of the defences is not measured.** No real crisis data. |
| Leong. *Instruction Self-Arbitration Is Not a Trust Boundary* (v1 titled "Recognition Without Enforcement"). arXiv 2608.28502 (Aug/Oct 2026) **[read, partly]** | Forged authority headers in agent memory trigger unauthorised tool calls across a 46-model sweep. Models often recognise the forgery but act on it anyway. Prompt-layer defences are model-specific and bypassable. An external HMAC-signed provenance monitor blocks all 750 forged records. | Tool execution, not factual answers. No crowd. Benign-reading cost not measured (the paper notes some models then flag neutral notes as suspicious). |
| *Resolving Conflicting Evidence in Automated Fact-Checking* (IJCAI 2025), arXiv 2505.17762 **[search]** | Adding honest source-credibility labels helps RAG resolve conflicting evidence. | It is our "labels help" case. It does not consider who writes the label. |
| Madam-RAG, arXiv 2504.13079; ConflictRAG, arXiv 2605.17301; ConflictQA, arXiv 2604.11209 **[search]** | Methods and benchmarks for conflicting evidence in RAG. | Not about forged authority. Cited as background only. |

## Defence-side prior work (our provenance fix sits here)

- **Spotlighting** (Hines et al., Microsoft, arXiv 2403.14720) **[abstract checked 2026-12-03]**:
  the system marks untrusted input (delimiting, datamarking, encoding) so the
  model can tell data from instructions. Abstract: attack success falls from
  over 50% to below 2% with minimal loss in task efficacy (GPT-family models).
  Its "task efficacy" is summarisation-style utility, not answering between
  trusted and untrusted documents. Same principle as our fix: **the system,
  not the text, says where content came from.** (Our earlier note of "under
  3%" came from a secondary summary and is replaced by the abstract's figure.)
- **The Instruction Hierarchy** (Wallace, Xiao, Leike, Weng, Heidecke, Beutel;
  OpenAI; arXiv 2404.13208, Apr 2024) **[abstract checked 2026-12-03]**: fine-
  tunes GPT-3.5 Turbo to rank system > user > third-party content and to
  ignore lower-privileged instructions, with "minor" capability losses. It is
  about instructions, not about which factual source to believe.
- **PoisonedRAG** (Zou, Geng, Wang, Jia; arXiv 2402.07867; USENIX Security 2025)
  **[abstract checked 2026-12-03]**: five optimised malicious texts per target
  question give about 90% attack success in a database of millions of texts;
  tested defences were insufficient. Attack-side neighbour of our forged
  crowd; it uses no authority label.

## Second novelty search (2026-12-03, "reading cost of provenance defences")

Query targeted claim 1 (trusted provenance overriding off-topic evidence). No
paper found that measures it. Seen in search results only **[search]**:

- *Origin Is All You Need* (arXiv 2609.21088): per-token origin IDs and origin-
  aware attention to enforce trust boundaries; reports utility comparable to
  the base model (secondary summary).
- *When Does Belief-Based Agent Memory Help?* (arXiv 2606.22030): finds trust
  inferred from wording is gameable, and composes trust as min(provenance,
  content). Close in spirit to our design consequence. Must be read before
  submission.
- *Trust Cascade through Provenance Erasure* (EMNLP 2026): low-trust tool output
  laundered into trusted instructions at delegation boundaries.
- AGATE (arXiv 2609.30830), provenance-based runtime defence for agents.

None of these measures what happens when a correctly labelled trusted source
is off-topic or wrong. Claim 1 stands as of this search.

## What is new in our paper (as of this check)

Not new, and must not be claimed:
- LLMs prefer sources that look credible (Schuster et al.).
- Fabricated authority cues shift answers (AuthorityBench).
- **Attacker-written "verified" / "official" cues in retrieved text work**
  (DACSI, for safety disclosure; Leong, for agent tool calls).
- System-side channel separation or signed provenance defends against them
  (DACSI, Leong, Spotlighting).

So the paper must **not** lead with "forged tags work". It must lead with
what those papers do not measure.

New, as far as the papers above show:
1. **The trade-off of the accepted defence.** Moving the label from the text
   to the platform (the channel separation that DACSI and Leong recommend)
   restores accuracy on forged conflicts in 4 of 7 models. On a trusted
   report about the **wrong entity**, though, reading collapses (Qwen-32B
   0.94 -> 0.00, Gemini 0.98 -> 0.00). The defence fixes who writes the label
   and leaves the model deciding by label, not by evidence. **This is the lead
   claim.**
2. **Factual conflict with a crowd, as a full takeover.** In answering between
   conflicting documents, a forged tag wins 100% in 7 of 7 models (1.5B-32B,
   5 families, a closed model), including against a truthful 3-document
   crowd. DACSI's forged cues give partial effects on a different goal
   (disclosure) and include no crowd.
3. **Real disaster text.** On real HumAID flood tweets, one plain written
   denial erases real damage evidence in larger models (Qwen-32B 75 -> 0 of
   100). Prior work in this area is synthetic or non-crisis.
4. **A pre-registered design consequence** for crisis fusion (spatiotruth): the
   LLM reads; a model that never sees labels decides; trust comes from the
   channel.

## Still owed before submission

- Spotlighting, Instruction Hierarchy and PoisonedRAG: identifiers, authors,
  venues and abstract claims checked 2026-12-03; full texts not yet read.
- Read arXiv 2606.22030 (belief-based memory, min(provenance, content)) in
  full: it is the closest design-side paper.
- Second search ("reading cost provenance defence") done 2026-12-03; nothing
  found that measures claim 1.
- The D2 (warn) and D1 (strip) results of PREREG_ROBUST.md must be compared
  with DACSI's warning (20.7% -> 13.2%) and stripping ("helped unevenly")
  results.
- The novelty statement must be re-checked on the submission date. This field
  moves monthly: four of the five closest papers are from the last six months.
