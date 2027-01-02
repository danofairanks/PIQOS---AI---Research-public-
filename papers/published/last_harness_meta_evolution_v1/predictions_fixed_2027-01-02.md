# Predictions fixed before reading: arXiv 2604.21003, "The Last Harness You'll Ever Build"

*AI-assisted. Written before the paper was opened or fetched, from the title, author line and abstract only (reproduced in the reading's own Scope line). The order is the evaluator's own record and is not independently timestamped.*

**Known before reading:** the title, the four author names (Haebin Seong, Li Yin, Haoran Zhang, Zhan Shi), and the abstract's own description of a two-level framework — an inner Harness Evolution Loop (Worker Agent `W_H`, adversarial Evaluator Agent `V`, Evolution Agent `E`) optimizing a harness `H` for one task, and an outer Meta-Evolution Loop optimizing the evolution blueprint `Λ = (W_H, H^(0), V, E)` itself across "diverse tasks" so that a new domain needs "no human harness engineering at all." No other section of the paper has been read.

| # | Prediction | Confidence |
|---|---|---|
| P1 | The "no human harness engineering at all" claim does not survive contact with the actual setup: the initial harness `H^(0)`, the Evaluator's scoring criteria, or the task distribution used to train the Meta-Evolution Loop is still human-authored or human-chosen | 0.75 |
| P2 | No ablation isolates the Meta-Evolution Loop's own contribution from the inner Harness Evolution Loop alone — i.e., the paper does not show the learned blueprint `Λ^(best)` beating a fixed or hand-picked evolution blueprint, only that some evolution loop beats a static harness | 0.65 |
| P3 | "Diverse tasks" resolves to a small, fixed set of benchmark domains (single digits), and the held-out tasks used to demonstrate "rapid convergence on any new task" come from the same narrow domain family the meta-loop was trained on, not a qualitatively different one | 0.60 |
| P4 | The adversarial Evaluator Agent `V`'s scoring criteria are at least partly human-specified (a prompt, a rubric, named failure categories) rather than learned end-to-end | 0.55 |
| P5 | The compute cost of the outer Meta-Evolution Loop itself (number of tasks, blueprint candidates, or total model calls to produce `Λ^(best)`) is reported sparsely or only partially, leaving the "automating the design of the automation itself" claim hard to cost against simply hand-designing blueprints per task | 0.55 |
| P6 | At least one compared hand-written-harness baseline is a single, non-iterated guess rather than a harness a human expert iterated on over multiple rounds | 0.50 |
| P7 | The paper does not address whether the adversarial Evaluator `V` shares model family or weights with the Worker Agent `W_H` it scores — the same policy/proposer/selector/judge-family confound already found undiscussed in `guard_regret_guided_harness_reading_v1.md` (§5.5) and `sim_crsi_harness_memory/` (flag 7) | 0.65 |
| P8 | No formal non-regression or safety guarantee (a GUARD-style theorem bounding held-out performance loss) is offered — this is an empirical meta-learning paper, not a theory paper, despite "we formalize the correspondence to meta-learning" | 0.55 |

Decision rule fixed with it: score each prediction only after the sections that bear on it are read; an absence is reported as "not found by reading and full-text search of the sections read," not as absence from the paper outright, unless the whole text layer is searched.
