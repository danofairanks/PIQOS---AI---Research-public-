#!/usr/bin/env python3
"""Link a review-feedback issue to its open review request and close the loop."""

from __future__ import annotations

import os
import re
import urllib.parse
from pathlib import Path
from typing import Any

from reviewer_common import (
    STATIC_LABELS,
    add_labels,
    api,
    ensure_label,
    get_issue,
    issue_path,
    load_index,
    paginate,
    repo,
    section_value,
)


def extract_paper_path(body: str, index_paths: list[str]) -> str | None:
    reference = section_value(body, "Paper reference").strip()
    if not reference:
        return None
    reference = urllib.parse.unquote(reference)
    reference = reference.strip().strip("<>").strip("`")
    link = re.search(r"\((https?://[^)]+)\)", reference)
    if link:
        reference = link.group(1)

    path_match = re.search(r"papers/(?:published|drafts)/[A-Za-z0-9._/-]+?\.md", reference)
    if path_match:
        candidate = path_match.group(0)
        if candidate in index_paths:
            return candidate

    candidate = reference.strip().strip("`").lstrip("./")
    if candidate in index_paths:
        return candidate

    matches = [
        path
        for path in index_paths
        if path.endswith("/" + candidate) or Path(path).name == candidate
    ]
    if len(matches) == 1:
        return matches[0]
    if matches:
        matches.sort(key=lambda path: (0 if "/published/" in path else 1, path))
        return matches[0]
    return None


def already_linked(issue_number: int) -> bool:
    comments = paginate(f"{issue_path(issue_number)}/comments")
    return any(
        "reviewer-pipeline feedback-linked" in (comment.get("body") or "")
        for comment in comments
    )


def post_comment(issue_number: int, body: str) -> None:
    api("POST", f"{issue_path(issue_number)}/comments", {"body": body})


def main() -> None:
    issue_number = int(os.environ["ISSUE_NUMBER"])
    feedback = get_issue(issue_number)
    labels = {label["name"] for label in feedback.get("labels", [])}
    if "review-feedback" not in labels:
        print(f"Issue #{issue_number} is not review feedback; nothing to do.")
        return
    if already_linked(issue_number):
        print(f"Issue #{issue_number} is already linked; nothing to do.")
        return

    _, papers = load_index()
    paper = extract_paper_path(feedback.get("body") or "", list(papers))
    if not paper:
        post_comment(
            issue_number,
            "Could not identify a paper reference from this feedback issue. "
            "A maintainer can link it to the review request manually.\n\n"
            "<!-- reviewer-pipeline feedback-unmatched -->",
        )
        print(f"Could not match a paper reference on feedback #{issue_number}.")
        return

    candidates = [
        issue
        for issue in paginate(
            f"/repos/{repo()}/issues", {"state": "open", "labels": "review-requested"}
        )
        if "pull_request" not in issue
        and f'paper="{paper}"' in (issue.get("body") or "")
    ]
    author = (feedback.get("user") or {}).get("login") or ""
    chosen: dict[str, Any] | None = None
    if candidates:
        author_matches = [
            issue
            for issue in candidates
            if re.search(
                rf"@{re.escape(author)}\b", issue.get("body") or "", re.IGNORECASE
            )
        ]
        if author_matches:
            chosen = author_matches[0]
        elif len(candidates) == 1:
            chosen = candidates[0]

    if not chosen:
        post_comment(
            issue_number,
            f"No single open review request matched `{paper}` for this feedback issue. "
            "A maintainer can link it manually.\n\n"
            "<!-- reviewer-pipeline feedback-unmatched -->",
        )
        print(f"No unique open review request matched feedback #{issue_number} ({paper}).")
        return

    recommendation = section_value(feedback.get("body") or "", "Recommendation")
    feedback_url = feedback.get("html_url") or (
        f"https://github.com/{repo()}/issues/{issue_number}"
    )
    request_number = chosen["number"]
    link_comment = (
        f"Feedback submitted in #{issue_number} by @{author}. "
        f"Recommendation: {recommendation or 'not stated'}.\n\n"
        f"See feedback: {feedback_url}"
    )
    post_comment(request_number, link_comment)

    feedback_comment = (
        f"Linked to review request #{request_number}.\n\n"
        f"<!-- reviewer-pipeline feedback-linked request=\"{request_number}\" -->"
    )
    post_comment(issue_number, feedback_comment)

    ensure_label(
        "reviewed",
        STATIC_LABELS["reviewed"]["color"],
        STATIC_LABELS["reviewed"]["description"],
    )
    add_labels(request_number, ["reviewed"])
    api("PATCH", issue_path(request_number), {"state": "closed"})
    print(f"Linked feedback #{issue_number} to review request #{request_number} and closed it.")


if __name__ == "__main__":
    main()
