"""Check every double-quoted string used in this reading's main file against
the text layer of the paper's own PDF. Needs `pdftotext` on PATH and the PDF
itself (not stored in this repo; sha256 below).

Usage: python3 quote_checks.py /path/to/paper.pdf
"""
import subprocess
import sys
import hashlib
import re

EXPECTED_SHA256 = "469fdb0f1673ab1aacce96d24a8a1f6a0c35a479db799e4574e65a3beb38678f"

QUOTES = [
    "Harness Learning Enables",
    "Generalizable Test-Time Adaptation",
    "We introduce harness learning, which trains a proposer model to revise",
    "a solver’s harness using execution feedback",
    "We formulate this process as meta-learning over executable programs",
    "with harness revisions playing the role of weight updates in gradient-",
    "based adaptation",
    "At test time, the proposer uses feedback from successive executions on a",
    "new task to refine the harness, without performing any parameter-space",
    "update",
    "the ability to adapt at test time transfers to unseen tasks",
    "Policies trained on individual revisions",
    "can continue improving harnesses over multiple rounds, while the",
    "benefits of training on revision sequences vary across settings",
    "the trained 4B proposer outperforms the",
    "35B teacher on average",
    "Both training stages improve mean single-revision scores",
    "on 21 unseen families, from 0.32 for Base to 0.62 after RL",
    "the trained 4B proposer’s revisions score",
    "above those of its 35B teacher on average (0.62 versus 0.56) under the",
    "same revision protocol",
    "The teacher achieves higher scores under oracle best-of-eight selection",
    "Learning from execution outcomes after",
    "supervised initialization can therefore raise average proposal quality",
    "above the teacher’s",
    "The main figures exclude five unseen families that",
    "both the 4B proposers and the teacher find hard to address with an",
    "algorithmic harness: knight_swap,",
    "letter_jumble, modulo_grid, sokoban, and ab",
    "Over all 26 unseen families, mean scores are 0.282 for Base, 0.415 for",
    "SFT, 0.528 for Single-step RL, and 0.501 for the teacher",
    "On the 27 families with teacher results in the 28-family comparison,",
    "mean scores are 0.600 for Single-step RL and 0.567 for the teacher",
    "Teacher averages cover 32 families overall and 27 in the 28-family",
    "comparison",
    "Training updates only the proposer",
    "At test time, its parameters θ and the solver’s parameters",
    "remain fixed while the harness changes",
    "Qwen3.5-4B proposer and solver",
    "Qwen3-4B proposer, Qwen3-8B solver",
    "Teacher",
    "Qwen3.6-35B-A3B",
    "a teacher receives the seed harness and its execution",
    "report and proposes edits",
    "Each run uses 80 proposals, so the",
    "comparison matches the number of proposals per run and leaves total",
    "compute and feedback unmatched",
    "The best-run score is therefore not a matched-budget comparison with the",
    "best of 80 independent revisions",
    "Composition-prompt RL produces fewer structurally composed harnesses at",
    "the later checkpoint, decreasing from 12 to 7 among 40 probe draws as",
    "the mean score increases slightly",
    "Under the tool-use reward, composed tool loops decline from 25 of 40",
    "draws at initialization to one at checkpoint 14",
    "These probes do not isolate the effects of the",
    "reward terms",
    "Differences in training and selection procedures prevent attributing",
    "this contrast solely to the starting harness",
    "providing no evidence that the fixed later-round states improve",
    "repeated revision",
    "Harness-R1 trains an editor through supervised initialization and",
    "reinforcement learning with a frozen",
    "solver, a training recipe similar to ours",
    "Limitations and Future Work",
    "Our Reasoning Gym supervision is limited to",
    "the harness designs produced by a single 35B teacher",
    "We keep the solver fixed during training, so our experiments",
    "do not examine whether learning to generate harnesses and learning to",
    "use them can reinforce each other",
    "Feedback can also fail to sustain improvement",
]


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 quote_checks.py /path/to/pdf")
        sys.exit(1)
    pdf_path = sys.argv[1]
    actual_sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
    sha_ok = actual_sha == EXPECTED_SHA256
    print(f"PDF sha256: {actual_sha}")
    print(f"Matches committed sha256 in README: {sha_ok}")

    text = subprocess.run(
        ["pdftotext", "-raw", pdf_path, "-"], capture_output=True, text=True
    ).stdout
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    text_norm = norm(text)

    found = 0
    for q in QUOTES:
        q_norm = norm(q)
        ok = q_norm in text_norm
        found += ok
        mark = "OK" if ok else "MISSING"
        print(f"  [{mark}] {q!r}")
    print(f"\n{found} of {len(QUOTES)} quoted fragments found in the text layer.")


if __name__ == "__main__":
    main()
