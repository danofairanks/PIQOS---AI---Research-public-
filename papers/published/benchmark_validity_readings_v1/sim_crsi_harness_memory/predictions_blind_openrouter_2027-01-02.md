*Genuinely blind predictions, run to replace the weak evidentiary standing
disclosed in `predictions_fixed_2026-12-09.md`. Two models, each called
directly via raw OpenRouter API (`blind_pass_openrouter.py`) — no
filesystem tie to this session, no repository context, no prior exposure
to this reading or to the existing predictions file, which was
deliberately not shown to either model so its specific framing couldn't
anchor a second reader. Each model was given only the paper's title,
author/affiliation block, and abstract+keywords, verbatim from the PDF
text layer (sha256 `92840bceb41248c74f1d868ecefa9c49df520f3abb5cc39b78d252898c79f682`,
same as every other check in this folder) — nothing else. Raw API
responses preserved in `blind_pass_openrouter_raw.json`. Predictions
below are quoted verbatim from each model's response; scoring against
the primary source was done by hand afterward, against the same
full-text extraction used for every other check in this reading, not by
asking either model to self-report its own accuracy.*

---

# deepseek/deepseek-v3.2

- P1 (0.8): "SIM will be implemented by augmenting a specific type of optimizer (e.g., one based on LLM-generated edits, genetic algorithms, or reinforcement learning) with a structured memory module that logs edit rationales and outcomes." **MET.** The optimizer is LLM-based proposer/selector ("harness engineers"); SIM logs modification, rationale, predicted and observed outcomes, and provenance, keyed by root-cause hypothesis.
- P2 (0.7): "The four experimental domains will include code generation... and at least one other domain like mathematical reasoning, web navigation, or game playing." **NOT MET.** Coding is correctly named as one domain, but the other three (text classification, agentic workspace, engineering design) match none of the three alternatives offered — "agentic workspace" is not web navigation in the benchmark sense (it's built from Harvey LAB/JobBench/GDPval/APEX-Agents, enterprise-agentic tasks, not browser navigation).
- P3 (0.9): "The evaluation will compare SIM against at least two baselines: a 'harness-only' method... and a 'root-cause-only' method..." **MET**, precisely. Harness Transfer (evolved harness, no memory) and Problem-Only Memory (root causes only) are exactly these two conditions, named almost exactly as predicted.
- P4 (0.85): "Cross-dataset comparisons will involve training an initial harness on one benchmark and then continuing optimization on a different, but related, benchmark from the same domain." **MET.** Policy fixed, benchmark/split varies within a domain (e.g., text classification's 3→8 dataset suite).
- P5 (0.8): "Cross-model comparisons will involve taking a harness optimized for one policy model... and using SIM to adapt it for use with a different policy model." **MET.** Benchmark/split fixed, policy family varies (Opus-evolved harness to Gemini policy).
- P6 (0.75): "A limitation discussed will be the increased computational or storage overhead of maintaining and querying the SIM..." **NOT MET.** The Limitations section (read in full) addresses only single-run variance outside coding; no sentence anywhere discusses SIM's own storage or compute overhead.
- P7 (0.7): "The paper will include an ablation study showing that components of SIM (e.g., storing rationales vs. storing only outcomes) each contribute to the performance improvement." **PARTIALLY MET.** An ablation exists (Problem-Only Memory vs. Full SIM) and shows the components matter, but at one coarser cut (root-cause labels vs. full record) rather than the finer rationale-alone-vs-outcomes-alone breakdown predicted.
- P8 (0.65): "The final reported scores in the coding domain (the 2.36 point average improvement) will be measured on a held-out test set not used during the continual optimization process." **MET**, precisely. §3.1: "Only evolve-set feedback is available for proposing edits, selecting candidates, updating SIM, or deciding when to stop" — held-out scores never reach the optimizer.

**Tally: 5 MET (P1, P3, P4, P5, P8), 2 NOT MET (P2, P6), 1 PARTIALLY MET (P7).**

---

# meta-llama/llama-4-maverick

- P1 (0.8): "The paper will propose a specific data structure or representation for Self-Improvement Memory (SIM) that allows it to effectively store and retrieve information about past edits." **MET**, though close to definitionally true given the named contribution.
- P2 (0.9): "The experiments will involve comparing SIM to baselines that do not use memory or use a simpler form of memory, such as storing only the most recent edits." **MET** on the core disjunct — Cold Start and Harness Transfer use no memory, Problem-Only Memory is a simpler form — though the specific illustrative example (recency-windowed memory) is not what the paper does; Problem-Only simplifies by breadth (root-causes only), not recency.
- P3 (0.6): "The four domains mentioned in the abstract will be diverse and include at least one domain that is not related to coding or programming." **MET**, easily — three of four (text classification, workspace, engineering design) are unrelated to coding.
- P4 (0.7): "The paper will discuss the trade-off between the benefits of using SIM... and its potential drawbacks (e.g., increased memory usage or computational overhead)." **NOT MET** — same gap as DeepSeek's P6, found independently: no such discussion exists in the text read.
- P5 (0.5): "The authors will evaluate SIM using metrics beyond just final scores, such as the number of edits required... or the robustness of the optimized harness..." **NOT MET.** The metric throughout is a pass@1/score-style percentage per condition; no distinct edits-to-threshold or robustness metric is reported. Llama's own lowest-but-one confidence on its own list.
- P6 (0.8): "The 'rationale' stored in SIM will be based on some form of automated analysis or annotation, rather than manual labeling or human judgment." **MET.** The same proposer/selector model generates the rationale as part of the optimization loop — this is the same underlying fact behind this reading's flag 6 (self-generated memory content, no independent check), correctly inferred from the abstract alone.
- P7 (0.4): "The paper will mention the potential for SIM to be applied to other areas beyond harness optimization..." **NOT MET.** No such generalization claim appears in Limitations, Conclusion, or Ethics. Llama's own lowest confidence on its list.

**Tally: 4 MET (P1, P2, P3, P6), 3 NOT MET (P4, P5, P7), 0 partial.**

---

# Reading

Both models, with zero exposure to the full paper, this reading, or each
other's output, independently and correctly inferred two structural
facts this reading's own flags depend on: the exact shape of the
Harness-Transfer/Problem-Only-Memory/Full-SIM baseline ladder (DeepSeek
P3), and that SIM's rationale content is self-generated by the
optimizing model rather than independently authored (Llama P6, DeepSeek
P1) — the same fact underlying flag 6. DeepSeek additionally predicted,
correctly and specifically, that the headline coding result would be
measured on held-out data kept from the optimizer (P8) — a precise,
non-obvious hit.

Both models missed the same thing independently: neither predicted, nor
could have been expected to predict from an abstract alone, this
reading's flag 2 (rollout granularity) or flag 5 (the Problem-Only
ablation's length/content confound) — both require reading Table 4 and
the exact Problem-Only Memory definition, respectively, which are not
available from the front matter alone. That is expected, not a gap in
this blind pass: its job was to generate genuinely pre-exposure
predictions, not to rediscover this reading's own primary-source flags.

Both models also independently guessed wrong on the same point — an SIM
storage/compute overhead limitation that the paper does not discuss
(DeepSeek P6, Llama P4) — a shared, specific, checkable miss rather than
two unrelated ones, since both guesses point at the identical absent
sentence.

Llama's own confidence values tracked its accuracy: its two
lowest-confidence predictions (0.4, 0.5) were its only two with no
DeepSeek-independent hit at all among the three it got wrong, and its
three highest (0.8, 0.9, 0.8) were all correct. DeepSeek's confidence
values tracked less cleanly — its highest-confidence item (P3, 0.9) was
its strongest hit, but its lowest-confidence item (P8, 0.65) was also a
precise hit, while a mid-confidence item (P6, 0.75) was a clean miss.

**What this does and does not change.** This closes the specific gap
named in the README's Disclosure and the v1 revision-log entry: this
reading now has a genuinely blind prediction component, run by two
models with no exposure to the paper, this folder, or each other, scored
against the same primary-source extraction as everything else here. It
does not retroactively validate `predictions_fixed_2026-12-09.md`, which
remains disclosed as non-blind and carries the same weak evidentiary
standing as before — this file supplements it with a clean data point
rather than repairing it. It also does not by itself decide whether this
reading should merge into the series' main table; that the gate named
was about the disclosure, and the disclosure can now say a real blind
pass exists, is a fact for the operator to weigh, not an automatic
promotion.
