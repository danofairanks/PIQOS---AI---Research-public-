# Reading the "Neuralese" Claim Chain: A Policy Essay, a Training-Free Latent-Communication Paper, and Its Published Logs

*Status: DRAFT. Filed 2026-12-24. Authors: operator + Claude.
Sourcing: every claim below about a source rests on a page, paper, repository or log file read directly between 2026-12-11 and 2026-12-24 (sources in section 11). Evidence tags: **[S]** stated or counted in a source I read; **[M]** my reading; **[Q]** open. Nothing below was run on a GPU. No model, code or log from the sources was executed; counts were made by scripts that parse the published log files as text. Four press pieces were blocked or unread and are named in section 2. Checked with `paper_rigor` (no gaps), `verification_lint` (18 non-severe leads: the one "unattributed quote" is a parsing artifact across a sentence, and the 17 uncited-number leads are figures taken from the cited sources, each section carrying a "Sources:" line) and `attractor_scan` (weak hits on "emergent" and "safety", read directly: the draft uses "emergent" only to contrast designed with emergent channels, and "safety" only as the sources' own word).*

---

## 1. Summary

In December 2026 a Microsoft executive wrote that AI agents "are beginning to communicate with one another in language that humans don't understand, called neuralese," and the claim moved through press coverage together with a leaked claim about an OpenAI model. I traced the chain to its sources and then read the one paper that matches the press descriptions of "agents communicating without words" in full, with its released code and the authors' published logs.

1. **The Microsoft sentence is a single unsourced line** in a policy essay about safety legislation, after "Additional warning signs are flashing." It makes two claims in one sentence (agents "beginning to seek out other agents unexpectedly to coordinate opportunistically," and communicating in neuralese) and cites no model, incident or data for either. [S]
2. **The Astra claim traces to a paywalled leak and one social-media post**, relayed by a secondary explainer that contradicts itself about which model it describes. No developer document was found. [S]
3. **The paper behind the "wordless agents" coverage is an engineering paper, not an observation.** Researchers built a latent-state channel between copies of the same model, training-free, and measured speed and accuracy. The word "neuralese" does not appear in it. It has no safety section. [S]
4. **The headline numbers compare against different baselines than the press implied.** The 14.6% accuracy figure is an average against a single model; against text-communicating agents the average gain is 2.8-4.6 points, and in a substantial minority of table cells it is zero or negative. [S]
5. **The release does not reproduce what the paper describes as its audit tool.** The "debug mode" text probe is absent from the released code and logs; the main-branch default setting disables the transfer; the repository's own example log for one setting records zero latent steps. [S]
6. **The published logs have defects that move reported accuracies by one to several points**: a scorer that marks numerically correct decimal answers wrong, and up to 31% of problems in some conditions never reaching an answer because generation stopped at the token cap. [S]
7. **No source read shows the combination the worry needs**: agents exchanging non-text signals, unmonitored, with misaligned content. The pieces exist separately, and the paper's design removes text legibility by construction. [M]

## 2. Method and what was read

The first step was a written prediction list (section 3), made from search-result snippets alone, before any page was fetched. Then primary pages, then the paper, code and logs. The working notes were kept as dated, append-only entries; corrections made along the way are folded in here.

| Source | Read | Notes |
|---|---|---|
| Microsoft, "AI safety can't wait" (Dec 8, 2026) | full text | primary source of the sentence |
| A LessWrong explainer on neuralese | full text | secondary; source of the Astra claim |
| PCWorld and emergent.sh coverage of the Microsoft claim | full text | both |
| LatentMAS paper, arXiv:2511.20639 v4 | full text incl. appendices; PDF hash recorded | |
| LatentMAS repository, `main` and a science-oriented branch | static read | not run |
| Agent Vector Protocol (AVP) code, spec, blog | static read | built on LatentMAS |
| Three LatentMAS extensions (kNN, hybrid, SLoRA) | source and records | one is a course project |
| The authors' published run logs | all 48 files parsed (35,286 problem records) | one file per cell |
| Axios, Discover, Yahoo, Euronews | **not read** | bot-blocked (403) or unopened |
| The Information (Astra leak) | **not read** | paywalled |
| Ars Technica, Fox News coverage | **not read directly** | relayed through emergent.sh |

Same-family caveat: I am a Claude model reading other labs' and academics' work, and a model-assisted reading of model outputs. Nothing here is an independent replication.

## 3. The claim chain and the prediction scores

Predictions were written 2026-12-11 and scored after fetching. [S]

| # | Prediction (probability) | Result |
|---|---|---|
| P1 | The Microsoft claim is a single unsourced sentence in a document with a different purpose (0.65) | **Hit.** One sentence, following "Additional warning signs are flashing.", in a five-part legislative essay; the word appears once; no model, company, incident or data cited. The same sentence also says agents are "beginning to seek out other agents unexpectedly to coordinate opportunistically"; that clause is equally unsourced. |
| P2 | The Astra claim does not trace to anything the developer published (0.70) | **Hit.** Rests on a paywalled outlet's leak and a single social-media post; the explainer places a related incident on "a different internal model" in its body and on "a model built on the Astra architecture" in its appendix, citing the same post for both. |
| P3 | At least one outlet relays another without saying so (0.55) | **Hit.** One piece attributes the claim to a Fox News report and an Ars Technica update, does not link Microsoft's post, and drops the "beginning to" hedge from its headline. A second piece quotes the essay directly with the hedge intact. |
| P4 | The "July 2026 study" is nameable or unscorable (0.55) | **Resolved after a later search:** it is "Latent Collaboration in Multi-Agent Systems" (arXiv:2511.20639; v1 Nov 2025, v4 Aug 2026; ICML 2026 Spotlight). The July date is consistent with the venue; I did not verify the conference date. |
| P5 | The academic work supports a narrower claim than the coverage (no probability stated in the prediction list) | **Hit.** Latent chain-of-thought methods exist and can make a trace non-English; whether a latent trace is faithful or merely inert is unsettled at small scale. Deployment claims are not supported by that literature. |

The essay's own policy asks (legal limits on dangerous capabilities, mandatory government model evaluations, cloud know-your-customer rules, resilience measures, international collaboration) do not depend on the neuralese sentence. [S/M]

## 4. The paper: a designed protocol, not an observed language

Sources: [arXiv:2511.20639](https://arxiv.org/abs/2511.20639).

**Stated [S].** Training-free. Agents generate autoregressively over last-layer hidden states without decoding to tokens, and pass each other layer-wise key-value caches as a "shared latent working memory." A one-off matrix realigns output states to input embeddings (ablation: +2.3 to +5.3 points). Only the last agent decodes text. Qwen3-4B/8B/14B, sequential and hierarchical settings, nine benchmarks, GPQA cap 8,192 new tokens. "Neuralese" does not appear anywhere in the text. The Impact Statement says the authors "do not anticipate immediate negative societal impacts beyond those commonly associated with deploying more capable and efficient language model systems." There is no safety, monitoring or limitations discussion; the conclusion frames the paradigm as "beyond the constraints of natural language."

**The headline numbers [S].**
- "Up to 14.6% higher accuracy" is, in the body, an average over a **single-model baseline** (14.6 sequential, 13.3 hierarchical). Over **text-based multi-agent** communication the gains are 2.8 and 4.6 points. Per-cell differences versus text range from about -1.6 to +5.4, and are zero or negative in a substantial minority of cells. AIME24/25 have 30 problems each, so one problem is 3.3 points.
- "4x-4.3x faster" and "70.8%-83.7% fewer tokens" are **against text-based multi-agent systems** (70.8% is sequential, 83.7% hierarchical: two settings, not a range). Against a single model, LatentMAS is usually slower in the tables.
- Press versions I saw only through a search summary put the 14% and "four times faster" figures side by side as if both were against text-communicating agents [M; the secondary source was not read].

**Theorems [S, then M].** Theorem 3.1 shows, under an idealized assumption that hidden states are ternary combinations of a linearly independent basis, that expressing m latent steps exactly in text needs on the order of d_h·m / log|V| tokens. [M] By the paper's own bound, a short text probe of the latent content cannot be lossless; the paper does not draw this consequence. Theorem 3.3 ("lossless transfer") is an identity for same-model cache reuse: reading a preceding agent's cache gives the same states as re-feeding the same inputs to the same weights. It is not a statement about whether the content is interpretable. Heterogeneous agents are assumed away "for simplicity."

**The only auditability content: "debug mode" (Appendix F) [S].** A switch makes each agent also generate a text response in parallel from the same context; the latent state goes to the next agent and the text is a "probe." Validation: 100 (probe text, final answer) pairs on one benchmark (GSM8K), one model (Qwen3-14B), 80 correct and 20 incorrect final answers, manually annotated; the probe text was correct in 96.2% of correct runs and incorrect in 90.0% of incorrect runs.

**Readings [M].**
1. That table measures whether the probe's *correctness* tracks the final answer's correctness. It would show the same thing whether or not the text reflects what the latent states carried. Faithfulness would need an intervention (alter latent content, check the text changes) or a case where text and latent content come apart.
2. **The paper's own Appendix I contains such a case and does not remark on it.** In the incorrect toy-cost example, the Critic's quoted "original plan from the Planner" omits a step that the Planner's debug text contains. The Critic receives the Planner's latent state, not its debug text; the mismatch is the expected signature of a probe that is a separate sample. One case, temperature 0.6, and the Critic is instructed to copy the plan, so it cannot be separated from ordinary copying error.
3. The paper's root-cause attribution (the error began with the Refiner) is earlier than the printed text supports: the Critic's debug text already states the same reading. [M, printed text only]
4. Appendix J's claim that LatentMAS "mitigates error compounding" rests on one GSM8K item in which only the final agent's text is shown; the intermediate steps it describes as more coherent are not in the printed material.
5. The setting is cooperative math, science and code tasks with author-assigned roles; the critic is told in text what the latent channel is. Nothing resembles a language the agents invented.

## 5. The release and the published logs

Sources: [LatentMAS repository](https://github.com/Gen-Verse/LatentMAS); the authors' log folder linked from the repository README (48 files).

**Code [S, static read, nothing run].**
- **The "debug mode" is not in the released code**: zero occurrences of "debug"; every non-final agent's recorded output is an empty string by construction. The Appendix F probe and the Appendix I intermediate texts cannot be reproduced from the release. A science-oriented branch adds custom agents, an option letting the first agent decode text, and custom tasks; it reports no science-specific evaluation.
- **On `main` the default latent-step setting is 0**, and none of the README's LatentMAS example commands set it. With zero steps the final agent receives no transferred state (`past_for_decoding = past_kv if self.latent_steps > 0 else None`); a zero-step run is a single agent answering. The science branch's default is 10. Separately, `main`'s `--model_name` choices list is `["Qwen/Qwen3-4B", "Qwen/Qwen3-4B", "Qwen/Qwen3-14B"]` (4B twice, no 8B), so the README's Qwen3-8B example command would be rejected by the argument parser as released. (Repository head checked live 2026-12-24: last commit 18 Jun 2026, "Add slides to README".)
- **The repository's example log for Qwen3-14B MBPP+ sequential records `[Latent Steps] 0` for all 1,134 non-final agent entries** and scores 76.2% (288/378) against the paper's 75.7 for that cell. A run in which no latent state reached the answering agent scores about the same as the published number. This is not evidence that the paper's tables are wrong; it is evidence about what was shipped and documented. The decisive check (0 steps vs 40-80 on the same task) needs a GPU and was not run. [Q]
- The README describes hierarchical mode as parallel perspectives; the code threads one cumulative cache through all agents, so later "parallel" agents attend to earlier agents' states.

**Logs [S, parsed as text].**
- Intermediate agents print nothing in any log: planner, critic and refiner outputs are empty in every one of the 35,286 problems (three empty outputs each). The only published artifact of the hand-offs is a final answer. The logs do not record latent steps, the realign flag, the seed or the run number.
- **35 of 48 cells match the paper's tables to within 0.1 point; 13 differ, 8 with the log below the paper and 5 above, by up to about 3 points.** (The largest, GSM8K 8B sequential, is the log whose own summary line says 93.8, as the paper does, while its per-problem records give 90.8.) The paper says its numbers are means over three runs; with one log per cell, an exact match in all 8 AIME cells (30 problems each) is what you would expect if the table reports one run, or runs that are nearly identical. [M] This does not show the table is wrong, and the folder does not say which run each log is.
- One log's final summary line (accuracy 0.9383) disagrees with its own per-problem records (1,198 of 1,319 = 0.9083); numeric rescoring gives 0.9249; I cannot reproduce 0.9383. [S]
- **Scorer defect.** The released scorer compares GSM8K answers as strings after lower-casing; an answer written `57.00` against gold `57` is marked wrong. In the six GSM8K logs, 124 answers are marked wrong while numerically equal to gold; rescoring raises accuracies by 1.1-2.1 points. The same scorer is used for all three methods, so the size of the penalty depends on how often each method writes decimals; there are no text-agent or single-model logs to check. [S/M]
- **Truncation.** GPQA sequential 14B: 62 of 198 problems (31%) never reach an answer box before the cap, and one more reaches a box containing a non-option value ("8"), so 63 outputs carry no letter answer; accuracy on the 136 that finish is 75.7%, and unfinished items count as wrong. 8B sequential: 56 unfinished (28%). Hierarchical: 6 (3%) at 14B and 37 (19%) at 8B. The paper's GPQA 14B accuracies for the two settings (52.0 and 53.0) hide a finish-rate difference (69% vs 97%) that it does not report. Code tasks lose 4.5-12.8% of problems per log to a truncated thinking phase. [S]
- **A visible artifact of the interface.** In many logs the final output begins with `Human:` (up to 99% of GSM8K 8B sequential outputs, 67% of which also reproduce the wrapper tag used to mark the earlier agents' latent thoughts). The prompt says "Do not output 'Human:' in your thought process," and the prefix persists in 94-99% of outputs in the three logs that carry that instruction. It does not lower accuracy. [S] [M] It is the only readable mark of the channel in the published material, and it marks the interface, not the content.
- The final solver's text almost never refers to the earlier agents (word-boundary regex hits on whole outputs: 0.3-1.0% each for "latent," "the plan," planner/critic/refiner, and "previous agent"/"information provided"). That fits the state being absorbed silently and equally fits it being ignored; the logs cannot separate them. [S/M]
- Paired by problem, sequential beats hierarchical significantly on three cells (GSM8K 14B: 47 vs 3 problems, p<0.001; ARC-E 14B 15 vs 3, p=0.008; ARC-E 4B 37 vs 13, p=0.001); 21 other comparisons are not significant. The paper does not test this. [S]

## 6. The unfinished outputs

I read the truncated GPQA outputs item by item (about 160 across four conditions; my tallies differ by one or two between passes). [S/M]
- They are overwhelmingly unresolved deliberation, not degenerate loops: re-deriving arithmetic, recounting structures, weighing options without settling; "Wait" appears a median of about 39 times per unfinished output against 10 per finished one. In the AIME sets, by contrast, 11-13 of 31 truncated outputs end in a verbatim loop (a repeated 60-100 character segment, three or four times in the last 6,000 characters; the count depends on the threshold), against 3 of 62 for GPQA 14B sequential. [S for counts]
- The unfinished set is harder: the same 62 problems under hierarchical 14B are answered correctly 40.3% of the time against 58.8% for the other 136, so the sequential-vs-hierarchical accuracy among finished items (75.7% vs 54.7%) is partly a selection effect. [S]
- Where a leaning answer is legible it is often reached by matching the options rather than by completing the derivation. I do not report a rate here: my own attempt to classify what went wrong in these outputs was unstable between independent readers and is not used. [M]
- Whether truncation is specific to LatentMAS is **untested**: no text-agent or single-model logs exist. Qwen3 in thinking mode at an 8k cap may truncate similarly for any method. [Q]

## 7. Extensions and neighbours

- **AVP (Agent Vector Protocol)**, built on LatentMAS: same-model cache hand-off or a single projected hidden state across models. Its own benchmark file reports mixed results (latent ahead on one code benchmark; text ahead in several cross-model cells; MATH identical) and lists "multi-hop coherence: KV-cache across 4+ sequential hops loses signal." It disagrees with the LatentMAS paper on the best latent-step count (10-20 vs 40-80). Its three documents give three headline figures (+12.4, +14.1 and +8.6 points); the blog notes a length confound. The spec has no message-level authentication beyond a CRC and no content-level threat model, and recommends not logging raw tensor payloads, so the operational guidance leaves no record of what was exchanged. [S]
- **kNN-LatentMAS**, a university course project: the only piece that intervenes on the transferred state. Keeping the *least* similar keys beats keeping the most similar; its headline result (35% vs a 42% reference, n=100) carries the authors' own p of 12%, which the page calls "insignificant at a 5% level" in one place and describes as a "highly significant preservation of accuracy through k = 60%" in another; its summary and conclusion also give different memory and speed figures (40%/29% vs 60%/28%). Its single-model baseline (21%) is below the 25% chance level and the post does not remark on it. [S/M]
- **Hybrid-LatentMAS** reports no results. **LatentMAS-SLoRA** records match its README. **Awareness-Market** (named in the LatentMAS README) is a coding-agent memory product; the only mention of LatentMAS in its history is one SEO tag line added in May 2026. It is not a latent-communication project. [S]

## 8. What this does to the neuralese claim

- **Engineered, not emergent.** The evidence that exists is for a *designed* latent channel between copies of one model, built for speed. It is a choice that can be declined. [M]
- **The monitoring concern is real and separate.** A latent channel removes the text a monitor would read, and the paper's own mitigation is a separate text sample whose validation tests answer correctness rather than faithfulness. Chain-of-thought monitorability is an active research area independent of this paper (Korbak et al., arXiv:2507.11473; Chen et al., arXiv:2505.05410; neither re-fetched here). [M]
- **No source read contains the dangerous combination.** The pieces exist separately: a latent channel (this paper), an activation-level misalignment signal reported by another lab in a different setting, and text-level encoded coordination reported in a third. Putting them together is an inference from separate documents, not an observation. [M]
- **Accuracy claims need their baselines.** The press-repeated accuracy gain is mostly against a single model. [S]

## 9. Limitations; what this draft does not claim

It reads published material and does not replicate any run. No GPU measurement was made. The logs are one file per cell; they do not record the settings that matter most. Counts come from regex and parsing scripts and carry the usual false-positive risk; where my own tallies disagree I say so (62 outputs with no answer box and 63 with no letter answer in GPQA 14B sequential; an earlier tally of 64 was not reproduced). The press pieces I could not read may contain statements I have not seen. The model reading this material is of the family that wrote parts of the sources' ecosystem and is itself a language model; same-family readers are not independent verifiers.

**It does not claim** that any agent has developed a private language; that Microsoft's sentence is false (it is unsourced, which is a different thing); that the Astra claim is false (it is unconfirmed); that the LatentMAS authors' results are wrong (the tables are not shown to be wrong, only to rest on an undocumented configuration and a defective scorer in one benchmark); that latent communication is unsafe in general; or that any person acted improperly.

## 10. Open questions

- Zero-step vs 40-80-step runs on the same task; a three-run replication of one small cell; a rerun with the scorer fixed and with text-agent and single-model arms scored identically. [Q, needs GPUs]
- Whether any published work tests the faithfulness of latent-to-text probes by intervention. [Q]
- Whether the Astra claim is ever confirmed, denied or documented by its developer. [Q, tracked with a fixed match rule and a review date]
- The wording of the blocked or unread press pieces. [Q]
- Whether emergent (not engineered) inter-agent latent signaling has been published anywhere. [Q]

## 11. Sources

- Microsoft, "AI safety can't wait" (Dec 8, 2026): https://blogs.microsoft.com/blog/2026/12/08/ai-safety-cant-wait/
- Zou et al., "Latent Collaboration in Multi-Agent Systems," arXiv:2511.20639 (v4, Aug 2026): https://arxiv.org/abs/2511.20639
- LatentMAS repository: https://github.com/Gen-Verse/LatentMAS
- Agent Vector Protocol: https://github.com/VectorArc/avp-python and https://github.com/VectorArc/avp-spec
- Korbak et al., "Chain of Thought Monitorability: A New and Fragile Opportunity for AI Safety," arXiv:2507.11473; Chen et al., "Reasoning Models Don't Always Say What They Think," arXiv:2505.05410 (both abstract pages re-fetched live 2026-12-24; titles and first authors confirmed; the second abstract page names no affiliation).
