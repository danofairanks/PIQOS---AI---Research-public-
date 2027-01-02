"""Check every double-quoted string used in this reading's README.md against
the text layer of the paper's own PDF. Needs `pdftotext` on PATH and the PDF
itself (not stored in this repo; sha256 of the copy read is in README.md and
in this script's own QUOTES list is checked against it at runtime).

Usage: python3 quote_checks.py /path/to/2611.18856v2.pdf
"""
import subprocess
import sys
import hashlib
import re

EXPECTED_SHA256 = "92840bceb41248c74f1d868ecefa9c49df520f3abb5cc39b78d252898c79f682"

QUOTES = [
    "Self-Improvement Memory Enables Continual",
    "Recursive Self-Improvement",
    "SIM achieves higher final scores",
    "Across ten independent source runs in",
    "an Opus-evolved harness starts at 68.41 on Gem",
    "ini, below the seed harness",
    "FewShotAll harness starts at 72.92 on",
    "the target suite, below the seed",
    "Only evolve-set feedback is available for propos",
    "Each attempt stores",
    "the modification and its rationale",
    "even when the edit regresses",
    "or fails to fix a predicted task",
    "SIM improves final scores in all six dataset",
    "transitions",
    "Full SIM finishes highest in all",
    "six settings, exceeding Harness Transfer by 2.43",
    "it ranges from 1.82 points",
    "below Harness",
    "Transfer to 2.40 above it",
    "Cold Start gains more than",
    "Full SIM (3.40 versus 2.20 points) but finishes",
    "lower (72.00 versus 73.60)",
    "Continuation improves over fresh RSI",
    "in two of the three subsequent generations",
    "finishing 0.8 points lower on",
    "The mean paired ad",
    "vantage is 2.36 points",
    "p = 0.003",
    "signed-rank check gives p = 0.006",
    "dz = 1.28",
    "Full SIM loses 3",
    "successful rollouts out of 225",
    "independent RSI",
    "repetitions focus on coding; the other domains",
    "are evaluated with one run per condition",
    "A self-modifying harness could sat",
    "isfy an evaluator without solving the intended",
    "task",
    "We keep held-out feedback away from",
    "the optimization agents",
    "Workspace scores may also re",
    "flect biases of the LLM judge",
    "Gemini 3.8 Flash also serves as proposer and",
    "selector in the main comparisons",
    "we adopt RRSI",
    "s environments, seed harnesses,",
    "and evaluation interfaces",
    "the same HS with",
    "root causes only, omitting modifications, out",
    "comes, and provenance",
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
