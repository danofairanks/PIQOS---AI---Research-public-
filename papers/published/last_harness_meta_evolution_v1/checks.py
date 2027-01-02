"""Structural checks on arXiv:2604.21003v3, "The Last Harness You'll Ever
Build" (Seong, Yin, Zhang, Shi; Sylph.AI).

This paper reports no numeric results (no table of scores, no percentage,
no p-value, no measured cost) anywhere in its main text -- the central
finding of this reading. There is therefore no statistic to recompute in
the way this series' other `checks.py`/`checks_arithmetic.py` scripts
recompute a paper's own printed numbers. What this script does instead:

 1. Verifies the PDF's sha256 against the value recorded in the reading.
 2. Counts the running page-header string to corroborate the stated page
    count (7) without needing a separate `pdfinfo` dependency.
 3. Scans the full text for common empirical-result markers (percentages,
    p-values, accuracy/outperform/SOTA language) and prints every match
    with line context, so the "zero empirical results" claim is a
    mechanically produced list, not an unchecked impression.
 4. Classifies the reference list by venue type (peer-reviewed / company
    engineering blog / non-peer-reviewed preprint / self-citation or
    same-company citation / book) and counts each class.
 5. Confirms the symbol set introduced in Eq. 1 (Lambda, W_H, H^(0), V, E)
    recurs consistently in both Algorithm 1's Require line and Algorithm
    2's body, and that Table 1's meta-learning correspondence has the row
    count the reading states.

Standard library only. Needs `pdftotext` on PATH and the paper's own PDF
(not stored in this repo; sha256 below).

Usage: python3 checks.py /path/to/2604.21003.pdf
"""
import subprocess
import sys
import hashlib
import re

EXPECTED_SHA256 = "7e2ca0b38d334f4ff10bbe30634c5fe50f2d3131aba75938ba8df4367a2bee73"

EMPIRICAL_MARKER_PATTERN = re.compile(
    r"%|p\s*=\s*0|p\s*<\s*0|\bn\s*=\s*[0-9]|\baccuracy\b|\boutperform|\bSOTA\b|"
    r"state-of-the-art result|improvement of|\bbaseline\b|95% CI|win rate|"
    r"pass rate|pass@|\bF1\b|\bprecision\b|\brecall\b",
    re.IGNORECASE,
)

# (authors/entry, venue classification)
REFERENCES = [
    ("Anthropic, Claude code: Best practices for agentic coding (2025)", "company_blog"),
    ("Guo et al., OpAgent (arXiv:2602.13559, 2026)", "preprint_non_peer_reviewed"),
    ("Lopopolo, Harness engineering... (OpenAI Engineering Blog, 2026)", "company_blog"),
    ("OpenAI, Introducing Codex (2025)", "company_blog"),
    ("Rajasekaran, Harness design for long-running application development (Anthropic Engineering Blog, 2026)", "company_blog"),
    ("SylphAI, AdaL: The self-evolving AI coding agent (2026)", "same_company_no_venue"),
    ("Thrun & Pratt, Learning to Learn (Springer, 1998)", "peer_reviewed_book"),
    ("Trivedy, The anatomy of an agent harness (LangChain Blog, 2026)", "company_blog"),
    ("Yin & Wang, LLM-AutoDiff (2025, no venue/identifier given)", "self_citation_no_venue"),
    ("Zhou et al., WebArena (ICLR, 2024)", "peer_reviewed_conference"),
]


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 checks.py /path/to/pdf")
        sys.exit(1)
    pdf_path = sys.argv[1]

    actual_sha = hashlib.sha256(open(pdf_path, "rb").read()).hexdigest()
    print(f"PDF sha256: {actual_sha}")
    print(f"Matches committed sha256 in reading: {actual_sha == EXPECTED_SHA256}")
    print()

    text = subprocess.run(
        ["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True
    ).stdout
    lines = text.splitlines()

    header_count = sum(1 for ln in lines if ln.strip() == "Technical Report")
    print(f"'Technical Report' running-header count: {header_count} (expected 7, one per page)")
    print()

    print("Empirical-result-marker scan (every match, with line number):")
    hits = 0
    for i, ln in enumerate(lines, start=1):
        if EMPIRICAL_MARKER_PATTERN.search(ln):
            hits += 1
            print(f"  line {i}: {ln.strip()}")
    print(f"  {hits} line(s) matched.")
    print(
        "  Expected 2: one naming OpAgent's (cited related work's) WebArena result, "
        "one from S3.3's prospective list of metrics the evaluation protocol *would* "
        "measure -- neither is a number this paper itself reports."
    )
    print()

    print("Reference list classification:")
    counts = {}
    for entry, cls in REFERENCES:
        counts[cls] = counts.get(cls, 0) + 1
        print(f"  [{cls}] {entry}")
    print(f"\n  Totals: {counts}")
    print(f"  {len(REFERENCES)} references total; "
          f"{counts.get('company_blog', 0)} company engineering blog posts, "
          f"{counts.get('same_company_no_venue', 0) + counts.get('self_citation_no_venue', 0)} "
          f"same-company/self-citations with no independent venue, "
          f"{counts.get('peer_reviewed_book', 0) + counts.get('peer_reviewed_conference', 0)} peer-reviewed.")
    print()

    eq1_line = next((ln for ln in lines if "Λ = (WH , H(0) , V, E)" in ln), None)
    algo1_require = next((ln for ln in lines if "Require:" in ln and "Worker Agent" in ln), None)
    algo2_body = next((ln for ln in lines if "historyi" in ln and "OOP(ti" in ln), None)
    print("Symbol-consistency check (Eq. 1 vs Algorithm 1 Require line vs Algorithm 2 body):")
    print(f"  Eq. 1 line found: {eq1_line is not None} -> {eq1_line!r}")
    print(f"  Algorithm 1 Require line found: {algo1_require is not None} -> {algo1_require!r}")
    print(f"  Algorithm 2 inner-loop call line found: {algo2_body is not None} -> {algo2_body!r}")
    print()

    table1_rows = [
        "Parameters being adapted",
        "Adaptation procedure",
        "Inner loop: gradient updates",
        "Outer loop: meta-gradient update",
        "Meta-train tasks",
        "Meta-test tasks",
        "Objective: fast adaptation",
    ]
    found_rows = sum(1 for row in table1_rows if any(row in ln for ln in lines))
    print(f"Table 1 row check: {found_rows} of {len(table1_rows)} expected left-column cells found verbatim.")


if __name__ == "__main__":
    main()
