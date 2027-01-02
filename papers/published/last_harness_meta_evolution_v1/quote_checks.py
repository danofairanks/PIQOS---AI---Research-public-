"""Check every double-quoted string used in last_harness_meta_evolution_v1.md
that claims to be the paper's own text against the text layer of arXiv
2604.21003v3's own PDF. Needs `pdftotext` on PATH and the PDF itself (not
stored in this repo; sha256 of the copy read is in the reading and in
EXPECTED_SHA256 below, checked against it at runtime).

Excluded from QUOTES (and why): "Diverse tasks" / "No human harness
engineering at all" are this reading's own predictions-file labels
(predictions_fixed_2027-01-02.md), written in the reader's own words before
the PDF was opened, not a claim about the paper's exact casing or wording.
"Reviewer and solver are the same model in the primary regime" is quoted
from a sibling reading (guard_regret_guided_harness_reading_v1.md S5.5),
already verified there, not a claim about this paper's text. "the authors"
is this reading's own stylistic device (see its Disclosure section).
"can... be set as" is this reading's own ellipsis-compressed paraphrase of
a fragment already checked in full elsewhere in QUOTES ("can all be set as
worker agents WH").

Usage: python3 quote_checks.py /path/to/2604.21003.pdf
"""
import subprocess
import sys
import hashlib
import re

EXPECTED_SHA256 = "7e2ca0b38d334f4ff10bbe30634c5fe50f2d3131aba75938ba8df4367a2bee73"

QUOTES = [
    # Title is not checked here: the PDF's own title page renders it in
    # small caps with a space inserted between every letter and a curly
    # apostrophe ("T HE L AST H ARNESS YOU ' LL..."), a typesetting artifact
    # pdftotext cannot be asked to undo without risking false positives
    # elsewhere. The title string used throughout the reading is the one
    # arxiv.org's own metadata/abstract page gives, which is how this
    # reading's task was seeded in the first place, not a claim checked
    # against this PDF's text layer.
    "Technical Report",
    "so that adapting an agent to a novel domain requires no human harness engineering at all",
    "painstaking",
    "expert-driven",
    "checklist of verifiable conditions the evaluator uses to judge completion",
    "automated prompt optimization methods such as LLM-AutoDiff (Yin & Wang, 2025)",
    "they do not address the full harness",
    "AdaL (SylphAI, 2026), Claude Code (Anthropic, 2025), and Codex (OpenAI, 2025) are harnesses for general-purpose software engineering",
    "The harness-based agents described in Section 2.1—AdaL, Claude Code, Codex, and OpAgent—can all be set as worker agents WH",
    "In the current system, Λ is designed by human engineers and remains fixed throughout the evolution process.",
    "Λ is designed by human engineers and remains fixed",
    "initial evolution blueprint Λ(0)",
    "Final performance: task pass rate after a fixed number of iterations",
    "well-optimized Λ(best)",
    "enable the harness evolution loop to rapidly adapt to any novel task—producing effective worker harnesses with fewer iterations and less compute than a manually designed harness evolution loop.",
    "We plan to follow up with empirical results on diverse workflows that have resisted easy automation even with state-of-the-art agents and harnesses",
    "empirical results on diverse workflows",
    "we will release a product built on the learned evolution blueprint Λ(best)",
    "product built on the learned evolution blueprint",
    "no harness engineering expertise required",
    "achieved state-of-the-art results on We",
    "are themselves products of highly intensive, specialized human engineering",
]


def norm(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*—\s*", "—", s)  # paper sets em-dashes with no surrounding spaces
    return s


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 quote_checks.py /path/to/pdf")
        sys.exit(1)
    pdf_path = sys.argv[1]
    actual_sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
    sha_ok = actual_sha == EXPECTED_SHA256
    print(f"PDF sha256: {actual_sha}")
    print(f"Matches committed sha256 in reading: {sha_ok}")

    text = subprocess.run(
        ["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True
    ).stdout
    # "automation" wraps across a line break as "au-\ntomation" in the
    # source; this is a typesetting hyphenation, not a compound word, so
    # it is rejoined explicitly rather than via a general rule that could
    # wrongly rejoin a genuine hyphenated compound elsewhere.
    text = text.replace("au-\ntomation", "automation")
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
