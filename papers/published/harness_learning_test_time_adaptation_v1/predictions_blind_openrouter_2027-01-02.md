*Genuinely blind predictions, run in place of a self-authored blind-predictions
file (see this reading's Disclosure: the reader had already fetched this
paper's full text earlier in the same broader session, before this specific
reading was staged, so a self-written "blind" file would repeat the exact
gap `sim_crsi_harness_memory/` had to disclose and patch). Two models, each
called directly via raw OpenRouter API (`blind_pass_openrouter.py`) — no
filesystem tie to this session, no repository context, no prior exposure to
this paper beyond what is quoted below. Each model was given only the
paper's title, author block, and abstract, verbatim from the PDF text layer
(sha256 `469fdb0f1673ab1aacce96d24a8a1f6a0c35a479db799e4574e65a3beb38678f`) —
nothing else. Unlike `sim_crsi_harness_memory/`'s blind pass, no institutional
affiliation was given, because this paper's own text prints none near the
author names (only equal-contribution / project-lead / equal-advising
footnote markers); the CMU/JHU affiliation reported elsewhere in this reading
comes from the Acknowledgment section, deliberately excluded from the front
matter these models saw. Raw API responses preserved in
`blind_pass_openrouter_raw.json`. Predictions below are quoted verbatim from
each model's response; scoring against the primary source was done by hand
afterward, against the same full-text extraction used for every other check
in this reading, not by asking either model to self-report its own accuracy.*

---

# deepseek/deepseek-v3.2

- P1 (0.85): "The proposer model is a neural network, likely an encoder-decoder Transformer, that takes as input the current harness code and execution feedback... and outputs revised harness code as a sequence of tokens." **PARTIALLY MET.** Functionally correct (the proposer reads the harness and a report, outputs a code edit as text), but the architecture guess is off: the proposer is an autoregressive decoder-only language model (Section 3.2: "A policy πθ(y | x) is an autoregressive language model"), not an encoder-decoder.
- P2 (0.9): "execution feedback... consists of, at minimum, a binary success/failure signal or a scalar reward derived from task performance metrics." **MET.** The grader assigns scores in [0, 1] (§4.1); rewards are exactly this kind of scalar task-performance signal (Eq. 6, Eq. 11).
- P3 (0.8): "compares... against at least one baseline method that performs test-time adaptation via gradient-based fine-tuning of the solver model's parameters." **NOT MET.** No such baseline appears; every compared condition (Base, SFT, Single-step RL, Multistep RL, Teacher) keeps the solver's parameters frozen. Parameter-updating adaptation is discussed only as related/future work (Ornith).
- P4 (0.75): "an ablation study removing the use of execution feedback during test-time adaptation, resulting in a performance drop." **NOT MET.** No feedback-ablation experiment of this shape is run; the paper compares trained vs. untrained proposers, not feedback-present vs. feedback-absent at fixed training.
- P5 (0.7): "the test tasks are from the same broad domain... as the training tasks but involve distinct formats or knowledge not seen during proposer training." **MET**, precisely — this is exactly how Reasoning Gym's unseen families and the HotpotQA-to-MuSiQue/2WikiMultihopQA transfer are constructed.
- P6 (0.95): "harness is represented as code in a specific... DSL, and the paper will include examples of harness code before and after revision." **MET.** The harness is executable Python, edited via SEARCH/REPLACE; Figures 1, 7, and 12 all show before/after harness structure.
- P7 (0.9): "policies trained on individual revisions... whereas the 'revision sequences' variant is trained on trajectories of multiple successive revisions; the paper will present separate results for these two training schemes." **MET**, precisely — this is exactly Single-step RL vs. Multistep RL.
- P8 (0.6): "A stated limitation will be that harness learning is ineffective... when the proposer model is significantly smaller or less capable than the solver model." **NOT MET.** No such limitation is stated; in the QA setting a 4B proposer successfully revises harnesses for an 8B solver, and Appendix F's limitations concern teacher capability, agentic training, and joint proposer/solver optimization — not a proposer/solver capability gap.

**Tally: 4 MET (P2, P5, P6, P7), 1 PARTIALLY MET (P1), 3 NOT MET (P3, P4, P8).**

---

# meta-llama/llama-4-maverick

- P1 (0.8): "The proposer model is likely a neural network, given that it is trained with reinforcement learning and is used to revise harnesses." **MET**, though close to definitionally true given what is stated in the abstract.
- P2 (0.7): "a comparison between harness learning and other meta-learning or test-time adaptation methods that update model weights." **NOT MET.** Weight-updating methods (e.g., Ornith) appear only in Related Work and Future Work discussion, never as an experimental comparison condition.
- P3 (0.9): "experiments on reasoning and multi-hop question answering will use existing benchmark datasets, such as those from the NLP or machine learning literature." **MET**, clearly — Reasoning Gym, HotpotQA, MuSiQue, and 2WikiMultihopQA are all established external benchmarks.
- P4 (0.6): "The reinforcement learning algorithm used... is likely an off-policy method, such as Q-learning or a variant of it." **NOT MET.** Training uses GRPO (§3.2), an on-policy policy-gradient method in the PPO family, not an off-policy value-based method.
- P5 (0.8): "The authors will analyze the types of harness revisions that the proposer model tends to propose, and discuss their relevance to the task at hand." **MET.** §6.2's "Qualitative analysis of learned harnesses" does exactly this (interpreter loops, tool-loop composition, retrieval restructuring).
- P6 (0.7): "The paper will discuss the computational cost of harness learning, particularly in comparison to other test-time adaptation methods." **NOT MET.** No wall-clock or token-cost accounting for harness learning appears anywhere in the main text or appendices read for this reading, and no comparison of adaptation cost against other TTA methods is made.
- P7 (0.8): "The results will show that harness learning is more effective for certain types of tasks or datasets than others." **MET**, clearly — §6.3 is an extended discussion of exactly this (why QA gains accumulate over more rounds than Reasoning Gym gains), and Tables 9/14 show substantial per-family heterogeneity.

**Tally: 4 MET (P1, P3, P5, P7), 3 NOT MET (P2, P4, P6).**

---

# Reading

Both models, with zero exposure to the full paper or to each other's output,
independently predicted a transfer-evaluation design close to what the paper
actually runs (DeepSeek P5, implicitly Llama's framing) and that the paper
would report uneven effectiveness across task types (DeepSeek's transfer
framing, Llama's explicit P7) — a real structural feature of the results
(Tables 9 and 14's per-family spread, §6.3's discussion of Reasoning-Gym vs.
QA).

Both models also missed the same thing, independently but in the same
direction: each expected a baseline or comparison condition that updates
model weights at test time or during adaptation (DeepSeek P3: a
gradient-fine-tuning baseline; Llama P2: a weight-updating meta-learning/TTA
comparison). Neither such condition exists anywhere in the paper's
experiments — every compared method (Base, SFT, Single-step RL, Multistep
RL, Teacher) keeps both the proposer's and the solver's parameters frozen at
test time, and weight-updating approaches (Ornith) are cited only in Related
Work. This is a specific, checkable, shared miss in one direction, not two
unrelated guesses: both models anticipated the contrast the paper's actual
design omits.

DeepSeek additionally and correctly predicted, in detail, the separation
between single-step and multistep (revision-sequence) training as a named
methodological axis (P7) and the code-as-harness representation with
worked before/after examples (P6) — both precise, non-obvious hits for a
model given only the abstract. Its one architectural guess that went beyond
what the abstract licenses (P1's "encoder-decoder Transformer") was the one
prediction scored as partial rather than a clean hit or miss.

Neither model predicted, nor could have been expected to predict from the
front matter alone, this reading's central finding — that the headline
21-family "unseen" comparison is the most favorable of four denominators
the paper's own Table 9 reports, and that the five families excluded to
reach it are exactly the five where the teacher beats the trained proposer.
That finding requires reading Table 9 and Appendix B.1 directly and is not
derivable from an abstract. That is expected, not a gap in this blind pass:
its job was to generate genuinely pre-exposure predictions, not to
rediscover this reading's own primary-source finding.

**What this does and does not change.** This gives the reading a genuinely
blind prediction component, run by two models with no exposure to the paper
or to each other, scored against the same primary-source extraction as
every other check here. It does not substitute for primary-source
verification of the paper's own numbers (that is `checks.py` and
`quote_checks.py`), and it does not by itself decide how this reading's
findings should be weighed — that is for the operator, not an automatic
promotion.
